import json

from ocelia import names


def test_names_point_at_the_english_name(tmp_path):
    path = tmp_path / "names.jsonl"
    things = [
        {"en": ["dog", "domestic dog"], "de": ["Hund", "Haushund"], "zh": ["狗", "家貓"]},
        {"en": ["list of dogs"], "de": ["Liste"]},
        {"en": ["2 dogs"], "de": ["Zwei"]},
        {"de": ["Ohne"]},
    ]
    path.write_text("\n".join(json.dumps({"names": thing}) for thing in things))
    got = names.pairs(path)
    assert got["en"] == [("dog", "dog"), ("domestic dog", "domestic dog")]
    assert got["de"] == [("dog", "Hund"), ("dog", "Haushund")]
    assert got["zh-Hans"] == [("dog", "狗"), ("dog", "家猫")]
    assert got["fr"] == []


def test_names_are_repeated_to_the_wanted_share():
    assert names.mixed(["text"] * 80, ["a", "b"], 0.2) == ["text"] * 80 + ["a", "b"] * 10
