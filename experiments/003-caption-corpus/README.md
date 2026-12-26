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

The hypothesis is wrong. Choosing by agreement beat the best single translator in none of 11 locales and was clearly worse in five. One translator is simply the strongest in most languages, usually MADLAD, and voting replaces its good work with weaker versions.

Using the other two only as a check works better. It matches the best single translator: slightly better in Hindi and Korean, slightly worse in Arabic, and no clear difference elsewhere. What the check drops is worse than what it keeps in all nine locales where it dropped any of the test sentences.

**Likeness to a human translation (chrF, 0 to 100), on 300 Tatoeba sentences per locale**

| Locale | MADLAD-400 3B | M2M100 1.2B | Qwen3 4B | Agreement minus best single | Best single with veto, minus best single | Kept | Dropped (count) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ar | 52.4 | 35.9 | 44.2 | -3.4 [-5.2, -1.7] | -0.6 [-1.1, -0.1] | 49.8 | 31.4 (13) |
| de | 67.4 | 60.0 | 57.9 | -2.7 [-4.3, -1.1] | 0.0 [0.0, 0.0] | 64.7 | none |
| es | 75.2 | 67.7 | 70.3 | -1.0 [-2.4, 0.4] | -0.2 [-0.9, 0.6] | 74.3 | 64.4 (3) |
| fr | 70.3 | 62.9 | 63.7 | -0.7 [-2.2, 0.7] | -0.1 [-0.3, 0.0] | 69.7 | 43.1 (1) |
| hi | 51.8 | 47.4 | 39.4 | 0.3 [-1.3, 1.9] | 1.1 [0.3, 2.0] | 52.6 | 17.9 (4) |
| it | 75.6 | 66.7 | 64.9 | -1.8 [-3.2, -0.4] | 0.2 [-0.3, 0.9] | 74.3 | 39.7 (4) |
| ja | 34.3 | 27.3 | 28.0 | -2.4 [-4.4, -0.6] | -0.3 [-0.7, 0.0] | 32.0 | 3.3 (2) |
| ko | 31.8 | 29.0 | 24.9 | -0.7 [-2.5, 1.2] | 0.6 [0.1, 1.4] | 31.3 | 18.1 (4) |
| pt | 71.2 | 69.2 | 69.8 | 0.9 [-0.8, 2.6] | -0.2 [-0.7, 0.2] | 72.3 | 23.7 (1) |
| ru | 61.9 | 56.4 | 51.7 | -2.0 [-3.5, -0.4] | -0.1 [-0.8, 0.6] | 60.6 | 24.2 (5) |
| zh-Hans | 23.9 | 24.0 | 27.9 | -1.5 [-3.0, 0.0] | 0.0 [-0.0, 0.1] | 26.4 | none |

**The corpus: captions kept, and whose translation was chosen**

| Locale | Threshold | Translated | Kept | Dropped | MADLAD-400 3B | M2M100 1.2B | Qwen3 4B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ar | 0.65 | 33,024 | 32,181 | 2.6% | 99% | 0% | 0% |
| de | 0.75 | 33,024 | 32,938 | 0.3% | 100% | 0% | 0% |
| es | 0.80 | 33,024 | 32,805 | 0.7% | 99% | 0% | 0% |
| fr | 0.77 | 33,024 | 32,956 | 0.2% | 100% | 0% | 0% |
| hi | 0.72 | 33,024 | 32,443 | 1.8% | 90% | 9% | 1% |
| it | 0.81 | 33,024 | 32,581 | 1.3% | 99% | 1% | 0% |
| ja | 0.63 | 33,024 | 32,875 | 0.5% | 98% | 1% | 1% |
| ko | 0.68 | 33,024 | 32,744 | 0.8% | 99% | 0% | 0% |
| pt | 0.80 | 33,024 | 32,560 | 1.4% | 99% | 1% | 0% |
| ru | 0.78 | 33,024 | 32,441 | 1.8% | 98% | 2% | 0% |
| zh-Hans | 0.70 | 33,024 | 32,550 | 1.4% | 2% | 2% | 96% |

**Decision.** The corpus uses Qwen for Chinese and MADLAD elsewhere, checked by the other two. That gives about 32,500 captions per locale. Next time, one strong translator and one fast checker should be enough: the third added hours of work and little quality.

**Limits**

- The best translator per locale was picked on the same 300 sentences that score it, which flatters it a little.
- Tatoeba is public, so the translators may have seen these sentences in training.
- Only 37 of 3,300 test sentences were dropped, so the kept and dropped scores are a rough comparison. Read by hand, many dropped captions were fine.
- Tatoeba sentences are everyday talk. Quality on photo captions was not measured.

## Reproduce

`uv run --project python --group lab python experiments/003-caption-corpus/run.py translate <madlad|m2m100|qwen3_4b> <minutes>, then judge` with seed 1.

Ran at commit `2a264035c63b` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
