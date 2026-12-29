<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 021: Is the averaged teacher strong by more than one measure?

## Context

**Question.** Does the averaged teacher beat So400m in a large library, and when finding the text for a photo?

The small models now copy the averaged teacher, half of which is MEXMA-SigLIP 2. The data that model was trained on is undisclosed. The maintainer accepts that only if more than one number shows that it is strong and that its texts and photos fit together. It won two tests so far: full descriptions among 2,433 web photos (experiment 016) and short queries on phone photos (experiment 017). Both search a small library, from text to photo. This experiment adds two tests that could turn out differently.

**Hypothesis.** The averaged teacher beats So400m on both new tests as well, and no language falls clearly on either.

## Method

1. Large library: search the 2,433 reporting photos among 100,000 PD12M photos, then among all of them, as in experiment 012. Both models search the same other photos. Any that nearly equals a test photo for either model is left out.
2. Photo to text: for each reporting photo, take the nearest of all descriptions in one language. It is right if it was written for that photo.
3. Use full-length vectors, so that only the models differ.

**Metric.** nDCG@10 in the large library, and the share of photos whose nearest text is their own. Both per language, with paired differences.

**Success.** The mean over 12 languages rises in all three tables, and no locale has an interval wholly below zero in any of them.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA

Data:

- [PD12M photos, public domain or CC0](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

The hypothesis holds. The averaged teacher beats So400m in all three tables, and in every locale each interval lies wholly above zero.

In a large library its lead is wider than in the small test. With 100,000 other photos it scores 0.679 against 0.506, a lead of 0.173, where experiment 016 found 0.099 among 2,433 photos. It still falls a long way, from 0.865 to 0.679.

It finds a photo's own text for 80.7% of photos against 72.0%. So its photos and texts fit together in both directions.

English gains least: 0.046 in the large library and 0.018 from photo to text. Hindi gains much and stays the weakest at 0.357.

**Text to photo, nDCG@10. 100,000 others: 100,000**

| Locale | So400m | Averaged teacher | Difference |
| --- | --- | --- | --- |
| Mean of 12 | 0.506 | 0.679 | +0.173 |
| ar | 0.418 | 0.625 | 0.207 [0.197, 0.217] |
| de | 0.644 | 0.772 | 0.129 [0.121, 0.137] |
| en | 0.537 | 0.583 | 0.046 [0.037, 0.054] |
| es | 0.541 | 0.682 | 0.141 [0.133, 0.149] |
| fr | 0.628 | 0.750 | 0.123 [0.114, 0.131] |
| hi | 0.101 | 0.357 | 0.256 [0.246, 0.265] |
| it | 0.629 | 0.763 | 0.134 [0.126, 0.142] |
| ja | 0.415 | 0.743 | 0.328 [0.317, 0.340] |
| ko | 0.497 | 0.702 | 0.206 [0.196, 0.215] |
| pt | 0.568 | 0.681 | 0.113 [0.104, 0.121] |
| ru | 0.635 | 0.788 | 0.153 [0.144, 0.162] |
| zh-Hans | 0.463 | 0.704 | 0.241 [0.230, 0.252] |
| zh-Hant | 0.428 | 0.689 | 0.261 [0.250, 0.272] |

**Text to photo, nDCG@10. All others: 398,374**

| Locale | So400m | Averaged teacher | Difference |
| --- | --- | --- | --- |
| Mean of 12 | 0.409 | 0.586 | +0.177 |
| ar | 0.317 | 0.524 | 0.207 [0.197, 0.217] |
| de | 0.543 | 0.687 | 0.145 [0.136, 0.154] |
| en | 0.440 | 0.485 | 0.046 [0.037, 0.054] |
| es | 0.429 | 0.581 | 0.153 [0.144, 0.161] |
| fr | 0.528 | 0.661 | 0.133 [0.125, 0.142] |
| hi | 0.062 | 0.261 | 0.200 [0.191, 0.209] |
| it | 0.522 | 0.670 | 0.148 [0.139, 0.157] |
| ja | 0.321 | 0.658 | 0.337 [0.326, 0.349] |
| ko | 0.391 | 0.610 | 0.218 [0.208, 0.229] |
| pt | 0.463 | 0.586 | 0.122 [0.113, 0.131] |
| ru | 0.523 | 0.701 | 0.178 [0.169, 0.188] |
| zh-Hans | 0.368 | 0.611 | 0.243 [0.232, 0.254] |
| zh-Hant | 0.335 | 0.592 | 0.258 [0.247, 0.269] |

**Photo to text: share of photos whose nearest text is their own**

| Locale | So400m | Averaged teacher | Difference |
| --- | --- | --- | --- |
| Mean of 12 | 0.720 | 0.807 | +0.087 |
| ar | 0.667 | 0.740 | 0.073 [0.055, 0.092] |
| de | 0.884 | 0.910 | 0.027 [0.014, 0.039] |
| en | 0.679 | 0.697 | 0.018 [0.002, 0.035] |
| es | 0.746 | 0.801 | 0.055 [0.039, 0.071] |
| fr | 0.834 | 0.874 | 0.040 [0.027, 0.054] |
| hi | 0.322 | 0.592 | 0.270 [0.249, 0.290] |
| it | 0.844 | 0.890 | 0.046 [0.032, 0.060] |
| ja | 0.650 | 0.859 | 0.209 [0.190, 0.228] |
| ko | 0.738 | 0.813 | 0.075 [0.058, 0.092] |
| pt | 0.781 | 0.824 | 0.043 [0.027, 0.059] |
| ru | 0.832 | 0.871 | 0.039 [0.024, 0.053] |
| zh-Hans | 0.669 | 0.819 | 0.150 [0.132, 0.169] |
| zh-Hant | 0.659 | 0.825 | 0.166 [0.148, 0.185] |

**Decision.** Keep the averaged teacher. With experiments 016 and 017 it has now won all four tests in docs/search-quality.md, which meets the maintainer's condition for a teacher whose training data is undisclosed.

**Limits**

- Three of the four tests use the same web photos and descriptions, so they are not fully independent. Only the test on phone photos uses others.
- The training data of MEXMA-SigLIP 2 is undisclosed, so it may contain these test photos or descriptions. That would flatter it, and nothing here can rule it out.
- Some of the other photos may fit a description as well as its own photo does, and they count as wrong.
- A first run left out no near-copies because of a mistake in the script. It was fixed and run again. No mean moved by more than 0.001.

## Reproduce

`uv run --project python --group lab python experiments/021-is-the-teacher-strong/run.py` with seed 1.

Ran at commit `5ed2230cbd93` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
