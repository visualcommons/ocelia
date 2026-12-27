<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 009: Would one small text model per language search better?

## Context

**Question.** Does a text model for one language plus English search better than a model of the same size, or twice the size, for all 13 locales?

A smaller model per language would shorten the download, if it is as good. Only the text model would be split. Every pack is trained towards the same teacher vectors, so all packs would search the same photo index. A library with photos from around the world is therefore no obstacle: the pack follows the language a person types, not what their photos show. The cost is in operation, with more models to train, test and ship, and a second pack for people who search in two languages besides English.

**Hypothesis.** At the same size, a pack beats the model for all languages by at least 0.02 nDCG@10. It also matches the model of twice its size.

## Method

1. Take the 64,000-piece, 12-layer model for all languages from experiment 004.
2. Train one of about half its size, with 32,000 pieces and 6 layers, on the same text for the same 15,000 steps.
3. Train four packs of that smaller size: Korean, Hindi, Arabic and German, each with English. Each has its own 16,000 pieces and 10 layers. (The plan was 32,000 pieces and 6 layers, but the Korean text is too small to fill such a table. This was changed before any pack was trained.) Each trains for 8,000 steps, which shows it each language over three times as often as the shared models saw it.
4. For the smaller models, keep the weights that score best on the tuning photos. Round all to 8 bits and search the reporting photos.

**Metric.** nDCG@10 per language, with paired differences on the same queries.

**Success.** In at least three of the four languages, the pack gains 0.02 or more over the small shared model with an interval wholly above zero, and its difference to the large one is not wholly below zero.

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

`uv run --project python --group lab python experiments/009-language-packs/run.py` with seed 1.
