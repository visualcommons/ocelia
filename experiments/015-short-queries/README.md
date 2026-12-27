<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 015: Do short queries find phone photos?

## Context

**Question.** When someone types one to three words, how many of the first ten photos match, in a collection of about 100,000 real phone photos?

Every score so far comes from full descriptions of web photos. People type “dog beach”, and their photos are blurred, crooked and full of near-repeats. A choice of model made on the old test could be wrong for a camera roll. This is the interim test described in docs/test-set.md, until a proper one is collected.

**Hypothesis.** The small text model keeps its share of So400m's quality on short queries. In experiment 005 that share was 84%.

## Method

1. Take 102,311 photos that people took on phones between about 2007 and 2014, whole libraries at a time, 256 owners. Search them as one collection.
2. Search with 60 short queries in each of 13 locales, listed in queries.tsv. An agent wrote them, and no native speaker has checked them.
3. Compare So400m, MEXMA-SigLIP 2, and the small text model of experiment 010 searching So400m's photo vectors.
4. Let Qwen3-VL-Reranker judge whether each photo in a first ten matches the English form of the query.
5. Label 240 of the judged photos by eye, without seeing the verdicts. Half of them set the judge's limit between match and mismatch. The other half measure how often it is wrong.

**Metric.** The share of the first ten photos that match, per language, with paired differences over the 60 queries.

**Success.** On the mean over 12 languages, the small text model reaches at least 84% of So400m's share.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA
- [Qwen/Qwen3-VL-Reranker-2B](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B), Apache-2.0, revision `4bd860ac4f15`. Trained on undisclosed

Data:

- [YFCC100M photos taken on phones, CC BY 2.0 or public domain, listed by owner](https://huggingface.co/datasets/thaoshibe/YFCC100M-Albums), CC-BY-2.0, revision `2fe8a72bbc55`
- [PD12M captions](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Localized Narratives, Open Images part](https://storage.googleapis.com/localized-narratives/annotations/open_images_train_v6_captions.jsonl), CC-BY-4.0, revision `a3ad02e46a99`
- [Tatoeba sentences](https://downloads.tatoeba.org/exports/sentences.tar.bz2), CC-BY-2.0-FR, revision `5bdb6e8c862f`
- [Tatoeba translation links](https://downloads.tatoeba.org/exports/links.tar.bz2), CC-BY-2.0-FR, revision `da511513c95d`

## Results

The hypothesis holds. The small text model fills 83.0% of the first ten places with matching photos, against 86.3% for So400m, its teacher. That is 96% of the teacher's share, where 84% was asked for.

Arabic is the exception, at 0.727 against 0.877, a clear loss. English loses 0.067. The other languages show no clear loss, but 60 queries leave wide intervals.

MEXMA-SigLIP 2 does not clearly beat So400m here: 0.878 against 0.863, with an interval that includes zero. It gains 0.153 in Hindi and loses 0.068 in English. Its large lead on web photos and long captions (experiment 013) mostly disappears on short, simple queries.

The small model fails on certain things in nearly every language: receipts, fireworks, Halloween costumes and selfies. After the run we counted the queries' words in the million English training captions. These four are rare there, with 4 to 69 each. The captions describe an archive of public-domain images, not what people photograph with a phone. Rarity does not explain everything, as “birthday cake” and “breakfast” are just as rare and work.

**Share of the first 10 photos that match, by language**

| Locale | So400m | MEXMA-SigLIP 2 | Small text model of 010, So400m's photos | MEXMA-SigLIP 2, change | Small text model of 010, So400m's photos, change |
| --- | --- | --- | --- | --- | --- |
| Mean of 12 | 0.863 | 0.878 | 0.830 | 0.015 [-0.021, 0.050] | -0.033 [-0.083, 0.010] |
| ar | 0.877 | 0.872 | 0.727 | -0.005 [-0.058, 0.043] | -0.150 [-0.237, -0.070] |
| de | 0.843 | 0.863 | 0.878 | 0.020 [-0.042, 0.085] | 0.035 [-0.043, 0.113] |
| en | 0.965 | 0.897 | 0.898 | -0.068 [-0.113, -0.028] | -0.067 [-0.128, -0.013] |
| es | 0.897 | 0.887 | 0.883 | -0.010 [-0.052, 0.032] | -0.013 [-0.073, 0.038] |
| fr | 0.887 | 0.862 | 0.855 | -0.025 [-0.075, 0.025] | -0.032 [-0.098, 0.032] |
| hi | 0.727 | 0.880 | 0.725 | 0.153 [0.077, 0.238] | -0.002 [-0.107, 0.105] |
| it | 0.868 | 0.870 | 0.853 | 0.002 [-0.057, 0.057] | -0.015 [-0.100, 0.062] |
| ja | 0.832 | 0.887 | 0.847 | 0.055 [-0.007, 0.122] | 0.015 [-0.060, 0.088] |
| ko | 0.838 | 0.900 | 0.767 | 0.062 [-0.003, 0.120] | -0.072 [-0.170, 0.017] |
| pt | 0.870 | 0.843 | 0.872 | -0.027 [-0.087, 0.032] | 0.002 [-0.067, 0.063] |
| ru | 0.860 | 0.888 | 0.788 | 0.028 [-0.023, 0.080] | -0.072 [-0.170, 0.022] |
| zh-Hans | 0.890 | 0.883 | 0.865 | -0.007 [-0.048, 0.038] | -0.025 [-0.108, 0.048] |
| zh-Hant | 0.883 | 0.877 | 0.845 | -0.007 [-0.052, 0.043] | -0.038 [-0.125, 0.040] |

**Hardest and easiest queries for the small text model, mean of 12 languages**

| Query | So400m | MEXMA-SigLIP 2 | Small text model of 010, So400m's photos | Training captions with it, per million |
| --- | --- | --- | --- | --- |
| receipt | 0.70 | 0.32 | 0.13 | 4 |
| fireworks | 1.00 | 1.00 | 0.20 | 69 |
| halloween costume | 0.72 | 0.79 | 0.24 | 6 |
| funny sign | 0.21 | 0.62 | 0.26 | 0 |
| selfie | 0.88 | 0.94 | 0.48 | 40 |
| book | 0.48 | 0.83 | 0.49 | 26,952 |
| menu | 0.87 | 0.86 | 0.56 | 153 |
| group photo | 0.77 | 1.00 | 0.66 | 1 |
| license plate | 0.78 | 0.57 | 0.67 | 3 |
| sushi | 0.92 | 0.80 | 0.67 | 20 |
| red car | 0.88 | 0.99 | 1.00 | 443 |
| statue | 0.98 | 1.00 | 1.00 | 11,506 |
| bus | 0.97 | 0.88 | 1.00 | 1,615 |
| boat | 0.86 | 0.98 | 1.00 | 16,468 |
| bridge | 0.92 | 1.00 | 1.00 | 9,577 |

**The judging model against labels made by eye**

| Measure | Value |
| --- | --- |
| Photos labelled to test it | 120 |
| Same verdict | 89% |
| Matches it rejected | 6 of 86 |
| Mismatches it accepted | 7 of 34 |

**Decision.** Judge models on phone photos and short queries as well as on Crossmodal-3600, because the two rank them differently. Before training a text model for release, add training text about what phones hold: receipts, screens, tickets, celebrations and selfies.

**Limits**

- The judge accepted 7 of 34 mismatches and rejected 6 of 86 matches, so every score here is probably a little too high. All models face the same judge.
- The labels were made by the agent that ran the experiment, not by a person. A drawing, statue or sign of a thing counted as a mismatch.
- Queries name common things, and 102,311 photos hold many of each. Finding one particular photo is much harder and is not tested.
- An agent wrote the queries. A poor translation would count against every model.
- The photos end in 2014 and hold no screenshots.
- The share of ten says nothing about photos that were missed.

## Reproduce

`uv run --project python --group lab python experiments/015-short-queries/run.py report` with seed 1.

Ran at commit `a7b0dc52e087` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
