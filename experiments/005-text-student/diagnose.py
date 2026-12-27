"""Compares the finished student of 005 with the short run of 004, on the tuning photos.

Run it after both. It prints its table and writes nothing.
"""

import numpy as np
import torch

from ocelia import corpus, data, distil, encode, experiment, student

SEED = 1
RUNS = {"15,000 steps": "004-siglip2_so400m-64000", "120,000 steps": "005-siglip2_so400m"}

tokens = distil.tokenizer("filtered", 64_000, distil.rows())
everyday = {loc: [text for _, text in pairs[:5_000]] for loc, pairs in corpus.tatoeba().items()}
everyday["en"] = [source for source, _ in corpus.tatoeba()["de"][:5_000]]
vectors = encode.xm3600("siglip2_so400m", [])
captions = data.xm3600_captions(list(data.LOCALES.values()))
tuning = ~experiment.reporting(vectors["ids"])

plain, centred = {}, {}
for run, folder in RUNS.items():
    model = student.TextStudent(tokens.vocab_size(), 1152, 384, 12).cuda()
    state = torch.load(data.CACHE / "students" / folder / "last.pt", weights_only=True)
    model.load_state_dict(state["model"])
    model.eval()
    for locale, language in data.LOCALES.items():
        texts = [text for _, text in captions[language]]
        mine = {
            "images": vectors["images"],
            f"{language}/image": vectors[f"{language}/image"],
            language: distil.embed(model, tokens, texts),
        }
        queries, images, target = experiment.subset(mine, language, tuning)
        average = distil.embed(model, tokens, everyday[locale]).mean(axis=0)
        plain[run, locale] = experiment.score(queries, images, target)["nDCG@10"]
        centred[run, locale] = experiment.score(queries - average, images, target)["nDCG@10"]

short, long = RUNS
print("Locale | 15,000 | 120,000 | difference | change from subtracting the average query")
for loc in data.LOCALES:
    print(
        loc,
        f"{plain[short, loc].mean():.3f}",
        f"{plain[long, loc].mean():.3f}",
        experiment.cell(plain[long, loc] - plain[short, loc], SEED),
        experiment.cell(centred[long, loc] - plain[long, loc], SEED),
        sep=" | ",
    )
for name, scores in (("Mean", plain), ("Mean, average subtracted", centred)):
    print(name, *(f"{np.mean([scores[r, x].mean() for x in data.LOCALES]):.3f}" for r in RUNS))
