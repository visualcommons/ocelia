<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 018: Does the small text model improve with the averaged teacher?

## Context

**Question.** How much better does the small text model search when it copies the averaged teacher instead of So400m?

Experiment 016 raised the teacher's mean from 0.766 to 0.865. That does not have to reach the small model. It learns from the teacher's vectors of English sentences only, and in English the average gained just 0.032. This decides whether the small models change teacher.

**Hypothesis.** The small model gains at least 0.02 nDCG@10 on the mean, less than its teacher gained.

## Method

1. Take the training text, tokenizer, model size and 15,000 steps of experiment 010.
2. For each English sentence, compute the text vectors of MEXMA-SigLIP 2 and SigLIP 2 So400m at 512 pixels, and average them. This average is the target for the sentence and all its translations.
3. Train the model again from random weights, and round it to 8 bits.
4. Search MEXMA-SigLIP 2's vectors of the reporting photos, and compare with experiment 010's model on So400m's photo vectors.

**Metric.** nDCG@10 per locale and its mean over 12 languages, with paired differences on the same queries.

**Success.** The mean rises by at least 0.02, and no counted language falls with an interval wholly below zero.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA

Data:

- [PD12M captions](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Localized Narratives, Open Images part](https://storage.googleapis.com/localized-narratives/annotations/open_images_train_v6_captions.jsonl), CC-BY-4.0, revision `a3ad02e46a99`
- [Tatoeba sentences](https://downloads.tatoeba.org/exports/sentences.tar.bz2), CC-BY-2.0-FR, revision `5bdb6e8c862f`
- [Tatoeba translation links](https://downloads.tatoeba.org/exports/links.tar.bz2), CC-BY-2.0-FR, revision `da511513c95d`
- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

The hypothesis holds. The small model rises from 0.633 to 0.717 on the mean, a gain of 0.084 against the 0.02 asked for. Every language gains between 0.058 and 0.112, with intervals wholly above zero. Nothing changed but the training targets and the photo vectors searched.

The gain is nearly as large as the teacher's own, 0.099. Experiment 016 expected it to follow the teacher's small gain in English, and that was wrong. English itself gained 0.073 in the small model and only 0.032 in the teacher. This run cannot say whether better photo vectors or better text targets did more.

The small model is now within 0.05 of So400m itself, which scored 0.766.

**Small text model, 8 bits, nDCG@10. Each searches its own teacher's photo vectors**

| Locale | Copy of So400m (010) | Copy of the average | Gain | The averaged teacher itself |
| --- | --- | --- | --- | --- |
| Mean of 12 | 0.633 | 0.717 | +0.084 | 0.865 |
| ar | 0.554 | 0.626 | 0.073 [0.064, 0.081] | 0.830 |
| de | 0.655 | 0.767 | 0.112 [0.103, 0.119] | 0.933 |
| en | 0.639 | 0.712 | 0.073 [0.065, 0.081] | 0.807 |
| es | 0.656 | 0.742 | 0.086 [0.079, 0.094] | 0.874 |
| fr | 0.698 | 0.789 | 0.090 [0.083, 0.098] | 0.918 |
| hi | 0.451 | 0.513 | 0.063 [0.055, 0.071] | 0.636 |
| it | 0.655 | 0.762 | 0.107 [0.099, 0.115] | 0.928 |
| ja | 0.675 | 0.757 | 0.082 [0.074, 0.091] | 0.896 |
| ko | 0.594 | 0.673 | 0.079 [0.071, 0.088] | 0.879 |
| pt | 0.667 | 0.741 | 0.073 [0.065, 0.081] | 0.878 |
| ru | 0.644 | 0.745 | 0.101 [0.092, 0.110] | 0.928 |
| zh-Hans | 0.714 | 0.778 | 0.064 [0.055, 0.072] | 0.871 |
| zh-Hant | 0.723 | 0.781 | 0.058 [0.050, 0.066] | 0.868 |

**Decision.** The text model copies the averaged teacher from now on. Text packs and further captions should be trained on it.

**Limits**

- It keeps 83% of its teacher's score, about the same share as before. Korean and Arabic keep the least, 77% and 75%.
- The photo vectors still come from the full MEXMA-SigLIP 2. What a small photo model loses is measured in experiment 011.
- Each model was trained once.

## Reproduce

`uv run --project python --group lab python experiments/018-text-student-of-the-average/run.py` with seed 1.

Ran at commit `0ed50f552c04` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
