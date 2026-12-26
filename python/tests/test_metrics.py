"""Every expected value here is worked out by hand."""

import numpy as np
import pytest

from ocelia import metrics


def test_rank_breaks_ties_by_index():
    scores = np.array([[0.5, 0.9, 0.5, 0.9]])
    assert metrics.rank(scores, 4).tolist() == [[1, 3, 0, 2]]


def test_recall():
    ranked = np.array([[0, 1, 2], [0, 0, 0], [0, 0, 0]])
    # 3 relevant exist and 1 is in the top 2; 1 exists and is missed; none exists.
    got = metrics.recall(ranked, np.array([3, 1, 0]), 2)
    assert got[:2].tolist() == [1 / 3, 0]
    assert np.isnan(got[2])


def test_ndcg():
    # DCG = 0/1 + 3/1.58496 + 1/2 = 2.39279. Ideal = 3/1 + 1/1.58496 = 3.63093.
    got = metrics.ndcg(np.array([[0, 2, 1]]), np.array([[2, 1, 0]]), 3)
    assert got[0] == pytest.approx(0.659002, abs=1e-6)


def test_ndcg_without_relevant_results_is_undefined():
    assert np.isnan(metrics.ndcg(np.zeros((1, 3)), np.zeros((1, 3)), 3)[0])


def test_reciprocal_rank():
    ranked = np.array([[0, 0, 1, 1], [2, 0, 0, 0], [0, 0, 0, 0]])
    assert metrics.reciprocal_rank(ranked).tolist() == [1 / 3, 1, 0]
    assert metrics.reciprocal_rank(ranked, k=2).tolist() == [0, 1, 0]


def test_interval():
    assert metrics.interval(np.array([0.5, 0.5, np.nan]), seed=1) == (0.5, 0.5)
    # Two values, 0 and 1: a resample averages 0 a quarter of the time, 1 a quarter.
    assert metrics.interval(np.array([0.0, 1.0]), seed=1) == (0.0, 1.0)
