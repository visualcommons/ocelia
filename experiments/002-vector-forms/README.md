<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 002: How small can a stored photo vector be?

## Context

**Question.** How much search quality is lost by storing photo vectors as 8-bit integers or single bits instead of 32-bit floats?

A host keeps one vector per photo and scans them all on every search, so their size sets both storage and speed. Experiment 001 made vectors for 3,600 photos. This one stores the same vectors in smaller forms and searches again.

**Hypothesis.** 8-bit vectors lose nothing measurable. Single bits lose clearly, and most of that loss returns when the best 100 are reordered with 8-bit vectors.

## Method

1. Take the photo and query vectors from experiment 001, for one small and one large model.
2. Make an 8-bit form: scale each photo vector so its largest value is 127, and round.
3. Make a 1-bit form: subtract the average vector and keep only the sign of each value. The photo average comes from the tuning photos. The query average comes from that language's queries.
4. Make a two-stage form: find the best 100 with single bits, then order them with the 8-bit vectors.
5. Search with each form on the reporting photos of experiment 001, and compare each query with its own 32-bit result. The query stays in 32 bits except in the 1-bit search.

**Metric.** nDCG@10, averaged over 12 locales. For each form, the locale that loses most is shown with the 95% interval of its paired difference.

**Success.** The 8-bit form loses under 0.002 nDCG@10 in every locale, and the two-stage form loses under 0.01.

Models:

- [google/siglip2-base-patch16-256](https://huggingface.co/google/siglip2-base-patch16-256), Apache-2.0, revision `3f9f96cb90da`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/002-vector-forms/run.py` with seed 1.
