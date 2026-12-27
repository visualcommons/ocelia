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

The hypothesis holds. With 64,000 to 68,000 more captions each, Korean gains 0.035, and Arabic and Hindi gain 0.025. All three intervals lie wholly above zero, and no other language loses.

With experiments 008 and 009 this settles most of the question of why some languages struggle. It is not a lack of everyday sentences, nor a lack of room in the model. The model needs text that describes photos.

The nine other languages counted in the mean also rose, by 0.007 on average, though their text did not change. So part of each gain, about that much, may come from the shared model or from luck, and not from the captions of that language.

**Search with three times the captions in Arabic, Hindi and Korean, nDCG@10**

| Locale | Training texts before | After | Before | With more captions | Gain |
| --- | --- | --- | --- | --- | --- |
| ar (more text) | 80,999 | 144,637 | 0.529 | 0.554 [0.543, 0.565] | 0.025 [0.017, 0.032] |
| de | 132,938 | 132,938 | 0.655 | 0.655 [0.645, 0.665] | -0.000 [-0.007, 0.006] |
| en | 1,548,454 | 1,548,454 | 0.635 | 0.638 [0.627, 0.649] | 0.003 [-0.002, 0.008] |
| es | 132,805 | 132,805 | 0.644 | 0.656 [0.647, 0.666] | 0.013 [0.007, 0.019] |
| fr | 132,956 | 132,956 | 0.694 | 0.699 [0.689, 0.708] | 0.005 [-0.000, 0.011] |
| hi (more text) | 46,219 | 110,222 | 0.426 | 0.451 [0.440, 0.462] | 0.025 [0.018, 0.031] |
| it | 132,581 | 132,581 | 0.650 | 0.655 [0.645, 0.665] | 0.005 [-0.001, 0.011] |
| ja | 132,875 | 132,875 | 0.663 | 0.675 [0.664, 0.686] | 0.012 [0.005, 0.018] |
| ko (more text) | 44,336 | 112,301 | 0.559 | 0.594 [0.583, 0.605] | 0.035 [0.027, 0.043] |
| pt | 132,560 | 132,560 | 0.655 | 0.668 [0.657, 0.678] | 0.012 [0.006, 0.019] |
| ru | 132,441 | 132,441 | 0.631 | 0.643 [0.632, 0.654] | 0.012 [0.005, 0.019] |
| zh-Hans | 110,819 | 110,819 | 0.711 | 0.714 [0.704, 0.724] | 0.003 [-0.004, 0.009] |
| zh-Hant | 110,819 | 110,819 | 0.716 | 0.723 [0.713, 0.733] | 0.007 [0.001, 0.013] |

**Decision.** Translate more captions for every language before training a text model for release. Machine time is the only cost.

**Limits**

- Korean, at 0.594, still trails most languages, and Hindi queries say little about their photos (experiment 008). More captions narrow the gap and do not close it.
- Whether the gain continues beyond 100,000 captions per language is unmeasured.
- Test queries are full descriptions, much like the added captions. The gain on short queries may be smaller.
- Each model was trained once.

## Reproduce

`uv run --project python --group lab python experiments/010-more-captions/run.py train` with seed 1.

Ran at commit `67a0db340421` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
