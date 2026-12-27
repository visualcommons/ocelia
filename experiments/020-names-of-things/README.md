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

The hypothesis fails on both counts. With names the small model finds 82.8% matches on phone photos against 84.2% without. The change of -0.014 has an interval that includes zero. On full descriptions it loses 0.021, twice what was allowed, and every language falls.

No language gains clearly on phone photos. French, Japanese and Chinese in both scripts clearly lose. Queries whose English is among the names do no better than before (0.854 against 0.865). Fireworks and selfies improve. Receipts get worse, although their name was in the training text of nearly every language.

The names took more of the training than planned. The script could repeat names to reach a fifth of each language's texts but could not leave any out, and most languages have too many. They took 16% (Hindi) to 46% (Spanish) of the texts, so the captions were read less often. Even so, an English name was drawn only about 2 times, and the others 5 to 9 times.

A check made afterwards, outside the script, compared the small model's vectors with their targets. For the 47 queries whose English is among the names, the mean similarity over 12 languages rose from 0.869 to 0.881. For 1,000 English training captions it fell from 0.937 to 0.907. So the model did move towards the names a little, and paid for it on captions.

**Phone photos and short queries: share of the first 10 photos that match**

| Locale | 018 | With names | Averaged teacher | Gain from names | Names added |
| --- | --- | --- | --- | --- | --- |
| Mean of 12 | 0.842 | 0.828 | 0.940 | -0.014 [-0.035, 0.008] |  |
| ar | 0.765 | 0.797 | 0.932 | 0.032 [-0.022, 0.088] | 78,206 |
| de | 0.865 | 0.863 | 0.943 | -0.002 [-0.047, 0.047] | 110,914 |
| en | 0.890 | 0.897 | 0.957 | 0.007 [-0.033, 0.050] | 126,194 |
| es | 0.880 | 0.895 | 0.930 | 0.015 [-0.018, 0.053] | 113,000 |
| fr | 0.893 | 0.828 | 0.937 | -0.065 [-0.118, -0.020] | 94,696 |
| hi | 0.762 | 0.802 | 0.917 | 0.040 [-0.022, 0.108] | 21,428 |
| it | 0.863 | 0.842 | 0.938 | -0.022 [-0.063, 0.020] | 72,623 |
| ja | 0.843 | 0.772 | 0.945 | -0.072 [-0.147, -0.003] | 92,043 |
| ko | 0.803 | 0.785 | 0.960 | -0.018 [-0.098, 0.062] | 56,464 |
| pt | 0.875 | 0.843 | 0.920 | -0.032 [-0.070, 0.005] | 75,737 |
| ru | 0.775 | 0.798 | 0.942 | 0.023 [-0.027, 0.082] | 89,243 |
| zh-Hans | 0.892 | 0.820 | 0.957 | -0.072 [-0.117, -0.028] | 89,599 |
| zh-Hant | 0.858 | 0.788 | 0.940 | -0.070 [-0.110, -0.035] | 33,853 |

**Web photos and full descriptions: nDCG@10**

| Locale | 018 | With names | Gain from names |
| --- | --- | --- | --- |
| Mean of 12 | 0.717 | 0.696 | -0.021 |
| ar | 0.626 | 0.611 | -0.015 [-0.023, -0.008] |
| de | 0.767 | 0.734 | -0.033 [-0.038, -0.027] |
| en | 0.712 | 0.688 | -0.024 [-0.029, -0.019] |
| es | 0.742 | 0.717 | -0.025 [-0.031, -0.020] |
| fr | 0.789 | 0.769 | -0.020 [-0.025, -0.015] |
| hi | 0.513 | 0.486 | -0.028 [-0.033, -0.022] |
| it | 0.762 | 0.740 | -0.022 [-0.028, -0.016] |
| ja | 0.757 | 0.738 | -0.019 [-0.025, -0.012] |
| ko | 0.673 | 0.659 | -0.014 [-0.021, -0.007] |
| pt | 0.741 | 0.724 | -0.017 [-0.023, -0.011] |
| ru | 0.745 | 0.720 | -0.025 [-0.032, -0.018] |
| zh-Hans | 0.778 | 0.762 | -0.015 [-0.021, -0.009] |
| zh-Hant | 0.781 | 0.773 | -0.008 [-0.014, -0.003] |

**Phone photos, by query, mean of 12 languages**

| Queries | 018 | With names |
| --- | --- | --- |
| 47 whose English is among the names | 0.865 | 0.854 |
| 13 whose English is not | 0.761 | 0.736 |
| receipt | 0.26 | 0.17 |
| fireworks | 0.36 | 0.56 |
| halloween costume | 0.38 | 0.28 |
| selfie | 0.57 | 0.72 |
| funny sign | 0.35 | 0.42 |
| license plate | 0.54 | 0.54 |

**Decision.** Keep the model of experiment 018. Do not add these names as they are. Missing words are neither confirmed nor ruled out as the cause of the gap. A fair repeat would keep only names of things a photo can show, hold them to a fixed share, and train longer so that the captions are read as often as before.

**Limits**

- The share of names differs from the method's fifth in most languages, so this tests one recipe and not the idea in general.
- Many names are scientific or abstract, such as pyridazine, and nobody would search photos for them.
- One training run each. How much a second run with another seed would differ is unknown.
- The judge is a model that accepted 7 of 34 mismatches in experiment 015, and 60 queries leave wide intervals for a single language.

## Reproduce

`uv run --project python --group lab python experiments/020-names-of-things/run.py` with seed 1.

Ran at commit `f3dc7f35d6ac` on AMD Ryzen 7 7800X3D 8-Core Processor, AMD Radeon RX 7900 XT, Linux.
