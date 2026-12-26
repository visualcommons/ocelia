"""Training text: English caption sentences, their translations, and Tatoeba pairs."""

import hashlib
import json
import re
import tarfile
import urllib.request

import numpy as np

from ocelia import data

TARGETS = ("ar", "de", "es", "fr", "hi", "it", "ja", "ko", "pt", "ru", "zh-Hans")
TATOEBA = {
    "ara": "ar", "deu": "de", "spa": "es", "fra": "fr", "hin": "hi", "ita": "it",
    "jpn": "ja", "kor": "ko", "por": "pt", "rus": "ru", "cmn": "zh-Hans",
}  # fmt: skip
FOLDER = data.CACHE / "corpus"

# Words that announce a caption and say nothing about the photo.
_OPENING = re.compile(
    r"^(in (this|the) (image|picture|photo|photograph),? ?(we|i|you)?( can)?( see| observe)?"
    r"|(the|this) (image|picture|photo|photograph) (shows|features|depicts|is of|contains)"
    r"|(here )?(we|i) (can )?see( that)?|there (is|are)|this is)\b[ ,:]*(there (is|are) )?",
    re.IGNORECASE,
)


def sentences(caption: str) -> list[str]:
    """Splits a caption into sentences of 3 to 30 words, without stock openings."""
    out = []
    for part in re.split(r"(?<=[.!?])\s+", " ".join(caption.split())):
        part = _OPENING.sub("", part).strip(" .,")
        if 3 <= len(part.split()) <= 30:
            out.append(part[0].upper() + part[1:])
    return out


def _order(text: str) -> bytes:
    return hashlib.sha256(text.encode()).digest()


def _pd12m(files: int):
    """Captions from `files` metadata files, spread evenly because they are grouped by source."""
    import pyarrow.parquet as pq

    source = data.sources()["pd12m"]
    api = source["url"].replace("/datasets/", "/api/datasets/")
    with urllib.request.urlopen(f"{api}/tree/{source['revision']}/metadata") as r:
        names = sorted(f["path"] for f in json.load(r))
    for i in np.linspace(0, len(names) - 1, files).astype(int):
        path = FOLDER / "pd12m" / names[i].rsplit("/", 1)[-1]
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            part = path.with_suffix(".part")
            urllib.request.urlretrieve(
                f"{source['url']}/resolve/{source['revision']}/{names[i]}", part
            )
            part.rename(path)
        yield from pq.read_table(path, columns=["caption"])["caption"].to_pylist()


def _narratives():
    """Captions of Open Images photos, without any photo used for evaluation."""
    held_out = data.open_images_ids()
    with data.file("localized_narratives").open() as lines:
        for line in lines:
            row = json.loads(line)
            if row["image_id"] not in held_out:
                yield row["caption"]


def english(count: int) -> list[str]:
    """Distinct caption sentences, half from each source, in an order fixed by their hash."""
    path = FOLDER / f"english-{count}.txt"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        chosen = {}
        for captions in (_pd12m(files=16), _narratives()):
            found = {s.lower(): s for c in captions if c for s in sentences(c)}
            chosen |= dict(sorted(found.items(), key=lambda kv: _order(kv[0]))[: count // 2])
        path.write_text("\n".join(sorted(chosen.values(), key=_order)) + "\n")
    return path.read_text().splitlines()


def tatoeba() -> dict[str, list[tuple[str, str]]]:
    """(English, translation) pairs written by people, per locale."""
    path = FOLDER / "tatoeba.jsonl"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        english, other = {}, {}
        for number, language, text in _rows("tatoeba_sentences", "sentences.csv"):
            if language == "eng":
                english[int(number)] = text
            elif language in TATOEBA:
                other[int(number)] = (TATOEBA[language], text)
        with path.open("w") as out:
            for a, b in _rows("tatoeba_links", "links.csv"):
                a, b = int(a), int(b)
                if a in english and b in other:
                    row = [other[b][0], english[a], other[b][1]]
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
    pairs = {locale: [] for locale in TARGETS}
    with path.open() as lines:
        for line in lines:
            locale, source, text = json.loads(line)
            pairs[locale].append((source, text))
    return {k: sorted(v, key=lambda p: _order(p[0] + p[1])) for k, v in pairs.items()}


def _rows(name: str, member: str):
    with tarfile.open(data.file(name)) as tar:
        for line in tar.extractfile(member):
            yield line.decode().rstrip("\n").split("\t")


def locales_for(index: int, each: int) -> list[str]:
    """The `each` locales sentence number `index` is translated into, in rotation."""
    return [TARGETS[(index * each + i) % len(TARGETS)] for i in range(each)]
