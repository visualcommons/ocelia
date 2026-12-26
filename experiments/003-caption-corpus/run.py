"""Experiment 003. See experiment.pkl for what it asks and how.

`translate <model> <minutes> [last shard]` once per translator, then `judge`.
"""

import json
import sys
import time

import numpy as np
from sacrebleu import sentence_chrf

from ocelia import corpus, experiment, translate

SEED = 1
SENTENCES = 1_000_000
EACH = 3  # Locales per caption sentence.
SHARD = 11 * 128  # Sentences per file, so every locale gets the same number.
HUMAN = 300  # Sentences per locale that also have a human translation.
CALIBRATION = 2000
BATCH = {"madlad": 192, "m2m100": 384, "qwen3_4b": 112}
TITLES = {"madlad": "MADLAD-400 3B", "m2m100": "M2M100 1.2B", "qwen3_4b": "Qwen3 4B"}
FOLDER = corpus.FOLDER / "translations"


def human_pairs():
    """Per locale: pairs to test the translators on, and other pairs to set thresholds with."""
    out = {}
    for locale, pairs in corpus.tatoeba().items():
        pairs = [p for p in pairs if 5 <= len(p[0].split()) <= 30]
        out[locale] = pairs[:HUMAN], pairs[HUMAN : HUMAN + CALIBRATION]
    return out


def jobs(shard: int, sentences: list[str]) -> dict[str, list[str]]:
    """English sentences by locale. Shard -1 holds the ones with human translations."""
    if shard < 0:
        return {locale: [en for en, _ in test] for locale, (test, _) in human_pairs().items()}
    out = {locale: [] for locale in corpus.TARGETS}
    for i in range(shard * SHARD, min((shard + 1) * SHARD, len(sentences))):
        for locale in corpus.locales_for(i, EACH):
            out[locale].append(sentences[i])
    return out


def run_translator(name: str, minutes: float, last: int | None = None) -> None:
    sentences = corpus.english(SENTENCES)
    model = translate.TRANSLATORS[name]()
    folder = FOLDER / name
    folder.mkdir(parents=True, exist_ok=True)
    start = time.time()
    for shard in range(-1, len(sentences) // SHARD if last is None else last + 1):
        path = folder / f"{shard}.json"
        if path.exists():
            continue
        if time.time() - start > minutes * 60:
            break
        began = time.time()
        out = {
            locale: translate.translate(model, texts, locale, BATCH[name])
            for locale, texts in jobs(shard, sentences).items()
        }
        part = path.with_suffix(".part")
        part.write_text(json.dumps(out, ensure_ascii=False))
        part.rename(path)
        count = sum(map(len, out.values()))
        print(f"{name} shard {shard}: {count / (time.time() - began):.0f}/s", flush=True)


def judge() -> None:
    names = list(translate.TRANSLATORS)
    labse = translate.Labse()
    pairs = human_pairs()
    thresholds = {}
    for locale, (_, calibration) in pairs.items():
        english, other = zip(*calibration, strict=True)
        same = (labse(list(english)) * labse(list(other))).sum(-1)
        thresholds[locale] = float(np.percentile(same, 5))
    print(thresholds, flush=True)

    def choose(shard, sentences):
        """Yields locale, English, the three translations, the best one, and whether to keep it."""
        done = [json.loads((FOLDER / n / f"{shard}.json").read_text()) for n in names]
        for locale, english in jobs(shard, sentences).items():
            texts = [d[locale] for d in done]
            valid = np.array(
                [
                    [
                        translate.is_translated(s, t, locale)
                        for s, t in zip(english, ts, strict=True)
                    ]
                    for ts in texts
                ]
            )
            vectors = np.stack([labse(ts) for ts in texts])
            yield (
                locale,
                english,
                texts,
                *translate.agree(labse(english), vectors, thresholds[locale], valid),
            )

    # How good are the choices, where a person also translated the sentence?
    quality = []
    for locale, _, texts, best, kept in choose(-1, []):
        wanted = [human for _, human in pairs[locale][0]]
        chrf = np.array(
            [[sentence_chrf(t, [w]).score for t, w in zip(ts, wanted, strict=True)] for ts in texts]
        )
        chosen = chrf[best, np.arange(len(best))]
        alone = chrf.mean(axis=1)
        gain = experiment.cell((chosen - chrf[alone.argmax()]) / 100, SEED)
        dropped = chosen[~kept]
        quality.append([
            locale, *(f"{a:.1f}" for a in alone), f"{chosen.mean():.1f}", gain,
            f"{chosen[kept].mean():.1f}", f"{dropped.mean():.1f}" if len(dropped) else "none",
        ])  # fmt: skip
        print(quality[-1], flush=True)

    sentences = corpus.english(SENTENCES)
    shards = sorted(
        set.intersection(*({int(p.stem) for p in (FOLDER / n).glob("*.json")} for n in names))
        - {-1}
    )
    total = {locale: 0 for locale in corpus.TARGETS}
    wins = {locale: np.zeros(3, int) for locale in corpus.TARGETS}
    with (corpus.FOLDER / "captions.part").open("w") as out:
        for shard in shards:
            for locale, english, texts, best, kept in choose(shard, sentences):
                total[locale] += len(english)
                wins[locale] += np.bincount(best[kept], minlength=3)
                # Every row is written, with its verdict, so 006 can train without the filter.
                for i, source in enumerate(english):
                    row = [
                        locale,
                        source,
                        texts[best[i]][i],
                        bool(kept[i]),
                        texts[0][i],
                    ]
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
    (corpus.FOLDER / "captions.part").rename(corpus.FOLDER / "captions.jsonl")

    yields = [
        [locale, f"{thresholds[locale]:.2f}", f"{total[locale]:,}", f"{wins[locale].sum():,}",
         f"{1 - wins[locale].sum() / total[locale]:.1%}",
         *(f"{w / wins[locale].sum():.0%}" for w in wins[locale])]
        for locale in corpus.TARGETS
    ]  # fmt: skip
    titles = [TITLES[n] for n in names]
    experiment.write("003-caption-corpus", [
        {
            "title": "Likeness to a human translation (chrF, 0 to 100), on "
            f"{HUMAN} Tatoeba sentences per locale",
            "columns": ["Locale", *titles, "Chosen", "Chosen minus best single, 0 to 1",
                        "Chosen and kept", "Chosen and dropped"],
            "rows": quality,
        },
        {
            "title": "The corpus: captions kept, and whose translation was chosen",
            "columns": ["Locale", "Threshold", "Translated", "Kept", "Dropped", *titles],
            "rows": yields,
        },
    ])  # fmt: skip


if sys.argv[1] == "translate":
    run_translator(sys.argv[2], float(sys.argv[3]), *map(int, sys.argv[4:]))
else:
    judge()
