# Release Manifest

**Draft. No release exists.** Every release has one manifest. It is a JSON document, published with the weights and signed by Sigstore build provenance from public CI. A host pins a release by the SHA-256 of the manifest's bytes. There is no project-signed registry.

## Fields

| Field                 | Type               | Content                                                                                                  |
| --------------------- | ------------------ | -------------------------------------------------------------------------------------------------------- |
| `schema`              | integer            | Manifest schema version. A reader refuses one it does not know                                           |
| `lineage`             | string             | Lineage id: one backbone architecture under one preprocessing version                                   |
| `version`             | semver string      | Release within the lineage                                                                               |
| `created`             | RFC 3339 timestamp | Build time                                                                                               |
| `source`              | object             | Repository URL, tag, commit id (64 hex characters, SHA-256 object format)                                |
| `preprocessing`       | object             | Preprocessing version and the `ocelia-preprocess` crate version that implements it                       |
| `onnx`                | object             | ONNX opset; ONNX Runtime version used for the known answers                                              |
| `heads[]`             | array              | Per head: name, output dimension, element type, metric (cosine, dot, L2, score), input size, file        |
| `heads[].metrics`     | object             | The head's headline evaluation, with set name and run id                                                 |
| `files[]`             | array              | Per file: path, SHA-256, size in bytes, role (backbone, head, tokenizer, known-answer)                   |
| `mirrors[]`           | array of URLs      | Base URLs. Any mirror is acceptable, because every file is checked by hash                               |
| `weight_licence`      | SPDX id            | `Apache-2.0`                                                                                             |
| `training_data[]`     | array              | Every dataset the student saw: name, version, SHA-256, licence (SPDX), URL, TDM opt-out check, purpose   |
| `teachers[]`          | array              | Every teacher: name, version, SHA-256 of weights, weight licence, terms-of-service check, recorded training data with licences where known |
| `evaluation`          | object             | Results per head and per locale, with intervals and run ids ([search-quality.md](search-quality.md))     |
| `evaluation.fairness` | object             | Face results per annotated demographic group, when a face head ships                                      |
| `known_answers[]`     | array              | Per case: input file and hash, expected output file and hash, path (deterministic or fast), tolerance     |
| `clustering`          | object             | Face clustering and near-duplicate constants, best-of weights                                             |
| `device_floor`        | object             | Weakest device class measured, OS floors, architectures on which the deterministic path matched exactly  |
| `size`                | object             | Total bytes and bytes per tier (Core, Optional)                                                           |
| `provenance`          | object             | Sigstore bundle file name and the CI workflow that produced it                                            |

The manifest does not list its own hash. The host records it.

## Licence rules

Checked by CI before a manifest is accepted. A release that fails any rule is not built.

1. `weight_licence` is `Apache-2.0`.
2. Every `training_data[].licence` is permissive or attribution-only: for example `CC-BY-4.0`, `CDLA-Permissive-2.0`, `ODC-By-1.0`, `CC0-1.0`, `Apache-2.0`, `MIT`. Non-commercial, no-derivatives, research-only and use-restricted licences are refused. Hard copyleft such as `CC-BY-SA-*` and `ODbL-1.0` is refused.
3. Every `teachers[].weight_licence` is permissive, with no non-commercial, research-only, no-derivatives or use-restricted terms. The teacher's terms of service were read and permit distillation.
4. A teacher's own training data is recorded as published by its authors. It is not gated. "Unknown" is an allowed value and is shown as such.
5. Attribution-only datasets are credited in NOTICE.

## Verification by a host

1. Compute SHA-256 of the manifest bytes. Compare with the pinned value.
2. Verify the provenance: `gh attestation verify <manifest> --repo visualcommons/ocelia`, or any Sigstore verifier.
3. Fetch each file from a mirror. Compare SHA-256 and size. `Engine::load` repeats this check.
4. Run `conformance_check` on the device. Record the result.

## Example

Illustrative only. Every value is a placeholder.

```json
{
  "schema": 1,
  "lineage": "ocelia-base-p1",
  "version": "0.1.0",
  "created": "2027-01-01T00:00:00Z",
  "source": {
    "repository": "https://github.com/visualcommons/ocelia",
    "tag": "weights-ocelia-base-p1-v0.1.0",
    "commit": "0000000000000000000000000000000000000000000000000000000000000000"
  },
  "preprocessing": { "version": "p1", "crate": "ocelia-preprocess 0.1.0" },
  "onnx": { "opset": 17, "runtime": "onnxruntime 1.x.y" },
  "heads": [
    {
      "name": "image_embedding",
      "dim": 512,
      "dtype": "f32",
      "metric": "cosine",
      "input": [256, 256],
      "file": "backbone.onnx",
      "metrics": { "set": "contributed-v1", "ndcg_at_10_macro": null, "run_id": null }
    },
    {
      "name": "text",
      "dim": 512,
      "dtype": "f32",
      "metric": "cosine",
      "file": "text.onnx",
      "metrics": { "set": "contributed-v1", "recall_at_10_macro": null, "run_id": null }
    },
    {
      "name": "face_detection",
      "dim": null,
      "dtype": "f32",
      "metric": "score",
      "input": [640, 640],
      "file": "face_det.onnx",
      "metrics": { "set": null, "ap50": null, "run_id": null }
    }
  ],
  "files": [
    { "path": "backbone.onnx", "role": "backbone", "sha256": "<64 hex>", "size": 0 },
    { "path": "text.onnx", "role": "head", "sha256": "<64 hex>", "size": 0 },
    { "path": "tokenizer.json", "role": "tokenizer", "sha256": "<64 hex>", "size": 0 },
    { "path": "known/input-000.rgb8", "role": "known-answer", "sha256": "<64 hex>", "size": 0 }
  ],
  "mirrors": ["https://example.org/ocelia/ocelia-base-p1/0.1.0/"],
  "weight_licence": "Apache-2.0",
  "training_data": [
    {
      "name": "example-dataset",
      "version": "1",
      "sha256": "<64 hex>",
      "licence": "CC-BY-4.0",
      "url": "https://example.org/dataset",
      "tdm_opt_out_checked": "2026-12-01",
      "purpose": "distillation"
    }
  ],
  "teachers": [
    {
      "name": "example-teacher",
      "version": "1",
      "sha256": "<64 hex>",
      "weight_licence": "Apache-2.0",
      "terms_checked": "2026-12-01",
      "training_data": [{ "name": "unknown", "licence": "unknown" }]
    }
  ],
  "evaluation": {
    "image_embedding": { "en": { "ndcg_at_10": null, "ci95": null }, "ja": { "ndcg_at_10": null, "ci95": null } },
    "fairness": null
  },
  "known_answers": [
    {
      "input": "known/input-000.rgb8",
      "input_sha256": "<64 hex>",
      "expected": "known/output-000.bin",
      "expected_sha256": "<64 hex>",
      "path": "deterministic",
      "tolerance": 0
    },
    {
      "input": "known/input-000.rgb8",
      "input_sha256": "<64 hex>",
      "expected": "known/output-000.bin",
      "expected_sha256": "<64 hex>",
      "path": "fast",
      "tolerance": { "max_abs": 0.001, "min_cosine": 0.999 }
    }
  ],
  "clustering": { "face_distance": null, "min_cluster_size": null, "near_duplicate_distance": null, "best_of_weights": null },
  "device_floor": {
    "class": "to measure",
    "os": { "ios": null, "android": null, "macos": null, "windows": null, "linux": null },
    "deterministic_exact_on": []
  },
  "size": { "total_bytes": 0, "core_bytes": 0 },
  "provenance": { "bundle": "manifest.sigstore.json", "workflow": ".github/workflows/release-weights.yml" }
}
```
