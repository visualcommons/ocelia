"""Experiment 020. See experiment.pkl for what it asks and how. Needs 010, 018 and 019 on disk."""

import importlib.util
import json

import numpy as np
import torch

from ocelia import corpus, data, distil, encode, experiment, names, rolls, student, vision

spec = importlib.util.spec_from_file_location(
    "short", data.ROOT / "experiments" / "015-short-queries" / "run.py"
)
short = importlib.util.module_from_spec(spec)
spec.loader.exec_module(short)

SEED, STEPS, SHARE = 1, 15_000, 0.2
PHOTOS, SECOND = "mexma_siglip2", "siglip2_so400m_512"
NAME = "020-names"

more = {
    locale: [tuple(p) for p in pairs]
    for locale, pairs in json.loads((corpus.FOLDER / "more" / "kept.json").read_text()).items()
}
things = names.pairs()


def change(pairs: dict) -> dict:
    texts = {locale: more.get(locale, []) + pairs[locale] for locale in pairs}
    return {locale: names.mixed(texts[locale], things[locale], SHARE) for locale in texts}


# Everything `distil.Setup` does for 018, plus the names and their targets.
base = distil.rows()
english = [source for source, _ in base["en"]]
new = sorted({source for pairs in things.values() for source, _ in pairs} - set(english))
old = np.load(corpus.FOLDER / f"teacher-average-{len(english)}.npy", mmap_mode="r")
path = corpus.FOLDER / f"teacher-average-{len(english) + len(new)}.npy"
if not path.exists():
    both = sum(distil.teacher_vectors(n, new).astype(np.float32) for n in (PHOTOS, SECOND))
    both /= np.linalg.norm(both, axis=1, keepdims=True)
    shape = (len(english) + len(new), old.shape[1])
    out = np.lib.format.open_memmap(path.with_suffix(".part"), "w+", np.float16, shape)
    for start in range(0, len(old), 65_536):
        stop = min(start + 65_536, len(old))
        out[start:stop] = old[start:stop]
    out[len(old) :] = both
    out.flush()
    path.with_suffix(".part").rename(path)

setup = distil.Setup.__new__(distil.Setup)
pairs = change(base)
setup.locales = list(data.LOCALES)
setup.tokens = distil.tokenizer("010-more", 64_000, {})  # Unchanged, so only the text differs.
setup.texts = distil.pack(setup.tokens, pairs, {e: i for i, e in enumerate(english + new)})
setup.targets = np.load(path, mmap_mode="r")
setup.vectors = encode.xm3600(PHOTOS, list(data.LOCALES.values()))
setup.captions = data.xm3600_captions(list(data.LOCALES.values()))
del pairs, base
setup.train(NAME, depth=12, steps=STEPS)

full = {}
for name in ("018-average", NAME):
    model = student.TextStudent(setup.tokens.vocab_size(), 1152, 384, 12).cuda()
    saved = data.CACHE / "students" / name / "last.pt"
    model.load_state_dict(torch.load(saved, weights_only=True)["model"])
    student.quantise(model.eval())
    full[name] = setup.score(model, tuning=False)
    del model

limit, scores = short.judge_limit()
found = {}
for stage in ("017", "019"):
    earlier = json.loads((short.FOLDER / f"{stage}.json").read_text())
    found |= earlier["found"]
    scores |= earlier["scores"]
path = short.FOLDER / "020.json"
if not path.exists():
    images = vision.targets(PHOTOS, rolls.FOLDER / "phone")
    images = torch.from_numpy(images).cuda().float()
    embed, lists = short.small_model(NAME), {}
    for loc in data.LOCALES:
        texts = torch.from_numpy(embed([q[loc] for q in short.queries])).cuda().float()
        lists[f"names/{loc}"] = (texts @ images.T).topk(short.TOP).indices.tolist()
    del images, embed
    torch.cuda.empty_cache()
    path.write_text(json.dumps({"found": lists, "scores": short.verdicts(lists, scores)}))
latest = json.loads(path.read_text())
found |= latest["found"]
scores |= latest["scores"]

MODELS = {"new": "018", "names": "With names", "average": "Averaged teacher"}
good = {
    name: {
        loc: np.array([
            np.mean([scores[f"{n}/{row}"] >= limit for row in ranked])
            for n, ranked in enumerate(found[f"{name}/{loc}"])
        ])
        for loc in data.LOCALES
    }
    for name in MODELS
}  # fmt: skip
for each in good.values():
    each["Mean of 12"] = np.mean([each[loc] for loc in data.COUNTED], axis=0)
before, after = full["018-average"], full[NAME]
means = good["new"]["Mean of 12"], good["names"]["Mean of 12"]
rare = ["receipt", "fireworks", "halloween costume", "selfie", "funny sign", "license plate"]
listed = {name.lower() for _, name in things["en"]}
number = {q["en"]: i for i, q in enumerate(short.queries)}
inside = np.array([q["en"] in listed for q in short.queries])
experiment.write("020-names-of-things", [
    {
        "title": "Phone photos and short queries: share of the first 10 photos that match",
        "columns": ["Locale", *MODELS.values(), "Gain from names", "Names added"],
        "rows": [
            [loc, *(f"{good[n][loc].mean():.3f}" for n in MODELS),
             experiment.cell(good["names"][loc] - good["new"][loc], SEED),
             f"{len(things[loc]):,}" if loc in things else ""]
            for loc in ["Mean of 12", *data.LOCALES]
        ],
    },
    {
        "title": "Web photos and full descriptions: nDCG@10",
        "columns": ["Locale", "018", "With names", "Gain from names"],
        "rows": [
            ["Mean of 12", f"{distil.macro(before):.3f}", f"{distil.macro(after):.3f}",
             f"{distil.macro(after) - distil.macro(before):+.3f}"],
            *([loc, f"{before[loc]['nDCG@10'].mean():.3f}", f"{after[loc]['nDCG@10'].mean():.3f}",
               experiment.cell(after[loc]["nDCG@10"] - before[loc]["nDCG@10"], SEED)]
              for loc in data.LOCALES),
        ],
    },
    {
        "title": "Phone photos, by query, mean of 12 languages",
        "columns": ["Queries", "018", "With names"],
        "rows": [
            [f"{inside.sum()} whose English is among the names",
             *(f"{m[inside].mean():.3f}" for m in means)],
            [f"{(~inside).sum()} whose English is not", *(f"{m[~inside].mean():.3f}" for m in means)],
            *([q, *(f"{m[number[q]]:.2f}" for m in means)] for q in rare),
        ],
    },
])  # fmt: skip
