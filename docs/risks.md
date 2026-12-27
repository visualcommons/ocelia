# Risks

Each risk below could stop Ocelia or make it unusable. Each has a mitigation. None of the mitigations is in place, because no part of the product is built yet.

## 1. Licence-clean data is the binding constraint

**Risk.** Most large image–text, face and quality datasets are non-commercial, research-only, share-alike or of unknown provenance. Quality will be capped by what may legally be trained on, not by compute or method.

**Mitigation.**

- Admit a dataset only under a permitted licence: permissive, or attribution-only (`CC-BY-4.0`, `CDLA-Permissive-2.0`, `ODC-By-1.0`). Refuse non-commercial, no-derivatives, research-only and use-restricted terms. Refuse hard copyleft such as `CC-BY-SA-*` and `ODbL-1.0`.
- Check licences per file where a dataset mixes them, and drop files that fail.
- Record every dataset, its version, hash and licence in the release manifest.
- Distil from permissive teachers rather than pretrain (see 6), so small clean data goes further.
- Publish the measured cost of the constraint, against a reference model, rather than hide it.

## 2. Faces

**Risk.** No large, licence-clean identity dataset is known. The well-known face sets are non-commercial or were scraped without consent. Synthetic identity data still trails real data on hard cases. Face images are biometric data: BIPA (Illinois) and GDPR article 9 apply to training data, not only to deployment. A face model that works on average can fail for some groups.

**Mitigation.**

- Treat face detection and face embedding as separate decisions from the rest. They may ship later than the other heads.
- Prefer synthetic identities and consented, licensed contributions. Record consent scope and withdrawal for every contributed face.
- Get a legal review of the training-data plan before collecting any face.
- Evaluate on a demographically annotated, licence-clean set. Report detection recall and verification error per group. A release with an unexplained gap between groups does not ship.
- Keep identity out of the engine. Ocelia returns vectors and clusters. Names and corrections are the host's.

## 3. A shared backbone couples every head

**Risk.** Every head reads the same features. A backbone change therefore changes every output, and a host must re-index its whole library at once. Face detection also wants more resolution than a global embedding. Small faces in a group photo vanish at the embedding's input size.

**Mitigation.**

- Version the backbone and the heads together as one lineage. A backbone change is a new lineage, and the docs say plainly that it re-indexes everything.
- Change the backbone rarely. Improve heads within a lineage where the features allow.
- Measure small-face recall at the embedding's input size early, before the backbone is fixed. If it fails, add tiling or a second higher-resolution pass for faces, and price its latency and energy.
- Give hosts a cutover procedure: build the new generation beside the old one and switch atomically ([runtime-and-pipelines.md](runtime-and-pipelines.md#generation-cutover)).

## 4. Multi-task interference

**Risk.** Training heads jointly can trade one head's quality for another's. A gain in face recall can cost retrieval quality in one language, and an average hides it.

**Mitigation.**

- Gate every head on its own metrics in every release. Compare each head with the previous release and with a single-task baseline.
- A head that regresses beyond its interval blocks the release, whatever the others gained.
- Freeze the backbone when training a new head, unless the release is a new lineage.

## 5. Bit-exact known answers on CPU int8 are not guaranteed across x86 and ARM

**Risk.** Integer kernels, accumulation order, SIMD paths and runtime versions differ between architectures. A device may not reproduce the known answer byte for byte. Hosts that share vectors between devices would then compare incomparable numbers.

**Mitigation.**

- Promise bit-exact answers only on the deterministic CPU path, and only after it is measured on each architecture.
- Pin the runtime version, thread count and kernels in the release.
- `conformance_check` reports exact, within tolerance, or failed. Hosts treat anything other than exact as non-shareable.
- Test on real x86 and ARM machines in CI and on a bench. Publish which devices matched.

## 6. Compute: distilling is feasible, pretraining is not

**Risk.** Pretraining an image–text model from scratch needs data and compute this project does not have.

**Mitigation.**

- Distil from a teacher whose weight licence is permissive (no non-commercial, research-only, no-derivatives or use-restricted terms). Students start from random weights. No released weight starts from a teacher's, because most teachers were trained on data that would fail the licence rules.
- Record each teacher, its weight licence and its own training data in the manifest. The teacher's data is recorded, not gated. The student's data is gated.
- Size every experiment to a budget stated in its log entry before it runs.

## 7. LLM-written ML code fails silently

**Risk.** Much of the code will be written with coding agents. ML bugs rarely crash. Train/test leakage, preprocessing skew between training and inference, and metric bugs all produce plausible numbers.

**Mitigation.**

- One preprocessing implementation, `ocelia-preprocess`, used by training through Python bindings and by inference in Rust. Its output is hashed in the known answers.
- Metric code tested against hand-computed fixtures, including ties and empty sets.
- Dataset splits fixed by hash and recorded. A test refuses overlap between training and evaluation sets.
- Documented experiments in `experiments/`. Each states its hypothesis first, and one that lost is kept.
- A sealed held-out set, used once per release decision.

## 8. The multilingual text tower dominates the download

**Risk.** A core download budget of about 150 MB must hold the backbone, every head and a text tower. A multilingual vocabulary and its embedding table can take most of that.

**Mitigation.**

- Measure the size of each component first, and publish it per release.
- Compare a multilingual dual encoder with an English encoder plus a distilled multilingual text tower ([research-brief.md](research-brief.md)).
- Try vocabulary pruning, shared embeddings and int8 for the text tower.
- Exceed the budget only through a recorded decision, never quietly.

## 9. Adopters need stability

**Risk.** Hosts store Ocelia outputs for years. A silent change to an output, a manifest field or an API breaks their data.

**Mitigation.**

- Semver for crates and packages. Before 1.0, every minor version may break, and the changelog says how.
- A versioned manifest schema. A reader refuses a schema version it does not know.
- Outputs are bound to a release. A changed output is a new release, never a patch to an old one.
- Publish the manifest schema and known answers so a host can test an upgrade before shipping it.

## 10. Data collection law and terms

**Risk.** EU text and data mining rules let rights holders opt out of mining, by machine-readable means. Teacher models may also come with terms of service that forbid using their outputs to train other models.

**Mitigation.**

- Check and record TDM opt-outs (for example `robots.txt`, TDM reservation headers and metadata) for every collected source. Respect them.
- Read each teacher's terms of service, not only its weight licence, before distilling. Record the check in the manifest.
- Prefer datasets whose publisher has already settled these questions under a permitted licence.
