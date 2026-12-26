import numpy as np
import pytest

torch = pytest.importorskip("torch")
from ocelia import translate

UP, RIGHT = np.array([0.0, 1.0]), np.array([1.0, 0.0])
NEAR_UP = np.array([0.28, 0.96])


def test_the_two_that_agree_win():
    source = np.stack([UP])
    candidates = np.stack([[RIGHT], [UP], [NEAR_UP]])
    best, kept = translate.agree(source, candidates, threshold=0.9)
    # Candidate 1: source 1, others 0 and .96. Candidate 2: .96, .28 and .96.
    assert best.tolist() == [2]
    assert kept.tolist() == [True]


def test_dropped_when_no_other_translator_agrees():
    source = np.stack([UP])
    candidates = np.stack([[UP], [RIGHT], [-UP]])
    _, kept = translate.agree(source, candidates, threshold=0.9)
    assert kept.tolist() == [False]


def test_an_untranslated_copy_is_ignored():
    source = np.stack([UP])
    candidates = np.stack([[UP], [NEAR_UP], [NEAR_UP]])
    valid = np.array([[False], [True], [True]])
    best, kept = translate.agree(source, candidates, threshold=0.9, valid=valid)
    assert best[0] in (1, 2)
    assert kept[0]


@pytest.mark.parametrize(
    ("text", "locale", "want"),
    [
        ("Ein rotes Auto auf der Straße", "de", True),
        ("A red car on the road", "de", False),
        ("道路上的一辆红色汽车", "zh-Hans", True),
        ("道路の上の赤い車", "zh-Hans", False),
        ("A red car on the road", "ja", False),
        ("سيارة حمراء على الطريق", "ar", True),
        ("سASH أحمر على الطريق", "ar", False),
        ("سيارة 道路 حمراء على الطريق", "ar", False),
        ("赤いTシャツ", "ja", True),
        ("道路の両側の木々", "ja", True),
        ("Красная BMW на дороге", "ru", True),
        ("", "ru", False),
    ],
)
def test_is_translated(text, locale, want):
    assert translate.is_translated("A red car on the road", text, locale) == want


def test_a_batch_that_does_not_fit_is_split():
    def translator(texts, locale):
        if len(texts) > 2:
            raise torch.OutOfMemoryError
        return [t.upper() for t in texts]

    texts = ["ccc", "a", "bb", "dddd", "e"]
    assert translate.translate(translator, texts, "de", 5) == [t.upper() for t in texts]


def test_the_preferred_translator_wins_unless_the_others_reject_it():
    source = np.stack([UP, UP])
    candidates = np.stack([[NEAR_UP, RIGHT], [UP, UP], [UP, UP]])
    best, kept = translate.agree(source, candidates, threshold=0.9, prefer=0)
    assert best[0] == 0
    assert best[1] in (1, 2)
    assert kept.all()
