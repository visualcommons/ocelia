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

The hypothesis holds for two of the four languages, so the packs miss the bar, which asked for three.

- German and Arabic search better with a pack: 0.110 and 0.064 above the small shared model, and 0.052 and 0.013 above the shared model of twice the size.
- Korean and Hindi gain nothing over the small shared model, and stay 0.018 and 0.013 below the large one.
- English gains in all four packs, by 0.076 to 0.087 over the small shared model and 0.040 to 0.051 over the large one.

So splitting makes a model stronger for its size, but not in every language. On the tuning photos, Korean and Hindi were best after 4,000 of the 8,000 steps and then slipped slightly, while English in the same packs kept improving to the end. The packs had taken what they could from their Korean and Hindi text halfway through. That points to the text rather than the size of the model, and experiment 010 tests it.

**nDCG@10 in each pack's own language**

| Language | All languages, large | All languages, small | One language plus English | Pack minus small | Pack minus large |
| --- | --- | --- | --- | --- | --- |
| Korean | 0.558 | 0.533 | 0.540 [0.529, 0.552] | 0.007 [-0.002, 0.016] | -0.018 [-0.027, -0.009] |
| Hindi | 0.426 | 0.414 | 0.413 [0.403, 0.423] | -0.001 [-0.009, 0.007] | -0.013 [-0.021, -0.006] |
| Arabic | 0.529 | 0.478 | 0.542 [0.530, 0.553] | 0.064 [0.055, 0.073] | 0.013 [0.005, 0.021] |
| German | 0.655 | 0.597 | 0.707 [0.698, 0.716] | 0.110 [0.102, 0.119] | 0.052 [0.045, 0.060] |

**nDCG@10 in English**

| Language | All languages, large | All languages, small | One language plus English | Pack minus small | Pack minus large |
| --- | --- | --- | --- | --- | --- |
| English, in the Korean pack | 0.634 | 0.598 | 0.685 [0.675, 0.695] | 0.087 [0.079, 0.094] | 0.051 [0.044, 0.057] |
| English, in the Hindi pack | 0.634 | 0.598 | 0.675 [0.664, 0.685] | 0.076 [0.069, 0.084] | 0.040 [0.034, 0.047] |
| English, in the Arabic pack | 0.634 | 0.598 | 0.681 [0.670, 0.691] | 0.082 [0.075, 0.090] | 0.046 [0.040, 0.053] |
| English, in the German pack | 0.634 | 0.598 | 0.682 [0.672, 0.693] | 0.084 [0.077, 0.091] | 0.048 [0.042, 0.054] |

**The two models for all languages, nDCG@10**

| Locale | Large | Small | Small minus large |
| --- | --- | --- | --- |
| ar | 0.529 [0.517, 0.540] | 0.478 [0.466, 0.489] | -0.051 [-0.059, -0.042] |
| de | 0.655 [0.645, 0.665] | 0.597 [0.586, 0.607] | -0.058 [-0.065, -0.051] |
| en | 0.634 [0.623, 0.645] | 0.598 [0.587, 0.609] | -0.036 [-0.042, -0.030] |
| es | 0.644 [0.634, 0.653] | 0.603 [0.594, 0.614] | -0.040 [-0.047, -0.034] |
| fr | 0.694 [0.684, 0.703] | 0.655 [0.645, 0.665] | -0.039 [-0.045, -0.032] |
| hi | 0.426 [0.416, 0.437] | 0.414 [0.404, 0.425] | -0.012 [-0.019, -0.005] |
| it | 0.650 [0.640, 0.660] | 0.610 [0.600, 0.620] | -0.040 [-0.047, -0.034] |
| ja | 0.663 [0.652, 0.673] | 0.646 [0.635, 0.657] | -0.017 [-0.024, -0.010] |
| ko | 0.558 [0.547, 0.569] | 0.533 [0.522, 0.545] | -0.025 [-0.033, -0.017] |
| pt | 0.656 [0.645, 0.667] | 0.618 [0.607, 0.629] | -0.038 [-0.045, -0.031] |
| ru | 0.631 [0.620, 0.642] | 0.578 [0.567, 0.590] | -0.053 [-0.061, -0.045] |
| zh-Hans | 0.711 [0.701, 0.721] | 0.691 [0.681, 0.702] | -0.020 [-0.027, -0.013] |
| zh-Hant | 0.717 [0.707, 0.727] | 0.696 [0.686, 0.706] | -0.020 [-0.027, -0.014] |

**Download size with tokenizer**

| Model | MB |
| --- | --- |
| All languages, large | 48.4 |
| All languages, small | 24.5 |
| One pack, on average | 25.3 |

**Decision.** Keep one model for all languages for now. A pack halves the download and suits German, Arabic and English, but it does not solve Korean and Hindi, and it adds a model to train, test and ship for every language. Packs remain an option if size becomes the limit, because they search the same photo index.

Superseded on 2026-12-27: the project chose packs, picked by the user's locale. Training cost is acceptable, and a pack must match the shared model in its language before release. See “Text Packs” in docs/runtime-and-pipelines.md.

**Limits**

- The packs differ from the small shared model in more than their languages. They have 10 layers instead of 6, half the word pieces, and more training per language. The gains belong to that whole recipe, and part of them might be had in a shared model that trains longer.
- The large model kept its last weights, the smaller ones their best on the tuning photos. This favours the smaller ones slightly.
- Four of the twelve possible packs were tried, each trained once. Differences near 0.01 could be the luck of a training run.

## Reproduce

`uv run --project python --group lab python experiments/009-language-packs/run.py` with seed 1.

Ran at commit `c499cbe94255` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
