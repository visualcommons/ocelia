<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 004: Should the text model spend its bytes on words or on layers?

## Context

**Question.** At the same download size, does a text model with 64,000 known word pieces search better than one with 32,000 and more layers?

The text model may take about 50 MB (docs/budgets.md). Its table of word pieces costs 384 bytes per entry and must serve 13 locales. A smaller table cuts rare words into more pieces, but pays for 7 more layers to make sense of them. Experiment 001 chose the teacher and 003 made the training text. This choice has to be settled before the long training run in 005.

**Hypothesis.** The smaller vocabulary with more layers is at least as good on the mean, and loses in no locale by more than 0.01 nDCG@10.

## Method

1. Train both vocabularies on the same text, with an equal share from each locale.
2. Build two models of about 46 MB: 64,000 pieces with 12 layers, and 32,000 pieces with 19 layers. Both start from random weights.
3. Train each for 15,000 steps of 1,024 texts to copy the teacher: given a text in any locale, produce the vector the teacher gives its English source.
4. Round the weights to 8 bits, as they would ship, and search the tuning photos of Crossmodal-3600. The reporting photos stay unused.

**Metric.** nDCG@10 per locale, then the mean over 12 locales with equal weight.

**Success.** The 32,000-piece model's mean is not lower, and no locale's paired difference lies wholly below -0.01.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown

Data:

- [PD12M captions](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Localized Narratives, Open Images part](https://storage.googleapis.com/localized-narratives/annotations/open_images_train_v6_captions.jsonl), CC-BY-4.0, revision `a3ad02e46a99`
- [Tatoeba sentences](https://downloads.tatoeba.org/exports/sentences.tar.bz2), CC-BY-2.0-FR, revision `5bdb6e8c862f`
- [Tatoeba translation links](https://downloads.tatoeba.org/exports/links.tar.bz2), CC-BY-2.0-FR, revision `da511513c95d`
- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

The hypothesis is wrong. The larger vocabulary scores 0.702 against 0.672, at the same size. It is ahead in all 12 locales, and clearly so in every one but Japanese. The smaller vocabulary also needs more pieces for the same caption in every language, so the model has more to read.

**nDCG@10 on the tuning photos after short, equal training**

|  | 64k words, 12 layers | 32k words, 19 layers |
| --- | --- | --- |
| Size at int8 | 46.9 MB | 47.2 MB |
| Mean over 12 locales | 0.702 | 0.672 |

**By locale**

| Locale | 64k words, 12 layers | 32k words, 19 layers | 32k minus 64k | Tokens per caption, 64k | 32k |
| --- | --- | --- | --- | --- | --- |
| ar | 0.610 | 0.556 | -0.054 [-0.066, -0.042] | 12.5 | 14.4 |
| de | 0.726 | 0.683 | -0.043 [-0.052, -0.034] | 17.6 | 19.7 |
| en | 0.725 | 0.699 | -0.025 [-0.034, -0.017] | 11.7 | 12.3 |
| es | 0.715 | 0.685 | -0.030 [-0.039, -0.021] | 12.5 | 13.9 |
| fr | 0.762 | 0.729 | -0.033 [-0.042, -0.025] | 16.9 | 18.3 |
| hi | 0.515 | 0.497 | -0.017 [-0.027, -0.007] | 18.0 | 18.8 |
| it | 0.738 | 0.696 | -0.042 [-0.051, -0.032] | 16.8 | 18.5 |
| ja | 0.750 | 0.745 | -0.004 [-0.014, 0.005] | 15.7 | 17.9 |
| ko | 0.646 | 0.620 | -0.026 [-0.037, -0.015] | 13.6 | 15.1 |
| pt | 0.734 | 0.703 | -0.031 [-0.040, -0.021] | 14.2 | 15.6 |
| ru | 0.715 | 0.668 | -0.047 [-0.058, -0.036] | 19.3 | 22.4 |
| zh-Hans | 0.790 | 0.778 | -0.012 [-0.021, -0.003] | 16.7 | 18.2 |

**Decision.** Experiment 005 trains the model with 64,000 pieces and 12 layers. Together with its 1.5 MB tokenizer it takes 48.4 MB, within the 50 MB budget.

**Limits**

- Both models were still improving slowly when training stopped, and deeper models can need longer. A much longer run could narrow the gap.
- Each model was trained once, with one learning rate. The intervals cover the choice of photos, not the luck of a training run.
- Vocabularies above 64,000 pieces were not tried.

## Reproduce

`uv run --project python --group lab python experiments/004-vocabulary/run.py siglip2_so400m 15000` with seed 1.

Ran at commit `21d4946c28e6` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
