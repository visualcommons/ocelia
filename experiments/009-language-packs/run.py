"""Experiment 009. See experiment.pkl for what it asks and how."""

import copy

from ocelia import data, distil, experiment, student

SEED = 1
TEACHER = "siglip2_so400m"
PACKS = {"ko": "Korean", "hi": "Hindi", "ar": "Arabic", "de": "German"}


def finish(setup, *args, **kwargs):
    """Trains, rounds to 8 bits, and returns nDCG@10 per locale with the size in MB."""
    small = copy.deepcopy(setup.train(*args, **kwargs))
    size = student.quantise(small) + len(setup.tokens.serialized_model_proto())
    scores = setup.score(small, tuning=False)
    print(args, size, {loc: round(s["nDCG@10"].mean(), 3) for loc, s in scores.items()}, flush=True)
    return {loc: s["nDCG@10"] for loc, s in scores.items()}, size / 1e6


setup = distil.Setup(TEACHER, 64_000)
large, large_size = finish(setup, f"004-{TEACHER}-64000", depth=12, steps=15_000)
setup = distil.Setup(TEACHER, 32_000)
half, half_size = finish(setup, "009-all", depth=6, steps=15_000, best=True)

rows, english, sizes = [], [], []
for locale, title in PACKS.items():
    setup = distil.Setup(
        TEACHER, 16_000, f"009-{locale}",
        lambda pairs, locale=locale: {loc: pairs[loc] for loc in ("en", locale)},
    )  # fmt: skip
    pack, size = finish(setup, f"009-{locale}", depth=10, steps=8_000, every=1_000, best=True)
    sizes.append(size)
    for loc, out in ((locale, rows), ("en", english)):
        out.append([
            title if loc == locale else f"English, in the {title} pack",
            f"{large[loc].mean():.3f}", f"{half[loc].mean():.3f}",
            experiment.cell(pack[loc], SEED),
            experiment.cell(pack[loc] - half[loc], SEED),
            experiment.cell(pack[loc] - large[loc], SEED),
        ])  # fmt: skip

columns = ["Language", "All languages, large", "All languages, small", "One language plus English",
           "Pack minus small", "Pack minus large"]  # fmt: skip
experiment.write("009-language-packs", [
    {"title": "nDCG@10 in each pack's own language", "columns": columns, "rows": rows},
    {"title": "nDCG@10 in English", "columns": columns, "rows": english},
    {
        "title": "The two models for all languages, nDCG@10",
        "columns": ["Locale", "Large", "Small", "Small minus large"],
        "rows": [
            [loc, experiment.cell(large[loc], SEED), experiment.cell(half[loc], SEED),
             experiment.cell(half[loc] - large[loc], SEED)]
            for loc in data.LOCALES
        ],
    },
    {
        "title": "Download size with tokenizer",
        "columns": ["Model", "MB"],
        "rows": [
            ["All languages, large", f"{large_size:.1f}"],
            ["All languages, small", f"{half_size:.1f}"],
            ["One pack, on average", f"{sum(sizes) / len(sizes):.1f}"],
        ],
    },
])  # fmt: skip
