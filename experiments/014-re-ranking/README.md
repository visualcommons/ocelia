<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 014: How much could re-ranking add?

## Context

**Question.** If a strong model reorders the first 30 photos, how much better does search get?

Comparing vectors is fast, but it squeezes a photo into one list of numbers before the query is known. A re-ranker looks at the query and the photo together. In experiment 001 the right photo was among So400m's first 100 for 97% of queries and first for only 64%. This test uses a re-ranker far too large for a phone. If even that adds little, a small one is not worth building.

**Hypothesis.** Re-ranking adds at least 0.05 nDCG@10 on the mean.

## Method

1. Draw 100 random queries per language and take So400m's first 30 of the reporting photos for each.
2. Ask Qwen3-VL-Reranker whether each photo answers the query, and sort the 30 by how strongly it prefers yes to no.
3. Compare the right photo's place before and after.

**Metric.** nDCG@10 per locale and its mean over 12 languages, with paired differences on the same queries.

**Success.** The mean rises by at least 0.05, and no language falls with an interval wholly below zero.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [Qwen/Qwen3-VL-Reranker-2B](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B), Apache-2.0, revision `4bd860ac4f15`. Trained on undisclosed

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/014-re-ranking/run.py` with seed 1.
