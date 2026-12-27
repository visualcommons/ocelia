"""Experiment 014. See experiment.pkl for what it asks and how."""

import json

import numpy as np
import torch

from ocelia import data, encode, experiment, metrics

SEED = 1
TEACHER, JUDGE = "siglip2_so400m", "qwen3_vl_reranker"
QUERIES, DEPTH, BATCH = 100, 30, 15
CHAT = (
    "<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and "
    'the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>\n'
    "<|im_start|>user\n<Instruct>: Given a search query, retrieve relevant candidates that answer "
    "the query.<Query>:{query}\n<Document>:{photo}<|im_end|>\n<|im_start|>assistant\n"
)

evaluation = encode.xm3600(TEACHER, list(data.LOCALES.values()))
keep = np.flatnonzero(experiment.reporting(evaluation["ids"]))
captions = data.xm3600_captions(list(data.LOCALES.values()))
jpegs = dict(data.xm3600_images())
folder = data.CACHE / "rerank"
folder.mkdir(exist_ok=True)
model = None


@torch.inference_mode()
def judge(query: str, photos: list) -> list[float]:
    """How much more likely the model is to answer yes than no, for each photo."""
    chats = [CHAT.format(query=query, photo=model.PHOTO)] * len(photos)
    head = model.whole.lm_head.weight
    yes, no = (model.processor.tokenizer.convert_tokens_to_ids(w) for w in ("yes", "no"))
    return (model.states(chats, photos).float() @ (head[yes] - head[no]).float()).tolist()


def ranks(locale: str) -> tuple[np.ndarray, np.ndarray]:
    """The right photo's place before and after re-ranking. 0 if beyond the first 30."""
    global model
    path = folder / f"{locale}.json"
    language = data.LOCALES[locale]
    target = evaluation[f"{language}/image"]
    own = np.flatnonzero(np.isin(target, keep))
    chosen = np.random.default_rng(SEED).choice(own, QUERIES, replace=False)
    similar = evaluation[language][chosen] @ evaluation["images"][keep].T
    first = keep[metrics.rank(similar, DEPTH)]
    if not path.exists():
        model = model or encode.Qwen(JUDGE)
        out = []
        for query, photos in zip(chosen, first, strict=True):
            pixels = [model.prepare(jpegs[evaluation["ids"][p]]) for p in photos]
            text = captions[language][query][1]
            parts = (judge(text, pixels[i : i + BATCH]) for i in range(0, DEPTH, BATCH))
            out.append([score for part in parts for score in part])
        path.write_text(json.dumps(out))
        print(locale, flush=True)
    new = np.take_along_axis(first, metrics.rank(np.array(json.loads(path.read_text())), DEPTH), 1)

    def place(order):
        hit = order == target[chosen][:, None]
        return np.where(hit.any(1), hit.argmax(1) + 1, 0)

    return place(first), place(new)


def ndcg(place):
    return np.where((place > 0) & (place <= 10), 1 / np.log2(place + 1.0), 0.0)


before, after = {}, {}
for locale in data.LOCALES:
    before[locale], after[locale] = ranks(locale)


def pooled(places, measure):
    return np.mean([measure(places[locale]).mean() for locale in data.COUNTED])


measures = {
    "Right photo first": lambda p: p == 1,
    "In the first 10": lambda p: (p > 0) & (p <= 10),
    "In the first 30": lambda p: p > 0,
    "nDCG@10": ndcg,
}
experiment.write("014-re-ranking", [
    {
        "title": "Mean over 12 languages, 100 queries each",
        "columns": ["Measure", "So400m", "Re-ranked"],
        "rows": [[n, f"{pooled(before, m):.3f}", f"{pooled(after, m):.3f}"]
                 for n, m in measures.items()],
    },
    {
        "title": "nDCG@10 by language",
        "columns": ["Locale", "So400m", "Re-ranked", "Change"],
        "rows": [
            [loc, f"{ndcg(before[loc]).mean():.3f}", f"{ndcg(after[loc]).mean():.3f}",
             experiment.cell(ndcg(after[loc]) - ndcg(before[loc]), SEED)]
            for loc in data.LOCALES
        ],
    },
])  # fmt: skip
