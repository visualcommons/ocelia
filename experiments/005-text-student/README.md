<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 005: Can a 50 MB text model stand in for its teacher in 12 languages?

## Context

**Question.** How much of the teacher's search quality survives in a text model small enough to ship, trained from random weights on openly licensed text?

Every search runs the text model on the user's device, so it has to be downloaded. The teacher chosen in experiment 001 is far too large, and its training data is not openly licensed. A model trained from scratch to copy its outputs solves both, if it is good enough. This is the largest known risk to the 150 MB download target.

**Hypothesis.** The student reaches at least 80% of the teacher's nDCG@10 on the mean. It falls furthest behind in the languages with the least human-written training text, Hindi and Korean.

## Method

1. Build the model in the shape that won experiment 004, 64,000 word pieces and 12 layers, with random weights.
2. Train it for 120,000 steps of 1,024 texts on the text of experiment 003, with an equal share from each of 13 locales. Given a text in any locale, it must produce the vector the teacher gives the English source.
3. Follow progress on the tuning photos only.
4. Round the finished weights to 8 bits, as they would ship.
5. Search the reporting photos with the student's queries. The photo vectors are the teacher's own, so the text model is the only thing that differs.

**Metric.** nDCG@10 per locale, then the mean over 12 locales with equal weight. “Share” is the student's score divided by the teacher's.

**Success.** The 8-bit student reaches 80% of the teacher's mean, and weights and tokenizer together stay under 50 MB. The 80% is our own bar, chosen before the run. No user test stands behind it.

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

`uv run --project python --group lab python experiments/005-text-student/run.py siglip2_so400m 64000 12 120000` with seed 1.
