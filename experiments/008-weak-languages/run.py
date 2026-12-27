"""Experiment 008. See experiment.pkl for what it asks and how."""

import json

import numpy as np
import torch

from ocelia import data, distil, encode, experiment, translate

SEED = 1
TEACHER, STEPS = "siglip2_so400m", 15_000
CUT = ("de", "ja", "ru")


def in_english(captions, keep) -> dict[str, list[str]]:
    """The captions of the photos in `keep`, translated to English by MADLAD-400."""
    path = data.CACHE / "corpus" / "xm3600-in-english.json"
    if not path.exists():
        model, out = translate.Madlad(), {}
        for locale, language in data.LOCALES.items():
            if locale not in ("en", "zh-Hant"):
                texts = [text for image, text in captions[language] if image in keep]
                out[locale] = translate.translate(model, texts, "en", 128)
                print(locale, len(texts), texts[0], "->", out[locale][0], flush=True)
        path.write_text(json.dumps(out, ensure_ascii=False))
        del model
        torch.cuda.empty_cache()
    return json.loads(path.read_text())


def cut(pairs):
    """Leaves each language in CUT with as many human-written pairs as Korean has."""
    extra = {loc: len(p) - captions[loc] for loc, p in pairs.items() if loc in captions}
    return {loc: p[: captions[loc] + extra["ko"]] if loc in CUT else p for loc, p in pairs.items()}


# Rows hold the translated captions first, then the human-written pairs.
captions = {}
with (data.CACHE / "corpus" / "captions.jsonl").open() as lines:
    for line in lines:
        locale, _, _, kept, _ = json.loads(line)
        captions[locale] = captions.get(locale, 0) + kept

# Translation comes first, because the translator and the corpus do not fit in memory together.
ids = encode.xm3600(TEACHER, [])["ids"]
keep = experiment.reporting(ids)
english = in_english(data.xm3600_captions(list(data.LOCALES.values())), set(ids[keep]))
setup = distil.Setup(TEACHER, 64_000)
teacher = encode.load(TEACHER)
own, through = {}, {}
for locale, language in data.LOCALES.items():
    queries, images, target = experiment.subset(setup.vectors, language, keep)
    own[locale] = experiment.score(queries, images, target)["nDCG@10"]
    if locale in english:
        queries = encode.embed_texts(teacher, english[locale])
        through[locale] = experiment.score(queries, images, target)["nDCG@10"]
through["en"], through["zh-Hant"] = own["en"], through["zh-Hans"]
del teacher
torch.cuda.empty_cache()

full = setup.score(setup.train(f"004-{TEACHER}-64000", depth=12, steps=STEPS), tuning=False)
full = {locale: s["nDCG@10"] for locale, s in full.items()}
rare = {}
for i, locale in enumerate(distil.LOCALES):
    if locale in data.LOCALES:
        start, end = setup.texts.offsets[[setup.texts.bounds[i], setup.texts.bounds[i + 1]]]
        seen = np.bincount(setup.texts.ids[start:end], minlength=64_000)
        texts = [text for _, text in setup.captions[data.LOCALES[locale]]]
        pieces = np.concatenate([np.array(c, int) for c in setup.tokens.encode(texts)])
        rare[locale] = float(np.mean(seen[pieces] < 20))
counts = setup.counts
del setup

less = distil.Setup(TEACHER, 64_000, "008-cut", cut)
short = less.score(less.train("008-cut", depth=12, steps=STEPS), tuning=False)
short = {locale: s["nDCG@10"] for locale, s in short.items()}

experiment.write("008-weak-languages", [
    {
        "title": "Where each language loses, nDCG@10",
        "columns": ["Locale", "Teacher", "Teacher, query put into English", "Student",
                    "Student's share of the English route", "Training texts",
                    "Query pieces seen fewer than 20 times in training"],
        "rows": [
            [loc, f"{own[loc].mean():.3f}", f"{through[loc].mean():.3f}",
             experiment.cell(full[loc], SEED), f"{full[loc].mean() / through[loc].mean():.0%}",
             f"{counts[loc]:,}", f"{rare[loc]:.1%}"]
            for loc in data.LOCALES
        ],
    },
    {
        "title": "Taking text away from German, Japanese and Russian, nDCG@10",
        "columns": ["Locale", "Training texts", "Left after the cut", "Full text", "After the cut",
                    "Difference"],
        "rows": [
            [loc, f"{counts[loc]:,}", f"{less.counts[loc]:,}", f"{full[loc].mean():.3f}",
             f"{short[loc].mean():.3f}", experiment.cell(short[loc] - full[loc], SEED)]
            for loc in data.LOCALES
        ],
    },
])  # fmt: skip
