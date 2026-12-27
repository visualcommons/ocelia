# Runtime and Pipelines

**Nothing here is built.** This page fixes how Ocelia runs, how its outputs are versioned, and what a host must do to use them safely.

## Risk

A model is often wrong. Its outputs are facts about a photo only in the sense that a given release produced them. Vectors from two releases, or from two machines that round differently, cannot be compared. Mixing them corrupts results without an error. A weight file is code-like input from the internet.

## Output classes

The runtime path is chosen by what an output is for, not by platform.

| Class         | Outputs                                                                              | Why                                         |
| ------------- | ------------------------------------------------------------------------------------ | ------------------------------------------- |
| Deterministic | Image and face embeddings, face boxes that feed clustering | Compared, stored, shared between devices    |
| Ephemeral     | Boxes for display, any output only a person reads                                    | Never recomputed for comparison             |

A host may treat any output as ephemeral. It may treat an output as deterministic only when the device passed the known-answer check exactly.

## Runtime

1. Every released weight file is ONNX at a fixed opset, named in the manifest. Ocelia runs it through ONNX Runtime from Rust.
2. The **deterministic path** runs on the CPU with a fixed thread count, deterministic kernels and quantised weights. Its goal is a byte-for-byte match with the release's known answers. That match is promised only on this path, and only on architectures where it was measured.
3. The **fast path** may use any accelerator the device has. It is held to the release's tolerance of the CPU reference, never to exact equality.
4. Text encoding for a query runs on every device that searches. It is cheap next to image analysis, and its output is never stored as a shared fact.

## Batching

1. One backbone pass per frame serves every requested head. A host that wants only some heads says so in `AnalyzeOptions`, and the rest are skipped.
2. Only one lineage stays resident at a time unless all fit the memory budget the host gives.
3. Micro-batches are of 8, 4 or 1. Ocelia exposes the batch size; the host decides when to pause for heat or battery.
4. Face detection may need a second, higher-resolution pass or tiles ([risks.md](risks.md#3-a-shared-backbone-couples-every-head)). If so, it is part of the same `analyze` call and its cost is reported per release.

## Lineages and Versioning

In Ocelia one lineage carries every head. The pipeline around the weights is versioned with them.

1. A **preprocessing version** fixes decoding expectations (RGB8, orientation already applied by the host), resize, crop, tiling, normalisation, the ONNX signatures, the operators and the postprocessing of each head. It is compiled into `ocelia-preprocess` and used by training and inference alike. Changing any of it is a new preprocessing version and a new crate release.
2. A **lineage** is one line of releases of the backbone and all its heads under one preprocessing version and one backbone architecture. A new preprocessing version or a new backbone starts a new lineage.
3. A **release** is a version within a lineage, described by one [release manifest](release-manifest.md). It may change head weights, but not output dimensions or metrics. A changed dimension or metric is a new lineage.
4. Every output carries `(lineage, release)`. Outputs of two different pairs are never compared, and Ocelia's pure functions refuse to mix them.
5. Clustering and grouping constants belong to a release. A host does not tune them per user. A better constant is a new release.
6. Ocelia never learns on a device. User corrections become constraints passed to `cluster_faces`, never weight updates.

Ocelia guarantees that grouping, clustering and best-of are pure functions: the same inputs, sorted by id, under the same release, give byte-identical output. Ties break by id.

## Distribution and Readiness

There is no project registry. A host picks a release and pins it.

| A host must                                                                                      | Ocelia guarantees                                                                 |
| ------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------- |
| Pin a release by the SHA-256 of its manifest, in its own build                                   | The manifest lists every file with its SHA-256 and size                           |
| Fetch weights on demand from any mirror. Override a URL if it likes, never a hash                | `Engine::load` refuses any file whose hash or size differs from the manifest      |
| Verify the Sigstore build provenance of a release before pinning it                             | Releases are built and attested by public CI, from a tagged commit                |
| Run `conformance_check` on each device before trusting outputs, and log the result              | Known-answer inputs, outputs and tolerances are in the manifest                   |
| Treat a non-exact device's deterministic outputs as non-shareable                               | The check reports exact, within tolerance, or failed, with provider and deviation |
| Keep the previous release serving if the new one fails the check                                | A failed check changes no state; the engine is stateless                          |
| Store `(lineage, release)` with every output and refuse to compare across pairs                  | Every output carries its pair                                                     |
| Decide opt-in, consent and what runs when                                                         | Nothing runs until the host calls it                                              |

Weights are not bundled in crates or packages. A host may bundle them in its own app, under Apache-2.0 with NOTICE.

## Text Packs

**Decided 2026-12-27, not built.** The text tower ships as packs, each for one language plus English. Simplified and Traditional Chinese share a pack.

1. The host picks a pack from the user's locale, fetches it on demand, and tells the user which languages search is tuned for. The user can choose another.
2. A pack follows the language a person types, not what their photos show. All packs of a lineage search the same photo vectors, so changing packs never re-indexes a library.
3. A pack is released only if it searches at least as well in its language as the best shared model. In experiment 009, German and Arabic passed at half the shared model's size. Korean and Hindi did not, so they still need better training text or a larger pack.
4. What a pack does with a language it was not trained on is unmeasured. The host should not promise it.

## Generation Cutover

A new lineage must not break the index a host already has. Ocelia cannot enforce this, because it stores nothing. It is the procedure hosts are advised to follow, and the reference client follows it.

1. Start regenerating a library only after the new release passes `conformance_check` on that device. A host that keeps an index should ask the user first.
2. Regenerate asset by asset from originals. Write new outputs beside the old ones. Process newly imported assets with both generations meanwhile.
3. Let the old generation answer queries until the new one covers every asset it covers. Switch atomically per task. Delete old outputs only after the switch.
4. User corrections survive the switch because they are anchored by asset and box, not by vector. The host re-derives constraints from them for the new generation.

A new release in the same lineage changes head weights only. Its outputs are still not comparable with the previous release's, so the same procedure applies, but the host can schedule it per head.

## Feature Map

One backbone serves every core feature. Zero-shot tags reuse the image–text embedding; there is no separate scene or object classifier. Exact duplicates need no model and are out of scope.

| Feature                    | Head or function                         | Tier                |
| -------------------------- | ---------------------------------------- | ------------------- |
| Text and similarity search | Image embedding, text tower, `rank`, `fuse_rrf` | Core          |
| Zero-shot tags             | Image embedding, text tower              | Core                |
| Near-duplicates            | Image embedding, `group_near_duplicates` | Core                |
| Best shot of a group       | `best_of`, over a score the app supplies | Core                |
| Quality, sensitivity and other labels | None. The app supplies them as fields ([search-system.md](search-system.md)) | Not a model |
| Faces and people           | Face detection, face embedding, `cluster_faces` | Core if it fits, else Optional. Blocked until licence-clean training data exists |
| Object boxes, recognised text, captions | Not planned                 | Out of scope for now |

## Tiers

1. Each task has one pipeline, and the backbone is reused wherever quality allows.
2. Tiers bound a download, counted over the files of one release: **Core** at most 150 MB in total, **Optional** at most 500 MB per feature, **Large** at most 4 GB per feature. Core fits the weakest device in the release's device floor. A ceiling changes only through a recorded decision.
3. Heavy generative features are not planned. If they come, they never run on Core-floor devices.
4. A dataset is for evaluation, or for training where no admissible weight exists. Each one used is named in the release manifest with its licence.

The text tower is the largest risk to the Core ceiling ([risks.md](risks.md#8-the-multilingual-text-tower-dominates-the-download)).
