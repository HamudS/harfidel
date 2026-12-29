"""The Ethiopic letters, laid out the way they are taught: rows of consonants, orders of vowels.

Unicode follows the same layout. Each row starts at a multiple of eight and holds the seven
vowel orders, then one extra form, so a letter's position tells its consonant and its vowel.
"""

from dataclasses import dataclass
from typing import NamedTuple


@dataclass(frozen=True)
class Consonant:
    """One consonant, in the exact scheme, in plain letters, and as typed on a keyboard."""

    exact: str
    simple: str
    typed: tuple[str, ...]


# First letter of the row: exact, simple, and the keys that type it. The first key is the main one.
ROWS: dict[str, Consonant] = {
    "ሀ": Consonant("h", "h", ("h",)),
    "ለ": Consonant("l", "l", ("l", "L")),
    "ሐ": Consonant("ḥ", "h", ("H",)),
    "መ": Consonant("m", "m", ("m", "M")),
    "ሠ": Consonant("ś", "s", ("`s", "s2")),
    "ረ": Consonant("r", "r", ("r", "R")),
    "ሰ": Consonant("s", "s", ("s",)),
    "ሸ": Consonant("š", "sh", ("x",)),
    "ቀ": Consonant("q", "k'", ("q",)),
    "ቐ": Consonant("q̱", "k'", ("Q",)),
    "በ": Consonant("b", "b", ("b", "B")),
    "ቨ": Consonant("v", "v", ("v", "V")),
    "ተ": Consonant("t", "t", ("t",)),
    "ቸ": Consonant("č", "ch", ("c",)),
    "ኀ": Consonant("ḫ", "h", ("`h", "h2")),
    "ነ": Consonant("n", "n", ("n",)),
    "ኘ": Consonant("ñ", "ny", ("N",)),
    "አ": Consonant("ʾ", "'", ()),
    "ከ": Consonant("k", "k", ("k",)),
    "ኸ": Consonant("x", "h", ("K",)),
    "ወ": Consonant("w", "w", ("w",)),
    "ዐ": Consonant("ʿ", "'", ()),
    "ዘ": Consonant("z", "z", ("z",)),
    "ዠ": Consonant("ž", "zh", ("Z",)),
    "የ": Consonant("y", "y", ("y", "Y")),
    "ደ": Consonant("d", "d", ("d",)),
    "ዸ": Consonant("ḏ", "d", ("D",)),
    "ጀ": Consonant("ǧ", "j", ("j", "J")),
    "ገ": Consonant("g", "g", ("g",)),
    "ጘ": Consonant("ŋ", "ng", ("G",)),
    "ጠ": Consonant("ṭ", "t'", ("T",)),
    "ጨ": Consonant("č̣", "ch'", ("C",)),
    "ጰ": Consonant("p̣", "p'", ("P",)),
    "ጸ": Consonant("ṣ", "ts'", ("S",)),
    "ፀ": Consonant("ḍ", "ts'", ("`S", "S2")),
    "ፈ": Consonant("f", "f", ("f", "F")),
    "ፐ": Consonant("p", "p", ("p",)),
}

# Rows of rounded consonants, which exist in five of the seven orders.
ROUNDED: dict[str, str] = {"ቈ": "ቀ", "ቘ": "ቐ", "ኈ": "ኀ", "ኰ": "ከ", "ዀ": "ኸ", "ጐ": "ገ"}
ROUNDED_ORDERS = (0, 2, 3, 4, 5)

VOWELS_EXACT = ("ä", "u", "i", "a", "e", "ə", "o")
VOWELS_SIMPLE = ("e", "u", "i", "a", "e", "i", "o")
SIXTH = 5  # the order that is written the same with a short vowel or with none

# The eighth form of these rows is not a rounded "wa".
OA_FORMS = "ሇቇኇኯዏዯጏፇ"
YA_FORMS = {"ፘ": "ረ", "ፙ": "መ", "ፚ": "ፈ"}
IRREGULAR_A = "ኧ"


class Syllable(NamedTuple):
    """A letter taken apart. ``kind`` is "", "w", "oa", "ya" or "irregular"."""

    row: str
    order: int
    kind: str = ""


def _build() -> dict[str, Syllable]:
    table: dict[str, Syllable] = {}
    for row in ROWS:
        for order in range(7):
            table[chr(ord(row) + order)] = Syllable(row, order)
        eighth = chr(ord(row) + 7)
        if eighth in OA_FORMS:
            table[eighth] = Syllable(row, 3, "oa")
        elif eighth == IRREGULAR_A:
            table[eighth] = Syllable(row, 0, "irregular")
        elif eighth.isalpha():
            table[eighth] = Syllable(row, 3, "w")
    for start, row in ROUNDED.items():
        for order in ROUNDED_ORDERS:
            table[chr(ord(start) + order)] = Syllable(row, order, "w")
    for letter, row in YA_FORMS.items():
        table[letter] = Syllable(row, 3, "ya")
    return table


SYLLABLES: dict[str, Syllable] = _build()
LETTERS: dict[Syllable, str] = {syllable: letter for letter, syllable in SYLLABLES.items()}
