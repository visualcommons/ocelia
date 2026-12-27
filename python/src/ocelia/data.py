"""Sources pinned in experiments/Sources.pkl, and the Crossmodal-3600 evaluation set."""

import hashlib
import json
import os
import subprocess
import tarfile
import urllib.request
import zipfile
from functools import cache
from pathlib import Path

ROOT = Path(__file__).parents[3]
CACHE = Path(os.environ.get("OCELIA_CACHE", "~/.cache/ocelia")).expanduser()

# Ocelia locale -> Crossmodal-3600 language. `pt` does not say which Portuguese it is. There
# is no zh-Hant set, so `zh-Hant` is the `zh` one converted to Traditional characters. That
# tests the script, not how people in Taiwan or Hong Kong write.
LOCALES = {
    "ar": "ar",
    "de": "de",
    "en": "en",
    "es": "es",
    "fr": "fr",
    "hi": "hi",
    "it": "it",
    "ja": "ja",
    "ko": "ko",
    "pt": "pt",
    "ru": "ru",
    "zh-Hans": "zh",
    "zh-Hant": "zh-Hant",
}
# Counted in a mean over languages. Converted captions would count Chinese twice.
COUNTED = [locale for locale in LOCALES if locale != "zh-Hant"]


@cache
def sources() -> dict[str, dict]:
    """Every source by name. Pkl refuses one whose licence is not permitted."""
    path = ROOT / "experiments" / "Sources.pkl"
    return json.loads(subprocess.check_output(["pkl", "eval", "-f", "json", path]))


def model_path(name: str, patterns: list[str] | None = None) -> str:
    """Downloads a Hugging Face model at its pinned revision."""
    from huggingface_hub import snapshot_download

    source = sources()[name]
    return snapshot_download(source["name"], revision=source["revision"], allow_patterns=patterns)


def file(name: str) -> Path:
    """Downloads a single file and checks its SHA-256."""
    source = sources()[name]
    path = CACHE / "files" / source["revision"][:16] / source["url"].rsplit("/", 1)[-1]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        urllib.request.urlretrieve(source["url"], part)
        with part.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != source["revision"]:
                raise ValueError(f"{name} does not match its pinned SHA-256")
        part.rename(path)
    return path


def is_tuning(image_id: str) -> bool:
    """True for the third of the images kept for tuning. The rest are for reporting."""
    return int(hashlib.sha256(image_id.encode()).hexdigest(), 16) % 3 == 0


def xm3600_captions(languages: list[str]) -> dict[str, list[tuple[str, str]]]:
    """(image id, caption) pairs per Crossmodal-3600 language."""
    import opencc

    captions = {language: [] for language in languages}
    with zipfile.ZipFile(file("xm3600_captions")) as z, z.open("captions.jsonl") as lines:
        for line in lines:
            row = json.loads(line)
            image = row["image/key"]
            for language in languages:
                texts = row.get(language, {}).get("caption", [])
                captions[language] += [(image, text) for text in texts]
    if "zh-Hant" in captions:
        convert = opencc.OpenCC("s2twp").convert
        simplified = xm3600_captions(["zh"])["zh"]
        captions["zh-Hant"] = [(image, convert(text)) for image, text in simplified]
    return captions


def xm3600_images():
    """Yields (image id, JPEG bytes)."""
    with tarfile.open(file("xm3600_images")) as tar:
        for member in tar:
            if member.name.endswith(".jpg"):
                yield Path(member.name).stem, tar.extractfile(member).read()


def open_images_ids() -> set[str]:
    """Ids of the evaluation images, which come from Open Images. Never train on these."""
    return {image for image, _ in xm3600_images()}
