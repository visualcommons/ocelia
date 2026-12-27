"""Prepares the corpus for a student: tokenizer, token ids and teacher vectors."""

import json
import random

import numpy as np

from ocelia import corpus, data, encode, experiment, student

LOCALES = ("en", *corpus.TARGETS, "zh-Hant")
TATOEBA_CAP = 100_000  # Pairs per locale, so that a few large locales do not fill memory.


def rows(filtered: bool = True) -> dict[str, list[tuple[str, str]]]:
    """(English source, text) pairs per locale, from captions and Tatoeba.

    English has every caption sentence, translated or not. With `filtered` false, captions are the first translator's output, unchecked.
    """
    import opencc

    out = {locale: [] for locale in LOCALES}
    english = dict.fromkeys(corpus.english(1_000_000))
    with (corpus.FOLDER / "captions.jsonl").open() as lines:
        for line in lines:
            locale, source, chosen, kept, first = json.loads(line)
            if not filtered:
                out[locale].append((source, first))
            elif kept:
                out[locale].append((source, chosen))
    for locale, pairs in corpus.tatoeba().items():
        out[locale] += pairs[:TATOEBA_CAP]
        english |= dict.fromkeys(en for en, _ in pairs[:TATOEBA_CAP])
    out["en"] = [(e, e) for e in english]
    convert = opencc.OpenCC("s2twp").convert
    out["zh-Hant"] = [(source, convert(text)) for source, text in out["zh-Hans"]]
    return out


def tokenizer(name: str, vocabulary: int, pairs: dict):
    """A SentencePiece model trained on equal amounts of text per locale, lower-cased."""
    import sentencepiece as spm

    path = corpus.FOLDER / f"{name}-{vocabulary}.model"
    if not path.exists():
        share = min(150_000, min(map(len, pairs.values())))
        pick = random.Random(1).sample
        text = (t for texts in pairs.values() for _, t in pick(texts, share))
        spm.SentencePieceTrainer.train(
            sentence_iterator=text,
            model_prefix=str(path.with_suffix("")),
            vocab_size=vocabulary,
            model_type="unigram",
            normalization_rule_name="nmt_nfkc_cf",
            character_coverage=0.9999,
            pad_id=student.PAD,
            unk_id=1,
            bos_id=-1,
            eos_id=-1,
            num_threads=4,
            minloglevel=1,
        )
    return spm.SentencePieceProcessor(model_file=str(path))


def pack(tokens, pairs: dict, index: dict[str, int]) -> student.Texts:
    """Token ids of every pair's text, pointing at the target of its English source."""
    ids, lengths, target, bounds = [], [], [], [0]
    for texts in pairs.values():
        for start in range(0, len(texts), 50_000):
            part = texts[start : start + 50_000]
            coded = [c[: student.MAX_TOKENS] for c in tokens.encode([t for _, t in part])]
            ids.append(np.fromiter((i for c in coded for i in c), np.uint16))
            lengths.append(np.fromiter(map(len, coded), np.int64))
            target.append(np.fromiter((index[source] for source, _ in part), np.int32))
        bounds.append(bounds[-1] + len(texts))
    offsets = np.concatenate([[0], np.cumsum(np.concatenate(lengths))])
    return student.Texts(np.concatenate(ids), offsets, np.concatenate(target), np.array(bounds))


def teacher_vectors(name: str, english: list[str]) -> np.ndarray:
    """The teacher's vector for each English text, as float16, cached on disk."""
    path = corpus.FOLDER / f"teacher-{name}-{len(english)}.npy"
    if not path.exists():
        model = encode.load(name)
        out = None
        for start in range(0, len(english), 65_536):
            part = encode.embed_texts(model, english[start : start + 65_536], batch=512)
            if out is None:
                shape = (len(english), part.shape[1])
                out = np.lib.format.open_memmap(path.with_suffix(".part"), "w+", np.float16, shape)
            out[start : start + len(part)] = part
            print(f"teacher {start + len(part):,}/{len(english):,}", flush=True)
        out.flush()
        path.with_suffix(".part").rename(path)
    return np.load(path, mmap_mode="r")


def embed(model, tokens, texts: list[str]) -> np.ndarray:
    """A student's vectors for texts, in order."""
    import torch

    out = []
    with torch.inference_mode():
        for start in range(0, len(texts), 1024):
            coded = [c[: student.MAX_TOKENS] for c in tokens.encode(texts[start : start + 1024])]
            width = max(map(len, coded))
            ids = torch.tensor([c + [student.PAD] * (width - len(c)) for c in coded]).cuda()
            out.append(model(ids).float().cpu().numpy())
    return np.concatenate(out)


def score(
    model, tokens, vectors: dict, captions: dict, tuning: bool, locales=tuple(data.LOCALES)
) -> dict[str, dict]:
    """Per-locale metrics of a student's queries against its teacher's photo vectors."""
    keep = experiment.reporting(vectors["ids"]) != tuning
    out = {}
    for locale in locales:
        language = data.LOCALES[locale]
        mine = {
            "images": vectors["images"],
            f"{language}/image": vectors[f"{language}/image"],
            language: embed(model, tokens, [text for _, text in captions[language]]),
        }
        out[locale] = experiment.score(*experiment.subset(mine, language, keep))
    return out


def macro(scores: dict[str, dict], metric: str = "nDCG@10") -> float:
    """The mean over languages, each counted once. zh-Hant is a conversion, so it is left out."""
    return float(np.mean([s[metric].mean() for loc, s in scores.items() if loc in data.COUNTED]))


class Setup:
    """The corpus, tokenizer, targets and evaluation set for one teacher and vocabulary.

    `change` may edit the training pairs of any locale but English, whose texts are the targets.
    `name` then names the tokenizer trained on the result.
    """

    def __init__(self, teacher: str, vocabulary: int, name: str = "filtered", change=None):
        pairs = rows()
        english = [source for source, _ in pairs["en"]]
        if change:
            pairs = change(pairs)
        self.locales = [locale for locale in data.LOCALES if locale in pairs]
        self.counts = {locale: len(texts) for locale, texts in pairs.items()}
        self.tokens = tokenizer(name, vocabulary, pairs)
        self.texts = pack(self.tokens, pairs, {e: i for i, e in enumerate(english)})
        self.targets = teacher_vectors(teacher, english)
        self.vectors = encode.xm3600(teacher, list(data.LOCALES.values()))
        self.captions = data.xm3600_captions(list(data.LOCALES.values()))

    def score(self, model, tuning: bool) -> dict[str, dict]:
        return score(model, self.tokens, self.vectors, self.captions, tuning, self.locales)

    def train(
        self, name: str, *, width=384, depth: int, steps: int, seed=1, every=2000, best=False
    ):
        """Trains a student from random weights and returns it, ready for scoring.

        With `best`, it returns the weights that scored highest on the tuning photos.
        """
        import torch

        torch.manual_seed(seed)
        out = self.targets.shape[1]
        model = student.TextStudent(self.tokens.vocab_size(), out, width, depth)
        folder = data.CACHE / "students" / name
        self.history = student.train(
            model, self.texts, self.targets, folder, self.by_locale,
            steps=steps, seed=seed, every=every,
        )  # fmt: skip
        if best:
            model.load_state_dict(torch.load(folder / "best.pt", weights_only=True))
        return model.eval()

    def by_locale(self, model) -> dict[str, float]:
        """nDCG@10 on the tuning photos: the mean, then every locale."""
        scores = self.score(model, tuning=True)
        each = {locale: round(float(s["nDCG@10"].mean()), 4) for locale, s in scores.items()}
        return {"mean": round(macro(scores), 4), **each}
