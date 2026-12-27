<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 008: Why do some languages search worse?

## Context

**Question.** Do Korean, Arabic and Hindi fall behind because of too little training text, because of the queries themselves, or because of the teacher?

The student of experiment 005 keeps 100% of its teacher's quality in Chinese and 66% in Korean. Each possible cause needs a different remedy: more text, a different teacher, or nothing at all if the test queries are simply vague. Korean and Hindi have a third of the text that German has, but that is a pattern and not yet proof.

**Hypothesis.** Too little text is the main cause. Give German, Japanese and Russian only as much as Korean has, and each loses at least 0.03 nDCG@10.

## Method

1. Translate every query into English and give it to the teacher. A low score here means the query says too little about its photo. The student learns to imitate this route, so it is also the student's practical ceiling.
2. Count how often the word pieces of the queries occur in the training text.
3. Train the 64,000-piece model of experiment 004 again for 15,000 steps, with German, Japanese and Russian cut to the same number of human-written sentences as Korean. Nothing else changes.
4. Search the reporting photos with both models.

**Metric.** nDCG@10 per locale. Traditional Chinese queries are the Simplified ones converted by software.

**Success.** Each of the three cut languages loses at least 0.03, with an interval wholly below zero, and more than any language that was not cut.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/madlad400-3b-mt](https://huggingface.co/google/madlad400-3b-mt), Apache-2.0, revision `fa184c675da0`. Trained on MADLAD-400 web text, licences unknown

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

`uv run --project python --group lab python experiments/008-weak-languages/run.py` with seed 1.
