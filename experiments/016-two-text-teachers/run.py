"""Experiment 016. See experiment.pkl for what it asks and how."""

import numpy as np

from ocelia import data, encode, experiment

SEED = 1
LANGUAGES = list(data.LOCALES.values())
OLD, PAIR, MEXMA = (
    encode.xm3600(name, LANGUAGES)
    for name in ("siglip2_so400m", "siglip2_so400m_512", "mexma_siglip2")
)
assert (OLD["ids"] == MEXMA["ids"]).all() and (PAIR["ids"] == MEXMA["ids"]).all()
keep = experiment.reporting(MEXMA["ids"])


def average(language):
    both = MEXMA[language] + PAIR[language]
    return both / np.linalg.norm(both, axis=1, keepdims=True)


TEXTS = {
    "MEXMA": lambda language: MEXMA[language],
    "SigLIP 2": lambda language: PAIR[language],
    "Average": average,
}


def search(vectors, language, chosen, queries=None):
    mine = vectors if queries is None else {**vectors, language: queries}
    return experiment.score(*experiment.subset(mine, language, chosen))["nDCG@10"]


old, scores, pick = {}, {name: {} for name in TEXTS}, {}
for locale, language in data.LOCALES.items():
    old[locale] = search(OLD, language, keep)
    tuning = {}
    for name, text in TEXTS.items():
        scores[name][locale] = search(MEXMA, language, keep, text(language))
        tuning[name] = search(MEXMA, language, ~keep, text(language)).mean()
    pick[locale] = max(tuning, key=tuning.get)
best = {locale: scores[pick[locale]][locale] for locale in data.LOCALES}
own = {locale: search(PAIR, language, keep) for locale, language in data.LOCALES.items()}


def mean(values):
    return f"{np.mean([values[locale].mean() for locale in data.COUNTED]):.3f}"


same = (MEXMA["images"] * PAIR["images"]).sum(1)
experiment.write("016-two-text-teachers", [
    {
        "title": "Mean nDCG@10 over 12 languages",
        "columns": ["Photos", "Queries", "nDCG@10"],
        "rows": [
            ["So400m, 384 pixels", "So400m, 384 pixels", mean(old)],
            ["SigLIP 2, 512 pixels", "SigLIP 2, 512 pixels", mean(own)],
            *(["MEXMA-SigLIP 2", name, mean(s)] for name, s in scores.items()),
            ["MEXMA-SigLIP 2", "The pick for each language", mean(best)],
        ],
    },
    {
        "title": "nDCG@10 by language, all on MEXMA-SigLIP 2's photos except So400m",
        "columns": ["Locale", "So400m", *TEXTS, "Pick", "Pick minus So400m", "Pick minus MEXMA"],
        "rows": [
            [loc, f"{old[loc].mean():.3f}", *(f"{s[loc].mean():.3f}" for s in scores.values()),
             pick[loc], experiment.cell(best[loc] - old[loc], SEED),
             experiment.cell(best[loc] - scores["MEXMA"][loc], SEED)]
            for loc in data.LOCALES
        ],
    },
    {
        "title": "Similarity of the two models' vectors for the same photo",
        "columns": ["Mean", "Lowest of 3,600"],
        "rows": [[f"{same.mean():.4f}", f"{same.min():.4f}"]],
    },
])  # fmt: skip
