"""Split text into words, numbers, punctuation and sentences."""

import re
from dataclasses import dataclass
from typing import Literal

from .cleaning import ARABIC_LETTERS, ARABIC_MARKS, ETHIOPIC_LETTERS

Kind = Literal["word", "number", "link", "punct"]
Script = Literal["arabic", "ethiopic", "other"]

_E = f"[{ETHIOPIC_LETTERS}]"
_TOKEN = re.compile(
    rf"""
      (?P<link>    (?:https?://|www\.)[^\s<>"«»።፣፤،؛؟]*[^\s<>"«»።፣፤،؛؟.,!?:;)\]'’]
                 | [\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+ )
    | (?P<ethiopic>{_E}(?:/{_E})*/{_E}+                    # ዓ/ም  ት/ቤት
                 | {_E}(?:\.{_E})+(?!{_E})\.?              # እ.ኤ.አ.
                 | {_E}[{ETHIOPIC_LETTERS}\u135d-\u135f]* )
    | (?P<number>  \d+(?:[.,٫٬]\d+)* | [፩-፼]+ )
    | (?P<arabic>  [{ARABIC_LETTERS}][{ARABIC_LETTERS}{ARABIC_MARKS}\u0640\u0653-\u0655\u200c\u200d]* )
    | (?P<other>   (?:(?![{ETHIOPIC_LETTERS}{ARABIC_LETTERS}\u0640፩-፼])[^\W\d_][\u0300-\u036f]*)+ )
    | (?P<punct>   ፡\ ?፡ | :: | \.{{2,}} | \S )
    """,  # noqa: E501
    re.VERBOSE,
)


@dataclass(frozen=True, slots=True)
class Token:
    """A piece of text and where it stands: ``text == source[start:end]``."""

    text: str
    kind: Kind
    script: Script
    start: int
    end: int


def tokenize(text: str) -> list[Token]:
    """Split text into tokens. Everything but spaces ends up in exactly one of them.

    Amharic abbreviations such as ``ዓ.ም.`` and ``ት/ቤት`` stay whole. A word that changes
    script, such as ``AIን``, is split where it changes.
    """
    tokens = []
    for match in _TOKEN.finditer(text):
        group = match.lastgroup
        kind: Kind = "word"
        script: Script = "other"
        if group == "arabic":
            script = "arabic"
        elif group == "ethiopic":
            script = "ethiopic"
        elif group == "number":
            kind = "number"
        elif group == "link":
            kind = "link"
        elif group == "punct":
            kind = "punct"
        tokens.append(Token(match.group(), kind, script, match.start(), match.end()))
    return tokens


def words(text: str) -> list[str]:
    """Return only the words, in order."""
    return [token.text for token in tokenize(text) if token.kind == "word"]


_ENDS = {"።", "፡፡", "፡ ፡", "::", "፧", "؟", "?", "!", "…", "۔"}
_CLOSERS = set("»›\"'”’)]") | _ENDS


def sentences(text: str) -> list[str]:
    """Split text into sentences, in Arabic, Amharic or both.

    A full stop ends a sentence only before a space, so ``3.5`` and ``ዓ.ም`` are safe.
    A blank line always ends one.
    """
    tokens = tokenize(text)
    found: list[str] = []
    start = 0
    for index, token in enumerate(tokens):
        following = tokens[index + 1] if index + 1 < len(tokens) else None
        gap = text[token.end : following.start] if following else ""
        blank_line = gap.count("\n") > 1
        dot = token.text.startswith(".") and (following is None or gap != "")
        ends = token.kind == "punct" and (token.text in _ENDS or dot)
        if not ends and token.kind == "punct" and token.text in _CLOSERS and index:
            before = tokens[index - 1]
            ends = before.end == token.start and (before.text in _ENDS or before.text == ".")
        if following and ends and gap == "" and following.text in _CLOSERS:
            continue
        if ends or blank_line or following is None:
            found.append(text[start : token.end].strip())
            start = token.end
    return found
