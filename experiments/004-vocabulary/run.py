"""Experiment 004. See experiment.pkl for what it asks and how."""

import sys

import numpy as np

from ocelia import data, distil, experiment, student

SEED = 1
TEACHER, STEPS = sys.argv[1], int(sys.argv[2])
# Same size: 32,000 fewer words of 384 bytes pay for 7 more layers of 1.77 MB.
SHAPES = {"64k words, 12 layers": (64_000, 12), "32k words, 19 layers": (32_000, 19)}

results, pieces, size = {}, {}, {}
for title, (vocabulary, depth) in SHAPES.items():
    setup = distil.Setup(TEACHER, vocabulary)
    model = setup.train(f"004-{TEACHER}-{vocabulary}", depth=depth, steps=STEPS)
    size[title] = student.quantise(model)
    results[title] = setup.score(model, tuning=True)
    pieces[title] = {
        locale: np.mean([len(c) for c in setup.tokens.encode([t for _, t in setup.captions[lang]])])
        for locale, lang in data.LOCALES.items()
    }
    print(title, size[title], distil.macro(results[title]), flush=True)
    del setup, model

wide, deep = SHAPES
experiment.write("004-vocabulary", [
    {
        "title": "nDCG@10 on the tuning photos after short, equal training",
        "columns": ["", *SHAPES],
        "rows": [
            ["Size at int8", *(f"{size[t] / 1e6:.1f} MB" for t in SHAPES)],
            ["Mean over 12 locales", *(f"{distil.macro(results[t]):.3f}" for t in SHAPES)],
        ],
    },
    {
        "title": "By locale",
        "columns": ["Locale", *SHAPES, "32k minus 64k", "Tokens per caption, 64k", "32k"],
        "rows": [
            [
                locale,
                *(f"{results[t][locale]['nDCG@10'].mean():.3f}" for t in SHAPES),
                experiment.cell(
                    results[deep][locale]["nDCG@10"] - results[wide][locale]["nDCG@10"], SEED
                ),
                f"{pieces[wide][locale]:.1f}",
                f"{pieces[deep][locale]:.1f}",
            ]
            for locale in data.LOCALES
        ],
    },
])  # fmt: skip
