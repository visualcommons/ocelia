<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 010: Do three times as many translated captions lift the weak languages?

## Context

**Question.** Do Arabic, Hindi and Korean search better when the model trains on about 100,000 translated captions in each, instead of 33,000?

Experiment 008 showed that everyday sentences are not what these languages lack. Captions describe photos, as the queries do, and every language has had the same 33,000 or so. If more captions help here, they should help every language, and the remedy is machine time rather than new sources.

**Hypothesis.** Each of the three gains at least 0.02 nDCG@10. The other languages stay where they are.

## Method

1. Translate 70,000 further English captions into Arabic, Hindi and Korean with MADLAD-400. M2M100 checks each one or stands in for it, with the similarity thresholds of experiment 003.
2. Add them to the training text, and train the 64,000-piece model again for 15,000 steps.
3. Search the reporting photos and compare with the model of experiment 004, which had the same training without the additions.

**Metric.** nDCG@10 per locale, with paired differences on the same queries.

**Success.** Each of the three gains 0.02 or more, with an interval wholly above zero, and no other language loses 0.01 or more.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/madlad400-3b-mt](https://huggingface.co/google/madlad400-3b-mt), Apache-2.0, revision `fa184c675da0`. Trained on MADLAD-400 web text, licences unknown
- [facebook/m2m100_1.2B](https://huggingface.co/facebook/m2m100_1.2B), MIT, revision `7b3618418052`. Trained on mined parallel web text, licences unknown
- [sentence-transformers/LaBSE](https://huggingface.co/sentence-transformers/LaBSE), Apache-2.0, revision `836121a0533e`. Trained on web text and translation pairs, licences unknown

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

`uv run --project python --group lab python experiments/010-more-captions/run.py train` with seed 1.
