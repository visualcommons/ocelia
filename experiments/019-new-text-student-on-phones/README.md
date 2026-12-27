<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 019: Is the new small text model better on phone photos too?

## Context

**Question.** Does the small text model that copies the averaged teacher also find more matching phone photos with short queries?

Experiment 018 raised the small text model from 0.633 to 0.717, but on web photos with full descriptions. In experiment 015 the older model kept 96% of its teacher's quality on phone photos, was weak in Arabic, and missed receipts, fireworks and selfies.

**Hypothesis.** The new model finds more matches than the old one on the mean, and Arabic gains clearly. Things that are rare in the training captions stay hard, because the captions did not change.

## Method

1. Use the photos, the 60 queries in 13 locales, the judge and its limit from experiment 015.
2. Search MEXMA-SigLIP 2's photo vectors with the small text model of experiment 018, rounded to 8 bits.
3. Let the judge rate the photos it has not seen yet.

**Metric.** The share of the first ten photos that match, per language, with paired differences over the 60 queries.

**Success.** The mean over 12 languages and Arabic both rise, with intervals wholly above zero.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA
- [Qwen/Qwen3-VL-Reranker-2B](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B), Apache-2.0, revision `4bd860ac4f15`. Trained on undisclosed

Data:

- [YFCC100M photos taken on phones, CC BY 2.0 or public domain, listed by owner](https://huggingface.co/datasets/thaoshibe/YFCC100M-Albums), CC-BY-2.0, revision `2fe8a72bbc55`

## Results

The hypothesis fails. The new small model finds 84.2% matches against 83.0% for the old one. The gain of 0.012 has an interval that includes zero, and so does Arabic's gain of 0.038.

Its teacher improved by 0.077 on the same test (experiment 017), and little of that reached the small model. It now trails its teacher by 0.098, where the old model trailed its own by 0.033.

The gap is widest on things that the training captions rarely mention. Fireworks score 0.36 against the teacher's 1.00, receipts 0.26 against 0.74, and Halloween costumes 0.38 against 0.90. They improved a little and stay the worst.

So full descriptions and short queries need different things. A better teacher helped with the first. For the second, the small model lacks words.

**Share of the first 10 photos that match**

| Locale | Small model of 010 | Small model of 018 | So400m | Averaged teacher | 018 minus 010 | 018 minus its teacher |
| --- | --- | --- | --- | --- | --- | --- |
| Mean of 12 | 0.830 | 0.842 | 0.863 | 0.940 | 0.012 [-0.010, 0.035] | -0.098 [-0.138, -0.061] |
| ar | 0.727 | 0.765 | 0.877 | 0.932 | 0.038 [-0.022, 0.100] | -0.167 [-0.252, -0.093] |
| de | 0.878 | 0.865 | 0.843 | 0.943 | -0.013 [-0.052, 0.022] | -0.078 [-0.135, -0.028] |
| en | 0.898 | 0.890 | 0.965 | 0.957 | -0.008 [-0.050, 0.032] | -0.067 [-0.123, -0.018] |
| es | 0.883 | 0.880 | 0.897 | 0.930 | -0.003 [-0.040, 0.032] | -0.050 [-0.097, -0.010] |
| fr | 0.855 | 0.893 | 0.887 | 0.937 | 0.038 [-0.002, 0.085] | -0.043 [-0.087, -0.007] |
| hi | 0.725 | 0.762 | 0.727 | 0.917 | 0.037 [-0.012, 0.090] | -0.155 [-0.242, -0.073] |
| it | 0.853 | 0.863 | 0.868 | 0.938 | 0.010 [-0.030, 0.055] | -0.075 [-0.135, -0.025] |
| ja | 0.847 | 0.843 | 0.832 | 0.945 | -0.003 [-0.040, 0.035] | -0.102 [-0.170, -0.042] |
| ko | 0.767 | 0.803 | 0.838 | 0.960 | 0.037 [-0.008, 0.092] | -0.157 [-0.240, -0.080] |
| pt | 0.872 | 0.875 | 0.870 | 0.920 | 0.003 [-0.043, 0.055] | -0.045 [-0.102, 0.003] |
| ru | 0.788 | 0.775 | 0.860 | 0.942 | -0.013 [-0.077, 0.055] | -0.167 [-0.262, -0.083] |
| zh-Hans | 0.865 | 0.892 | 0.890 | 0.957 | 0.027 [-0.010, 0.068] | -0.065 [-0.125, -0.015] |
| zh-Hant | 0.845 | 0.858 | 0.883 | 0.940 | 0.013 [-0.020, 0.052] | -0.082 [-0.157, -0.017] |

**Hardest queries for the new small model, mean of 12 languages**

| Query | Small model of 010 | Small model of 018 | So400m | Averaged teacher |
| --- | --- | --- | --- | --- |
| receipt | 0.13 | 0.26 | 0.70 | 0.74 |
| funny sign | 0.26 | 0.35 | 0.21 | 0.71 |
| fireworks | 0.20 | 0.36 | 1.00 | 1.00 |
| halloween costume | 0.24 | 0.38 | 0.72 | 0.90 |
| license plate | 0.67 | 0.54 | 0.78 | 0.90 |
| broken phone | 0.74 | 0.56 | 0.55 | 0.61 |
| selfie | 0.48 | 0.57 | 0.88 | 0.97 |
| camping tent | 0.72 | 0.66 | 0.67 | 0.73 |
| handwritten note | 0.73 | 0.67 | 0.78 | 0.98 |
| group photo | 0.66 | 0.67 | 0.77 | 0.99 |
| supermarket | 0.73 | 0.68 | 0.88 | 0.83 |
| menu | 0.56 | 0.69 | 0.87 | 0.98 |

**Decision.** Keep the averaged teacher, which costs nothing here and helps much on full descriptions. The next step for the text model is training text: short names of everyday things in every language.

**Limits**

- The judge is a model that accepted 7 of 34 mismatches in experiment 015.
- 60 queries leave intervals of about 0.05 either way for a single language.
- That missing words cause the gap is a likely explanation, not a tested one. Training on such words would test it.

## Reproduce

`uv run --project python --group lab python experiments/019-new-text-student-on-phones/run.py` with seed 1.

Ran at commit `b02f1affdf21` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
