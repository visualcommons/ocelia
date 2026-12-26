import json
from collections import Counter

import pytest

from ocelia import corpus, data


def test_sentences_lose_their_stock_opening():
    caption = "In this image I can see a red car on a road. There are two dogs near it. Nice."
    assert corpus.sentences(caption) == ["A red car on a road", "Two dogs near it"]


def test_every_locale_gets_the_same_share():
    counts = Counter(loc for i in range(11) for loc in corpus.locales_for(i, 3))
    assert set(counts.values()) == {3}


def test_no_evaluation_photo_is_used_for_training(monkeypatch, tmp_path):
    file = tmp_path / "narratives.jsonl"
    rows = [{"image_id": "seen", "caption": "a"}, {"image_id": "held", "caption": "b"}]
    file.write_text("\n".join(map(json.dumps, rows)))
    monkeypatch.setattr(data, "open_images_ids", lambda: {"held"})
    monkeypatch.setattr(data, "file", lambda name: file)
    assert list(corpus._narratives()) == ["a"]


@pytest.mark.parametrize("name", ["pd12m", "localized_narratives"])
def test_sources_are_pinned(name):
    assert len(data.sources()[name]["revision"]) in (40, 64)
