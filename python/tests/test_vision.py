import numpy as np
import pytest
import torch

from ocelia import student

vision = pytest.importorskip("ocelia.vision")


def test_a_photo_student_gives_unit_vectors_of_the_target_size():
    model = vision.PhotoStudent(20, width=64, depth=1)
    out = model(torch.randn(2, 3, vision.SIZE, vision.SIZE))
    assert out.shape == (2, 20)
    np.testing.assert_allclose(out.detach().norm(dim=-1), 1, atol=1e-5)


def test_loss_in_parts_equals_loss_as_a_whole_when_others_are_fixed():
    rng = torch.Generator().manual_seed(0)
    unit = lambda *s: torch.nn.functional.normalize(torch.randn(*s, generator=rng), dim=-1)
    mine, teacher, others = unit(8, 5), unit(8, 5), unit(11, 5)
    whole = student.distil_loss(mine, teacher, others)
    halves = [student.distil_loss(mine[i], teacher[i], others) / 2 for i in (slice(4), slice(4, 8))]
    torch.testing.assert_close(whole, sum(halves))


def test_loss_is_zero_for_a_perfect_copy():
    teacher = torch.nn.functional.normalize(torch.randn(6, 5), dim=-1)
    assert abs(student.distil_loss(teacher, teacher)) < 1e-5
