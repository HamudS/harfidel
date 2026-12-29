"""Tools for Arabic and Amharic text."""

from .cleaning import clean, strip_marks
from .counting import WordCount, count_words
from .latin import to_ethiopic, to_latin
from .numerals import ethiopic_to_int
from .spelling import RULES, normalize
from .tokens import Token, sentences, tokenize, words

__version__ = "0.1.0"

__all__ = [
    "RULES",
    "Token",
    "WordCount",
    "clean",
    "count_words",
    "ethiopic_to_int",
    "normalize",
    "sentences",
    "strip_marks",
    "to_ethiopic",
    "to_latin",
    "tokenize",
    "words",
]
