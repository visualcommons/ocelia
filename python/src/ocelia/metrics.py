"""Retrieval metrics as defined in docs/search-quality.md.

`ranked` holds the relevance grade of each result, best first, one row per query.
"""

import numpy as np


def rank(scores: np.ndarray, k: int) -> np.ndarray:
    """Indices of the top k candidates per query. Equal scores order by index."""
    return np.argsort(-scores, axis=1, kind="stable")[:, :k]


def recall(ranked: np.ndarray, relevant: np.ndarray, k: int) -> np.ndarray:
    """Relevant results in the top k, over all relevant ones. NaN if there are none."""
    found = (ranked[:, :k] > 0).sum(axis=1)
    return np.divide(found, relevant, out=np.full(len(ranked), np.nan), where=relevant > 0)


def ndcg(ranked: np.ndarray, ideal: np.ndarray, k: int) -> np.ndarray:
    """DCG over the DCG of `ideal`, the query's grades in descending order. NaN if none."""

    def dcg(grades):
        top = grades[:, :k]
        return ((2.0**top - 1) / np.log2(np.arange(2, top.shape[1] + 2))).sum(axis=1)

    best = dcg(ideal)
    return np.divide(dcg(ranked), best, out=np.full(len(ranked), np.nan), where=best > 0)


def reciprocal_rank(ranked: np.ndarray, k: int = 100) -> np.ndarray:
    """One over the rank of the first relevant result, or 0 if the top k has none."""
    hits = ranked[:, :k] > 0
    return np.where(hits.any(axis=1), 1.0 / (hits.argmax(axis=1) + 1), 0.0)


def interval(values: np.ndarray, seed: int, resamples: int = 10_000) -> tuple[float, float]:
    """95% bootstrap interval of the mean over queries. Pass differences for a paired test."""
    values = values[~np.isnan(values)]
    rng = np.random.default_rng(seed)
    means = [
        values[rng.integers(len(values), size=(100, len(values)))].mean(axis=1)
        for _ in range(resamples // 100)
    ]
    low, high = np.percentile(np.concatenate(means), [2.5, 97.5])
    return float(low), float(high)
