# ocelia-runtime

`ocelia-runtime` is the runtime crate that loads released ONNX weights and runs the backbone and its heads of [Ocelia](https://github.com/visualcommons/ocelia).

Ocelia is an on-device vision and semantic-search engine for photo libraries. It is one shared backbone with heads for image–text embedding (with a multilingual text tower), face detection, face embedding, quality and sensitivity, plus pure functions for ranking, fusion, face clustering, near-duplicate grouping and best-of-group selection. It is stateless: the host supplies decoded frames and stores the outputs. Code and released weights are Apache-2.0.

**Status: this 0.0.0 release only reserves the name.** It has no API, and nothing is built yet. Follow the repository for the design and the first real release.

Licence: Apache-2.0.
