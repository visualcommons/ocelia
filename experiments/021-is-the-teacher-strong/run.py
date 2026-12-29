"""Experiment 021. See experiment.pkl for what it asks and how. Needs 011's photo vectors."""

import numpy as np
import torch

from ocelia import data, encode, experiment, vision

SEED = 1
LANGUAGES = list(data.LOCALES.values())
CROWDS = {"100,000 others": 100_000, "All others": None}
NAMES = {"old": "So400m", "new": "Averaged teacher"}
PHOTOS = {"old": "siglip2_so400m", "new": "mexma_siglip2"}


def cuda(x: np.ndarray) -> torch.Tensor:
    return torch.nn.functional.normalize(torch.from_numpy(x).cuda().float(), dim=-1)


def crowded(queries, photos, crowd, target) -> list[np.ndarray]:
    """nDCG@10 with one right photo per query, for each size of crowd."""
    own = queries @ photos.T
    right = own.gather(1, target[:, None])
    ahead = 1 + (own > right).sum(1)
    more = [(queries @ part.float().T > right).sum(1) for part in crowd.split(50_000)]
    out = []
    for size in CROWDS.values():
        rank = ahead + sum(more if size is None else more[: size // 50_000])
        gain = torch.where(rank <= 10, 1 / torch.log2(rank.double() + 1), 0.0)
        out.append(gain.cpu().numpy())
    return out


def described(queries, photos, target) -> np.ndarray:
    """For each photo, whether the nearest of all texts is one of its own."""
    nearest = (photos @ queries.T).argmax(1)
    return (target[nearest] == torch.arange(len(photos)).cuda()).double().cpu().numpy()


evaluation = {name: encode.xm3600(model, LANGUAGES) for name, model in PHOTOS.items()}
second = encode.xm3600("siglip2_so400m_512", LANGUAGES)
for language in LANGUAGES:  # The averaged teacher of experiment 016.
    evaluation["new"][language] = evaluation["new"][language] + second[language]
del second
ids = evaluation["new"]["ids"]
assert (ids == evaluation["old"]["ids"]).all()
keep = experiment.reporting(ids)

# The same other photos, in the same order, for both.
copies = np.zeros(len(vision.targets(PHOTOS["old"])), bool)
for name, model in PHOTOS.items():
    copies |= vision.familiar(vision.targets(model), evaluation[name]["images"])
print(f"{copies.sum()} left out as copies of test photos", flush=True)
order = np.random.default_rng(SEED).permutation(np.flatnonzero(~copies))

large, backwards = {}, {}
for name, model in PHOTOS.items():
    crowd = torch.from_numpy(vision.targets(model)[order]).cuda()
    for locale, language in data.LOCALES.items():
        queries, photos, target = experiment.subset(evaluation[name], language, keep)
        queries, photos, target = cuda(queries), cuda(photos), torch.from_numpy(target).cuda()
        large[name, locale] = crowded(queries, photos, crowd, target)
        backwards[name, locale] = described(queries, photos, target)
    del crowd
    torch.cuda.empty_cache()


def table(title: str, scores: dict) -> dict:
    """`scores` holds one row of values per query or photo, by model and locale."""
    means = {n: np.mean([scores[n, loc].mean() for loc in data.COUNTED]) for n in NAMES}
    return {
        "title": title,
        "columns": ["Locale", *NAMES.values(), "Difference"],
        "rows": [
            ["Mean of 12", *(f"{m:.3f}" for m in means.values()),
             f"{means['new'] - means['old']:+.3f}"],
            *([loc, *(f"{scores[n, loc].mean():.3f}" for n in NAMES),
               experiment.cell(scores["new", loc] - scores["old", loc], SEED)]
              for loc in data.LOCALES),
        ],
    }  # fmt: skip


experiment.write("021-is-the-teacher-strong", [
    *(table(f"Text to photo, nDCG@10. {label}: {size or len(order):,}",
            {key: parts[number] for key, parts in large.items()})
      for number, (label, size) in enumerate(CROWDS.items())),
    table("Photo to text: share of photos whose nearest text is their own", backwards),
])  # fmt: skip
