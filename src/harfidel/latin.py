"""Convert between the Ethiopic script and Latin letters."""

import re
import unicodedata
from typing import Literal

from ._fidel import (
    IRREGULAR_A,
    LETTERS,
    ROWS,
    SIXTH,
    SYLLABLES,
    VOWELS_EXACT,
    VOWELS_SIMPLE,
    Syllable,
)
from .numerals import ETHIOPIC_NUMBER, ethiopic_to_int

LatinStyle = Literal["simple", "exact"]
EthiopicStyle = Literal["exact", "typed"]

_OPEN, _CLOSE = "‹", "›"


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


# --- Exact: one spelling for each letter, so it can be read back -------------------------------


def _exact(letter: str) -> str:
    row, order, kind = SYLLABLES[letter]
    consonant = ROWS[row].exact
    if letter == IRREGULAR_A:
        return _nfc(consonant + "ɛ")
    middle = {"": "", "w": "ʷ", "oa": "o", "ya": "y"}[kind]
    return _nfc(consonant + middle + VOWELS_EXACT[order])


_TO_EXACT = {letter: _exact(letter) for letter in SYLLABLES}
_FROM_EXACT = {latin: letter for letter, latin in _TO_EXACT.items()}
_EXACT_SYLLABLE = re.compile(
    "|".join(re.escape(latin) for latin in sorted(_FROM_EXACT, key=len, reverse=True))
)


def _is_latin(char: str) -> bool:
    """True for anything that could be mistaken for part of a converted letter."""
    return (
        char in "ʾʿʷ‹›"
        or unicodedata.category(char).startswith("M")
        or unicodedata.name(char, "").startswith(("LATIN", "KELVIN", "ANGSTROM"))
    )


def _to_exact(text: str) -> str:
    out: list[str] = []
    guarded: list[str] = []

    def close() -> None:
        if guarded:
            out.append(_OPEN + "".join(guarded).replace(_CLOSE, _CLOSE * 2) + _CLOSE)
            guarded.clear()

    for char in text:
        if char in _TO_EXACT:
            close()
            out.append(_TO_EXACT[char])
        elif _is_latin(char) and not "\u135d" <= char <= "\u135f":
            guarded.append(char)
        else:
            close()
            out.append(char)
    close()
    return "".join(out)


_GUARDED = re.compile(f"{_OPEN}((?:[^{_CLOSE}]|{_CLOSE}{{2}})*){_CLOSE}")
_LATIN_RUN = re.compile(r"[a-zʾʿʷɛəŋ\u00c0-\u024f\u0300-\u036f\u1e00-\u1eff]+")


def _from_exact(text: str) -> str:
    def run(match: re.Match[str]) -> str:
        return _EXACT_SYLLABLE.sub(lambda m: _FROM_EXACT[m.group()], _nfc(match.group()))

    return _LATIN_RUN.sub(run, text)


# --- Typed: plain keyboard input, after SERA -----------------------------------------------------

_CARRIERS = {
    **{"a": "አ", "e": "አ", "u": "ኡ", "i": "ኢ", "A": "ኣ", "E": "ኤ", "I": "እ", "o": "ኦ"},
    **{"`e": "ዐ", "`u": "ዑ", "`i": "ዒ", "`a": "ዓ", "`E": "ዔ", "`I": "ዕ", "`o": "ዖ"},
    "ea": IRREGULAR_A,
}
_TYPED_VOWELS = {"e": 0, "u": 1, "i": 2, "a": 3, "E": 4, "I": 5, "": 5, "o": 6}
_KEYS = {key: row for row, consonant in ROWS.items() for key in consonant.typed}


def _build_typed() -> dict[str, str]:
    table = dict(_CARRIERS)
    for key, row in _KEYS.items():
        for vowel, order in _TYPED_VOWELS.items():
            table[key + vowel] = LETTERS[Syllable(row, order)]
            rounded = LETTERS.get(Syllable(row, order, "w"))
            if rounded and vowel:
                table[f"{key}W{vowel}"] = rounded
        wa = LETTERS.get(Syllable(row, 3, "w"))
        if wa:
            # A bare W is the "wa" form, except where the row also has a rounded sixth order.
            table[key + "W"] = LETTERS.get(Syllable(row, SIXTH, "w"), wa)
    return table


_FROM_TYPED = _build_typed()
_TYPED_SYLLABLE = re.compile(
    "|".join(re.escape(keys) for keys in sorted(_FROM_TYPED, key=len, reverse=True))
)
_SEPARATOR = re.compile(r"(?<=[A-Za-z0-9])'(?=[A-Za-z`])")


def _from_typed(text: str) -> str:
    # The apostrophe only keeps two keys apart, as in m'a for ምአ.
    parts = _SEPARATOR.split(text)
    return "".join(
        _TYPED_SYLLABLE.sub(lambda match: _FROM_TYPED[match.group()], part) for part in parts
    )


# --- Simple: easy to read, cannot be reversed ----------------------------------------------------

_PUNCTUATION = str.maketrans({"፡": " ", "።": ".", "፣": ",", "፤": ";", "፥": ":", "፦": ":", "፧": "?"})
_ETHIOPIC_WORD = re.compile(f"[{''.join(SYLLABLES)}\u135d-\u135f]+")
_GLOTTAL = "አዐ"
# Rows whose first order is said with the "a" of the fourth. ኸ is not one of them.
_FIRST_ORDER_A = "ሀሐኀአዐ"
_SONORITY = {
    **dict.fromkeys("ወየ", 4),
    **dict.fromkeys("ረለ", 3),
    **dict.fromkeys("መነኘጘ", 2),
    **dict.fromkeys("ሀሐሠሰሸቨኀኸዘዠፈ", 1),
}
_SIBILANTS = "ሰሠሸጸፀ"


def _ends_easily(first: str, last: str) -> bool:
    """Whether a word can end in these two consonants with no vowel between them."""
    first_rank, last_rank = _SONORITY.get(first, 0), _SONORITY.get(last, 0)
    return first_rank > last_rank or (last in _SIBILANTS and first_rank <= 1 and first != last)


def _spoken_sixths(syllables: list[Syllable]) -> list[bool]:
    """Guess which letters are said with a vowel.

    A sixth-order letter is written the same with its short vowel or without it. The guess
    walks through the word and avoids three consonants in a row.
    """
    spoken: list[bool] = []
    last = len(syllables) - 1
    for index, (row, order, kind) in enumerate(syllables):
        if order != SIXTH or kind:
            spoken.append(True)
            continue
        if index == last and (index > 0 or row not in _GLOTTAL):
            if index and not spoken[-1] and not _ends_easily(syllables[-2].row, row):
                spoken[-1] = True
            spoken.append(False)
            continue
        doubled = index < last and syllables[index + 1].row == row
        spoken.append(index == 0 or row in _GLOTTAL or doubled or not spoken[-1])
    return spoken


def _simple_word(match: re.Match[str]) -> str:
    syllables = [SYLLABLES[char] for char in match.group() if char in SYLLABLES]
    out: list[str] = []
    for index, (syllable, spoken) in enumerate(
        zip(syllables, _spoken_sixths(syllables), strict=True)
    ):
        row, order, kind = syllable
        consonant = ROWS[row].simple
        if row in _GLOTTAL and (index == 0 or not spoken):
            consonant = ""
        glide = {"w": "w", "oa": "o", "ya": "y"}.get(kind, "")
        vowel = VOWELS_SIMPLE[order]
        if order == 0 and not kind and row in _FIRST_ORDER_A:
            vowel = "a"
        out.append(consonant + glide + (vowel if spoken else ""))
    return "".join(out)


# --- Public functions ----------------------------------------------------------------------------


def to_latin(text: str, style: LatinStyle = "simple") -> str:
    """Write Ethiopic letters in the Latin alphabet.

    ``"simple"`` is for reading: ``ሰላም`` becomes ``selam``. Letters that sound alike become the
    same, so it can't be reversed.

    ``"exact"`` is for storing: ``ሰላም`` becomes ``sälamə``, and :func:`to_ethiopic` gives back
    the same text. Latin letters that were already there are kept apart in ``‹ ›``.
    """
    if style == "exact":
        return _to_exact(text)
    if style == "simple":
        text = ETHIOPIC_NUMBER.sub(lambda match: str(ethiopic_to_int(match.group())), text)
        text = re.sub("፡[ ]?፡", "።", text)
        return _ETHIOPIC_WORD.sub(_simple_word, text).translate(_PUNCTUATION)
    raise ValueError(f"style must be 'simple' or 'exact', not {style!r}")


def to_ethiopic(text: str, style: EthiopicStyle = "exact") -> str:
    """Write Latin letters in the Ethiopic script.

    ``"exact"`` reads what :func:`to_latin` wrote with the same style.

    ``"typed"`` reads plain keyboard letters after the SERA convention: ``selam`` becomes
    ``ሰላም``. Capitals matter: ``t`` is ተ and ``T`` is ጠ.

    In both, text inside ``‹ ›`` is left as it is.
    """
    if style not in ("exact", "typed"):
        raise ValueError(f"style must be 'exact' or 'typed', not {style!r}")
    convert = _from_exact if style == "exact" else _from_typed
    out: list[str] = []
    position = 0
    for match in _GUARDED.finditer(text):
        out.append(convert(text[position : match.start()]))
        out.append(match.group(1).replace(_CLOSE * 2, _CLOSE))
        position = match.end()
    out.append(convert(text[position:]))
    return "".join(out)
