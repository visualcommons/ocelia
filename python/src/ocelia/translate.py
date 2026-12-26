"""Three independent translators from English, and the filter that compares them."""

import re
import unicodedata

import numpy as np
import torch

from ocelia import data

DEVICE = "cuda"
NAMES = {
    "ar": "Arabic",
    "de": "German",
    "es": "Spanish",
    "fr": "French",
    "hi": "Hindi",
    "it": "Italian",
    "ja": "Japanese",
    "ko": "Korean",
    "pt": "Brazilian Portuguese",
    "ru": "Russian",
    "zh-Hans": "Simplified Chinese",
}


def _code(locale: str) -> str:
    return "zh" if locale == "zh-Hans" else locale


class Madlad:
    def __init__(self):
        from transformers import AutoTokenizer, T5ForConditionalGeneration

        path = data.model_path("madlad", ["*.json", "model.safetensors", "*.model"])
        self.tokenizer = AutoTokenizer.from_pretrained(path)
        self.model = T5ForConditionalGeneration.from_pretrained(path, dtype=torch.bfloat16)
        self.model.to(DEVICE).eval()

    def __call__(self, texts, locale):
        texts = [f"<2{_code(locale)}> {t}" for t in texts]
        tokens = self.tokenizer(texts, padding=True, return_tensors="pt").to(DEVICE)
        out = self.model.generate(**tokens, max_new_tokens=96, do_sample=False, num_beams=1)
        return self.tokenizer.batch_decode(out, skip_special_tokens=True)


class M2m100:
    def __init__(self):
        from transformers import M2M100ForConditionalGeneration, M2M100Tokenizer

        path = data.model_path("m2m100", ["*.json", "pytorch_model.bin", "*.model"])
        self.tokenizer = M2M100Tokenizer.from_pretrained(path, src_lang="en")
        self.model = M2M100ForConditionalGeneration.from_pretrained(path, dtype=torch.float16)
        self.model.to(DEVICE).eval()

    def __call__(self, texts, locale):
        tokens = self.tokenizer(texts, padding=True, return_tensors="pt").to(DEVICE)
        bos = self.tokenizer.get_lang_id(_code(locale))
        out = self.model.generate(
            **tokens, forced_bos_token_id=bos, max_new_tokens=96, do_sample=False, num_beams=1
        )
        return self.tokenizer.batch_decode(out, skip_special_tokens=True)


class Qwen:
    def __init__(self):
        from transformers import AutoModelForCausalLM, AutoTokenizer

        path = data.model_path("qwen3_4b", ["*.json", "*.safetensors", "*.txt"])
        self.tokenizer = AutoTokenizer.from_pretrained(path, padding_side="left")
        self.model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16)
        self.model.to(DEVICE).eval()

    def __call__(self, texts, locale):
        prompts = [
            self.tokenizer.apply_chat_template(
                [{"role": "user", "content": f"Translate this image caption into natural "
                  f"{NAMES[locale]}. Reply with the translation only.\n\n{t}"}],
                tokenize=False, add_generation_prompt=True, enable_thinking=False,
            )
            for t in texts
        ]  # fmt: skip
        tokens = self.tokenizer(prompts, padding=True, return_tensors="pt").to(DEVICE)
        out = self.model.generate(
            **tokens, max_new_tokens=96, do_sample=False, temperature=None, top_p=None, top_k=None
        )
        new = out[:, tokens["input_ids"].shape[1] :]
        return [t.strip() for t in self.tokenizer.batch_decode(new, skip_special_tokens=True)]


TRANSLATORS = {"madlad": Madlad, "m2m100": M2m100, "qwen3_4b": Qwen}


@torch.inference_mode()
def translate(translator, texts: list[str], locale: str, batch: int) -> list[str]:
    """Translates in order of length, so that batches carry little padding."""

    def run(chosen):
        try:
            return translator([texts[i] for i in chosen], locale)
        except torch.OutOfMemoryError:
            if len(chosen) == 1:
                raise
        torch.cuda.empty_cache()
        half = len(chosen) // 2
        return run(chosen[:half]) + run(chosen[half:])

    order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
    out = [""] * len(texts)
    for start in range(0, len(order), batch):
        chosen = order[start : start + batch]
        for i, text in zip(chosen, run(chosen), strict=True):
            out[i] = " ".join(text.split())
    return out


class Labse:
    """Sentence vectors in which a sentence and its translation lie close together."""

    def __init__(self):
        from safetensors.torch import load_file
        from transformers import AutoModel, AutoTokenizer

        path = data.model_path("labse", ["*.json", "model.safetensors", "*.txt", "2_Dense/*"])
        self.tokenizer = AutoTokenizer.from_pretrained(path)
        self.model = AutoModel.from_pretrained(path, dtype=torch.float16).to(DEVICE).eval()
        try:
            dense = load_file(f"{path}/2_Dense/model.safetensors")
        except FileNotFoundError:
            dense = torch.load(f"{path}/2_Dense/pytorch_model.bin", weights_only=True)
        self.weight = dense["linear.weight"].to(DEVICE).half()
        self.bias = dense["linear.bias"].to(DEVICE).half()

    @torch.inference_mode()
    def __call__(self, texts: list[str], batch: int = 512) -> np.ndarray:
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        out = np.empty((len(texts), 768), np.float32)
        for start in range(0, len(order), batch):
            chosen = order[start : start + batch]
            tokens = self.tokenizer(
                [texts[i] for i in chosen],
                padding=True, truncation=True, max_length=128, return_tensors="pt",
            ).to(DEVICE)  # fmt: skip
            cls = self.model(**tokens).last_hidden_state[:, 0]
            dense = torch.tanh(cls @ self.weight.T + self.bias).float()
            out[chosen] = torch.nn.functional.normalize(dense, dim=-1).cpu().numpy()
        return out


_SCRIPTS = {
    "ar": r"[\u0600-\u06ff]",
    "hi": r"[\u0900-\u097f]",
    "ja": r"[\u3005\u3040-\u30ff\u4e00-\u9fff]",
    "ko": r"[\uac00-\ud7af]",
    "ru": r"[\u0400-\u04ff]",
    "zh-Hans": r"[\u3005\u4e00-\u9fff]",
}


def is_translated(source: str, text: str, locale: str) -> bool:
    """False for output that is empty, still English, in the wrong script, or runs on.

    Sentence vectors cannot catch this: a copy of the source matches it perfectly.
    """
    letters = [c for c in text if c.isalpha()]
    if not letters or len(text) > 3 * len(source) + 20:
        return False
    if locale in _SCRIPTS:
        native = [c for c in letters if re.match(_SCRIPTS[locale], c)]
        # Latin names are fine inside any script. A third script is not.
        foreign = any(c not in native and "LATIN" not in unicodedata.name(c, "") for c in letters)
        # Japanese, Korean and Chinese write Latin letters into words, as in Tシャツ.
        spaced = locale in ("ar", "hi", "ru")
        mixed = spaced and re.search(
            rf"[a-zA-Z]{_SCRIPTS[locale]}|{_SCRIPTS[locale]}[a-zA-Z]", text
        )
        return len(native) >= 0.5 * len(letters) and not foreign and not mixed
    words = text.lower().split()
    return sum(w in set(source.lower().split()) for w in words) <= 0.5 * len(words)


def agree(source: np.ndarray, candidates: np.ndarray, threshold: float, valid=None, prefer=None):
    """Picks one translation per sentence, or none.

    `source` is n × d and `candidates` translators × n × d, all unit vectors. The choice
    is the candidate closest on average to the source and to the other candidates. It is
    kept only if both the source and at least one other candidate reach the threshold.
    With `prefer`, that translator's version is taken whenever it would be kept, and the
    others only check it or stand in for it.
    `valid` marks candidates that passed `is_translated`; the others count for nothing.
    Returns the chosen translator's index per sentence and whether it is kept.
    """
    if valid is not None:
        candidates = candidates * valid[..., None]
    to_source = (candidates * source).sum(-1)
    between = np.einsum("ind,jnd->ijn", candidates, candidates)
    count = len(candidates)
    between[np.arange(count), np.arange(count)] = np.nan
    best = (to_source + np.nansum(between, axis=1)).argmax(axis=0)
    sound = (to_source >= threshold) & (np.nanmax(between, axis=1) >= threshold)
    if prefer is not None:
        best = np.where(sound[prefer], prefer, best)
    return best, sound[best, np.arange(source.shape[0])]
