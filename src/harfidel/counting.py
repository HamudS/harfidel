"""Count words, with spelling variants counted together."""

from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass

from .cleaning import clean
from .spelling import normalize
from .tokens import words


@dataclass(frozen=True, slots=True)
class WordCount:
    """A word, how often it appears, and how often each spelling of it does."""

    word: str
    count: int
    spellings: dict[str, int]


def count_words(text: str, *, group: bool = True, skip: Iterable[str] = ()) -> list[WordCount]:
    """Count the words in a text, most frequent first.

    Spellings that :func:`~harfidel.normalize` brings together share one count, shown under
    the most common of them. ``skip`` names rules to leave out, and ``group=False`` counts
    every spelling on its own.
    """
    skip = [skip] if isinstance(skip, str) else list(skip)
    groups: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for word in words(clean(text)):
        key = normalize(word, skip=skip).casefold() if group else word
        groups[key][word] += 1
    counts = [
        WordCount(spellings.most_common(1)[0][0], spellings.total(), dict(spellings.most_common()))
        for spellings in groups.values()
    ]
    return sorted(counts, key=lambda entry: -entry.count)
