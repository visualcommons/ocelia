"""Experiment 011. See experiment.pkl for what it asks and how. Takes the number of steps."""

import copy
import json
import sys

import numpy as np
import torch

from ocelia import data, distil, encode, experiment, student, vision

SEED = 1
STEPS = int(sys.argv[1])
RUNS = {"Copy of MEXMA-SigLIP 2": "mexma_siglip2", "Copy of B/16": "siglip2_b16"}
LANGUAGES = list(data.LOCALES.values())

source = vision.Photos()
evaluation = {name: encode.xm3600(name, LANGUAGES) for name in RUNS.values()}
second = encode.xm3600("siglip2_so400m_512", LANGUAGES)
for language in LANGUAGES:  # The averaged teacher of experiment 016.
    both = evaluation["mexma_siglip2"][language] + second[language]
    both /= np.linalg.norm(both, axis=1, keepdims=True)
    evaluation["mexma_siglip2"][language] = both
ids = evaluation["mexma_siglip2"]["ids"]
assert (ids == evaluation["siglip2_b16"]["ids"]).all()
keep = experiment.reporting(ids)
seen = vision.familiar(vision.targets("mexma_siglip2"), evaluation["mexma_siglip2"]["images"])
usable = np.random.default_rng(SEED).permutation(np.flatnonzero(~seen))
print(f"{len(source):,} photos, {seen.sum()} left out as copies of test photos", flush=True)

jpegs = dict(data.xm3600_images())
# In a file, so that the system can drop them from memory during training.
shape = (len(ids), 3, vision.SIZE, vision.SIZE)
pixels = torch.from_numpy(np.memmap(data.CACHE / "011-pixels.bin", np.float16, "w+", shape=shape))
for row, photo in enumerate(source.pool.map(vision.prepare, (jpegs[i] for i in ids))):
    pixels[row] = torch.from_numpy(photo)
del jpegs


def search(photos, teacher, chosen, queries=None):
    """nDCG@10 per locale of the teacher's queries, or the given ones, on a model's photos."""
    out = {}
    for locale, language in data.LOCALES.items():
        mine = {**evaluation[teacher], "images": photos}
        if queries:
            mine[language] = queries[locale]
        out[locale] = experiment.score(*experiment.subset(mine, language, chosen))["nDCG@10"]
    return out


def mean(scores):
    return float(np.mean([scores[locale].mean() for locale in data.COUNTED]))


def on_tuning(model, teacher):
    photos = np.zeros_like(evaluation[teacher]["images"], np.float32)
    photos[~keep] = vision.embed(model, pixels[torch.from_numpy(~keep)])
    scores = search(photos, teacher, ~keep)
    return {"mean": round(mean(scores), 4), **{k: round(v.mean(), 4) for k, v in scores.items()}}


results = {f"Teacher {t}": search(evaluation[t]["images"], t, keep) for t in evaluation}
sizes = {}
for name, teacher in RUNS.items():
    vectors = vision.targets(teacher)
    assert len(vectors) == len(source)
    model = vision.train(
        f"011-{teacher}", source, vectors, usable,
        lambda m, teacher=teacher: on_tuning(m, teacher), steps=STEPS, seed=SEED,
    )  # fmt: skip
    small = copy.deepcopy(model)
    sizes[name] = student.quantise(small) / 1e6
    photos = vision.embed(small, pixels)
    results[name] = search(photos, teacher, keep)
    if name == "Copy of MEXMA-SigLIP 2":
        # Both halves small: the text student of 018 searches the photo student's vectors.
        tokens = distil.tokenizer("010-more", 64_000, {})
        text = student.TextStudent(tokens.vocab_size(), photos.shape[1], 384, 12).cuda()
        saved = data.CACHE / "students" / "018-average" / "last.pt"
        text.load_state_dict(torch.load(saved, weights_only=True)["model"])
        student.quantise(text.eval())
        captions = data.xm3600_captions(LANGUAGES)
        queries = {
            locale: distil.embed(text, tokens, [t for _, t in captions[language]])
            for locale, language in data.LOCALES.items()
        }
        results["Small photo and text models"] = search(photos, teacher, keep, queries)
        del text
    print(name, json.dumps({k: round(v.mean(), 3) for k, v in results[name].items()}), flush=True)

titles = {"Teacher mexma_siglip2": "MEXMA-SigLIP 2 itself", "Teacher siglip2_b16": "B/16 itself"}
large, base = results["Copy of MEXMA-SigLIP 2"], results["Copy of B/16"]
experiment.write("011-photo-student", [
    {
        "title": "Mean nDCG@10 over 12 languages, on photos seen by each model",
        "columns": ["Photo model", "Queries from", "nDCG@10", "Share of its teacher", "MB"],
        "rows": [
            [titles.get(name, name),
             "text student of 018" if name.startswith("Small") else "the teacher",
             f"{mean(s):.3f}",
             "" if name in titles else
             f"{mean(s) / mean(results['Teacher ' + RUNS.get(name, 'mexma_siglip2')]):.0%}",
             f"{sizes[name]:.1f}" if name in sizes else ""]
            for name, s in results.items()
        ],
    },
    {
        "title": "nDCG@10 by language",
        "columns": ["Locale", *(titles.get(n, n) for n in results),
                    "Copy of MEXMA-SigLIP 2 minus copy of B/16"],
        "rows": [
            [loc, *(f"{s[loc].mean():.3f}" for s in results.values()),
             experiment.cell(large[loc] - base[loc], SEED)]
            for loc in data.LOCALES
        ],
    },
])  # fmt: skip
