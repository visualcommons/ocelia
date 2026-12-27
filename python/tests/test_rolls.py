from ocelia import rolls


def row(**changes):
    return {"licensename": "Attribution License", "marker": "0", "capturedevice": ""} | changes


def test_only_open_photos_are_used():
    assert rolls.usable(row())
    assert not rolls.usable(row(marker="1"))
    for licence in ("Attribution-ShareAlike License", "Attribution-NonCommercial License"):
        assert not rolls.usable(row(licensename=licence))


def test_phones_are_told_from_cameras():
    assert rolls.phone(row(capturedevice="Apple+iPhone+4S"))
    assert rolls.phone(row(capturedevice="SAMSUNG+GT-I9100"))
    assert not rolls.phone(row(capturedevice="Canon+EOS+5D+Mark+II"))
    assert not rolls.phone(row(capturedevice="SAMSUNG+NX100"))
