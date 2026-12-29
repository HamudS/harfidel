import unicodedata

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from harfidel import to_ethiopic, to_latin

MAIN_BLOCK = [chr(code) for code in range(0x1200, 0x135B) if chr(code).isalpha()]


def test_every_letter_has_its_own_exact_form():
    forms = {letter: to_latin(letter, "exact") for letter in MAIN_BLOCK}
    assert all(unicodedata.name(form[0]).startswith(("LATIN", "MODIFIER")) for form in
               forms.values())  # fmt: skip
    assert len(set(forms.values())) == len(MAIN_BLOCK)
    for letter, form in forms.items():
        assert to_ethiopic(form) == letter


def test_every_pair_of_letters_survives_the_round_trip():
    for first in MAIN_BLOCK:
        text = "".join(first + second for second in MAIN_BLOCK)
        assert to_ethiopic(to_latin(text, "exact")) == text


@settings(max_examples=1000)
@given(st.text())
def test_any_text_survives_the_round_trip(text):
    assert to_ethiopic(to_latin(text, "exact")) == text


@settings(max_examples=1000)
@given(
    st.text(alphabet=[*MAIN_BLOCK, *"aäeəoʷʾɛs‹› '1።፡፳", "\u0301", "\u0323", "\u135f", "\u212a"])
)
def test_awkward_text_survives_the_round_trip(text):
    assert to_ethiopic(to_latin(text, "exact")) == text


@pytest.mark.parametrize(
    ("ethiopic", "exact"),
    [
        ("ሰላም", "sälamə"),
        ("ፀሐይ", "ḍäḥäyə"),
        ("ጸሀይ", "ṣähäyə"),
        ("ቋንቋ", "qʷanəqʷa"),
        ("ዓለም", "ʿalämə"),
        ("AI ነው።", "‹AI› näwə።"),
    ],
)
def test_exact(ethiopic, exact):
    assert to_latin(ethiopic, "exact") == unicodedata.normalize("NFC", exact)


def test_exact_reads_decomposed_letters():
    assert to_ethiopic(unicodedata.normalize("NFD", "ḍäḥäyə")) == "ፀሐይ"


@pytest.mark.parametrize(
    ("ethiopic", "simple"),
    [
        ("ሰላም", "selam"),
        ("ትምህርት", "timhirt"),
        ("መጽሐፍ", "mets'haf"),
        ("መንግሥት", "mengist"),
        ("ትግርኛ", "tigrinya"),
        ("ትክክል", "tikikil"),
        ("ሕዝብ", "hizb"),
        ("ነብር", "nebir"),
        ("ሀገር", "hager"),
        ("አዲስ አበባ", "adis abeba"),
        ("ቋንቋ", "k'wank'wa"),
        ("ረቡዕ", "rebu"),
        ("AIን", "AIn"),
        ("በ፳፻፲፱ ዓ.ም ነው።", "be2019 a.m new."),
        ("مرحبا hello", "مرحبا hello"),
    ],
)
def test_simple(ethiopic, simple):
    assert to_latin(ethiopic) == simple


def test_simple_loses_which_letter_was_used():
    assert to_latin("ፀሐይ") == to_latin("ጸሀይ") == "ts'ehay"


@pytest.mark.parametrize(
    ("keys", "ethiopic"),
    [
        ("selam lehulu", "ሰላም ለሁሉ"),
        ("amarNa", "አማርኛ"),
        ("tmhrt bEt", "ትምህርት ቤት"),
        ("qWanqWa", "ቋንቋ"),
        ("`alem", "ዓለም"),
        ("`SeHey", "ፀሐይ"),
        ("m'a", "ምአ"),
        ("‹AI› new", "AI ነው"),
        ("bWa bW kW kWe", "ቧ ቧ ኵ ኰ"),
    ],
)
def test_typed(keys, ethiopic):
    assert to_ethiopic(keys, "typed") == ethiopic


def test_unknown_styles_are_refused():
    with pytest.raises(ValueError, match="style"):
        to_latin("ሰላም", "fancy")
    with pytest.raises(ValueError, match="style"):
        to_ethiopic("selam", "simple")
