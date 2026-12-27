<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 017: Does the averaged teacher also win on phone photos?

## Context

**Question.** Does the average of two text teachers beat So400m on phone photos with short queries, as it did on web photos with full descriptions?

Experiment 016 found a stronger teacher: MEXMA-SigLIP 2's photo vectors, searched with the average of its own and SigLIP 2's text vectors. But experiment 015 showed that a lead on web photos can disappear on phone photos, where MEXMA-SigLIP 2 alone even lost 0.068 in English. Both small models would be trained on this teacher, so it needs the same check first.

**Hypothesis.** The average is at least as good as So400m on the mean, and it removes the loss in English.

## Method

1. Use the photos, the 60 queries in 13 locales, the judge and its limit from experiment 015.
2. Search MEXMA-SigLIP 2's photo vectors with its own text vectors, with SigLIP 2's, and with the average of the two.
3. Let the judge rate the photos it has not seen yet.

**Metric.** The share of the first ten photos that match, per language, with paired differences over the 60 queries.

**Success.** On the mean over 12 languages the average is not below So400m, and no language is below it with an interval wholly below zero.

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

`uv run --project python --group lab python experiments/017-averaged-teacher-on-phones/run.py` with seed 1.
