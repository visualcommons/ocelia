"""The Rust preprocessing is compared with Pillow and libjpeg-turbo."""

import io

import numpy as np
import ocelia_native
import pytest
from PIL import Image

UNIT = {"mean": [0.0] * 3, "std": [1.0] * 3}


def frame(height, width):
    return np.random.default_rng(0).integers(0, 256, (height, width, 3), dtype=np.uint8)


def to_bytes(chw):
    return np.rint(chw.transpose(1, 2, 0) * 255).astype(np.uint8)


@pytest.mark.parametrize("name", ["bilinear", "bicubic"])
@pytest.mark.parametrize("shape", [(480, 640), (640, 480), (64, 90)])
def test_squash_matches_pillow(name, shape):
    image = frame(*shape)
    want = Image.fromarray(image).resize((224, 224), getattr(Image.Resampling, name.upper()))
    got = ocelia_native.preprocess(image, 224, name, "squash", **UNIT)
    assert np.array_equal(to_bytes(got), np.asarray(want))


def test_tall_frames_differ_from_pillow_only_by_rounding():
    # Pillow resizes the height first when it shrinks more than twice as much as the width.
    image = frame(1000, 200)
    want = Image.fromarray(image).resize((224, 224), Image.Resampling.BILINEAR)
    got = to_bytes(ocelia_native.preprocess(image, 224, "bilinear", "squash", **UNIT))
    assert np.abs(got.astype(int) - np.asarray(want)).max() == 1


def test_centre_crop_matches_pillow():
    image = frame(480, 640)
    want = Image.fromarray(image).resize((298, 224), Image.Resampling.BICUBIC)
    want = np.asarray(want)[:, 37 : 37 + 224]
    got = ocelia_native.preprocess(image, 224, "bicubic", "centre-crop", **UNIT)
    assert np.array_equal(to_bytes(got), want)


@pytest.mark.parametrize("subsampling", [0, 2])
def test_jpeg_matches_libjpeg_turbo(subsampling):
    smooth = Image.fromarray(frame(20, 30)).resize((301, 203), Image.Resampling.BICUBIC)
    file = io.BytesIO()
    smooth.save(file, "JPEG", quality=90, subsampling=subsampling)
    got = ocelia_native.decode_jpeg(file.getvalue())
    assert np.array_equal(got, np.asarray(Image.open(file)))


def test_shrinking_sets_the_short_side_and_never_enlarges():
    frame = np.zeros((600, 900, 3), np.uint8)
    frame[:, :450] = 200
    source = io.BytesIO()
    Image.fromarray(frame).save(source, "JPEG", quality=95)
    small = ocelia_native.decode_jpeg(ocelia_native.shrink_jpeg(source.getvalue(), 384, 90))
    assert small.shape == (384, 576, 3)
    assert abs(int(small[100, 100, 0]) - 200) <= 2
    assert small[100, 500, 0] <= 2
    same = ocelia_native.decode_jpeg(ocelia_native.shrink_jpeg(source.getvalue(), 700, 90))
    assert same.shape == (600, 900, 3)


def test_a_square_copy_equals_what_the_model_would_see():
    source = io.BytesIO()
    smooth = np.linspace(0, 255, 500, dtype=np.uint8)
    Image.fromarray(np.stack([np.tile(smooth, (300, 1))] * 3, -1)).save(source, "JPEG", quality=95)
    square = ocelia_native.decode_jpeg(ocelia_native.square_jpeg(source.getvalue(), 64, 95))
    frame = ocelia_native.decode_jpeg(source.getvalue())
    direct = ocelia_native.preprocess(frame, 64, "bilinear", "squash", [0.5] * 3, [0.5] * 3)
    assert square.shape == (64, 64, 3)
    np.testing.assert_allclose(square.transpose(2, 0, 1) / 127.5 - 1, direct, atol=0.03)
