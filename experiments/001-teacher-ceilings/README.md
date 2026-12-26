<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 001: How well do permissive teachers search photos in 12 languages?

## Context

**Question.** Which permissively licensed image–text model should teach Ocelia's search, and how good is it in each required language?

Ocelia will train small models to copy a larger one, the teacher. A student rarely beats its teacher, so the teacher's score is a ceiling. Nothing in this project has been measured yet, so this is also the first test of the measuring tools.

**Hypothesis.** The larger SigLIP 2 models lead on the mean, as their paper reports. The gap between a model's best and worst language is larger than the gap between SigLIP 2 B/16 and L/16.

## Method

1. Take 3,600 photos that people described separately in each language, without translating.
2. Turn every photo and every description into a vector with each model, unmodified. Ocelia's own preprocessing prepares the photos.
3. Use each description as a search query. The one right answer is the photo it describes.
4. Score on two thirds of the photos. The other third is set aside for tuning later experiments. The split is fixed by a hash of the photo's id.
5. Check the tools: repeat Recall@1 over all photos and 36 languages, and compare it with the figures the SigLIP 2 authors published.

**Metric.** nDCG@10 per language, then the mean over languages with equal weight. Recall@k and MRR are reported beside it.

**Success.** Our Recall@1 is within 0.01 of the published figure for every model that has one. The hypothesis holds if the best-to-worst language gap exceeds the B/16 to L/16 gap for each SigLIP 2 model.

Models:

- [google/siglip2-base-patch32-256](https://huggingface.co/google/siglip2-base-patch32-256), Apache-2.0, revision `94dffa8cb117`. Trained on WebLI, licences unknown
- [google/siglip2-base-patch16-256](https://huggingface.co/google/siglip2-base-patch16-256), Apache-2.0, revision `3f9f96cb90da`. Trained on WebLI, licences unknown
- [google/siglip2-large-patch16-256](https://huggingface.co/google/siglip2-large-patch16-256), Apache-2.0, revision `787800c8990e`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip-base-patch16-256-multilingual](https://huggingface.co/google/siglip-base-patch16-256-multilingual), Apache-2.0, revision `8952a4eafcde`. Trained on WebLI, licences unknown
- [laion/CLIP-ViT-B-32-xlm-roberta-base-laion5B-s13B-b90k](https://huggingface.co/laion/CLIP-ViT-B-32-xlm-roberta-base-laion5B-s13B-b90k), MIT, revision `506d40eb551f`. Trained on LAION-5B, licences unknown

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/001-teacher-ceilings/run.py` with seed 1.
