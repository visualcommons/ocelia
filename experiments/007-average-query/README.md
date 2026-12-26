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

It works for both SigLIP 2 models and not for LAION, so the bar set beforehand is missed. With an average per language, SigLIP 2 So400m rises from 0.766 to 0.794. Hindi, Japanese and Chinese gain most.

The gain comes from language, not from the style of captions: an average of everyday sentences keeps nearly all of it (0.793). One average for all languages keeps little, and one from English captions does harm. SigLIP 2 seems to place each language slightly apart from the others, and subtracting removes that offset. English loses a little with everyday sentences, by 0.006.

**Search quality by which average is subtracted**

| Model | Average | nDCG@10 | Smallest gain in one locale |
| --- | --- | --- | --- |
| SigLIP 2 B/16 | None | 0.721 |  |
| SigLIP 2 B/16 | Per language | 0.757 | en 0.003 [-0.002, 0.007] |
| SigLIP 2 B/16 | Per language, everyday sentences | 0.755 | en -0.008 [-0.012, -0.004] |
| SigLIP 2 B/16 | All languages | 0.731 | zh-Hans -0.004 [-0.011, 0.002] |
| SigLIP 2 B/16 | English training captions | 0.707 | ja -0.051 [-0.057, -0.044] |
| SigLIP 2 So400m/14 | None | 0.766 |  |
| SigLIP 2 So400m/14 | Per language | 0.794 | en 0.004 [-0.001, 0.008] |
| SigLIP 2 So400m/14 | Per language, everyday sentences | 0.793 | en -0.006 [-0.010, -0.002] |
| SigLIP 2 So400m/14 | All languages | 0.769 | ja -0.019 [-0.025, -0.013] |
| SigLIP 2 So400m/14 | English training captions | 0.748 | ja -0.065 [-0.072, -0.058] |
| LAION B/32 XLM-R | None | 0.720 |  |
| LAION B/32 XLM-R | Per language | 0.735 | en -0.008 [-0.013, -0.003] |
| LAION B/32 XLM-R | Per language, everyday sentences | 0.713 | ru -0.030 [-0.036, -0.024] |
| LAION B/32 XLM-R | All languages | 0.721 | ar -0.011 [-0.017, -0.005] |
| LAION B/32 XLM-R | English training captions | 0.701 | ar -0.034 [-0.041, -0.028] |

**Gain in nDCG@10 per locale, with everyday sentences**

| Locale | SigLIP 2 B/16 | SigLIP 2 So400m/14 | LAION B/32 XLM-R |
| --- | --- | --- | --- |
| ar | 0.054 [0.047, 0.060] | 0.038 [0.033, 0.043] | 0.008 [0.001, 0.015] |
| de | 0.027 [0.023, 0.031] | 0.019 [0.015, 0.022] | 0.001 [-0.004, 0.006] |
| en | -0.008 [-0.012, -0.004] | -0.006 [-0.010, -0.002] | -0.015 [-0.020, -0.010] |
| es | 0.015 [0.011, 0.019] | 0.010 [0.006, 0.014] | -0.014 [-0.019, -0.009] |
| fr | 0.013 [0.009, 0.016] | 0.007 [0.004, 0.010] | -0.024 [-0.029, -0.018] |
| hi | 0.069 [0.062, 0.075] | 0.057 [0.051, 0.063] | 0.020 [0.014, 0.027] |
| it | 0.025 [0.021, 0.029] | 0.012 [0.008, 0.016] | -0.023 [-0.028, -0.018] |
| ja | 0.079 [0.073, 0.086] | 0.066 [0.060, 0.072] | -0.003 [-0.010, 0.003] |
| ko | 0.051 [0.045, 0.057] | 0.038 [0.033, 0.043] | 0.000 [-0.007, 0.007] |
| pt | 0.026 [0.022, 0.031] | 0.016 [0.012, 0.020] | -0.019 [-0.025, -0.013] |
| ru | 0.026 [0.021, 0.030] | 0.017 [0.013, 0.021] | -0.030 [-0.036, -0.024] |
| zh-Hans | 0.033 [0.027, 0.039] | 0.048 [0.043, 0.054] | 0.003 [-0.003, 0.010] |

**Decision.** Do not build this into Ocelia yet. The text student of experiment 005 is trained to give every language the vector of its English source, which should remove the same offset without an extra step. If it does not, use a per-language average for every language except English.

**Limits**

- The app would have to know the language of a query. Two-word queries make that hard to detect.
- All queries here are full descriptions, not the short ones people type.

## Reproduce

`uv run --project python --group lab python experiments/007-average-query/run.py` with seed 1.

Ran at commit `2a264035c63b` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
