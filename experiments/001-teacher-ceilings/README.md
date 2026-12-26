<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 001: How well do permissive teachers search photos in 12 languages?

## Context

**Question.** Which permissively licensed image–text model should teach Ocelia's search, and how good is it in each required language?

Ocelia will train small models to copy a larger one, the teacher. A student rarely beats its teacher, so the teacher's score is a ceiling. Nothing in this project has been measured yet, so this is also the first test of the measuring tools.

**Hypothesis.** The larger SigLIP 2 models lead on the mean, as their paper reports. The gap between a model's best and worst language is larger than the gap between SigLIP 2 B/16 and L/16.

## Method

1. Take 3,600 photos that people described separately in each language, without translating.
2. Turn every photo and every description into a vector with each model, unmodified. Ocelia's own preprocessing prepares the photos.
3. Use each description as a search query. The one right answer is the photo it describes.
4. Score on two thirds of the photos. The other third is set aside for tuning later experiments. The split is fixed by a hash of the photo's id.
5. Check the tools: repeat Recall@1 over all photos and 36 languages, and compare it with the figures the SigLIP 2 authors published.

**Metric.** nDCG@10 per language, then the mean over languages with equal weight. Recall@k and MRR are reported beside it.

**Success.** Our Recall@1 is within 0.01 of the published figure for every model that has one. The hypothesis holds if the best-to-worst language gap exceeds the B/16 to L/16 gap for each SigLIP 2 model.

Models:

- [google/siglip2-base-patch32-256](https://huggingface.co/google/siglip2-base-patch32-256), Apache-2.0, revision `94dffa8cb117`. Trained on WebLI, licences unknown
- [google/siglip2-base-patch16-256](https://huggingface.co/google/siglip2-base-patch16-256), Apache-2.0, revision `3f9f96cb90da`. Trained on WebLI, licences unknown
- [google/siglip2-large-patch16-256](https://huggingface.co/google/siglip2-large-patch16-256), Apache-2.0, revision `787800c8990e`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip-base-patch16-256-multilingual](https://huggingface.co/google/siglip-base-patch16-256-multilingual), Apache-2.0, revision `8952a4eafcde`. Trained on WebLI, licences unknown
- [laion/CLIP-ViT-B-32-xlm-roberta-base-laion5B-s13B-b90k](https://huggingface.co/laion/CLIP-ViT-B-32-xlm-roberta-base-laion5B-s13B-b90k), MIT, revision `506d40eb551f`. Trained on LAION-5B, licences unknown

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

SigLIP 2 So400m is the best teacher: it leads on the mean and in 8 of 12 locales. Every model with a published figure lands within 0.01 of it, so the measuring tools can be trusted.

Language matters more than model size. Within each SigLIP 2 model, the best and worst languages are 0.57 to 0.62 apart, while B/16 and L/16 differ by 0.03 on the mean. The hypothesis holds.

No model is best everywhere. The much smaller LAION model beats So400m in Japanese by 0.11 and in Chinese by 0.05. Hindi is far behind in all six.

**Mean over 12 locales, each counted once**

| Model | R@1 | R@10 | R@100 | nDCG@10 | MRR | Worst nDCG@10 |
| --- | --- | --- | --- | --- | --- | --- |
| SigLIP 2 B/32 | 0.558 | 0.845 | 0.958 | 0.700 | 0.659 | hi 0.232 |
| SigLIP 2 B/16 | 0.585 | 0.858 | 0.960 | 0.721 | 0.682 | hi 0.234 |
| SigLIP 2 L/16 | 0.618 | 0.881 | 0.971 | 0.750 | 0.712 | hi 0.307 |
| SigLIP 2 So400m/14 | 0.642 | 0.888 | 0.973 | 0.766 | 0.731 | hi 0.309 |
| SigLIP B/16 multilingual | 0.572 | 0.860 | 0.970 | 0.714 | 0.673 | hi 0.334 |
| LAION B/32 XLM-R | 0.568 | 0.874 | 0.977 | 0.720 | 0.676 | hi 0.342 |

**nDCG@10 per locale, with 95% intervals**

| Locale | SigLIP 2 B/32 | SigLIP 2 B/16 | SigLIP 2 L/16 | SigLIP 2 So400m/14 | SigLIP B/16 multilingual | LAION B/32 XLM-R |
| --- | --- | --- | --- | --- | --- | --- |
| ar | 0.620 [0.610, 0.631] | 0.641 [0.631, 0.652] | 0.695 [0.685, 0.706] | 0.718 [0.708, 0.728] | 0.669 [0.659, 0.680] | 0.621 [0.610, 0.632] |
| de | 0.836 [0.829, 0.844] | 0.852 [0.845, 0.859] | 0.879 [0.872, 0.885] | 0.891 [0.885, 0.897] | 0.831 [0.824, 0.839] | 0.818 [0.810, 0.825] |
| en | 0.761 [0.752, 0.771] | 0.777 [0.768, 0.786] | 0.776 [0.767, 0.785] | 0.775 [0.766, 0.784] | 0.730 [0.720, 0.740] | 0.713 [0.703, 0.723] |
| es | 0.794 [0.786, 0.802] | 0.817 [0.809, 0.824] | 0.821 [0.813, 0.829] | 0.840 [0.833, 0.847] | 0.786 [0.778, 0.795] | 0.755 [0.747, 0.763] |
| fr | 0.829 [0.821, 0.836] | 0.848 [0.841, 0.855] | 0.867 [0.860, 0.873] | 0.881 [0.874, 0.887] | 0.817 [0.809, 0.825] | 0.808 [0.800, 0.815] |
| hi | 0.232 [0.223, 0.241] | 0.234 [0.224, 0.243] | 0.307 [0.297, 0.317] | 0.309 [0.299, 0.319] | 0.334 [0.323, 0.344] | 0.342 [0.331, 0.352] |
| it | 0.820 [0.812, 0.828] | 0.833 [0.825, 0.840] | 0.871 [0.864, 0.877] | 0.885 [0.879, 0.891] | 0.804 [0.795, 0.812] | 0.787 [0.779, 0.795] |
| ja | 0.560 [0.549, 0.572] | 0.595 [0.583, 0.606] | 0.661 [0.650, 0.672] | 0.680 [0.670, 0.691] | 0.622 [0.611, 0.634] | 0.793 [0.784, 0.802] |
| ko | 0.692 [0.682, 0.702] | 0.719 [0.709, 0.729] | 0.740 [0.730, 0.750] | 0.780 [0.771, 0.789] | 0.676 [0.666, 0.687] | 0.671 [0.661, 0.681] |
| pt | 0.780 [0.771, 0.789] | 0.804 [0.796, 0.813] | 0.820 [0.811, 0.828] | 0.842 [0.835, 0.850] | 0.782 [0.773, 0.791] | 0.760 [0.750, 0.769] |
| ru | 0.832 [0.824, 0.840] | 0.856 [0.848, 0.863] | 0.864 [0.857, 0.872] | 0.889 [0.883, 0.896] | 0.847 [0.840, 0.855] | 0.824 [0.816, 0.833] |
| zh-Hans | 0.649 [0.638, 0.660] | 0.676 [0.665, 0.686] | 0.695 [0.684, 0.705] | 0.701 [0.691, 0.712] | 0.674 [0.664, 0.685] | 0.755 [0.745, 0.764] |

**Harness check: R@1 over all 3,600 images and 36 languages**

| Model | Here | Published |
| --- | --- | --- |
| SigLIP 2 B/32 | 0.385 | not published |
| SigLIP 2 B/16 | 0.408 | 0.407 |
| SigLIP 2 L/16 | 0.463 | 0.465 |
| SigLIP 2 So400m/14 | 0.490 | 0.484 |
| SigLIP B/16 multilingual | 0.442 | not published |
| LAION B/32 XLM-R | 0.426 | not published |

**Decision.** SigLIP 2 So400m/14 becomes the teacher. Its photo encoder is too large for a phone, so a small photo model must later learn to copy it. How well that works is not yet measured.

**Limits**

- The test may cause part of the Hindi gap. Its captions are often vague, such as “close view of food in a white bowl”, so several photos fit and only one counts as right. This was not measured.
- The queries are full descriptions. People type shorter ones, which are harder.
- There is no Traditional Chinese set, and Portuguese mixes the European and Brazilian forms. This says nothing about zh-Hant or pt-BR.

## Reproduce

`uv run --project python --group lab python experiments/001-teacher-ceilings/run.py` with seed 1.

Ran at commit `818283a6863b` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
