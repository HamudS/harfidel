"""Repair text without changing how any word is spelled."""

import re
import unicodedata
from collections.abc import Callable

ETHIOPIC_LETTERS = "\u1200-\u135a\u1380-\u138f\u2d80-\u2dde\uab01-\uab2e"
ARABIC_LETTERS = (
    "\u0620-\u063f\u0641-\u064a\u066e\u066f\u0671-\u06d3\u06d5\u06ee\u06ef\u06fa-\u06ff"
)

# Marks written above or below Arabic letters: short vowels, shadda, sukun and Quranic signs.
ARABIC_MARKS = (
    "\u0610-\u061a\u064b-\u0652\u0656-\u065f\u0670\u06d6-\u06dc\u06df-\u06e8\u06ea-\u06ed"
)

_INVISIBLE = re.compile("[\u00ad\u061c\u200b\u200e\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]")

# Arabic letters stored as fixed shapes, usually by copying from a PDF. The honorific
# phrases ﷺ, ﷻ and ﷽ are single signs on purpose, so they stay.
_FIXED_SHAPES = re.compile("[\ufb50-\ufdf9\ufdfc\ufe70-\ufefc]+")

_STRETCH = "\u0640"
_STRETCHED = re.compile(f"{_STRETCH}+")
_HIJRI = re.compile(f"(?<![{ARABIC_LETTERS}{ARABIC_MARKS}{_STRETCH}])ه{_STRETCH}+"
                    f"(?![{ARABIC_LETTERS}{ARABIC_MARKS}{_STRETCH}])")  # fmt: skip
_HIJRI_HOLD = "\ue000"

_SPACES = re.compile(r"[^\S\n]+")
_LETTER = f"[{ETHIOPIC_LETTERS}]"
_FULL_STOP = re.compile(f"፡ ?፡|(?<={_LETTER}) ?::")
_PREFACE = re.compile("፡ ?[-–—]")
_WORDSPACE = re.compile(f"(?<={_LETTER})(?:፡| ፡ )(?={_LETTER})")
_SPACE_BEFORE = re.compile(" +([።፣፤፥፦፧،؛؟])")


def _unshape(match: re.Match[str]) -> str:
    # A lone mark is stored on a space or a stretch, which is not part of the text.
    return "".join(
        shape[1:] if len(shape) > 1 and shape[0] in f" {_STRETCH}" else shape
        for shape in (unicodedata.normalize("NFKC", char) for char in match.group())
    )


def settle(step: Callable[[str], str], text: str) -> str:
    """Repeat a step until it changes nothing, since one repair can uncover another."""
    while (after := step(text)) != text:
        text = after
    return text


def clean(text: str) -> str:
    """Remove what copying, typing and old software leave behind.

    Words keep their spelling. What changes is invisible characters, stretched Arabic letters,
    letters stored as fixed shapes, extra spaces, and Ethiopic punctuation typed as two signs.
    """
    return settle(_clean_once, text)


def _clean_once(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _INVISIBLE.sub("", text)
    text = _FIXED_SHAPES.sub(_unshape, text)
    text = unicodedata.normalize("NFC", text)
    # هـ marks a Hijri year and is written with one stretch, so that one stays.
    text = text.replace(_HIJRI_HOLD, "")
    text = _HIJRI.sub(_HIJRI_HOLD, text)
    text = _STRETCHED.sub("", text).replace(_HIJRI_HOLD, f"ه{_STRETCH}")
    text = _SPACES.sub(" ", text)
    text = _FULL_STOP.sub("።", text)
    text = _PREFACE.sub("፦", text)
    text = _WORDSPACE.sub(" ", text)
    text = _SPACE_BEFORE.sub(r"\1", text)
    text = re.sub(" ?\n ?", "\n", text)
    return re.sub("\n{3,}", "\n\n", text).strip()


_MARKS = re.compile(f"[{ARABIC_MARKS}]")


def strip_marks(text: str) -> str:
    """Remove Arabic short vowels and other marks: ``كَتَبَ`` becomes ``كتب``."""
    return unicodedata.normalize("NFC", _MARKS.sub("", unicodedata.normalize("NFC", text)))
