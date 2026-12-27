<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 019: Is the new small text model better on phone photos too?

## Context

**Question.** Does the small text model that copies the averaged teacher also find more matching phone photos with short queries?

Experiment 018 raised the small text model from 0.633 to 0.717, but on web photos with full descriptions. In experiment 015 the older model kept 96% of its teacher's quality on phone photos, was weak in Arabic, and missed receipts, fireworks and selfies.

**Hypothesis.** The new model finds more matches than the old one on the mean, and Arabic gains clearly. Things that are rare in the training captions stay hard, because the captions did not change.

## Method

1. Use the photos, the 60 queries in 13 locales, the judge and its limit from experiment 015.
2. Search MEXMA-SigLIP 2's photo vectors with the small text model of experiment 018, rounded to 8 bits.
3. Let the judge rate the photos it has not seen yet.

**Metric.** The share of the first ten photos that match, per language, with paired differences over the 60 queries.

**Success.** The mean over 12 languages and Arabic both rise, with intervals wholly above zero.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA
- [Qwen/Qwen3-VL-Reranker-2B](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B), Apache-2.0, revision `4bd860ac4f15`. Trained on undisclosed

Data:

- [YFCC100M photos taken on phones, CC BY 2.0 or public domain, listed by owner](https://huggingface.co/datasets/thaoshibe/YFCC100M-Albums), CC-BY-2.0, revision `2fe8a72bbc55`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/019-new-text-student-on-phones/run.py` with seed 1.
