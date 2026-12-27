"""Experiment 015. See experiment.pkl for what it asks and how.

`search` ranks the photos and judges the results. `sheets` draws photos to label by hand.
`report` needs those labels in `short/labels.json`: {"concept/photo": 1 or 0}.
"""

import csv
import io
import json
import re
import sys

import numpy as np
import torch

from ocelia import corpus, data, distil, encode, experiment, rolls, student, vision

SEED, TOP, LABELS = 1, 10, 240
JUDGE = "qwen3_vl_reranker"
MODELS = {
    "siglip2_so400m": "So400m",
    "mexma_siglip2": "MEXMA-SigLIP 2",
    "small": "Small text model of 010, So400m's photos",
}
FOLDER = data.CACHE / "short"
HERE = data.ROOT / "experiments" / "015-short-queries"
CHAT = (
    "<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and "
    'the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>\n'
    "<|im_start|>user\n<Instruct>: Given a search query, retrieve relevant candidates that answer "
    "the query.<Query>:{query}\n<Document>:{photo}<|im_end|>\n<|im_start|>assistant\n"
)

queries = list(csv.DictReader((HERE / "queries.tsv").open(), delimiter="\t"))
packs = sorted((rolls.FOLDER / "phone").glob("*.json"))
where = [(pack, *row) for pack in packs for row in json.loads(pack.read_text())]


def jpeg(row: int) -> bytes:
    pack, _, at, size = where[row]
    with pack.with_suffix(".bin").open("rb") as file:
        file.seek(at)
        return file.read(size)


def small_model(name: str = "010-more"):
    tokens = distil.tokenizer("010-more", 64_000, {})
    model = student.TextStudent(tokens.vocab_size(), 1152, 384, 12).cuda()
    saved = data.CACHE / "students" / name / "last.pt"
    model.load_state_dict(torch.load(saved, weights_only=True)["model"])
    student.quantise(model.eval())
    return lambda texts: distil.embed(model, tokens, texts)


@torch.inference_mode()
def verdicts(found: dict, known: dict | None = None) -> dict[str, float]:
    """How strongly the judge prefers yes to no, for each photo found and not yet known."""
    judge, scores = encode.Qwen(JUDGE), {}
    head = judge.whole.lm_head.weight
    yes, no = (judge.processor.tokenizer.convert_tokens_to_ids(w) for w in ("yes", "no"))
    for number, query in enumerate(queries):
        rows = {row for lists in found.values() for row in lists[number]}
        rows = sorted(row for row in rows if f"{number}/{row}" not in (known or {}))
        for start in range(0, len(rows), 16):
            part = rows[start : start + 16]
            chats = [CHAT.format(query=query["en"], photo=judge.PHOTO)] * len(part)
            states = judge.states(chats, [judge.prepare(jpeg(row)) for row in part]).float()
            values = (states @ (head[yes] - head[no]).float()).tolist()
            scores |= {f"{number}/{row}": v for row, v in zip(part, values, strict=True)}
        print(query["en"], len(rows), flush=True)
    return scores


def search() -> None:
    FOLDER.mkdir(exist_ok=True)
    found = {}
    for name in MODELS:
        images = vision.targets(
            "siglip2_so400m" if name == "small" else name, rolls.FOLDER / "phone"
        )
        assert len(images) == len(where)
        images = torch.from_numpy(images).cuda().float()
        if name == "small":
            embed = small_model()
        else:
            model = encode.load(name)
            embed = lambda texts, model=model: encode.embed_texts(model, texts)
        for locale in data.LOCALES:
            texts = torch.from_numpy(embed([q[locale] for q in queries])).cuda().float()
            found[f"{name}/{locale}"] = (texts @ images.T).topk(TOP).indices.tolist()
        model = embed = images = None
        torch.cuda.empty_cache()
        print(name, flush=True)
    (FOLDER / "found.json").write_text(json.dumps(found))

    scores = verdicts(found)
    (FOLDER / "scores.json").write_text(json.dumps(scores))


def drawn() -> list[str]:
    """Judged pairs to label by hand: 4 per query, spread evenly over the judge's scores."""
    scores = json.loads((FOLDER / "scores.json").read_text())
    rng, out = np.random.default_rng(SEED), []
    for number in range(len(queries)):
        mine = sorted((k for k in scores if k.startswith(f"{number}/")), key=scores.get)
        for part in np.array_split(np.arange(len(mine)), LABELS // len(queries)):
            out.append(mine[rng.choice(part)])
    return [out[i] for i in rng.permutation(len(out))]


def sheets() -> None:
    from PIL import Image, ImageDraw

    pairs = drawn()
    for sheet in range(0, len(pairs), 24):
        page = Image.new("RGB", (6 * 260, 4 * 290), "white")
        for i, pair in enumerate(pairs[sheet : sheet + 24]):
            number, row = map(int, pair.split("/"))
            photo = Image.open(io.BytesIO(jpeg(row))).convert("RGB")
            photo.thumbnail((256, 256))
            x, y = i % 6 * 260, i // 6 * 290
            page.paste(photo, (x, y + 24))
            ImageDraw.Draw(page).text(
                (x + 4, y + 4), f"{sheet + i} {queries[number]['en']}", "black"
            )
        page.save(FOLDER / f"sheet-{sheet // 24:02}.jpg", quality=85)


def seen(query: str) -> int:
    """How many of the million English training captions hold the query's words."""
    word = re.compile(rf"\b{re.escape(query.rstrip('s'))}s?\b", re.IGNORECASE)
    return sum(bool(word.search(caption)) for caption in corpus.english(1_000_000))


def judge_limit() -> tuple[float, dict[str, float]]:
    """The score above which the judge's verdict counts as a match, and all its scores.

    The first half of the labels sets the limit. The second half tests it.
    """
    scores = json.loads((FOLDER / "scores.json").read_text())
    labels = json.loads((FOLDER / "labels.json").read_text())
    half = drawn()[: LABELS // 2]
    truth, value = np.array([labels[p] for p in half], bool), np.array([scores[p] for p in half])
    return max(np.sort(value), key=lambda x: ((value >= x) == truth).mean()), scores


def report() -> None:
    found = json.loads((FOLDER / "found.json").read_text())
    labels = json.loads((FOLDER / "labels.json").read_text())
    limit, scores = judge_limit()
    pairs = drawn()
    truth = np.array([labels[p] for p in pairs], bool)
    value = np.array([scores[p] for p in pairs])
    half = len(pairs) // 2
    said, true = value[half:] >= limit, truth[half:]

    def right(name, locale):
        return np.array([
            np.mean([scores[f"{n}/{row}"] >= limit for row in rows])
            for n, rows in enumerate(found[f"{name}/{locale}"])
        ])  # fmt: skip

    good = {name: {locale: right(name, locale) for locale in data.LOCALES} for name in MODELS}
    mean = {n: np.mean([g[loc].mean() for loc in data.COUNTED]) for n, g in good.items()}
    base = good["siglip2_so400m"]
    others = [n for n in MODELS if n != "siglip2_so400m"]
    per_query = {n: np.mean([g[loc] for loc in data.COUNTED], axis=0) for n, g in good.items()}
    order = np.argsort(per_query["small"])
    experiment.write("015-short-queries", [
        {
            "title": "Share of the first 10 photos that match, by language",
            "columns": ["Locale", *MODELS.values(), *(f"{MODELS[n]}, change" for n in others)],
            "rows": [
                ["Mean of 12", *(f"{mean[n]:.3f}" for n in MODELS),
                 *(experiment.cell(per_query[n] - per_query["siglip2_so400m"], SEED) for n in others)],
                *([loc, *(f"{good[n][loc].mean():.3f}" for n in MODELS),
                   *(experiment.cell(good[n][loc] - base[loc], SEED) for n in others)]
                  for loc in data.LOCALES),
            ],
        },
        {
            "title": "Hardest and easiest queries for the small text model, mean of 12 languages",
            "columns": ["Query", *MODELS.values(), "Training captions with it, per million"],
            "rows": [
                [queries[i]["en"], *(f"{per_query[n][i]:.2f}" for n in MODELS),
                 f"{seen(queries[i]['en']):,}"]
                for i in [*order[:10], *order[-5:]]
            ],
        },
        {
            "title": "The judging model against labels made by eye",
            "columns": ["Measure", "Value"],
            "rows": [
                ["Photos labelled to test it", str(len(true))],
                ["Same verdict", f"{(said == true).mean():.0%}"],
                ["Matches it rejected", f"{(~said & true).sum()} of {true.sum()}"],
                ["Mismatches it accepted", f"{(said & ~true).sum()} of {(~true).sum()}"],
            ],
        },
    ])  # fmt: skip


if __name__ == "__main__":
    {"search": search, "sheets": sheets, "report": report}[sys.argv[1]]()
