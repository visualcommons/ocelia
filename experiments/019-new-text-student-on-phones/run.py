"""Experiment 019. See experiment.pkl for what it asks and how. Needs 015 and 017 on disk."""

import importlib.util
import json

import numpy as np
import torch

from ocelia import data, experiment, rolls, vision

spec = importlib.util.spec_from_file_location(
    "short", data.ROOT / "experiments" / "015-short-queries" / "run.py"
)
short = importlib.util.module_from_spec(spec)
spec.loader.exec_module(short)

SEED = 1
MODELS = {
    "small": "Small model of 010",
    "new": "Small model of 018",
    "siglip2_so400m": "So400m",
    "average": "Averaged teacher",
}
found = json.loads((short.FOLDER / "found.json").read_text())
earlier = json.loads((short.FOLDER / "017.json").read_text())
limit, scores = short.judge_limit()
found |= earlier["found"]
scores |= earlier["scores"]
path = short.FOLDER / "019.json"

if not path.exists():
    images = vision.targets("mexma_siglip2", rolls.FOLDER / "phone")
    images = torch.from_numpy(images).cuda().float()
    embed, lists = short.small_model("018-average"), {}
    for loc in data.LOCALES:
        texts = torch.from_numpy(embed([q[loc] for q in short.queries])).cuda().float()
        lists[f"new/{loc}"] = (texts @ images.T).topk(short.TOP).indices.tolist()
    del images, embed
    torch.cuda.empty_cache()
    path.write_text(json.dumps({"found": lists, "scores": short.verdicts(lists, scores)}))

latest = json.loads(path.read_text())
found |= latest["found"]
scores |= latest["scores"]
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
new = good["new"]["Mean of 12"]
experiment.write("019-new-text-student-on-phones", [
    {
        "title": "Share of the first 10 photos that match",
        "columns": ["Locale", *MODELS.values(), "018 minus 010", "018 minus its teacher"],
        "rows": [
            [loc, *(f"{good[n][loc].mean():.3f}" for n in MODELS),
             experiment.cell(good["new"][loc] - good["small"][loc], SEED),
             experiment.cell(good["new"][loc] - good["average"][loc], SEED)]
            for loc in ["Mean of 12", *data.LOCALES]
        ],
    },
    {
        "title": "Hardest queries for the new small model, mean of 12 languages",
        "columns": ["Query", *MODELS.values()],
        "rows": [
            [short.queries[i]["en"], *(f"{good[n]['Mean of 12'][i]:.2f}" for n in MODELS)]
            for i in np.argsort(new)[:12]
        ],
    },
])  # fmt: skip
