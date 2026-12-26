<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 007: Does subtracting the average query improve search?

## Context

**Question.** Does search improve if the average query vector is subtracted from every query, when that average comes from other text?

Some photos lie close to every query, so they appear in results where they do not belong. Subtracting the average query removes that head start. While checking experiment 002, this lifted SigLIP 2 So400m from 0.766 to 0.794 nDCG@10. But the average came from the test queries themselves, which a real app never has. If it still works with an average made in advance, it is a gain for one stored vector and one subtraction.

**Hypothesis.** An average made in advance from other captions keeps most of the gain. One average for all languages keeps less than one per language.

## Method

1. Compute an average query in three ways, none of which uses a reporting query: per language, from the captions of the tuning photos; over all 12 languages together, from the same captions; and from 20,000 English training captions.
2. Added after a first run showed a gain: compute a fourth average per language from 5,000 everyday Tatoeba sentences. If the gain only came from the style of photo captions, this one would lose it.
3. Subtract it from each query and search the reporting photos of experiment 001.
4. Compare each query with its own result without the subtraction.

**Metric.** nDCG@10, averaged over 12 locales. For each form, the locale that does worst is shown with the 95% interval of its paired difference.

**Success.** The average per language gains at least 0.01 on the mean for every model, and no locale's paired difference lies wholly below zero.

Models:

- [google/siglip2-base-patch16-256](https://huggingface.co/google/siglip2-base-patch16-256), Apache-2.0, revision `3f9f96cb90da`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [laion/CLIP-ViT-B-32-xlm-roberta-base-laion5B-s13B-b90k](https://huggingface.co/laion/CLIP-ViT-B-32-xlm-roberta-base-laion5B-s13B-b90k), MIT, revision `506d40eb551f`. Trained on LAION-5B, licences unknown

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`
- [PD12M captions](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Localized Narratives, Open Images part](https://storage.googleapis.com/localized-narratives/annotations/open_images_train_v6_captions.jsonl), CC-BY-4.0, revision `a3ad02e46a99`
- [Tatoeba sentences](https://downloads.tatoeba.org/exports/sentences.tar.bz2), CC-BY-2.0-FR, revision `5bdb6e8c862f`
- [Tatoeba translation links](https://downloads.tatoeba.org/exports/links.tar.bz2), CC-BY-2.0-FR, revision `da511513c95d`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/007-average-query/run.py` with seed 1.

Ran at commit `f1c70f883bf6` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
