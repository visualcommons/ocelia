<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 012: How long must a photo vector be in a large library?

## Context

**Question.** How many numbers per photo does search need when 100,000 or more other photos are searched alongside?

Both small models must produce vectors of the same length, so the length should be settled before their design is. Experiment 001 inherited 1,152 numbers from So400m, and nobody tested whether they are needed. Every test so far also searched only 2,433 photos, while a camera roll can hold more than 100,000. A short vector may be good enough in a small library and too coarse in a large one.

**Hypothesis.** 512 numbers are enough. With 100,000 other photos, no language loses 0.01 nDCG@10 or more against 1,152 numbers.

## Method

1. Take So400m's vectors of the reporting photos and of all PD12M photos from experiment 011. Leave out any PD12M photo that nearly equals a test photo.
2. Find the directions in which 100,000 of the PD12M vectors differ most (principal components), and keep the first 768, 512, 384, 256 or 128. The test photos play no part in this.
3. Shorten the queries and photos in the same way, and round the photos to 8 bits.
4. Search the reporting photos alone, then among 100,000 PD12M photos, then among all of them.

**Metric.** nDCG@10 per locale, with paired differences on the same queries. Only the caption's own photo counts as right.

**Success.** At 512 numbers and 100,000 other photos, every locale's interval lies wholly above −0.01.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown

Data:

- [PD12M photos, public domain or CC0](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/012-vector-length/run.py` with seed 1.
