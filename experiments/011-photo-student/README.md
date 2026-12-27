<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 011: Can a small photo model copy a large teacher?

## Context

**Question.** Does a small photo model search better when it copies the best teacher, MEXMA-SigLIP 2, or when it copies the weaker B/16, which is closer to it in size?

The photo model must live in the same vector space as the text model, so both halves need the same teacher. Experiments 016 and 017 chose MEXMA-SigLIP 2's photo vectors, but that model is far larger than anything that fits on a phone. If a small photo model cannot follow it, a weaker teacher could give the better product, and the text model would have to be trained again.

**Hypothesis.** The large teacher is not too hard to copy. Its copy searches at least as well as the copy of B/16.

## Method

1. Download about 400,000 random PD12M photos of at most 2 megapixels, and leave out any that nearly equals a test photo.
2. Compute both teachers' vectors for every photo.
3. Train a vision transformer with 12 layers of width 384 from random weights to reproduce MEXMA-SigLIP 2's vectors. It reads 256 × 256 pixels and trains for 25,000 steps of 256 photos.
4. Repeat with B/16 as the teacher. Nothing else changes.
5. Keep the weights that score best on the tuning photos, and round them to 8 bits. Search the reporting photos with the teacher's own queries. For MEXMA-SigLIP 2 these are the averaged queries of experiment 016.
6. Search the copy of MEXMA-SigLIP 2 once more with the text model of experiment 018, so that both halves are small.
7. The first version of this plan copied So400m, used 40,000 steps and added a run on a quarter of the photos. It was changed before any training, because experiment 016 found a better teacher and a step takes 0.45 seconds, too long for three such runs.

**Metric.** nDCG@10 per locale and its mean over 12 languages. Traditional Chinese is shown but not counted, as its queries are converted by software.

**Success.** On the mean, the copy of MEXMA-SigLIP 2 scores no lower than the copy of B/16.

Models:

- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA
- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [google/siglip2-base-patch16-256](https://huggingface.co/google/siglip2-base-patch16-256), Apache-2.0, revision `3f9f96cb90da`. Trained on WebLI, licences unknown

Data:

- [PD12M photos, public domain or CC0](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/011-photo-student/run.py 25000` with seed 1.
