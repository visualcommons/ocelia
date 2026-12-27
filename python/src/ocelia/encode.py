"""Runs a teacher over images and text. Preprocessing is always `ocelia-preprocess`."""

from collections import deque
from concurrent.futures import ThreadPoolExecutor
from itertools import batched

import numpy as np
import ocelia_native
import torch

from ocelia import data

DEVICE = "cuda"
SIGLIP = {"filter": "bilinear", "fit": "squash", "mean": [0.5] * 3, "std": [0.5] * 3}
CLIP = {
    "filter": "bicubic",
    "fit": "centre-crop",
    "mean": [0.48145466, 0.4578275, 0.40821073],
    "std": [0.26862954, 0.26130258, 0.27577711],
}


class Siglip:
    """SigLIP and SigLIP 2 checkpoints in Hugging Face format."""

    def __init__(self, name: str):
        from transformers import AutoModel, AutoTokenizer

        path = data.model_path(name, ["*.json", "*.safetensors", "*.model"])
        self.model = AutoModel.from_pretrained(path, dtype=torch.float16).to(DEVICE).eval()
        self.tokenizer = AutoTokenizer.from_pretrained(path)
        self.lower = name.startswith("siglip2")  # SigLIP 2 was trained on lower-cased text.
        self.spec = {"size": self.model.config.vision_config.image_size, **SIGLIP}

    def images(self, pixels):
        return self.model.get_image_features(pixel_values=pixels.half())

    def texts(self, texts):
        if self.lower:
            texts = [t.lower() for t in texts]
        tokens = self.tokenizer(
            texts, padding="max_length", max_length=64, truncation=True, return_tensors="pt"
        )
        return self.model.get_text_features(input_ids=tokens["input_ids"].to(DEVICE))


class OpenClip:
    """The LAION checkpoint with an XLM-RoBERTa text tower."""

    def __init__(self, name: str):
        import open_clip
        from transformers import PreTrainedTokenizerFast

        path = data.model_path(name, ["open_clip_pytorch_model.bin", "tokenizer.json"])
        # The repository has no config. Its architecture is one that open_clip knows by name.
        self.model = open_clip.create_model(
            "xlm-roberta-base-ViT-B-32", pretrained=f"{path}/open_clip_pytorch_model.bin"
        )
        self.model = self.model.half().to(DEVICE).eval()
        self.tokenizer = PreTrainedTokenizerFast(
            tokenizer_file=f"{path}/tokenizer.json", pad_token="<pad>"
        )
        self.spec = {"size": 224, **CLIP}

    def images(self, pixels):
        return self.model.encode_image(pixels.half())

    def texts(self, texts):
        tokens = self.tokenizer(
            texts, padding=True, max_length=77, truncation=True, return_tensors="pt"
        )
        return self.model.encode_text(tokens["input_ids"].to(DEVICE))


class _Pool(torch.nn.Module):
    """MEXMA-SigLIP2's step from word states to one vector. Names follow its weight file."""

    def __init__(self):
        super().__init__()
        nn = torch.nn
        self.probe = nn.Parameter(torch.zeros(1, 1, 1024))
        self.attention = nn.MultiheadAttention(1024, 16, batch_first=True)
        self.layernorm = nn.LayerNorm(1024, eps=1e-5)
        self.mlp = nn.ModuleDict({"fc1": nn.Linear(1024, 4304), "fc2": nn.Linear(4304, 1024)})
        self.projector = nn.Linear(1024, 1152)

    def forward(self, x, padding):
        # The authors attend to padding too. Hiding it makes a text's vector its own.
        x = self.attention(self.probe.expand(len(x), -1, -1), x, x, key_padding_mask=padding)[0]
        inner = self.mlp["fc1"](self.layernorm(x))
        return self.projector(x + self.mlp["fc2"](torch.nn.functional.silu(inner)))[:, 0]


class Mexma:
    """SigLIP 2's photo tower with the MEXMA text tower."""

    def __init__(self, name: str):
        from safetensors.torch import load_file
        from transformers import (
            PreTrainedTokenizerFast,
            SiglipVisionConfig,
            SiglipVisionModel,
            XLMRobertaConfig,
            XLMRobertaModel,
        )

        path = data.model_path(name, ["*.json", "model.safetensors", "*.model"])
        words = XLMRobertaConfig(
            vocab_size=250_002, hidden_size=1024, num_hidden_layers=24, num_attention_heads=16,
            intermediate_size=4096, max_position_embeddings=514, type_vocab_size=1,
            layer_norm_eps=1e-5,
        )  # fmt: skip
        photo = SiglipVisionConfig(
            hidden_size=1152, intermediate_size=4304, num_hidden_layers=27,
            num_attention_heads=16, image_size=512, patch_size=16,
        )  # fmt: skip
        parts = {
            "text_model.": XLMRobertaModel(words, add_pooling_layer=False),
            "text_projector.": _Pool(),
            "vision_model.": SiglipVisionModel(photo),
        }
        weights = load_file(f"{path}/model.safetensors")
        for prefix, part in parts.items():
            mine = {k.removeprefix(prefix): v for k, v in weights.items() if k.startswith(prefix)}
            if (
                prefix == "vision_model."
                and "vision_model.post_layernorm.weight" in part.state_dict()
            ):
                mine = {prefix + k: v for k, v in mine.items()}
            part.load_state_dict(mine)
            part.to(DEVICE, torch.bfloat16).eval()
        self.words, self.pool, self.photo = parts.values()
        # Straight from the file: the automatic loader offers to run the repository's code.
        self.tokenizer = PreTrainedTokenizerFast(
            tokenizer_file=f"{path}/tokenizer.json", pad_token="<pad>"
        )
        self.spec = {"size": 512, **SIGLIP}

    def images(self, pixels):
        return self.photo(pixel_values=pixels.bfloat16()).pooler_output

    def texts(self, texts):
        tokens = self.tokenizer(
            texts, padding=True, max_length=128, truncation=True, return_tensors="pt"
        ).to(DEVICE)
        states = self.words(**tokens).last_hidden_state
        return self.pool(states, tokens["attention_mask"] == 0)


def _whole_patch(conv: torch.nn.Conv3d) -> torch.nn.Module:
    """The same layer as a matrix product, for a convolution that sees one patch at a time.

    With many patches, AMD's convolution library fails and warns of wrong results.
    """
    assert conv.kernel_size == conv.stride
    weight = conv.weight.flatten(1)
    linear = torch.nn.Linear(weight.shape[1], weight.shape[0], dtype=weight.dtype)
    linear.weight, linear.bias = torch.nn.Parameter(weight), conv.bias
    layer = torch.nn.Sequential(torch.nn.Flatten(1), linear)
    layer.weight = linear.weight  # The model reads its data type from here.
    return layer


class Qwen:
    """Qwen3-VL as an embedding model: the state of the last token of a chat.

    It takes photos of any shape, so its own processor prepares them.
    """

    PHOTO = "<|vision_start|><|image_pad|><|vision_end|>"
    CHAT = (
        "<|im_start|>system\n{instruction}<|im_end|>\n"
        "<|im_start|>user\n{content}<|im_end|>\n<|im_start|>assistant\n"
    )

    def __init__(self, name: str):
        from transformers import AutoProcessor, Qwen3VLForConditionalGeneration

        path = data.model_path(name, ["*.json", "*.jinja", "*.txt", "model.safetensors"])
        whole = Qwen3VLForConditionalGeneration.from_pretrained(path, dtype=torch.bfloat16)
        patches = whole.model.visual.patch_embed
        patches.proj = _whole_patch(patches.proj)
        self.whole = whole.to(DEVICE).eval()
        self.processor = AutoProcessor.from_pretrained(path, padding_side="left")
        self.processor.image_processor.size = {
            "shortest_edge": 4 * 32 * 32, "longest_edge": 768 * 32 * 32
        }  # fmt: skip

    @staticmethod
    def prepare(jpeg):
        return ocelia_native.decode_jpeg(jpeg)

    def states(self, chats, photos=None):
        """The last token's state for each chat."""
        inputs = self.processor(text=chats, images=photos, padding=True, return_tensors="pt")
        return self.whole.model(**inputs.to(DEVICE)).last_hidden_state[:, -1]

    def chat(self, content):
        return self.CHAT.format(instruction="Represent the user's input.", content=content)

    def images(self, photos):
        return self.states([self.chat(self.PHOTO)] * len(photos), photos)

    def texts(self, texts):
        """In small parts, as this model needs far more memory per text than the others."""
        chats = [self.chat(t) for t in texts]
        return torch.cat([self.states(list(part)) for part in batched(chats, 32)])


def load(name: str):
    kinds = {"laion": OpenClip, "mexma": Mexma, "qwen3_vl": Qwen}
    return next((k for start, k in kinds.items() if name.startswith(start)), Siglip)(name)


def _unit(features) -> np.ndarray:
    features = getattr(features, "pooler_output", features).float()
    return torch.nn.functional.normalize(features, dim=-1).cpu().numpy()


@torch.inference_mode()
def embed_images(model, jpegs, batch: int = 32) -> tuple[list[str], np.ndarray]:
    """Unit vectors for (id, JPEG bytes) pairs."""

    def prepare(jpeg):
        if isinstance(model, Qwen):
            return model.prepare(jpeg)
        return ocelia_native.preprocess(ocelia_native.decode_jpeg(jpeg), **model.spec)

    def ready(pool):
        """Each batch of photos, with the next one being prepared while the GPU works."""
        waiting = deque()
        for chunk in batched(jpegs, batch):
            waiting.append(([i for i, _ in chunk], [pool.submit(prepare, j) for _, j in chunk]))
            if len(waiting) > 2:
                yield waiting.popleft()
        yield from waiting

    ids, out = [], []
    with ThreadPoolExecutor(4) as pool:
        for names, jobs in ready(pool):
            ids += names
            photos = [job.result() for job in jobs]
            if not isinstance(model, Qwen):
                photos = torch.from_numpy(np.stack(photos)).to(DEVICE)
            out.append(_unit(model.images(photos)))
    return ids, np.concatenate(out)


@torch.inference_mode()
def embed_texts(model, texts: list[str], batch: int = 256) -> np.ndarray:
    """Unit vectors for texts, in order."""
    return np.concatenate([_unit(model.texts(list(chunk))) for chunk in batched(texts, batch)])


def xm3600(name: str, languages: list[str]) -> dict[str, np.ndarray]:
    """A model's vectors for the evaluation set, cached on disk.

    Keys: `ids`, `images`, and per language `<lang>` (captions) and `<lang>/image`
    (the index of each caption's image).
    """
    path = data.CACHE / "vectors" / f"{name}-{data.sources()[name]['revision'][:12]}.npz"
    out = dict(np.load(path)) if path.exists() else {}
    missing = [language for language in languages if language not in out]
    if missing or not out:
        model = load(name)
        if not out:
            ids, images = embed_images(model, data.xm3600_images())
            out = {"ids": np.array(ids), "images": images}
        index = {image: i for i, image in enumerate(out["ids"])}
        for language, pairs in data.xm3600_captions(missing).items():
            out[language] = embed_texts(model, [text for _, text in pairs])
            out[f"{language}/image"] = np.array([index[image] for image, _ in pairs])
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part.npz")
        np.savez(part, **out)
        part.rename(path)
        del model
        torch.cuda.empty_cache()
    return out
