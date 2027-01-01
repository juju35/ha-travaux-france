"""The translations: the same keys everywhere, and really translated."""

import json
from pathlib import Path

FOLDER = Path(__file__).parents[1] / "custom_components" / "travaux_france"
LANGUAGES = [
    "bg",
    "cs",
    "da",
    "de",
    "el",
    "en",
    "es",
    "fr",
    "hu",
    "it",
    "lv",
    "nl",
    "pl",
    "pt",
    "ro",
    "ru",
    "sk",
    "sl",
    "sr",
    "sr-Latn",
    "sv",
    "uk",
]


def _flat(node: dict, path: str = "") -> dict[str, str]:
    flat = {}
    for key, value in node.items():
        flat |= _flat(value, f"{path}{key}.") if isinstance(value, dict) else {f"{path}{key}": value}
    return flat


def _read(language: str) -> dict[str, str]:
    return _flat(json.loads((FOLDER / "translations" / f"{language}.json").read_text(encoding="utf-8")))


def test_every_language_has_every_text() -> None:
    assert sorted(path.stem for path in (FOLDER / "translations").glob("*.json")) == sorted(LANGUAGES)
    english = _read("en")
    for language in LANGUAGES:
        texts = _read(language)
        assert texts.keys() == english.keys(), language
        for key, text in texts.items():
            # The same placeholders, or Home Assistant shows the text with its braces.
            assert text.count("{") == english[key].count("{"), f"{language} {key}"
        if language != "en":
            same = [key for key, text in texts.items() if text == english[key]]
            assert len(same) <= len(english) / 3, f"{language} is left in English: {same}"


def test_the_version_is_the_same_everywhere() -> None:
    manifest = json.loads((FOLDER / "manifest.json").read_text(encoding="utf-8"))
    assert f'VERSION: Final = "{manifest["version"]}"' in (FOLDER / "const.py").read_text(encoding="utf-8")
    assert manifest["categories"]
