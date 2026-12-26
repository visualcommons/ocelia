# Ocelia

Ocelia is an on-device vision and semantic-search engine for photo libraries. It is one shared backbone with several heads, plus a small set of pure functions over their outputs. Code and released weights are Apache-2.0, and every weight's training data is licence-clean and recorded.

**Status: early experiments.** No model is released and none of the API below exists. What has been measured is in [experiments/](experiments). Every other claim below is a plan.

## What it is

One backbone, run once per photo, feeds these heads:

| Head            | Output                                                                     |
| --------------- | -------------------------------------------------------------------------- |
| Image embedding | A vector in a shared image–text space                                      |
| Text tower      | A vector in the same space, from text in any supported language            |
| Face detection  | Boxes, landmarks and a score per face                                      |
| Face embedding  | A vector per detected face                                                 |
| Quality         | A technical quality score (blur, exposure, noise, closed eyes)             |
| Sensitivity     | An advisory score for content a viewer may not want on screen              |

Pure functions work on those outputs and hold no state:

- exact and approximate k-nearest-neighbour ranking;
- reciprocal-rank fusion of several rankings;
- face clustering under must-link and cannot-link constraints, the generic form of user corrections;
- near-duplicate grouping;
- best-of-group selection.

Ocelia is stateless. The host decodes images, hands over RGB8 frames and opaque byte ids, and stores whatever comes back.

It is not an ML framework and not a vector database. It also carries no types from any one app. Capsule, an end-to-end encrypted photo library, is the first adopter. The API must serve apps with other security and storage models.

## The cut line

| Ocelia owns                                                    | The host owns                                              |
| -------------------------------------------------------------- | ---------------------------------------------------------- |
| The backbone, the heads and their weights                      | Decoding files to RGB8 frames                              |
| Preprocessing: resize, crop, normalise, tiling                 | Storage of frames, vectors, boxes and scores               |
| The release manifest and its verification                      | Sync, encryption and access control                        |
| Known-answer conformance checks                                | Identifiers for assets, faces and people                   |
| kNN ranking, fusion, clustering, grouping, best-of             | Persisting user corrections and turning them into constraints |
| Clustering constants, fixed per release                        | Lexical search and its index                               |
| Evaluation harness and published results                       | Opt-in policy, consent and what runs when                  |
| Deterministic and accelerated execution paths                  | UI, review queues and every user-facing word               |
|                                                                | Fetching weights, pinning a release, scheduling, thermals  |

## API sketch

Rust. Names and shapes are proposals.

```rust
use ocelia::{Engine, Frame, AnalyzeOptions, Analysis, Vector, Lang};
use ocelia::{rank, fuse_rrf, cluster_faces, group_near_duplicates, best_of, Constraints};

// Load a pinned release. `manifest` and `weights` are bytes the host fetched;
// the engine checks every file's SHA-256 against the manifest.
let engine = Engine::load(&manifest_bytes, weights)?;

// Run the known-answer inputs on this device before trusting any output.
let report = engine.conformance_check()?;     // exact, within tolerance, or failed

// One photo, one backbone pass, the heads the host asks for.
let frame = Frame::rgb8(width, height, &pixels)?;
let analysis: Analysis = engine.analyze(&frame, &AnalyzeOptions::default())?;
// analysis.embedding, analysis.faces[i].{bbox, landmarks, score, embedding},
// analysis.quality, analysis.sensitivity, analysis.release

let query: Vector = engine.encode_text("鎌倉の海", Lang::Ja)?;

// Pure functions. Ids are opaque bytes the host chose.
let hits = rank(&query, &candidates, k);                 // exact; an approximate index is a separate type
let merged = fuse_rrf(&[hits, lexical_hits], rrf_k);
let people = cluster_faces(&faces, &Constraints { must_link, cannot_link });
let groups = group_near_duplicates(&items);
let keeper = best_of(&group_members);
```

Every output carries the release it came from. Outputs of two releases are never comparable, and the functions refuse to mix them.

## Two execution modes

| Mode          | Runs on                                            | Promise                                                                 |
| ------------- | -------------------------------------------------- | ----------------------------------------------------------------------- |
| Deterministic | CPU, fixed thread count, deterministic kernels, quantised weights | Bit-exact match with the release's known answers is the goal, and the only path on which it is promised |
| Fast          | Any accelerator the device has                     | Within the release's stated tolerance of the CPU reference. Never bit-exact |

`conformance_check` reports which one a device achieved. A host must treat any device that does not match exactly as producing **non-shareable** outputs. Such outputs stay on that device, or in a partition for that platform. They are never merged with exact outputs from other devices. The worst case is duplicated work, never a wrong comparison.

Bit-exact results across x86 and ARM are a hypothesis. See [docs/risks.md](docs/risks.md).

## Proposed crate layout

| Crate               | Responsibility                                                                 |
| ------------------- | ------------------------------------------------------------------------------ |
| `ocelia`            | Facade. Re-exports the public API                                              |
| `ocelia-core`       | Types: frames, vectors, analyses, release ids, errors. No I/O, no runtime      |
| `ocelia-runtime`    | Loads ONNX weights, runs the backbone and heads, both execution modes          |
| `ocelia-preprocess` | The one implementation of preprocessing. Python bindings let training use the same code |
| `ocelia-cluster`    | Constrained face clustering, near-duplicate grouping, best-of selection         |
| `ocelia-rank`       | Exact and approximate kNN, reciprocal-rank fusion                              |
| `ocelia-manifest`   | Release manifest schema, parsing and hash verification                         |

`python/` holds training, distillation and the evaluation harness. It imports `ocelia-preprocess` through its bindings, so training and inference cannot drift apart.

## Documents

- [docs/risks.md](docs/risks.md): what could sink the project, and the mitigation for each risk.
- [docs/search-quality.md](docs/search-quality.md): how retrieval quality is measured, across languages.
- [docs/runtime-and-pipelines.md](docs/runtime-and-pipelines.md): the runtime, batching, versioning, tiers and what a host must do.
- [docs/release-manifest.md](docs/release-manifest.md): the per-release manifest.
- [docs/budgets.md](docs/budgets.md): where each size number comes from.
- [docs/research-brief.md](docs/research-brief.md): how the first backbone and text tower are chosen.

## Using Ocelia

Pin a release by the SHA-256 of its manifest in your build. Fetch the files from any mirror and check every hash. Run `conformance_check` on each device. There is no project-run registry and no project signing key. Releases are signed by Sigstore build provenance from public CI.

Consume published crates and packages. Do not use git submodules or git dependencies. This repository uses the SHA-256 object format, and much tooling cannot fetch it.

## Contributing

Cloning needs Git 2.41 or newer. Contributions need a DCO sign-off. See [CONTRIBUTING.md](CONTRIBUTING.md) and, for coding agents, [AGENTS.md](AGENTS.md).

## Licence

Code and released weights: [Apache-2.0](LICENSE). Redistribution carries [NOTICE](NOTICE) with it. The name is covered by [TRADEMARKS.md](TRADEMARKS.md).
