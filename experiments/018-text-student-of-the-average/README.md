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

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/018-text-student-of-the-average/run.py` with seed 1.
