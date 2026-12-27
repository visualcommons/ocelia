//! Turns an RGB8 frame into model input: resize, crop, normalise.
//!
//! This is the only implementation of preprocessing in Ocelia. Training uses it
//! through `ocelia-py`, so training and inference cannot drift apart.
//!
//! Resizing works in integers and follows Pillow, which most published image
//! models were evaluated with. The bytes are the same, except that Pillow
//! shrinks tall frames in the other order, which moves some values by rounding.
//! Here the order is always width, then height.

#![forbid(unsafe_code)]

/// Interpolation kernel. Both widen when shrinking, which avoids aliasing.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Filter {
    Bilinear,
    Bicubic,
}

/// How a frame of any shape becomes a square.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Fit {
    /// Resize both sides to the target, ignoring the aspect ratio.
    Squash,
    /// Resize the shorter side to the target, then crop the centre.
    CentreCrop,
}

/// Everything that turns a frame into one model's input.
#[derive(Clone, Copy, Debug)]
pub struct Spec {
    pub size: usize,
    pub filter: Filter,
    pub fit: Fit,
    pub mean: [f32; 3],
    pub std: [f32; 3],
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct BadFrame;

impl std::fmt::Display for BadFrame {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("frame is empty, or its length is not width × height × 3")
    }
}

impl std::error::Error for BadFrame {}

/// Returns `3 × size × size` values, channel first.
pub fn preprocess(
    rgb: &[u8],
    width: usize,
    height: usize,
    spec: &Spec,
) -> Result<Vec<f32>, BadFrame> {
    let size = spec.size;
    let square = match spec.fit {
        Fit::Squash => resize(rgb, width, height, size, size, spec.filter)?,
        Fit::CentreCrop => {
            let short = width.min(height).max(1);
            let (w, h) = (size * width / short, size * height / short);
            let resized = resize(rgb, width, height, w, h, spec.filter)?;
            crop_centre(&resized, w, h, size)
        }
    };
    let mut out = vec![0.0; 3 * size * size];
    for (i, px) in square.chunks_exact(3).enumerate() {
        for c in 0..3 {
            out[c * size * size + i] = (f32::from(px[c]) / 255.0 - spec.mean[c]) / spec.std[c];
        }
    }
    Ok(out)
}

/// Resizes an RGB8 frame, one axis at a time.
pub fn resize(
    rgb: &[u8],
    width: usize,
    height: usize,
    to_width: usize,
    to_height: usize,
    filter: Filter,
) -> Result<Vec<u8>, BadFrame> {
    let len = width.checked_mul(height).and_then(|n| n.checked_mul(3));
    if len != Some(rgb.len()) || rgb.is_empty() || to_width == 0 || to_height == 0 {
        return Err(BadFrame);
    }
    let mut wide = vec![0; to_width * height * 3];
    // Row by row, because neighbours in a row are neighbours in memory.
    let across = kernels(width, to_width, filter);
    for (from, to) in rgb
        .chunks_exact(width * 3)
        .zip(wide.chunks_exact_mut(to_width * 3))
    {
        for (px, k) in to.chunks_exact_mut(3).zip(&across) {
            for (c, v) in px.iter_mut().enumerate() {
                *v = k.apply(|i| from[i * 3 + c]);
            }
        }
    }
    let mut out = vec![0; to_width * to_height * 3];
    let stride = to_width * 3;
    for (row, k) in out
        .chunks_exact_mut(stride)
        .zip(kernels(height, to_height, filter))
    {
        for (x, v) in row.iter_mut().enumerate() {
            *v = k.apply(|i| wide[i * stride + x]);
        }
    }
    Ok(out)
}

fn crop_centre(rgb: &[u8], width: usize, height: usize, size: usize) -> Vec<u8> {
    let (left, top) = ((width - size) / 2, (height - size) / 2);
    (top..top + size)
        .flat_map(|y| &rgb[(y * width + left) * 3..(y * width + left + size) * 3])
        .copied()
        .collect()
}

/// Fixed-point bits, as in Pillow: 8 bits of pixel and 2 of headroom in an i32.
const BITS: u32 = 32 - 8 - 2;

/// Weights for one output pixel, over inputs from `start`.
struct Kernel {
    start: usize,
    weights: Vec<i32>,
}

impl Kernel {
    fn apply(&self, input: impl Fn(usize) -> u8) -> u8 {
        let half = 1 << (BITS - 1);
        let sum = self.weights.iter().enumerate().fold(half, |sum, (i, w)| {
            sum + i32::from(input(self.start + i)) * w
        });
        (sum >> BITS).clamp(0, 255) as u8
    }
}

fn kernels(from: usize, to: usize, filter: Filter) -> Vec<Kernel> {
    let scale = from as f64 / to as f64;
    let stretch = scale.max(1.0);
    let support = stretch
        * match filter {
            Filter::Bilinear => 1.0,
            Filter::Bicubic => 2.0,
        };
    (0..to)
        .map(|i| {
            let centre = (i as f64 + 0.5) * scale;
            let start = (centre - support + 0.5).max(0.0) as usize;
            let end = ((centre + support + 0.5) as usize).min(from);
            let raw: Vec<f64> = (start..end)
                .map(|x| weight(filter, (x as f64 - centre + 0.5) / stretch))
                .collect();
            let total: f64 = raw.iter().sum();
            let weights = raw
                .iter()
                .map(|w| (w / total * f64::from(1 << BITS)).round() as i32)
                .collect();
            Kernel { start, weights }
        })
        .collect()
}

fn weight(filter: Filter, x: f64) -> f64 {
    let x = x.abs();
    match filter {
        Filter::Bilinear => (1.0 - x).max(0.0),
        // Keys' cubic with a = -0.5.
        Filter::Bicubic if x < 1.0 => (1.5 * x - 2.5) * x * x + 1.0,
        Filter::Bicubic if x < 2.0 => ((-0.5 * x + 2.5) * x - 4.0) * x + 2.0,
        Filter::Bicubic => 0.0,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn grey(values: &[u8]) -> Vec<u8> {
        values.iter().flat_map(|v| [*v; 3]).collect()
    }

    #[test]
    fn same_size_is_unchanged() {
        let px = grey(&[0, 10, 200, 255]);
        for filter in [Filter::Bilinear, Filter::Bicubic] {
            assert_eq!(resize(&px, 2, 2, 2, 2, filter).unwrap(), px);
        }
    }

    #[test]
    fn halving_weighs_neighbours_as_computed_by_hand() {
        // Output 0 is centred at 1.0 with support 2, so inputs 0, 1, 2 sit at
        // distance .25, .25, .75 and weigh .75, .75, .25, over 1.75.
        // (0 * .75 + 70 * .75 + 140 * .25) / 1.75 = 50
        let out = resize(&grey(&[0, 70, 140, 210]), 4, 1, 2, 1, Filter::Bilinear).unwrap();
        assert_eq!(out, grey(&[50, 160]));
    }

    #[test]
    fn centre_crop_drops_the_sides_and_normalises() {
        let spec = Spec {
            size: 1,
            filter: Filter::Bilinear,
            fit: Fit::CentreCrop,
            mean: [0.5; 3],
            std: [0.5; 3],
        };
        assert_eq!(
            preprocess(&grey(&[0, 255, 0]), 3, 1, &spec).unwrap(),
            [1.0; 3]
        );
    }

    #[test]
    fn wrong_lengths_are_refused() {
        assert_eq!(resize(&[0; 5], 1, 2, 1, 1, Filter::Bilinear), Err(BadFrame));
        assert_eq!(resize(&[], 0, 0, 1, 1, Filter::Bilinear), Err(BadFrame));
    }
}
