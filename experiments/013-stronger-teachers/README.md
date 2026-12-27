<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 013: Is there a better teacher than So400m?

## Context

**Question.** Do newer open models find photos better than SigLIP 2 So400m, above all in the languages where So400m is weak?

Experiment 001 compared six models and left out the strongest newer ones, so its choice of So400m was made too early. The teacher decides the embedding space of both small models, and changing it later means training everything again. MEXMA-SigLIP 2 joins a strong multilingual text model to a SigLIP 2 photo model. Qwen3-VL-Embedding is built on a large language model. Both have licences that allow their use as teachers.

**Hypothesis.** MEXMA-SigLIP 2 beats So400m on the mean by at least 0.03 nDCG@10, mostly through Hindi, Japanese and Chinese.

## Method

1. Compute each model's vectors for the test photos and captions, and search the reporting photos as in experiment 001.
2. MEXMA-SigLIP 2 sees photos at 512 × 512 pixels. Qwen3-VL-Embedding keeps their shape, and its own processor prepares them, at up to 768 × 1,024 pixels or the same area.
3. Repeat MEXMA-SigLIP 2's published test, over 36 languages, to check that it is used correctly. Its authors report 0.625 for “image retrieval” and 0.600 for “text retrieval”.

**Metric.** nDCG@10 per locale and its mean over 12 languages, with paired differences on the same queries.

**Success.** MEXMA-SigLIP 2's mean is at least 0.03 above So400m's, and no language is worse with an interval wholly below zero.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA
- [Qwen/Qwen3-VL-Embedding-2B](https://huggingface.co/Qwen/Qwen3-VL-Embedding-2B), Apache-2.0, revision `9f2f7e710d6d`. Trained on undisclosed

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/013-stronger-teachers/run.py` with seed 1.
