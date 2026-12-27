"""Experiment 018. See experiment.pkl for what it asks and how. Needs 010's translations."""

import json

import numpy as np
import torch

from ocelia import corpus, data, distil, encode, experiment, student

SEED, STEPS = 1, 15_000
OLD, PHOTOS, SECOND = "siglip2_so400m", "mexma_siglip2", "siglip2_so400m_512"
NAME = "018-average"


def average(first: np.ndarray, second: np.ndarray) -> np.ndarray:
    both = first.astype(np.float32) + second.astype(np.float32)
    return both / np.linalg.norm(both, axis=1, keepdims=True)


more = {
    locale: [tuple(p) for p in pairs]
    for locale, pairs in json.loads((corpus.FOLDER / "more" / "kept.json").read_text()).items()
}
setup = distil.Setup(OLD, 64_000, "010-more", lambda p: {k: more.get(k, []) + p[k] for k in p})


def load(name: str):
    """A trained student with the weights of its last step, rounded to 8 bits as it would ship."""
    model = student.TextStudent(setup.tokens.vocab_size(), 1152, 384, 12).cuda()
    saved = data.CACHE / "students" / name / "last.pt"
    model.load_state_dict(torch.load(saved, weights_only=True)["model"])
    student.quantise(model.eval())
    return model


before = setup.score(load("010-more"), tuning=False)

# The same training, with other targets: the average of two teachers for each English text.
english = [source for source, _ in distil.rows()["en"]]
path = corpus.FOLDER / f"teacher-average-{len(english)}.npy"
if not path.exists():
    parts = [distil.teacher_vectors(name, english) for name in (PHOTOS, SECOND)]
    out = np.lib.format.open_memmap(path.with_suffix(".part"), "w+", np.float16, parts[0].shape)
    for start in range(0, len(out), 65_536):
        out[start : start + 65_536] = average(*(p[start : start + 65_536] for p in parts))
    out.flush()
    path.with_suffix(".part").rename(path)
setup.targets = np.load(path, mmap_mode="r")
setup.vectors = encode.xm3600(PHOTOS, list(data.LOCALES.values()))
setup.train(NAME, depth=12, steps=STEPS)
after = setup.score(load(NAME), tuning=False)

second = encode.xm3600(SECOND, list(data.LOCALES.values()))
keep = experiment.reporting(setup.vectors["ids"])
teacher = {}
for locale, language in data.LOCALES.items():
    mine = {**setup.vectors, language: average(setup.vectors[language], second[language])}
    teacher[locale] = experiment.score(*experiment.subset(mine, language, keep))


def cell(scores, locale):
    return f"{scores[locale]['nDCG@10'].mean():.3f}"


experiment.write("018-text-student-of-the-average", [
    {
        "title": "Small text model, 8 bits, nDCG@10. Each searches its own teacher's photo vectors",
        "columns": ["Locale", "Copy of So400m (010)", "Copy of the average", "Gain",
                    "The averaged teacher itself"],
        "rows": [
            ["Mean of 12", *(f"{distil.macro(s):.3f}" for s in (before, after)),
             f"{distil.macro(after) - distil.macro(before):+.3f}", f"{distil.macro(teacher):.3f}"],
            *([loc, cell(before, loc), cell(after, loc),
               experiment.cell(after[loc]["nDCG@10"] - before[loc]["nDCG@10"], SEED),
               cell(teacher, loc)]
              for loc in data.LOCALES),
        ],
    },
])  # fmt: skip
