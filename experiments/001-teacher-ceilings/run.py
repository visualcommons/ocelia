"""Experiment 001. See experiment.pkl for what it asks and how."""

import sys

import numpy as np

from ocelia import data, encode, experiment

SEED = 1
MODELS = {
    "siglip2_b32": "SigLIP 2 B/32",
    "siglip2_b16": "SigLIP 2 B/16",
    "siglip2_l16": "SigLIP 2 L/16",
    "siglip2_so400m": "SigLIP 2 So400m/14",
    "siglip_b16_multilingual": "SigLIP B/16 multilingual",
    "laion_xlmr_b32": "LAION B/32 XLM-R",
}
# Text-to-image Recall@1 over 36 languages, from table 1 of arXiv 2502.14786.
PAPER = {"siglip2_b16": 0.407, "siglip2_l16": 0.465, "siglip2_so400m": 0.484}
ALL = [
    "ar",
    "bn",
    "cs",
    "da",
    "de",
    "el",
    "en",
    "es",
    "fa",
    "fi",
    "fil",
    "fr",
    "hi",
    "hr",
    "hu",
    "id",
    "it",
    "he",
    "ja",
    "ko",
    "mi",
    "nl",
    "no",
    "pl",
    "pt",
    "quz",
    "ro",
    "ru",
    "sv",
    "sw",
    "te",
    "th",
    "tr",
    "uk",
    "vi",
    "zh",
]

only = sys.argv[1:] or list(MODELS)
summary, by_locale, check = [], {locale: [locale] for locale in data.LOCALES}, []
for name in only:
    vectors = encode.xm3600(name, ALL)
    print(name, vectors["images"].shape, flush=True)

    everything = np.ones(len(vectors["ids"]), bool)
    r1 = np.mean(
        [
            experiment.score(*experiment.subset(vectors, lang, everything))["R@1"].mean()
            for lang in ALL
        ]
    )
    paper = f"{PAPER[name]:.3f}" if name in PAPER else "not published"
    check.append([MODELS[name], f"{r1:.3f}", paper])
    print("  36-language R@1", check[-1], flush=True)

    keep = experiment.reporting(vectors["ids"])
    scores = {
        locale: experiment.score(*experiment.subset(vectors, lang, keep))
        for locale, lang in data.LOCALES.items()
    }
    ndcg = {locale: s["nDCG@10"].mean() for locale, s in scores.items()}
    worst = min(ndcg, key=ndcg.get)
    macro = [f"{np.mean([s[m].mean() for s in scores.values()]):.3f}" for m in scores["en"]]
    summary.append([MODELS[name], *macro, f"{worst} {ndcg[worst]:.3f}"])
    for locale, s in scores.items():
        by_locale[locale].append(experiment.cell(s["nDCG@10"], SEED))

if not sys.argv[1:]:
    names = list(MODELS.values())
    experiment.write(
        "001-teacher-ceilings",
        [
            {
                "title": "Mean over 12 locales, each counted once",
                "columns": [
                    "Model",
                    "R@1",
                    "R@10",
                    "R@100",
                    "nDCG@10",
                    "MRR",
                    "Worst nDCG@10",
                ],
                "rows": summary,
            },
            {
                "title": "nDCG@10 per locale, with 95% intervals",
                "columns": ["Locale", *names],
                "rows": list(by_locale.values()),
            },
            {
                "title": "Harness check: R@1 over all 3,600 images and 36 languages",
                "columns": ["Model", "Here", "Published"],
                "rows": check,
            },
        ],
    )
