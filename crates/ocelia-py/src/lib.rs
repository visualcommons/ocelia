//! Python bindings for training and evaluation: JPEG decoding through `gamut`,
//! and the same preprocessing the runtime uses.

use gamut_core::{DecodeImage, Dimensions, EncodeImage, ImageBuf, ImageRef, Rgb8};
use gamut_jpeg::{JpegDecoder, JpegEncoder};
use numpy::{PyArray1, PyArray3, PyArrayMethods, PyReadonlyArray3, PyUntypedArrayMethods};
use ocelia_preprocess::{Filter, Fit, Spec};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;

fn invalid(e: impl std::fmt::Display) -> PyErr {
    PyValueError::new_err(e.to_string())
}

/// Decodes a JPEG to an array of height × width × 3 bytes.
#[pyfunction]
fn decode_jpeg<'py>(py: Python<'py>, jpeg: &[u8]) -> PyResult<Bound<'py, PyArray3<u8>>> {
    let image: ImageBuf<Rgb8> = py
        .detach(|| JpegDecoder::new().decode_image(jpeg))
        .map_err(invalid)?;
    let shape = [image.height() as usize, image.width() as usize, 3];
    PyArray1::from_vec(py, image.into_samples()).reshape(shape)
}

/// Turns a height × width × 3 frame into a 3 × size × size model input.
#[pyfunction]
fn preprocess<'py>(
    py: Python<'py>,
    frame: PyReadonlyArray3<'py, u8>,
    size: usize,
    filter: &str,
    fit: &str,
    mean: [f32; 3],
    std: [f32; 3],
) -> PyResult<Bound<'py, PyArray3<f32>>> {
    let filter = match filter {
        "bilinear" => Filter::Bilinear,
        "bicubic" => Filter::Bicubic,
        other => return Err(invalid(format!("unknown filter {other}"))),
    };
    let fit = match fit {
        "squash" => Fit::Squash,
        "centre-crop" => Fit::CentreCrop,
        other => return Err(invalid(format!("unknown fit {other}"))),
    };
    let spec = Spec {
        size,
        filter,
        fit,
        mean,
        std,
    };
    let (height, width) = (frame.shape()[0], frame.shape()[1]);
    let rgb = frame.as_slice().map_err(invalid)?;
    let out = py
        .detach(|| ocelia_preprocess::preprocess(rgb, width, height, &spec))
        .map_err(invalid)?;
    PyArray1::from_vec(py, out).reshape([3, size, size])
}

/// Decodes a JPEG, resizes it to what `to` makes of its width and height, and encodes it.
fn resized(
    jpeg: &[u8],
    quality: u8,
    to: impl Fn(usize, usize) -> (usize, usize),
) -> Result<Vec<u8>, String> {
    let image: ImageBuf<Rgb8> = JpegDecoder::new()
        .decode_image(jpeg)
        .map_err(|e| e.to_string())?;
    let (width, height) = (image.width() as usize, image.height() as usize);
    let (w, h) = to(width, height);
    let rgb = image.into_samples();
    let small = ocelia_preprocess::resize(&rgb, width, height, w, h, Filter::Bilinear)
        .map_err(|e| e.to_string())?;
    let size = Dimensions::new(w as u32, h as u32).map_err(|e| e.to_string())?;
    let view = ImageRef::<Rgb8>::new(&small, size).map_err(|e| e.to_string())?;
    let mut out = Vec::new();
    JpegEncoder::new()
        .with_quality(quality)
        .encode_image(view, &mut out)
        .map_err(|e| e.to_string())?;
    Ok(out)
}

/// Re-encodes a JPEG with its short side at `short` pixels. A smaller one keeps its size.
#[pyfunction]
fn shrink_jpeg<'py>(
    py: Python<'py>,
    jpeg: &[u8],
    short: usize,
    quality: u8,
) -> PyResult<Bound<'py, PyBytes>> {
    let to = |width: usize, height: usize| {
        let least = width.min(height).max(1);
        let side = |n: usize| {
            if least <= short {
                n
            } else {
                (n * short + least / 2) / least
            }
        };
        (side(width), side(height))
    };
    let out = py.detach(|| resized(jpeg, quality, to)).map_err(invalid)?;
    Ok(PyBytes::new(py, &out))
}

/// Re-encodes a JPEG squashed to `size` × `size` pixels.
#[pyfunction]
fn square_jpeg<'py>(
    py: Python<'py>,
    jpeg: &[u8],
    size: usize,
    quality: u8,
) -> PyResult<Bound<'py, PyBytes>> {
    let out = py
        .detach(|| resized(jpeg, quality, |_, _| (size, size)))
        .map_err(invalid)?;
    Ok(PyBytes::new(py, &out))
}

#[pymodule]
fn ocelia_native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(decode_jpeg, m)?)?;
    m.add_function(wrap_pyfunction!(shrink_jpeg, m)?)?;
    m.add_function(wrap_pyfunction!(square_jpeg, m)?)?;
    m.add_function(wrap_pyfunction!(preprocess, m)?)
}
