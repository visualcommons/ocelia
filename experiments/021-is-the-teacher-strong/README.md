<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 021: Is the averaged teacher strong by more than one measure?

## Context

**Question.** Does the averaged teacher beat So400m in a large library, and when finding the text for a photo?

The small models now copy the averaged teacher, half of which is MEXMA-SigLIP 2. The data that model was trained on is undisclosed. The maintainer accepts that only if more than one number shows that it is strong and that its texts and photos fit together. It won two tests so far: full descriptions among 2,433 web photos (experiment 016) and short queries on phone photos (experiment 017). Both search a small library, from text to photo. This experiment adds two tests that could turn out differently.

**Hypothesis.** The averaged teacher beats So400m on both new tests as well, and no language falls clearly on either.

## Method

1. Large library: search the 2,433 reporting photos among 100,000 PD12M photos, then among all of them, as in experiment 012. Both models search the same other photos. Any that nearly equals a test photo for either model is left out.
2. Photo to text: for each reporting photo, take the nearest of all descriptions in one language. It is right if it was written for that photo.
3. Use full-length vectors, so that only the models differ.

**Metric.** nDCG@10 in the large library, and the share of photos whose nearest text is their own. Both per language, with paired differences.

**Success.** The mean over 12 languages rises in all three tables, and no locale has an interval wholly below zero in any of them.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA

Data:

- [PD12M photos, public domain or CC0](https://huggingface.co/datasets/Spawning/PD12M), CDLA-Permissive-2.0, revision `867988b01138`
- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/021-is-the-teacher-strong/run.py` with seed 1.
