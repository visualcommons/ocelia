"""Experiment 005. See experiment.pkl for what it asks and how."""

import copy
import sys

import numpy as np

from ocelia import data, distil, experiment, student

SEED = 1
TEACHER, VOCABULARY, DEPTH, STEPS = sys.argv[1], *map(int, sys.argv[2:5])

setup = distil.Setup(TEACHER, VOCABULARY)
model = setup.train(f"005-{TEACHER}", depth=DEPTH, steps=STEPS)
small = copy.deepcopy(model)
size = student.quantise(small)
tokenizer = len(setup.tokens.serialized_model_proto())

keep = experiment.reporting(setup.vectors["ids"])
teacher = {
    locale: experiment.score(*experiment.subset(setup.vectors, language, keep))
    for locale, language in data.LOCALES.items()
}
scores = {
    "Teacher": teacher,
    "Student, 32-bit": setup.score(model, tuning=False),
    "Student, 8-bit": setup.score(small, tuning=False),
}
shipped = scores["Student, 8-bit"]

experiment.write("005-text-student", [
    {
        "title": "Mean over 12 locales, each counted once",
        "columns": ["", "R@1", "R@10", "R@100", "nDCG@10", "MRR", "Share of teacher's nDCG@10"],
        "rows": [
            [
                title,
                *(f"{distil.macro(s, m):.3f}" for m in s["en"]),
                f"{distil.macro(s) / distil.macro(teacher):.0%}",
            ]
            for title, s in scores.items()
        ],
    },
    {
        "title": "nDCG@10 by locale, with 95% intervals",
        "columns": ["Locale", "Teacher", "Student, 8-bit", "Student minus teacher", "Share",
                    "Training texts"],
        "rows": [
            [
                locale,
                experiment.cell(teacher[locale]["nDCG@10"], SEED),
                experiment.cell(shipped[locale]["nDCG@10"], SEED),
                experiment.cell(shipped[locale]["nDCG@10"] - teacher[locale]["nDCG@10"], SEED),
                f"{shipped[locale]['nDCG@10'].mean() / teacher[locale]['nDCG@10'].mean():.0%}",
                f"{setup.counts[locale]:,}",
            ]
            for locale in data.LOCALES
        ],
    },
    {
        "title": "Download size",
        "columns": ["Part", "MB"],
        "rows": [
            ["Weights, 8-bit", f"{size / 1e6:.1f}"],
            ["Tokenizer", f"{tokenizer / 1e6:.1f}"],
            ["Together", f"{(size + tokenizer) / 1e6:.1f}"],
        ],
    },
])  # fmt: skip
print({t: round(distil.macro(s), 4) for t, s in scores.items()}, np.round(size / 1e6, 1))
