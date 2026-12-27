"""Experiment 017. See experiment.pkl for what it asks and how. Needs 015's results on disk."""

import importlib.util
import json

import numpy as np
import torch

from ocelia import data, encode, experiment, rolls, vision

spec = importlib.util.spec_from_file_location(
    "short", data.ROOT / "experiments" / "015-short-queries" / "run.py"
)
short = importlib.util.module_from_spec(spec)
spec.loader.exec_module(short)

SEED, TOP = 1, short.TOP
NEW = {"siglip2": "SigLIP 2 text", "average": "Average of both"}
MODELS = {"siglip2_so400m": "So400m", "mexma_siglip2": "MEXMA text", **NEW}
found = json.loads((short.FOLDER / "found.json").read_text())
path = short.FOLDER / "017.json"

if not path.exists():
    texts = {}
    for name in ("mexma_siglip2", "siglip2_so400m_512"):
        model = encode.load(name)
        texts[name] = {
            loc: encode.embed_texts(model, [q[loc] for q in short.queries]) for loc in data.LOCALES
        }
        del model
        torch.cuda.empty_cache()
    images = vision.targets("mexma_siglip2", rolls.FOLDER / "phone")
    images = torch.from_numpy(images).cuda().float()
    lists = {}
    for loc in data.LOCALES:
        own, other = texts["mexma_siglip2"][loc], texts["siglip2_so400m_512"][loc]
        for name, queries in (("siglip2", other), ("average", own + other)):
            near = torch.from_numpy(queries).cuda().float() @ images.T
            lists[f"{name}/{loc}"] = near.topk(TOP).indices.tolist()
    del images
    torch.cuda.empty_cache()

    judge, scores = encode.Qwen(short.JUDGE), {}
    known = json.loads((short.FOLDER / "scores.json").read_text())
    head = judge.whole.lm_head.weight
    yes, no = (judge.processor.tokenizer.convert_tokens_to_ids(w) for w in ("yes", "no"))
    for number, query in enumerate(short.queries):
        rows = {row for ranked in lists.values() for row in ranked[number]}
        rows = sorted(row for row in rows if f"{number}/{row}" not in known)
        for start in range(0, len(rows), 16):
            part = rows[start : start + 16]
            chats = [short.CHAT.format(query=query["en"], photo=judge.PHOTO)] * len(part)
            with torch.inference_mode():
                states = judge.states(chats, [judge.prepare(short.jpeg(r)) for r in part]).float()
                values = (states @ (head[yes] - head[no]).float()).tolist()
            scores |= {f"{number}/{row}": v for row, v in zip(part, values, strict=True)}
    path.write_text(json.dumps({"found": lists, "scores": scores}))

new = json.loads(path.read_text())
found |= new["found"]
limit, scores = short.judge_limit()
scores |= new["scores"]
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
base = good["siglip2_so400m"]
experiment.write("017-averaged-teacher-on-phones", [
    {
        "title": "Share of the first 10 photos that match. All but So400m search MEXMA-SigLIP 2's photos",
        "columns": ["Locale", *MODELS.values(), "Average minus So400m", "Average minus MEXMA text"],
        "rows": [
            [loc, *(f"{good[n][loc].mean():.3f}" for n in MODELS),
             experiment.cell(good["average"][loc] - base[loc], SEED),
             experiment.cell(good["average"][loc] - good["mexma_siglip2"][loc], SEED)]
            for loc in ["Mean of 12", *data.LOCALES]
        ],
    },
])  # fmt: skip
