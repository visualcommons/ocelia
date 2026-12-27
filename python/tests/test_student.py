import numpy as np
import pytest

torch = pytest.importorskip("torch")
from ocelia import student


def small():
    torch.manual_seed(0)
    return student.TextStudent(vocabulary=50, out=16, width=64, depth=2).eval()


def test_padding_does_not_change_a_vector():
    ids = torch.tensor([[5, 6, 7]])
    padded = torch.tensor([[5, 6, 7, 0, 0, 0, 0, 0]])
    model = small()
    assert torch.allclose(model(ids), model(padded), atol=1e-6)


def test_batch_reads_the_right_tokens():
    texts = student.Texts(np.array([3, 4, 5, 6, 7]), np.array([0, 2, 5]), np.array([0, 1]))
    assert texts.batch(np.array([1, 0])).tolist() == [[5, 6, 7] + [0] * 5, [3, 4] + [0] * 6]


def test_rows_are_ordered_by_length():
    texts = student.Texts(np.zeros(6), np.array([0, 3, 4, 6]), np.zeros(3))
    assert texts.by_length(np.array([0, 1, 2])).tolist() == [1, 2, 0]


def test_training_learns_and_resumes(tmp_path):
    if not torch.cuda.is_available():
        pytest.skip("needs a GPU")
    rng = np.random.default_rng(0)
    texts = student.Texts(rng.integers(2, 50, 400), np.arange(0, 401, 4), np.arange(100))
    targets = rng.normal(size=(100, 16)).astype(np.float32)
    targets /= np.linalg.norm(targets, axis=1, keepdims=True)

    def run(steps):
        return student.train(
            small(),
            texts,
            targets,
            tmp_path,
            lambda m: {"mean": 0},
            steps=steps,
            batch=32,
            every=100,
        )

    run(100)
    history = run(300)
    assert [h["step"] for h in history] == [100, 200, 300]
    assert (tmp_path / "best.pt").exists()
    assert history[-1]["loss"] < history[0]["loss"] / 2


def test_locales_are_drawn_equally_often():
    bounds = np.array([0, 10, 1000])
    texts = student.Texts(np.zeros(1), np.zeros(1001), np.zeros(1000), bounds)
    rows = texts.draw(np.random.default_rng(0), 10_000)
    assert (rows < 10).mean() == pytest.approx(0.5, abs=0.02)
    assert rows.max() < 1000


def test_loss_is_zero_only_for_a_perfect_copy():
    teacher = torch.nn.functional.normalize(torch.randn(8, 16), dim=-1)
    assert student.distil_loss(teacher, teacher).item() == pytest.approx(0, abs=1e-5)
    assert student.distil_loss(-teacher, teacher).item() > 1


def test_planned_size_matches_the_budget_arithmetic():
    model = student.TextStudent(vocabulary=64_000, out=768)
    # 24.6M embeddings + 21.3M layers + 0.3M projection, see docs/budgets.md.
    assert sum(p.numel() for p in model.parameters()) == pytest.approx(46.2e6, rel=0.005)
    assert student.quantise(model) < 50e6
