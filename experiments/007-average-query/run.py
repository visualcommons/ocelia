"""Experiment 007. See experiment.pkl for what it asks and how."""

import numpy as np

from ocelia import corpus, data, encode, experiment

SEED = 1
MODELS = {
    "siglip2_b16": "SigLIP 2 B/16",
    "siglip2_so400m": "SigLIP 2 So400m/14",
    "laion_xlmr_b32": "LAION B/32 XLM-R",
}
english = corpus.english(1_000_000)[-20_000:]
talk = {locale: [text for _, text in pairs[:5_000]] for locale, pairs in corpus.tatoeba().items()}
talk["en"] = [source for source, _ in corpus.tatoeba()["de"][:5_000]]

rows, locales = [], {locale: [locale] for locale in data.LOCALES}
for name, title in MODELS.items():
    vectors = encode.xm3600(name, [])
    keep = experiment.reporting(vectors["ids"])
    tuning = {
        locale: experiment.subset(vectors, language, ~keep)[0].mean(axis=0)
        for locale, language in data.LOCALES.items()
    }
    shared = np.mean(list(tuning.values()), axis=0)
    model = encode.load(name)
    captions = encode.embed_texts(model, english).mean(axis=0)
    everyday = {loc: encode.embed_texts(model, texts).mean(axis=0) for loc, texts in talk.items()}
    averages = {
        "None": dict.fromkeys(tuning, 0),
        "Per language": tuning,
        "Per language, everyday sentences": everyday,
        "All languages": dict.fromkeys(tuning, shared),
        "English training captions": dict.fromkeys(tuning, captions),
    }
    scores = {}
    for form, average in averages.items():
        scores[form] = {}
        for locale, language in data.LOCALES.items():
            queries, images, target = experiment.subset(vectors, language, keep)
            result = experiment.score(queries - average[locale], images, target)
            scores[form][locale] = result["nDCG@10"]
        delta = {loc: v - scores["None"][loc] for loc, v in scores[form].items()}
        worst = min(delta, key=lambda loc: delta[loc].mean())
        rows.append(
            [
                title,
                form,
                f"{np.mean([v.mean() for v in scores[form].values()]):.3f}",
                "" if form == "None" else f"{worst} {experiment.cell(delta[worst], SEED)}",
            ]
        )
        print(rows[-1], flush=True)
    for locale in data.LOCALES:
        gain = scores["Per language, everyday sentences"][locale] - scores["None"][locale]
        locales[locale].append(experiment.cell(gain, SEED))

experiment.write("007-average-query", [
    {
        "title": "Search quality by which average is subtracted",
        "columns": ["Model", "Average", "nDCG@10", "Smallest gain in one locale"],
        "rows": rows,
    },
    {
        "title": "Gain in nDCG@10 per locale, with everyday sentences",
        "columns": ["Locale", *MODELS.values()],
        "rows": list(locales.values()),
    },
])  # fmt: skip
