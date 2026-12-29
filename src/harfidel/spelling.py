"""Bring spelling variants of the same word together."""

import re
from collections.abc import Callable, Iterable

from ._fidel import LETTERS, ROWS, Syllable
from .cleaning import clean, settle, strip_marks


def _swap(table: dict[str, str]) -> Callable[[str], str]:
    codes = str.maketrans(table)
    return lambda text: text.translate(codes)


def _fold_row(source: str, target: str) -> dict[str, str]:
    """Map every order of one row to the same order of another."""
    return {
        letter: LETTERS[Syllable(target, order, kind)]
        for (row, order, kind), letter in LETTERS.items()
        if row == source and kind in ("", "w") and Syllable(target, order, kind) in LETTERS
    }


_H = {
    **_fold_row("ሐ", "ሀ"),
    **_fold_row("ኀ", "ሀ"),
    **_fold_row("ኸ", "ሀ"),
    **{"ሃ": "ሀ", "ሓ": "ሀ", "ኃ": "ሀ", "ኻ": "ሀ", "ሗ": "ኋ", "ዃ": "ኋ"},
}
del _H["ኸ"]  # the one h that is said "hä", so it is a different sound
_GLOTTAL = {**_fold_row("ዐ", "አ"), "ኣ": "አ", "ዓ": "አ"}
_ROUNDED = {
    **{"ቈ": "ቆ", "ኰ": "ኮ", "ጐ": "ጎ", "ኈ": "ሆ"},
    **{"ቍ": "ቁ", "ኵ": "ኩ", "ጕ": "ጉ", "ኍ": "ሁ"},
}

_WA = {LETTERS[Syllable(row, 1)]: LETTERS.get(Syllable(row, 3, "w")) for row in ROWS}
_WA["ሁ"] = "ኋ"
_SPELLED_WA = re.compile(f"([{''.join(u for u, wa in _WA.items() if wa)}])ዋ")


def _join_wa(text: str) -> str:
    return _SPELLED_WA.sub(lambda match: _WA[match.group(1)] or match.group(), text)


_DIGITS = {
    **{chr(0x0660 + value): str(value) for value in range(10)},
    **{chr(0x06F0 + value): str(value) for value in range(10)},
}

_RULES: dict[str, tuple[str, Callable[[str], str]]] = {
    "marks": ("كَتَبَ → كتب", strip_marks),
    "stretch": ("هـ → ه", _swap({"\u0640": ""})),
    "alef": ("أ إ آ ٱ → ا", _swap(dict.fromkeys("أإآٱ", "ا"))),
    "teh-marbuta": ("ة → ه", _swap({"ة": "ه"})),
    "alef-maksura": ("ى → ي", _swap({"ى": "ي"})),
    "keyboard": ("ک ی → ك ي", _swap({"ک": "ك", "ی": "ي", "ھ": "ه", "ہ": "ه"})),
    "h": ("ሐ ኀ ሃ → ሀ", _swap(_H)),
    "s": ("ሠ → ሰ", _swap(_fold_row("ሠ", "ሰ"))),
    "glottal": ("ዐ ዓ ኣ → አ", _swap(_GLOTTAL)),
    "ts": ("ፀ → ጸ", _swap(_fold_row("ፀ", "ጸ"))),
    "rounded": ("ጐ ኰ ቈ → ጎ ኮ ቆ", _swap(_ROUNDED)),
    "wa": ("ቱዋ → ቷ", _join_wa),
    "digits": ("٢٠٢٦ → 2026", _swap(_DIGITS)),
}

RULES: dict[str, str] = {name: example for name, (example, _) in _RULES.items()}
"""Every rule :func:`normalize` applies, in order, with an example."""


def normalize(text: str, *, skip: Iterable[str] = ()) -> str:
    """Give spelling variants of a word one spelling, for search, counting and comparison.

    ``ፀሐይ`` and ``ጸሀይ`` both become ``ጸሀይ``. The result is a key and not correct spelling:
    don't show it to readers. Name rules from :data:`RULES` in ``skip`` to leave them out.
    """
    skipped = {skip} if isinstance(skip, str) else set(skip)
    unknown = skipped - _RULES.keys()
    if unknown:
        raise ValueError(f"unknown rule: {', '.join(sorted(unknown))}")
    rules = [apply for name, (_, apply) in _RULES.items() if name not in skipped]

    def step(text: str) -> str:
        text = clean(text)
        for apply in rules:
            text = apply(text)
        return text

    return settle(step, text)
