//! Python bindings for training and evaluation: JPEG decoding through `gamut`,
//! and the same preprocessing the runtime uses.

use gamut_core::{DecodeImage, ImageBuf, Rgb8};
use gamut_jpeg::JpegDecoder;
use numpy::{PyArray1, PyArray3, PyArrayMethods, PyReadonlyArray3, PyUntypedArrayMethods};
use ocelia_preprocess::{Filter, Fit, Spec};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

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

#[pymodule]
fn ocelia_native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(decode_jpeg, m)?)?;
    m.add_function(wrap_pyfunction!(preprocess, m)?)
}
