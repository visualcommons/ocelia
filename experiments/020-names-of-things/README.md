<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 020: Do short names of things fix short queries?

## Context

**Question.** Does the small text model find more phone photos with short queries once it has read the names of 47,000 things in every language?

In experiment 019 the small model trailed its teacher by 0.098 on short queries, most of all on receipts, fireworks and Halloween costumes, which its training captions rarely mention. A likely cause is missing words, and nobody has tested it. Wikidata holds the names and synonyms of common things, written by people in all 13 locales, for anyone to use.

**Hypothesis.** The names close at least a third of the gap to the teacher on short queries, 0.03 or more, and cost less than 0.01 on full descriptions.

## Method

1. List the Wikidata entries that have pages in at least 20 Wikimedia projects and an English name in lower case, which leaves out most people and places. The test queries played no part in this choice.
2. Keep names and synonyms of at most 4 words and 40 characters, without digits. The target of each is the averaged teacher's vector of the English name.
3. Add them to the training text of experiment 018, repeated until about a fifth of each language's texts are names. Keep the tokenizer, model size and 15,000 steps.
4. Repeat experiment 019's test on phone photos with 60 short queries, and experiment 018's test on web photos with full descriptions.

**Metric.** On phone photos, the share of the first ten that match. On web photos, nDCG@10. Both per language, with paired differences.

**Success.** On phone photos the mean over 12 languages rises by at least 0.03 with an interval wholly above zero. On web photos the mean falls by less than 0.01.

Models:

- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA
- [Qwen/Qwen3-VL-Reranker-2B](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B), Apache-2.0, revision `4bd860ac4f15`. Trained on undisclosed

Data:

- [Wikidata names and synonyms of 47,435 common things](https://www.wikidata.org/w/api.php?action=wbgetentities), CC0-1.0, revision `c4ddf9aab38e`
- [PD12M captions](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Localized Narratives, Open Images part](https://storage.googleapis.com/localized-narratives/annotations/open_images_train_v6_captions.jsonl), CC-BY-4.0, revision `a3ad02e46a99`
- [Tatoeba sentences](https://downloads.tatoeba.org/exports/sentences.tar.bz2), CC-BY-2.0-FR, revision `5bdb6e8c862f`
- [Tatoeba translation links](https://downloads.tatoeba.org/exports/links.tar.bz2), CC-BY-2.0-FR, revision `da511513c95d`
- [YFCC100M photos taken on phones, CC BY 2.0 or public domain, listed by owner](https://huggingface.co/datasets/thaoshibe/YFCC100M-Albums), CC-BY-2.0, revision `2fe8a72bbc55`
- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/020-names-of-things/run.py` with seed 1.
