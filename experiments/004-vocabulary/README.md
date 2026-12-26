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

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/004-vocabulary/run.py siglip2_so400m 15000` with seed 1.
