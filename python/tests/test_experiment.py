import numpy as np

from ocelia import experiment


def test_judge_on_a_case_worked_by_hand():
    scores = np.array([[0.9, 0.1, 0.5], [0.2, 0.3, 0.3]])
    # Query 0 wants image 2, ranked second. Query 1 wants image 1, first by tie-break.
    got = experiment.judge(scores, np.array([2, 1]))
    assert got["R@1"].tolist() == [0, 1]
    assert got["R@10"].tolist() == [1, 1]
    assert got["MRR"].tolist() == [0.5, 1]
    assert np.allclose(got["nDCG@10"], [1 / np.log2(3), 1])


def test_subset_renumbers_targets():
    vectors = {"images": np.eye(3), "en": np.eye(3), "en/image": np.array([0, 1, 2])}
    queries, images, target = experiment.subset(vectors, "en", np.array([True, False, True]))
    assert len(queries) == len(images) == 2
    assert target.tolist() == [0, 1]
