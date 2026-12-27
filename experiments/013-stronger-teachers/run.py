"""Experiment 013. See experiment.pkl for what it asks and how."""

import numpy as np

from ocelia import data, encode, experiment

SEED = 1
MODELS = {
    "siglip2_so400m": "SigLIP 2 So400m/14",
    "mexma_siglip2": "MEXMA-SigLIP 2",
    "qwen3_vl_embedding": "Qwen3-VL-Embedding 2B",
}
LANGUAGES = list(data.LOCALES.values())
ALL = [
    "ar", "bn", "cs", "da", "de", "el", "en", "es", "fa", "fi", "fil", "fr", "hi", "hr", "hu",
    "id", "it", "he", "ja", "ko", "mi", "nl", "no", "pl", "pt", "quz", "ro", "ru", "sv", "sw",
    "te", "th", "tr", "uk", "vi", "zh",
]  # fmt: skip

scores, dims, check = {}, {}, []
for name in MODELS:
    vectors = encode.xm3600(name, LANGUAGES)
    dims[name] = vectors["images"].shape[1]
    keep = experiment.reporting(vectors["ids"])
    scores[name] = {
        locale: experiment.score(*experiment.subset(vectors, language, keep))
        for locale, language in data.LOCALES.items()
    }
    print(name, {k: round(v["nDCG@10"].mean(), 3) for k, v in scores[name].items()}, flush=True)

vectors = encode.xm3600("mexma_siglip2", ALL)
images, there, back = vectors["images"], [], []
for language in ALL:
    texts, target = vectors[language], vectors[f"{language}/image"]
    similar = texts @ images.T
    there.append((similar.argmax(1) == target).mean())
    back.append((target[similar.argmax(0)] == np.arange(len(images))).mean())
check = [["Text to photo", f"{np.mean(there):.3f}"], ["Photo to text", f"{np.mean(back):.3f}"]]
print(check, flush=True)


def mean(name, metric):
    return np.mean([scores[name][locale][metric].mean() for locale in data.COUNTED])


base = scores["siglip2_so400m"]
others = [n for n in MODELS if n != "siglip2_so400m"]
metrics = ["R@1", "R@10", "R@100", "nDCG@10"]
experiment.write("013-stronger-teachers", [
    {
        "title": "Mean over 12 languages",
        "columns": ["Model", "Numbers per photo", *metrics],
        "rows": [
            [title, f"{dims[name]:,}", *(f"{mean(name, m):.3f}" for m in metrics)]
            for name, title in MODELS.items()
        ],
    },
    {
        "title": "nDCG@10 by language",
        "columns": ["Locale", *MODELS.values(), *(f"{MODELS[n]} minus So400m" for n in others)],
        "rows": [
            [locale, *(f"{scores[n][locale]['nDCG@10'].mean():.3f}" for n in MODELS),
             *(experiment.cell(scores[n][locale]["nDCG@10"] - base[locale]["nDCG@10"], SEED)
               for n in others)]
            for locale in data.LOCALES
        ],
    },
    {
        "title": "MEXMA-SigLIP 2, R@1 over all 3,600 photos and 36 languages",
        "columns": ["Direction", "Here"],
        "rows": check,
    },
])  # fmt: skip
