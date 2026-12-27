"""Experiment 012. See experiment.pkl for what it asks and how."""

import numpy as np
import torch

from ocelia import data, encode, experiment, vision

SEED = 1
TEACHER = "siglip2_so400m"
LENGTHS = [1152, 768, 512, 384, 256, 128]
CROWDS = [0, 100_000, None]  # Other photos searched alongside. None is all there are.
LANGUAGES = list(data.LOCALES.values())


def unit(x: torch.Tensor) -> torch.Tensor:
    return torch.nn.functional.normalize(x.float(), dim=-1)


def rounded(x: torch.Tensor) -> torch.Tensor:
    """8-bit values, one scale per photo. The scale does not matter once made unit length."""
    return unit((x / x.abs().amax(1, keepdim=True) * 127).round())


def ndcg(queries, photos, others, target):
    """nDCG@10 with one right photo per query, for each size of crowd."""
    own = queries @ photos.T
    right = own.gather(1, target[:, None])
    ahead = (own > right).sum(1)
    crowd = [torch.zeros_like(ahead)]
    for part in others.split(50_000):
        crowd.append((queries @ part.T > right).sum(1))
    out = []
    for size in CROWDS:
        parts = crowd[1:] if size is None else crowd[1 : 1 + size // 50_000]
        rank = 1 + ahead + sum(parts, crowd[0])
        gain = torch.where(rank <= 10, 1 / torch.log2(rank.double() + 1), 0.0)
        out.append(gain.cpu().numpy())
    return out


evaluation = encode.xm3600(TEACHER, LANGUAGES)
keep = experiment.reporting(evaluation["ids"])
others = vision.targets(TEACHER)
others = others[~vision.familiar(others, evaluation["images"])]
others = torch.from_numpy(others[np.random.default_rng(SEED).permutation(len(others))]).cuda()
centred = others[:100_000].double() - others[:100_000].double().mean(0)
axes = torch.linalg.eigh(centred.T @ centred).eigenvectors.flip(1).float()  # Widest first.
del centred

scores = {}
for length in LENGTHS:
    basis = axes[:, :length]

    def shorten(x, basis=basis):
        return unit(torch.as_tensor(x).cuda().float() @ basis)

    crowd = torch.cat([rounded(shorten(p)).half() for p in others.split(50_000)]).float()
    for locale, language in data.LOCALES.items():
        queries, photos, target = experiment.subset(evaluation, language, keep)
        scores[length, locale] = ndcg(
            shorten(queries), rounded(shorten(photos)), crowd, torch.from_numpy(target).cuda()
        )
    del crowd
    print(length, flush=True)


def mean(length, crowd):
    return np.mean([scores[length, locale][crowd].mean() for locale in data.COUNTED])


names = ["None", "100,000", f"{len(others):,}"]
tables = [{
    "title": "Mean nDCG@10 over 12 languages, by how many other photos are searched alongside",
    "columns": ["Numbers per photo", "MB per 100,000 photos", *names],
    "rows": [
        [f"{n:,}", f"{n / 10:.0f}", *(f"{mean(n, c):.3f}" for c in range(len(CROWDS)))]
        for n in LENGTHS
    ],
}]  # fmt: skip
tables.append({
    "title": "nDCG@10 by language with 100,000 other photos, and what shorter vectors change",
    "columns": ["Locale", "1,152", *(f"{n} minus 1,152" for n in LENGTHS[1:])],
    "rows": [
        [locale, experiment.cell(scores[1152, locale][1], SEED),
         *(experiment.cell(scores[n, locale][1] - scores[1152, locale][1], SEED)
           for n in LENGTHS[1:])]
        for locale in data.LOCALES
    ],
})  # fmt: skip
experiment.write("012-vector-length", tables)
