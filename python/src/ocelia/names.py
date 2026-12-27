"""Short names of things in every language, from Wikidata."""

import json

import opencc

from ocelia import corpus, data

FILE = corpus.FOLDER / "wikidata" / "names.jsonl"
# Locale -> Wikidata's language codes, best first.
CODES = {
    **{locale: [locale] for locale in data.LOCALES},
    "pt": ["pt", "pt-br"],
    "zh-Hans": ["zh-hans", "zh-cn", "zh"],
    "zh-Hant": ["zh-hant", "zh-tw", "zh-hk"],
}


def usable(name: str) -> bool:
    return len(name) <= 40 and len(name.split()) <= 4 and not any(c.isdigit() for c in name)


def pairs(path=FILE) -> dict[str, list[tuple[str, str]]]:
    """(English name, name) pairs per locale. A synonym points at the main English name.

    An English synonym is its own source, so that it gets its own target.
    """
    simplify = opencc.OpenCC("t2s").convert
    out = {locale: {} for locale in data.LOCALES}
    with path.open() as lines:
        for line in lines:
            names = json.loads(line)["names"]
            main = names.get("en", [""])[0]
            if not main or not usable(main) or main.startswith("list of "):
                continue
            for locale, codes in CODES.items():
                for name in (n for code in codes for n in names.get(code, []) if usable(n)):
                    if locale == "zh-Hans":  # The plain "zh" names mix both scripts.
                        name = simplify(name)
                    source = name if locale == "en" else main
                    out[locale][source, name] = None
    return {locale: list(found) for locale, found in out.items()}


def mixed(texts: list, names: list, share: float) -> list:
    """The texts plus names, repeated until names are about `share` of the total."""
    wanted = round(len(texts) * share / (1 - share))
    return texts + names * max(1, round(wanted / len(names)))
