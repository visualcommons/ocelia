<!-- Generated from experiment.pkl by `mise run experiments`. -->

# 016: Can one photo space take each language's best text teacher?

## Context

**Question.** Can SigLIP 2's text model supply the languages where MEXMA-SigLIP 2 is weaker, while every language searches the same photo vectors?

In experiment 013 MEXMA-SigLIP 2 gained much in Hindi, Japanese and Chinese and lost a little in English, Spanish, Portuguese and Italian. A phone stores one vector per photo, so every language must search the same photo space. MEXMA-SigLIP 2 was built on SigLIP 2 So400m at 512 pixels. In the 13 weight tensors compared, its photo model differs from that one by 0.5% at most, so both text models may fit the same photos. If they do, each small text model can copy whichever teacher is better in its languages.

**Hypothesis.** Yes. With the best text teacher per language, no language is worse than So400m, the teacher used so far, and the mean stays at least as high as MEXMA-SigLIP 2's.

## Method

1. Take MEXMA-SigLIP 2's vectors of the test photos. Every search below uses these photos.
2. Search them with the captions' vectors from MEXMA-SigLIP 2, from SigLIP 2 So400m at 512 pixels, and with the average of the two.
3. For each language, pick the best of the three on the tuning photos. Score the pick on the reporting photos, which played no part in the choice.
4. Compare the photo vectors of the two models directly.

**Metric.** nDCG@10 per locale and its mean over 12 languages, with paired differences on the same queries.

**Success.** With the pick, no counted language is below So400m of experiment 001 with an interval wholly below zero, and the mean is no lower than MEXMA-SigLIP 2's.

Models:

- [google/siglip2-so400m-patch14-384](https://huggingface.co/google/siglip2-so400m-patch14-384), Apache-2.0, revision `e8e487298228`. Trained on WebLI, licences unknown
- [google/siglip2-so400m-patch16-512](https://huggingface.co/google/siglip2-so400m-patch16-512), Apache-2.0, revision `ceea1cba8130`. Trained on WebLI, licences unknown
- [visheratin/mexma-siglip2](https://huggingface.co/visheratin/mexma-siglip2), MIT, revision `0f9c76950b80`. Trained on undisclosed; built on SigLIP 2 and MEXMA

Data:

- [Crossmodal-3600 captions](https://google.github.io/crossmodal-3600/web-data/captions.zip), CC-BY-4.0, revision `7964f969d393`
- [Crossmodal-3600 images](https://open-images-dataset.s3.amazonaws.com/crossmodal-3600/images.tgz), CC-BY-2.0, revision `ba57c58d7f7a`

## Results

Not run yet.

## Reproduce

`uv run --project python --group lab python experiments/016-two-text-teachers/run.py` with seed 1.
