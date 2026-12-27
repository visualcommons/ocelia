import torch

from ocelia.encode import _whole_patch


def test_a_matrix_product_replaces_a_convolution_over_whole_patches():
    conv = torch.nn.Conv3d(3, 8, (2, 4, 4), (2, 4, 4))
    patches = torch.randn(5, 3, 2, 4, 4)
    got = _whole_patch(conv)(patches)
    assert torch.allclose(got, conv(patches).flatten(1), atol=1e-6)
