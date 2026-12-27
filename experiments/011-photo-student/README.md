<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 011: Can a small photo model copy So400m?

## Context

**Question.** Does a small photo model search better when it copies the best teacher, So400m, or when it copies the weaker B/16, which is closer to it in size?

Experiment 001 chose So400m because it searches best. The text model of experiment 005 already copies it. The photo model must live in the same vector space, so both halves need the same teacher. So400m is far larger than anything that fits on a phone. If a small photo model cannot follow it, a weaker teacher could give the better product, and the text model would have to be trained again. A quarter of the photos is tried as well, to learn whether more photos are worth downloading.

**Hypothesis.** So400m is not too hard to copy. Its copy searches at least as well as the copy of B/16.

## Method

1. Download about 400,000 random PD12M photos of at most 2 megapixels, and leave out any that nearly equals a test photo.
2. Compute both teachers' vectors for every photo.
3. Train a vision transformer with 12 layers of width 384 from random weights to reproduce So400m's vectors. It reads 256 × 256 pixels and trains for 40,000 steps of 256 photos.
4. Repeat with a quarter of the photos, and with B/16 as the teacher. Nothing else changes.
5. Keep the weights that score best on the tuning photos, and round them to 8 bits. Search the reporting photos with the teacher's own queries.
6. Search So400m's copy once more with the text model of experiment 005, so that both halves are small.

**Metric.** nDCG@10 per locale and its mean over 12 languages. Traditional Chinese is shown but not counted, as its queries are converted by software.

**Success.** On the mean, the copy of So400m scores no lower than the copy of B/16.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip2-base-patch16-256](https://huggingface.co/google/siglip2-base-patch16-256), Apache-2.0, revision `3f9f96cb90da`. Trained on WebLI, licences unknown

Data:

- [PD12M photos, public domain or CC0](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/011-photo-student/run.py 40000` with seed 1.
