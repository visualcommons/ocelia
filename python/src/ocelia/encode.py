"""Runs a teacher over images and text. Preprocessing is always `ocelia-preprocess`."""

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


def load(name: str):
    return OpenClip(name) if name.startswith("laion") else Siglip(name)


def _unit(features) -> np.ndarray:
    features = getattr(features, "pooler_output", features).float()
    return torch.nn.functional.normalize(features, dim=-1).cpu().numpy()


@torch.inference_mode()
def embed_images(model, jpegs, batch: int = 32) -> tuple[list[str], np.ndarray]:
    """Unit vectors for (id, JPEG bytes) pairs."""

    def prepare(jpeg):
        return ocelia_native.preprocess(ocelia_native.decode_jpeg(jpeg), **model.spec)

    ids, out = [], []
    with ThreadPoolExecutor(4) as pool:
        for chunk in batched(jpegs, batch):
            ids += [i for i, _ in chunk]
            pixels = np.stack(list(pool.map(prepare, [jpeg for _, jpeg in chunk])))
            out.append(_unit(model.images(torch.from_numpy(pixels).to(DEVICE))))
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
