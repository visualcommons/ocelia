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
6. Added after the run, to explain a late decline: compare it with the 15,000-step model of experiment 004 on the tuning photos (`diagnose.py`).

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

The 8-bit student keeps 84% of the teacher's quality in 48.4 MB, so it passes both bars. Rounding to 8 bits costs nothing measurable.

The mean hides a wide spread. English, Japanese and Chinese keep about 90% or more. Korean (66%), Arabic (72%), Russian (74%), German and Italian (both 78%) stay under 80%. Hindi beats the teacher, because the student learned from the teacher's English vectors and the teacher itself is weak in Hindi. Without Hindi the student keeps 82%. So the hypothesis is right about the mean and about Korean, and wrong about Hindi.

Training ran too long for the languages with little text. The tuning score peaked at 0.729 near step 60,000 and ended at 0.712. Compared with the 15,000-step model, the four locales with the fewest training texts (Korean, Hindi, Arabic and Chinese) got worse, Korean by 0.049. Seven of the other eight improved, and Japanese did not clearly change. The likely cause is repetition: each Korean and Hindi text was seen about 200 times, each English one about 6 times.

The offset between languages found in experiment 007 is gone. Subtracting the average query no longer helps in any locale.

**Mean over 12 locales, each counted once**

|  | R@1 | R@10 | R@100 | nDCG@10 | MRR | Share of teacher's nDCG@10 |
| --- | --- | --- | --- | --- | --- | --- |
| Teacher | 0.642 | 0.888 | 0.973 | 0.766 | 0.731 | 100% |
| Student, 32-bit | 0.484 | 0.806 | 0.953 | 0.640 | 0.595 | 84% |
| Student, 8-bit | 0.484 | 0.806 | 0.953 | 0.641 | 0.595 | 84% |

**nDCG@10 by locale, with 95% intervals**

| Locale | Teacher | Student, 8-bit | Student minus teacher | Share | Training texts |
| --- | --- | --- | --- | --- | --- |
| ar | 0.718 [0.708, 0.728] | 0.519 [0.507, 0.530] | -0.200 [-0.211, -0.188] | 72% | 80,999 |
| de | 0.891 [0.885, 0.897] | 0.695 [0.686, 0.705] | -0.195 [-0.204, -0.187] | 78% | 132,938 |
| en | 0.775 [0.766, 0.784] | 0.694 [0.684, 0.704] | -0.081 [-0.089, -0.074] | 90% | 1,548,454 |
| es | 0.840 [0.833, 0.847] | 0.678 [0.669, 0.688] | -0.162 [-0.170, -0.153] | 81% | 132,805 |
| fr | 0.881 [0.874, 0.887] | 0.736 [0.727, 0.745] | -0.145 [-0.153, -0.137] | 84% | 132,956 |
| hi | 0.309 [0.299, 0.319] | 0.423 [0.412, 0.433] | 0.114 [0.102, 0.125] | 137% | 46,219 |
| it | 0.885 [0.879, 0.891] | 0.693 [0.683, 0.702] | -0.193 [-0.202, -0.184] | 78% | 132,581 |
| ja | 0.680 [0.670, 0.691] | 0.673 [0.662, 0.683] | -0.008 [-0.021, 0.005] | 99% | 132,875 |
| ko | 0.780 [0.771, 0.789] | 0.518 [0.507, 0.530] | -0.262 [-0.274, -0.250] | 66% | 44,336 |
| pt | 0.842 [0.835, 0.850] | 0.694 [0.684, 0.705] | -0.148 [-0.157, -0.139] | 82% | 132,560 |
| ru | 0.889 [0.883, 0.896] | 0.661 [0.650, 0.672] | -0.228 [-0.239, -0.217] | 74% | 132,441 |
| zh-Hans | 0.701 [0.691, 0.712] | 0.704 [0.693, 0.714] | 0.002 [-0.009, 0.013] | 100% | 110,819 |

**Download size**

| Part | MB |
| --- | --- |
| Weights, 8-bit | 46.9 |
| Tokenizer | 1.5 |
| Together | 48.4 |

**Decision.** Keep the 50 MB budget for the text model, and do not build the step from experiment 007. Before changing the model, get more varied text for Korean, Hindi and Arabic, and keep the checkpoint that scores best on the tuning photos.

**Limits**

- The photo vectors are the teacher's own. A small photo model will lose more, so this is a ceiling for the shipped pair.
- The link between little text and decline is a pattern across languages, not a controlled test.
- Queries are full descriptions. Short queries, Traditional Chinese and Brazilian Portuguese were not measured.
- The model was trained once. The intervals cover the choice of photos, not the luck of a training run.
- Nothing was run on a phone, so speed and memory are unknown.

## Reproduce

`uv run --project python --group lab python experiments/005-text-student/run.py siglip2_so400m 64000 12 120000` with seed 1.

Ran at commit `2475b4f8bd6e` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
