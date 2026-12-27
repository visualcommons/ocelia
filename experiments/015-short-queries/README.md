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

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/015-short-queries/run.py report` with seed 1.
