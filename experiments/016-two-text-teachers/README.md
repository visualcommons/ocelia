<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 016: Can one photo space take each language's best text teacher?

## Context

**Question.** Can SigLIP 2's text model supply the languages where MEXMA-SigLIP 2 is weaker, while every language searches the same photo vectors?

In experiment 013 MEXMA-SigLIP 2 gained much in Hindi, Japanese and Chinese and lost a little in English, Spanish, Portuguese and Italian. A phone stores one vector per photo, so every language must search the same photo space. MEXMA-SigLIP 2 was built on SigLIP 2 So400m at 512 pixels. In the 13 weight tensors compared, its photo model differs from that one by 0.5% at most, so both text models may fit the same photos. If they do, each small text model can copy whichever teacher is better in its languages.

**Hypothesis.** Yes. With the best text teacher per language, no language is worse than So400m, the teacher used so far, and the mean stays at least as high as MEXMA-SigLIP 2's.

## Method

1. Take MEXMA-SigLIP 2's vectors of the test photos. Every search below uses these photos.
2. Search them with the captions' vectors from MEXMA-SigLIP 2, from SigLIP 2 So400m at 512 pixels, and with the average of the two.
3. For each language, pick the best of the three on the tuning photos. Score the pick on the reporting photos, which played no part in the choice.
4. Compare the photo vectors of the two models directly.

**Metric.** nDCG@10 per locale and its mean over 12 languages, with paired differences on the same queries.

**Success.** With the pick, no counted language is below So400m of experiment 001 with an interval wholly below zero, and the mean is no lower than MEXMA-SigLIP 2's.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

The hypothesis holds, but the best choice is not one teacher per language. It is the average of both. Averaging the two models' text vectors scores 0.865 on the mean, against 0.823 for MEXMA-SigLIP 2 alone and 0.766 for So400m. It wins in every language but Hindi, where MEXMA-SigLIP 2 alone is 0.007 better.

Every language is now clearly above So400m, including the four that lost in experiment 013. English rises from 0.775 to 0.807 and Spanish from 0.840 to 0.874.

One assumption was wrong. The two photo models are close in their weights but not in their vectors: the same photo gets a similarity of 0.79 on average. The text models still fit both. MEXMA-SigLIP 2's photos are also the better ones: SigLIP 2's text scores 0.807 on them and 0.767 on its own.

**Mean nDCG@10 over 12 languages**

| Photos | Queries | nDCG@10 |
| --- | --- | --- |
| So400m, 384 pixels | So400m, 384 pixels | 0.766 |
| SigLIP 2, 512 pixels | SigLIP 2, 512 pixels | 0.767 |
| MEXMA-SigLIP 2 | MEXMA | 0.823 |
| MEXMA-SigLIP 2 | SigLIP 2 | 0.807 |
| MEXMA-SigLIP 2 | Average | 0.865 |
| MEXMA-SigLIP 2 | The pick for each language | 0.866 |

**nDCG@10 by language, all on MEXMA-SigLIP 2's photos except So400m**

| Locale | So400m | MEXMA | SigLIP 2 | Average | Pick | Pick minus So400m | Pick minus MEXMA |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ar | 0.718 | 0.786 | 0.763 | 0.830 | Average | 0.112 [0.104, 0.120] | 0.044 [0.039, 0.050] |
| de | 0.891 | 0.893 | 0.922 | 0.933 | Average | 0.042 [0.038, 0.047] | 0.040 [0.036, 0.044] |
| en | 0.775 | 0.749 | 0.793 | 0.807 | Average | 0.032 [0.026, 0.038] | 0.058 [0.053, 0.063] |
| es | 0.840 | 0.819 | 0.864 | 0.874 | Average | 0.034 [0.029, 0.039] | 0.055 [0.051, 0.060] |
| fr | 0.881 | 0.875 | 0.907 | 0.918 | Average | 0.038 [0.033, 0.043] | 0.044 [0.039, 0.048] |
| hi | 0.309 | 0.643 | 0.370 | 0.636 | MEXMA | 0.333 [0.323, 0.344] | 0.000 [0.000, 0.000] |
| it | 0.885 | 0.878 | 0.918 | 0.928 | Average | 0.043 [0.038, 0.048] | 0.051 [0.046, 0.055] |
| ja | 0.680 | 0.862 | 0.761 | 0.896 | Average | 0.216 [0.206, 0.226] | 0.035 [0.030, 0.039] |
| ko | 0.780 | 0.832 | 0.825 | 0.879 | Average | 0.098 [0.091, 0.105] | 0.047 [0.042, 0.051] |
| pt | 0.842 | 0.826 | 0.866 | 0.878 | Average | 0.036 [0.030, 0.042] | 0.053 [0.048, 0.058] |
| ru | 0.889 | 0.883 | 0.920 | 0.928 | Average | 0.039 [0.034, 0.044] | 0.046 [0.041, 0.050] |
| zh-Hans | 0.701 | 0.834 | 0.769 | 0.871 | Average | 0.170 [0.161, 0.179] | 0.037 [0.033, 0.042] |
| zh-Hant | 0.699 | 0.835 | 0.771 | 0.868 | Average | 0.169 [0.160, 0.179] | 0.033 [0.029, 0.038] |

**Similarity of the two models' vectors for the same photo**

| Mean | Lowest of 3,600 |
| --- | --- |
| 0.7921 | 0.6621 |

**Decision.** MEXMA-SigLIP 2's photo vectors and the average of both text models are the new candidate teacher. Confirm them on phone photos and short queries before training on them (experiment 017).

**Limits**

- The small text model learns from the teacher's vectors of English sentences, whatever language it reads. So its gain should follow the English gain of 0.032 more than the gains of 0.1 to 0.3 elsewhere.
- The test photos come from the web and the queries are full descriptions.
- The average gives both models equal weight. No other weights were tried.

## Reproduce

`uv run --project python --group lab python experiments/016-two-text-teachers/run.py` with seed 1.

Ran at commit `145a67b2ccae` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
