"""Experiment 002. See experiment.pkl for what it asks and how."""

import numpy as np

from ocelia import data, encode, experiment

SEED = 1
MODELS = {"siglip2_b16": "SigLIP 2 B/16", "siglip2_so400m": "SigLIP 2 So400m/14"}


def int8(x: np.ndarray) -> np.ndarray:
    """One scale for the whole vector, so a photo's vector is just its bytes."""
    return np.rint(x / np.abs(x).max(axis=1, keepdims=True) * 127).astype(np.int8)


def unit(x: np.ndarray) -> np.ndarray:
    return x / np.linalg.norm(x, axis=1, keepdims=True)


rows, losses = [], []
for name, title in MODELS.items():
    vectors = encode.xm3600(name, [])
    keep = experiment.reporting(vectors["ids"])
    centre = vectors["images"][~keep].mean(axis=0)  # From the tuning photos only.
    images = vectors["images"][keep]
    small = unit(int8(images).astype(np.float32))
    bits = np.sign(images - centre)
    dims = images.shape[1]

    results = {form: {} for form in ("f32", "int8", "binary", "binary, then int8")}
    for locale, language in data.LOCALES.items():
        queries, _, target = experiment.subset(vectors, language, keep)
        exact = queries @ small.T
        coarse = np.sign(queries - queries.mean(axis=0)) @ bits.T
        # Keep the 100 best by binary distance and order those by int8.
        cut = np.partition(coarse, -100, axis=1)[:, -100][:, None]
        scores = {
            "f32": queries @ images.T,
            "int8": exact,
            "binary": coarse,
            "binary, then int8": np.where(coarse >= cut, exact, -2.0),
        }
        for form, s in scores.items():
            results[form][locale] = experiment.judge(s, target)["nDCG@10"]

    size = {
        "f32": 4 * dims,
        "int8": dims,
        "binary": dims // 8,
        "binary, then int8": dims * 9 // 8,
    }
    for form, by_locale in results.items():
        delta = {loc: v - results["f32"][loc] for loc, v in by_locale.items()}
        worst = min(delta, key=lambda loc: delta[loc].mean())
        macro = np.mean([v.mean() for v in by_locale.values()])
        rows.append(
            [
                title,
                form,
                f"{size[form]:,}",
                f"{size[form] / 10:,.0f} MB",
                f"{macro:.4f}",
                "" if form == "f32" else f"{worst} {experiment.cell(delta[worst], SEED)}",
            ]
        )
        print(rows[-1], flush=True)

experiment.write(
    "002-vector-forms",
    [
        {
            "title": "Search quality by stored form",
            "columns": [
                "Model",
                "Form",
                "Bytes per photo",
                "Per 100,000 photos",
                "nDCG@10",
                "Largest loss in one locale",
            ],
            "rows": rows,
        }
    ],
)
