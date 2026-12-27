<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 017: Does the averaged teacher also win on phone photos?

## Context

**Question.** Does the average of two text teachers beat So400m on phone photos with short queries, as it did on web photos with full descriptions?

Experiment 016 found a stronger teacher: MEXMA-SigLIP 2's photo vectors, searched with the average of its own and SigLIP 2's text vectors. But experiment 015 showed that a lead on web photos can disappear on phone photos, where MEXMA-SigLIP 2 alone even lost 0.068 in English. Both small models would be trained on this teacher, so it needs the same check first.

**Hypothesis.** The average is at least as good as So400m on the mean, and it removes the loss in English.

## Method

1. Use the photos, the 60 queries in 13 locales, the judge and its limit from experiment 015.
2. Search MEXMA-SigLIP 2's photo vectors with its own text vectors, with SigLIP 2's, and with the average of the two.
3. Let the judge rate the photos it has not seen yet.

**Metric.** The share of the first ten photos that match, per language, with paired differences over the 60 queries.

**Success.** On the mean over 12 languages the average is not below So400m, and no language is below it with an interval wholly below zero.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA
- [Qwen/Qwen3-VL-Reranker-2B](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B), Apache-2.0, revision `4bd860ac4f15`. Trained on undisclosed

Data:

- [YFCC100M photos taken on phones, CC BY 2.0 or public domain, listed by owner](https://huggingface.co/datasets/thaoshibe/YFCC100M-Albums), CC-BY-2.0, revision `2fe8a72bbc55`

## Results

The hypothesis holds. With the averaged queries, 94.0% of the first ten photos match, against 86.3% for So400m. The gain of 0.077 lies wholly above zero.

Every language gains clearly except English, which is level at 0.957 against 0.965. The loss of 0.068 that MEXMA-SigLIP 2 had there is gone. Hindi rises from 0.727 to 0.917.

The average also beats both of its parts, 0.878 and 0.900. The two text models seem to make different mistakes, so each corrects the other.

**Share of the first 10 photos that match. All but So400m search MEXMA-SigLIP 2's photos**

| Locale | So400m | MEXMA text | SigLIP 2 text | Average of both | Average minus So400m | Average minus MEXMA text |
| --- | --- | --- | --- | --- | --- | --- |
| Mean of 12 | 0.863 | 0.878 | 0.900 | 0.940 | 0.077 [0.055, 0.101] | 0.062 [0.037, 0.091] |
| ar | 0.877 | 0.872 | 0.910 | 0.932 | 0.055 [0.023, 0.088] | 0.060 [0.028, 0.103] |
| de | 0.843 | 0.863 | 0.897 | 0.943 | 0.100 [0.050, 0.158] | 0.080 [0.043, 0.122] |
| en | 0.965 | 0.897 | 0.947 | 0.957 | -0.008 [-0.030, 0.013] | 0.060 [0.030, 0.095] |
| es | 0.897 | 0.887 | 0.922 | 0.930 | 0.033 [0.008, 0.060] | 0.043 [0.013, 0.080] |
| fr | 0.887 | 0.862 | 0.907 | 0.937 | 0.050 [0.015, 0.090] | 0.075 [0.042, 0.112] |
| hi | 0.727 | 0.880 | 0.752 | 0.917 | 0.190 [0.128, 0.260] | 0.037 [0.007, 0.067] |
| it | 0.868 | 0.870 | 0.903 | 0.938 | 0.070 [0.032, 0.113] | 0.068 [0.032, 0.113] |
| ja | 0.832 | 0.887 | 0.870 | 0.945 | 0.113 [0.063, 0.165] | 0.058 [0.020, 0.100] |
| ko | 0.838 | 0.900 | 0.920 | 0.960 | 0.122 [0.080, 0.165] | 0.060 [0.025, 0.103] |
| pt | 0.870 | 0.843 | 0.917 | 0.920 | 0.050 [0.017, 0.087] | 0.077 [0.032, 0.130] |
| ru | 0.860 | 0.888 | 0.933 | 0.942 | 0.082 [0.043, 0.123] | 0.053 [0.025, 0.085] |
| zh-Hans | 0.890 | 0.883 | 0.928 | 0.957 | 0.067 [0.030, 0.107] | 0.073 [0.045, 0.105] |
| zh-Hant | 0.883 | 0.877 | 0.913 | 0.940 | 0.057 [0.018, 0.098] | 0.063 [0.030, 0.100] |

**Decision.** Both small models now copy this teacher: MEXMA-SigLIP 2's vectors for photos, and the average of both text models for text.

**Limits**

- The judge is a model, and it accepted 7 of 34 mismatches in experiment 015. Its errors apply to every column.
- Scores near 1 leave little room, so this test will not separate better teachers. It needs harder queries, such as one particular photo.
- An agent wrote the queries, and the photos hold no screenshots and end in 2014.
- Both text models are far too large for a phone. Averaging is a way to make training targets, not something a phone would do.

## Reproduce

`uv run --project python --group lab python experiments/017-averaged-teacher-on-phones/run.py` with seed 1.

Ran at commit `d1c320681cc7` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
