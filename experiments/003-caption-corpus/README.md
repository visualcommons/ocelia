<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 003: Can three translators that check each other make a clean caption corpus?

## Context

**Question.** Do three independent translators, compared with each other, give better training captions than the best one alone?

The text student has to learn 13 locales, but openly licensed photo captions exist almost only in English. Machine translation fills the gap, and its mistakes would be taught to the student as truth. Three unrelated translators rarely make the same mistake, so agreement between them is a sign of a sound translation.

**Hypothesis.** The translation chosen by agreement is closer to a human one than the best single translator's, in most locales. The translations the filter drops are clearly worse than the ones it keeps.

## Method

1. Split English captions into single sentences and remove openings such as “In this image we can see”. Leave out every photo that is used for evaluation.
2. Translate each sentence into 3 of the 11 other locales, in rotation, with all three translators.
3. Discard output that is still English, in the wrong script, or far too long.
4. Turn the source and the translations into vectors with LaBSE, in which a sentence lies close to its own translation. Choose the translation that is closest on average to the source and to the others.
5. Keep it only if both the source and at least one other translation are close enough. “Close enough” is set per locale: 95% of human translation pairs from Tatoeba pass it.
6. Test the choice on 300 other Tatoeba sentences per locale, against the translation a person wrote.
7. Added after the first run, in which agreement lost: take the best single translator, Qwen for Chinese and MADLAD elsewhere, and use the other two only to reject its output or replace it.

**Metric.** chrF against the human translation: the share of short letter sequences that match, from 0 to 100. A good translation worded differently also loses points, so only differences between columns mean something.

**Success.** The chosen translation beats the best single translator in at least 6 of 11 locales, with a 95% interval above zero. Dropped translations score lower than kept ones in every locale.

Models:

- [google/madlad400-3b-mt](https://huggingface.co/google/madlad400-3b-mt), Apache-2.0, revision `fa184c675da0`. Trained on MADLAD-400 web text, licences unknown
- [facebook/m2m100_1.2B](https://huggingface.co/facebook/m2m100_1.2B), MIT, revision `7b3618418052`. Trained on mined parallel web text, licences unknown
- [Qwen/Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B), Apache-2.0, revision `1cfa9a720891`. Trained on undisclosed text
- [sentence-transformers/LaBSE](https://huggingface.co/sentence-transformers/LaBSE), Apache-2.0, revision `836121a0533e`. Trained on web text and translation pairs, licences unknown

Data:

- [PD12M captions](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Localized Narratives, Open Images part](https://storage.googleapis.com/localized-narratives/annotations/open_images_train_v6_captions.jsonl), CC-BY-4.0, revision `a3ad02e46a99`
- [Tatoeba sentences](https://downloads.tatoeba.org/exports/sentences.tar.bz2), CC-BY-2.0-FR, revision `5bdb6e8c862f`
- [Tatoeba translation links](https://downloads.tatoeba.org/exports/links.tar.bz2), CC-BY-2.0-FR, revision `da511513c95d`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/003-caption-corpus/run.py translate <madlad|m2m100|qwen3_4b> <minutes>, then judge` with seed 1.

Ran at commit `f1c70f883bf6` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
