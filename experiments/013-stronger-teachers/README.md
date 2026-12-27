<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 013: Is there a better teacher than So400m?

## Context

**Question.** Do newer open models find photos better than SigLIP 2 So400m, above all in the languages where So400m is weak?

Experiment 001 compared six models and left out the strongest newer ones, so its choice of So400m was made too early. The teacher decides the embedding space of both small models, and changing it later means training everything again. MEXMA-SigLIP 2 joins a strong multilingual text model to a SigLIP 2 photo model. Qwen3-VL-Embedding is built on a large language model. Both have licences that allow their use as teachers.

**Hypothesis.** MEXMA-SigLIP 2 beats So400m on the mean by at least 0.03 nDCG@10, mostly through Hindi, Japanese and Chinese.

## Method

1. Compute each model's vectors for the test photos and captions, and search the reporting photos as in experiment 001.
2. MEXMA-SigLIP 2 sees photos at 512 × 512 pixels. Qwen3-VL-Embedding keeps their shape, and its own processor prepares them, at up to 768 × 1,024 pixels or the same area.
3. Repeat MEXMA-SigLIP 2's published test, over 36 languages, to check that it is used correctly. Its authors report 0.625 for “image retrieval” and 0.600 for “text retrieval”.

**Metric.** nDCG@10 per locale and its mean over 12 languages, with paired differences on the same queries.

**Success.** MEXMA-SigLIP 2's mean is at least 0.03 above So400m's, and no language is worse with an interval wholly below zero.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA
- [Qwen/Qwen3-VL-Embedding-2B](https://huggingface.co/Qwen/Qwen3-VL-Embedding-2B), Apache-2.0, revision `9f2f7e710d6d`. Trained on undisclosed

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

The hypothesis fails on its second condition. MEXMA-SigLIP 2 scores 0.823 on the mean against 0.766, well over the 0.03 asked for. But English, Spanish, Portuguese and Italian lose 0.008 to 0.026, with intervals wholly below zero.

The gain is where So400m is weak: Hindi rises from 0.309 to 0.643, Japanese from 0.680 to 0.862, and both forms of Chinese by more than 0.13. Arabic and Korean gain too. So much of what looked like hard languages was a weak teacher.

Qwen3-VL-Embedding is better than So400m in Hindi, Japanese and Chinese, and best of all in Chinese. It loses in most European languages, and its mean is 0.785.

The published test gives 0.624 from text to photo, which matches the authors' 0.625. From photo to text it gives 0.676 against their 0.600. They do not define their measure, so that difference is unexplained.

**Mean over 12 languages**

| Model | Numbers per photo | R@1 | R@10 | R@100 | nDCG@10 |
| --- | --- | --- | --- | --- | --- |
| SigLIP 2 So400m/14 | 1,152 | 0.642 | 0.888 | 0.973 | 0.766 |
| MEXMA-SigLIP 2 | 1,152 | 0.700 | 0.942 | 0.995 | 0.823 |
| Qwen3-VL-Embedding 2B | 2,048 | 0.655 | 0.915 | 0.988 | 0.785 |

**nDCG@10 by language**

| Locale | SigLIP 2 So400m/14 | MEXMA-SigLIP 2 | Qwen3-VL-Embedding 2B | MEXMA-SigLIP 2 minus So400m | Qwen3-VL-Embedding 2B minus So400m |
| --- | --- | --- | --- | --- | --- |
| ar | 0.718 | 0.786 | 0.715 | 0.068 [0.058, 0.077] | -0.004 [-0.014, 0.007] |
| de | 0.891 | 0.893 | 0.868 | 0.002 [-0.004, 0.008] | -0.022 [-0.029, -0.016] |
| en | 0.775 | 0.749 | 0.763 | -0.026 [-0.034, -0.018] | -0.011 [-0.019, -0.004] |
| es | 0.840 | 0.819 | 0.787 | -0.021 [-0.028, -0.014] | -0.053 [-0.061, -0.045] |
| fr | 0.881 | 0.875 | 0.852 | -0.006 [-0.012, 0.000] | -0.028 [-0.035, -0.022] |
| hi | 0.309 | 0.643 | 0.484 | 0.333 [0.323, 0.344] | 0.174 [0.163, 0.186] |
| it | 0.885 | 0.878 | 0.825 | -0.008 [-0.014, -0.001] | -0.061 [-0.068, -0.053] |
| ja | 0.680 | 0.862 | 0.838 | 0.181 [0.170, 0.192] | 0.157 [0.146, 0.168] |
| ko | 0.780 | 0.832 | 0.777 | 0.052 [0.043, 0.060] | -0.003 [-0.012, 0.006] |
| pt | 0.842 | 0.826 | 0.792 | -0.016 [-0.024, -0.009] | -0.050 [-0.058, -0.042] |
| ru | 0.889 | 0.883 | 0.868 | -0.007 [-0.014, 0.000] | -0.021 [-0.028, -0.014] |
| zh-Hans | 0.701 | 0.834 | 0.855 | 0.133 [0.122, 0.143] | 0.153 [0.143, 0.163] |
| zh-Hant | 0.699 | 0.835 | 0.844 | 0.136 [0.126, 0.147] | 0.146 [0.136, 0.156] |

**MEXMA-SigLIP 2, R@1 over all 3,600 photos and 36 languages**

| Direction | Here |
| --- | --- |
| Text to photo | 0.624 |
| Photo to text | 0.676 |

**Decision.** So400m is no longer the settled teacher. Do not switch yet: first see how both do on phone photos with short queries (experiment 015), and whether one photo space can serve every language without the losses in English, Spanish, Portuguese and Italian (experiment 016).

**Limits**

- The test photos come from the web and the queries are full descriptions. All three models may have been trained on photos like these.
- The models see photos at different sizes. MEXMA-SigLIP 2 reads 512 × 512 pixels and So400m 384 × 384, so part of the difference may come from the size.
- Qwen3-VL-Embedding was given its default instruction. A better instruction may help it.
- A better teacher does not guarantee a better small model.

## Reproduce

`uv run --project python --group lab python experiments/013-stronger-teachers/run.py` with seed 1.

Ran at commit `0dc56b0c29b7` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
