"""Experiment 010. See experiment.pkl for what it asks and how.

`translate madlad` and `translate m2m100`, then `train`.
"""

import json
import sys

import numpy as np

from ocelia import corpus, data, distil, experiment, translate

SEED = 1
TEACHER, STEPS = "siglip2_so400m", 15_000
MORE = {"ar": 0.65, "hi": 0.72, "ko": 0.68}  # Locale -> threshold, from experiment 003.
FIRST = 86 * 1408  # Experiment 003 used the sentences before this one.
SHARD, SHARDS = 5_000, 14
FOLDER = corpus.FOLDER / "more"
BATCH = {"madlad": 192, "m2m100": 384}


def sentences(shard: int) -> list[str]:
    return corpus.english(1_000_000)[FIRST + shard * SHARD : FIRST + (shard + 1) * SHARD]


def run_translator(name: str) -> None:
    model = translate.TRANSLATORS[name]()
    (FOLDER / name).mkdir(parents=True, exist_ok=True)
    for shard in range(SHARDS):
        path = FOLDER / name / f"{shard}.json"
        if not path.exists():
            english = sentences(shard)
            out = {loc: translate.translate(model, english, loc, BATCH[name]) for loc in MORE}
            path.write_text(json.dumps(out, ensure_ascii=False))
            print(name, shard, flush=True)


def judged() -> dict[str, list[tuple[str, str]]]:
    """MADLAD's translations, or M2M100's where only that one passes the check."""
    path = FOLDER / "kept.json"
    if not path.exists():
        labse, out = translate.Labse(), {locale: [] for locale in MORE}
        for shard in range(SHARDS):
            english = sentences(shard)
            source = labse(english)
            done = [json.loads((FOLDER / n / f"{shard}.json").read_text()) for n in BATCH]
            for locale, threshold in MORE.items():
                texts = [d[locale] for d in done]
                valid = np.array([
                    [translate.is_translated(s, t, locale) for s, t in zip(english, ts, strict=True)]
                    for ts in texts
                ])  # fmt: skip
                vectors = np.stack([labse(ts) for ts in texts])
                best, kept = translate.agree(source, vectors, threshold, valid, prefer=0)
                out[locale] += [(english[i], texts[best[i]][i]) for i in np.flatnonzero(kept)]
        path.write_text(json.dumps(out, ensure_ascii=False))
    return json.loads(path.read_text())


def train() -> None:
    more = {locale: [tuple(p) for p in pairs] for locale, pairs in judged().items()}
    setup = distil.Setup(TEACHER, 64_000)
    before = setup.score(setup.train(f"004-{TEACHER}-64000", depth=12, steps=STEPS), tuning=False)
    counts = setup.counts
    del setup

    setup = distil.Setup(
        TEACHER, 64_000, "010-more", lambda p: {loc: more.get(loc, []) + p[loc] for loc in p}
    )
    after = setup.score(setup.train("010-more", depth=12, steps=STEPS), tuning=False)
    columns = ["Locale", "Training texts before", "After", "Before", "With more captions", "Gain"]
    experiment.write("010-more-captions", [
        {
            "title": "Search with three times the captions in Arabic, Hindi and Korean, nDCG@10",
            "columns": columns,
            "rows": [
                [f"{loc} (more text)" if loc in MORE else loc,
                 f"{counts[loc]:,}", f"{setup.counts[loc]:,}",
                 f"{before[loc]['nDCG@10'].mean():.3f}",
                 experiment.cell(after[loc]["nDCG@10"], SEED),
                 experiment.cell(after[loc]["nDCG@10"] - before[loc]["nDCG@10"], SEED)]
                for loc in data.LOCALES
            ],
        },
    ])  # fmt: skip


if __name__ == "__main__":
    train() if sys.argv[1] == "train" else run_translator(sys.argv[2])
