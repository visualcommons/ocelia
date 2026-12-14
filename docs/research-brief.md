# Research Brief: Choosing the First Backbone and Text Tower

**Nothing has been run.** This brief states how the first lineage is chosen. The choice is made by measurement on the weakest supported device, across every required language. The measurements are fixed in [search-quality.md](search-quality.md) before any candidate is run.

## Outcome

A backbone and a text tower are chosen against stated metrics on the weakest device in the release's device floor. The comparison is published, with run ids, as a write-up that anyone can reproduce.

## Now

There is no retrieval metric implementation, no query set, no multilingual benchmark and no measured device floor. The model class is unchosen.

## Scope

- Recall@1, 10 and 100; nDCG@10; MRR; zero-result and false-result rates.
- Latency (cold and warm, p50 and p95), encoder latency, index size, peak memory, energy and heat.
- A reproducible query set across all required languages, written natively.
- Lexical, semantic and hybrid runs over the same queries.
- Results published as a write-up that cites run ids.

## Decisions that shape the measurement

**Everything runs on the device.** The host embeds the query locally and keeps the index locally. A host without the weights runs lexical search only. Speed, memory and heat are therefore part of search quality.

**An image is analysed once; text is encoded on every query.** A host may share image outputs between devices that pass the known-answer check exactly. So image analysis and query encoding are priced apart. The text tower's latency and size matter on every device; the backbone's matter at indexing time.

**Semantic search ranks and never filters.** A host narrows by structured terms first. Similarity orders what is left and is fused with the lexical ranking. Every measure is reported for lexical, semantic and hybrid runs.

**The weights have to be publishable under Apache-2.0.** Licences are checked before quality. A candidate that fails the licence rules ([release-manifest.md](release-manifest.md#licence-rules)) is not measured. The first adopter already refused several well-known picks for this reason. Its records state that MobileCLIP's weights are research-only, the InsightFace detector and recogniser weights are non-commercial, and YOLOv10 is AGPL-3.0.

**One backbone serves several heads.** The backbone is chosen for retrieval first. Small-face detection at its input size is measured in the same round, because a backbone that cannot see small faces forces a second pass ([risks.md](risks.md#3-a-shared-backbone-couples-every-head)).

## Every language counts once

Results are averaged per query, then per language, then over languages with equal weight. A pooled mean is never the headline. Each language has its own failure: Chinese and Japanese have no spaces and one- or two-character words; German compounds hide the searched word; Korean attaches particles; Arabic and Hindi have spellings that differ in bytes and not in meaning. A model that raises the average and lowers one language does not pass.

## Text tower options

| Option                                              | For                                              | Against                                                        |
| --------------------------------------------------- | ------------------------------------------------ | -------------------------------------------------------------- |
| Multilingual dual encoder, trained jointly          | One model, aligned in every language             | Large vocabulary; few multilingual teachers pass the licence rules |
| English image–text model plus a distilled multilingual text tower | Smaller image side; text tower tunable to the budget | Alignment depends on parallel text, which must itself be licence-clean |
| Either, with on-device query translation            | Reuses an English tower                          | Adds a translation model to the download; network translation is inadmissible |

The text tower is measured for size first. It may dominate the 150 MB Core budget ([risks.md](risks.md#8-the-multilingual-text-tower-dominates-the-download)).

## Candidate teachers to evaluate

These are names to check, not choices. **No weight licence below has been verified for this project.** Each must be verified against the published weight licence and terms of service before any run, and recorded in the experiment log. A teacher's own training data is recorded but not gated. Some candidates exist in several checkpoints with different licences; the check is per checkpoint.

| Role                      | Candidates to check                                                       |
| ------------------------- | ------------------------------------------------------------------------- |
| Image–text teacher        | SigLIP and SigLIP 2 checkpoints; OpenCLIP checkpoints (several training sets); EVA-CLIP |
| Image backbone teacher    | DINOv2 and later self-supervised backbones                                |
| Multilingual text teacher | multilingual E5; LaBSE; BGE-M3; multilingual SigLIP checkpoints           |
| Multilingual image–text   | jina-clip and nomic-embed-vision checkpoints; multilingual OpenCLIP checkpoints |
| Face detection            | None known that passes. Candidate permissive detectors are to be listed after a licence survey |
| Face embedding            | None known that passes. Training in-project on synthetic or consented data is the default plan |
| Quality and sensitivity   | Heads trained in-project over the backbone, on licence-clean labels        |

## Order of work

Each step is a run in the experiment log, with its hypothesis written first. A run that failed or lost is kept.

1. Build the metrics. Check them against hand-computed fixtures.
2. Run the reference lexical baseline on synthetic text.
3. Survey candidate teachers' weight licences and terms. Drop those that fail.
4. Run each surviving image–text teacher, unmodified, as a ceiling.
5. Compare a multilingual dual encoder with an English encoder plus a distilled multilingual text tower.
6. Measure small-face recall at each candidate backbone's input size.
7. Compare fusion constants, starting from reciprocal rank fusion with k = 60.
8. Compare vector forms: 32-bit float, 8-bit, binary with rescoring, shortened vectors.
9. Measure exact scan against library size, and find where an approximate index is needed, if anywhere.
10. Measure size, latency, memory and energy on the device floor. Drop any candidate over budget.

## Exit

The first lineage is chosen when one candidate passes every gate in [search-quality.md](search-quality.md#targets-and-gates) on the device floor, its licences are verified and recorded, and the held-out set confirms it. If none passes, the gap is published and the budget or scope is reopened by a recorded decision.
