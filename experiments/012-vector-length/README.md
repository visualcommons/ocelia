<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 012: How long must a photo vector be in a large library?

## Context

**Question.** How many numbers per photo does search need when 100,000 or more other photos are searched alongside?

Both small models must produce vectors of the same length, so the length should be settled before their design is. Experiment 001 inherited 1,152 numbers from So400m, and nobody tested whether they are needed. Every test so far also searched only 2,433 photos, while a camera roll can hold more than 100,000. A short vector may be good enough in a small library and too coarse in a large one.

**Hypothesis.** 512 numbers are enough. With 100,000 other photos, no language loses 0.01 nDCG@10 or more against 1,152 numbers.

## Method

1. Take So400m's vectors of the reporting photos and of all PD12M photos from experiment 011. Leave out any PD12M photo that nearly equals a test photo.
2. Find the directions in which 100,000 of the PD12M vectors differ most (principal components), and keep the first 768, 512, 384, 256 or 128. The test photos play no part in this.
3. Shorten the queries and photos in the same way, and round the photos to 8 bits.
4. Search the reporting photos alone, then among 100,000 PD12M photos, then among all of them.

**Metric.** nDCG@10 per locale, with paired differences on the same queries. Only the caption's own photo counts as right.

**Success.** At 512 numbers and 100,000 other photos, every locale's interval lies wholly above −0.01.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown

Data:

- [PD12M photos, public domain or CC0](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

The hypothesis fails, narrowly. With 100,000 other photos, 512 numbers cost Portuguese 0.011 [0.008, 0.014], which is over the limit set beforehand. Italian touches the limit. The mean over 12 languages falls by only 0.002, and Hindi, Japanese and Korean even gain a little.

768 numbers pass the same test in every language: no interval reaches below −0.004. From 384 down, most languages lose clearly.

The size of the library matters far more than the length of the vector. The same queries score 0.766 among 2,433 photos, 0.506 with 100,000 others and 0.408 with 398,477 others. Scores from our small test say little about a large camera roll.

**Mean nDCG@10 over 12 languages, by how many other photos are searched alongside**

| Numbers per photo | MB per 100,000 photos | None | 100,000 | 398,477 |
| --- | --- | --- | --- | --- |
| 1,152 | 115 | 0.766 | 0.506 | 0.408 |
| 768 | 77 | 0.766 | 0.505 | 0.407 |
| 512 | 51 | 0.764 | 0.504 | 0.407 |
| 384 | 38 | 0.756 | 0.480 | 0.380 |
| 256 | 26 | 0.731 | 0.411 | 0.309 |
| 128 | 13 | 0.589 | 0.183 | 0.113 |

**nDCG@10 by language with 100,000 other photos, and what shorter vectors change**

| Locale | 1,152 | 768 minus 1,152 | 512 minus 1,152 | 384 minus 1,152 | 256 minus 1,152 | 128 minus 1,152 |
| --- | --- | --- | --- | --- | --- | --- |
| ar | 0.419 [0.407, 0.430] | -0.001 [-0.002, 0.001] | 0.001 [-0.002, 0.004] | -0.034 [-0.039, -0.029] | -0.108 [-0.116, -0.101] | -0.294 [-0.305, -0.283] |
| de | 0.642 [0.632, 0.653] | 0.000 [-0.001, 0.001] | -0.006 [-0.008, -0.003] | -0.039 [-0.044, -0.035] | -0.126 [-0.133, -0.119] | -0.422 [-0.433, -0.412] |
| en | 0.538 [0.526, 0.551] | -0.001 [-0.002, 0.000] | -0.005 [-0.008, -0.002] | -0.018 [-0.022, -0.014] | -0.069 [-0.076, -0.063] | -0.284 [-0.294, -0.273] |
| es | 0.537 [0.526, 0.548] | -0.000 [-0.001, 0.001] | -0.005 [-0.008, -0.002] | -0.030 [-0.034, -0.026] | -0.113 [-0.120, -0.106] | -0.369 [-0.380, -0.359] |
| fr | 0.628 [0.617, 0.639] | -0.000 [-0.001, 0.001] | -0.005 [-0.008, -0.003] | -0.032 [-0.036, -0.028] | -0.112 [-0.119, -0.106] | -0.410 [-0.420, -0.399] |
| hi | 0.102 [0.096, 0.109] | -0.001 [-0.002, 0.000] | 0.006 [0.003, 0.008] | -0.004 [-0.007, -0.001] | -0.026 [-0.031, -0.022] | -0.070 [-0.076, -0.064] |
| it | 0.627 [0.617, 0.638] | -0.001 [-0.002, -0.000] | -0.007 [-0.010, -0.004] | -0.035 [-0.039, -0.031] | -0.117 [-0.124, -0.110] | -0.407 [-0.417, -0.396] |
| ja | 0.418 [0.406, 0.430] | -0.001 [-0.003, 0.000] | 0.008 [0.005, 0.012] | -0.008 [-0.013, -0.004] | -0.053 [-0.060, -0.046] | -0.235 [-0.246, -0.224] |
| ko | 0.493 [0.481, 0.505] | -0.000 [-0.001, 0.001] | 0.004 [0.001, 0.008] | -0.024 [-0.029, -0.019] | -0.097 [-0.104, -0.089] | -0.321 [-0.332, -0.310] |
| pt | 0.568 [0.556, 0.580] | -0.001 [-0.002, 0.000] | -0.011 [-0.014, -0.008] | -0.027 [-0.032, -0.023] | -0.112 [-0.119, -0.105] | -0.384 [-0.395, -0.372] |
| ru | 0.634 [0.623, 0.646] | 0.000 [-0.001, 0.001] | -0.002 [-0.005, 0.001] | -0.034 [-0.039, -0.029] | -0.127 [-0.135, -0.119] | -0.406 [-0.418, -0.395] |
| zh-Hans | 0.465 [0.453, 0.477] | -0.002 [-0.004, -0.000] | -0.002 [-0.005, 0.002] | -0.029 [-0.034, -0.024] | -0.086 [-0.093, -0.079] | -0.280 [-0.291, -0.269] |
| zh-Hant | 0.426 [0.413, 0.438] | -0.001 [-0.003, 0.000] | 0.005 [0.001, 0.008] | -0.017 [-0.021, -0.012] | -0.082 [-0.089, -0.075] | -0.283 [-0.294, -0.272] |

**Decision.** Plan for 768 numbers per photo, or 77 MB per 100,000 photos at 8 bits. Return to 512, which would save 26 MB, once the small models exist and can be tested at that length themselves. Report search among 100,000 other photos beside the small test from now on.

**Limits**

- Some of the other photos may fit a caption as well as its own photo does, and they count as wrong here. So part of the fall in a large library is not a real failure. Nobody has looked at how much.
- PD12M photos are not a camera roll. Someone's own photos resemble each other more, which may need longer vectors.
- The vectors were shortened after training. A model trained to give short vectors may lose less.
- This measures So400m, not a model small enough for a phone.

## Reproduce

`uv run --project python --group lab python experiments/012-vector-length/run.py` with seed 1.

Ran at commit `89724862df13` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
