<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 014: How much could re-ranking add?

## Context

**Question.** If a strong model reorders the first 30 photos, how much better does search get?

Comparing vectors is fast, but it squeezes a photo into one list of numbers before the query is known. A re-ranker looks at the query and the photo together. In experiment 001 the right photo was among So400m's first 100 for 97% of queries and first for only 64%. This test uses a re-ranker far too large for a phone. If even that adds little, a small one is not worth building.

**Hypothesis.** Re-ranking adds at least 0.05 nDCG@10 on the mean.

## Method

1. Draw 100 random queries per language and take So400m's first 30 of the reporting photos for each.
2. Ask Qwen3-VL-Reranker whether each photo answers the query, and sort the 30 by how strongly it prefers yes to no.
3. Compare the right photo's place before and after.

**Metric.** nDCG@10 per locale and its mean over 12 languages, with paired differences on the same queries.

**Success.** The mean rises by at least 0.05, and no language falls with an interval wholly below zero.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [Qwen/Qwen3-VL-Reranker-2B](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B), Apache-2.0, revision `4bd860ac4f15`. Trained on undisclosed

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

The hypothesis holds. Reordering 30 photos raises the mean from 0.763 to 0.829, or 0.066. The right photo comes first for 73% of queries instead of 63%. No language falls with an interval wholly below zero.

Most of the gain is where So400m is weak: 0.202 in Simplified Chinese, 0.173 in Hindi and 0.129 in Japanese. English gains nothing that 100 queries can show. A better teacher helps the same languages without any work at search time (experiment 013), so the two gains probably overlap.

This re-ranker judged 39,000 photos in 41 minutes on a desktop graphics card. That is about 16 a second, or 2 seconds for 30 photos. On a phone it would be far slower.

**Mean over 12 languages, 100 queries each**

| Measure | So400m | Re-ranked |
| --- | --- | --- |
| Right photo first | 0.630 | 0.733 |
| In the first 10 | 0.888 | 0.920 |
| In the first 30 | 0.942 | 0.942 |
| nDCG@10 | 0.763 | 0.829 |

**nDCG@10 by language**

| Locale | So400m | Re-ranked | Change |
| --- | --- | --- | --- |
| ar | 0.668 | 0.739 | 0.071 [0.012, 0.132] |
| de | 0.897 | 0.949 | 0.052 [0.006, 0.101] |
| en | 0.760 | 0.764 | 0.005 [-0.050, 0.058] |
| es | 0.835 | 0.851 | 0.016 [-0.022, 0.056] |
| fr | 0.886 | 0.907 | 0.021 [-0.017, 0.059] |
| hi | 0.335 | 0.507 | 0.173 [0.097, 0.249] |
| it | 0.900 | 0.908 | 0.008 [-0.042, 0.059] |
| ja | 0.742 | 0.871 | 0.129 [0.072, 0.191] |
| ko | 0.759 | 0.789 | 0.030 [-0.041, 0.103] |
| pt | 0.814 | 0.845 | 0.032 [-0.008, 0.072] |
| ru | 0.884 | 0.928 | 0.045 [0.003, 0.087] |
| zh-Hans | 0.682 | 0.884 | 0.202 [0.134, 0.272] |
| zh-Hant | 0.720 | 0.890 | 0.170 [0.106, 0.236] |

**Decision.** Do not build a re-ranker now. Fix the teacher first, then repeat this test on top of it. Re-ranking stays an open step in the search pipeline.

**Limits**

- 100 queries per language leave intervals of about 0.05 to 0.08 either way.
- The re-ranker has 2 billion parameters. What a small one could add is unmeasured.
- It can only reorder the 30 photos it is given. For 6% of queries the right photo was not among them.
- Queries are full descriptions. Short ones leave a re-ranker less to compare.

## Reproduce

`uv run --project python --group lab python experiments/014-re-ranking/run.py` with seed 1.

Ran at commit `f12185e33bf8` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
