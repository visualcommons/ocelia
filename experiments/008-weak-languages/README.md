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

The hypothesis is wrong. Without two thirds of their text, German lost 0.007, Japanese lost 0.024 and Russian gained 0.010. What was removed was everyday sentences, so more of those would not rescue Korean. The number of translated captions stayed the same for all, about 33,000 per language, and remains untested.

Two other causes show clearly:

- The teacher is weak in some languages. The same Hindi queries score 0.309 as written and 0.632 in English. Japanese and Chinese also gain more than 0.1. The student avoids most of this, because it learns from the English vectors.
- Hindi queries say less about their photos. Even in English they score lowest of all, so no text model can bring Hindi level with French on this test.

Neither explains Korean and Arabic. Their queries work well in English, yet the student reaches only 67% and 69% of that. German, Italian and Russian are not far above, at 70% to 72%. Korean also has the most word pieces that training rarely showed, 10.5% of them. The student falls short everywhere, even in English (82%), and the weak languages are the far end of that.

**Where each language loses, nDCG@10**

| Locale | Teacher | Teacher, query put into English | Student | Student's share of the English route | Training texts | Query pieces seen fewer than 20 times in training |
| --- | --- | --- | --- | --- | --- | --- |
| ar | 0.718 | 0.770 | 0.529 [0.518, 0.541] | 69% | 80,999 | 4.1% |
| de | 0.891 | 0.911 | 0.655 [0.645, 0.665] | 72% | 132,938 | 4.1% |
| en | 0.775 | 0.775 | 0.635 [0.624, 0.646] | 82% | 1,548,454 | 0.1% |
| es | 0.840 | 0.835 | 0.644 [0.634, 0.653] | 77% | 132,805 | 4.0% |
| fr | 0.881 | 0.889 | 0.694 [0.684, 0.703] | 78% | 132,956 | 3.2% |
| hi | 0.309 | 0.632 | 0.426 [0.416, 0.437] | 67% | 46,219 | 2.6% |
| it | 0.885 | 0.898 | 0.650 [0.640, 0.660] | 72% | 132,581 | 4.7% |
| ja | 0.680 | 0.849 | 0.663 [0.653, 0.674] | 78% | 132,875 | 2.5% |
| ko | 0.780 | 0.828 | 0.559 [0.548, 0.570] | 67% | 44,336 | 10.5% |
| pt | 0.842 | 0.851 | 0.655 [0.644, 0.666] | 77% | 132,560 | 4.2% |
| ru | 0.889 | 0.898 | 0.631 [0.620, 0.642] | 70% | 132,441 | 1.7% |
| zh-Hans | 0.701 | 0.809 | 0.711 [0.701, 0.721] | 88% | 110,819 | 5.4% |
| zh-Hant | 0.699 | 0.809 | 0.716 [0.706, 0.726] | 89% | 110,819 | 6.1% |

**Taking text away from German, Japanese and Russian, nDCG@10**

| Locale | Training texts | Left after the cut | Full text | After the cut | Difference |
| --- | --- | --- | --- | --- | --- |
| ar | 80,999 | 80,999 | 0.529 | 0.525 | -0.004 [-0.011, 0.003] |
| de | 132,938 | 44,530 | 0.655 | 0.649 | -0.007 [-0.014, 0.000] |
| en | 1,548,454 | 1,548,454 | 0.635 | 0.638 | 0.003 [-0.002, 0.008] |
| es | 132,805 | 132,805 | 0.644 | 0.649 | 0.005 [-0.001, 0.011] |
| fr | 132,956 | 132,956 | 0.694 | 0.702 | 0.008 [0.002, 0.014] |
| hi | 46,219 | 46,219 | 0.426 | 0.426 | -0.000 [-0.006, 0.005] |
| it | 132,581 | 132,581 | 0.650 | 0.652 | 0.001 [-0.005, 0.007] |
| ja | 132,875 | 44,467 | 0.663 | 0.639 | -0.024 [-0.032, -0.016] |
| ko | 44,336 | 44,336 | 0.559 | 0.560 | 0.001 [-0.006, 0.008] |
| pt | 132,560 | 132,560 | 0.655 | 0.670 | 0.014 [0.008, 0.021] |
| ru | 132,441 | 44,033 | 0.631 | 0.641 | 0.010 [0.002, 0.018] |
| zh-Hans | 110,819 | 110,819 | 0.711 | 0.708 | -0.003 [-0.010, 0.003] |
| zh-Hant | 110,819 | 110,819 | 0.716 | 0.716 | -0.000 [-0.007, 0.006] |

**Decision.** Do not collect more everyday sentences. Experiment 010 tests more translated captions for Korean, Hindi and Arabic.

**Limits**

- Machine translation makes mistakes, so the English route understates how much a query says. The first Arabic query, a rooster and a hen, came out as “Dick and Ferb”.
- Changing the text also changed the shared table of word pieces. That may explain the small gains of Portuguese and French, which were not cut.
- Each model was trained once, for 15,000 steps. Differences near 0.01 could be the luck of a training run.

## Reproduce

`uv run --project python --group lab python experiments/008-weak-languages/run.py` with seed 1.

Ran at commit `1e58a6df0ee4` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
