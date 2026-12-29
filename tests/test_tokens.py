import pytest
from hypothesis import given
from hypothesis import strategies as st

from harfidel import ethiopic_to_int, sentences, tokenize, words


@given(st.text())
def test_tokens_cover_the_text_exactly(text):
    position = 0
    for token in tokenize(text):
        assert text[token.start : token.end] == token.text
        assert text[position : token.start].strip() == ""
        position = token.end
    assert text[position:].strip() == ""


@given(st.text(alphabet="ሰላ ።!?.\n»)أب1፡:"))
def test_sentences_lose_nothing_but_spaces(text):
    assert "".join("".join(sentences(text)).split()) == "".join(text.split())


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("ሰላም፡ለዓለም።", ["ሰላም", "ለዓለም"]),
        ("ት/ቤት በ2019 ዓ.ም.", ["ት/ቤት", "በ", "ዓ.ም."]),
        ("ወንድ/ሴት", ["ወንድ", "ሴት"]),
        ("ነው.አለ", ["ነው", "አለ"]),
        ("AIን", ["AI", "ን"]),
        ("ذَهَبَ أحمد، ثم رجع.", ["ذَهَبَ", "أحمد", "ثم", "رجع"]),
        ("جمـيل", ["جمـيل"]),
        ("café", ["café"]),
    ],
)
def test_words(text, expected):
    assert words(text) == expected


def test_kinds():
    text = "٣٫٥ 1,000 ፳፻፲፱ https://example.com/a. me@example.com"
    assert [(token.text, token.kind) for token in tokenize(text)] == [
        ("٣٫٥", "number"),
        ("1,000", "number"),
        ("፳፻፲፱", "number"),
        ("https://example.com/a", "link"),
        (".", "punct"),
        ("me@example.com", "link"),
    ]


def test_scripts():
    assert [token.script for token in tokenize("ሰላም سلام peace")] == [
        "ethiopic",
        "arabic",
        "other",
    ]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("ሰላም። ደህና ነህ?", ["ሰላም።", "ደህና ነህ?"]),
        ("ሰላም፡፡ እሺ", ["ሰላም፡፡", "እሺ"]),
        ("هل أنت بخير؟ نعم!", ["هل أنت بخير؟", "نعم!"]),
        ("«ደህና ነህ?» አለ።", ["«ደህና ነህ?»", "አለ።"]),
        ("ዋጋው 3.5 ነው. እሺ", ["ዋጋው 3.5 ነው.", "እሺ"]),
        ("በ2019 ዓ.ም ተከፈተ።", ["በ2019 ዓ.ም ተከፈተ።"]),
        ("ርዕስ\n\nጽሑፍ", ["ርዕስ", "ጽሑፍ"]),
        ("ምን?!", ["ምን?!"]),
        ("", []),
    ],
)
def test_sentences(text, expected):
    assert sentences(text) == expected


@pytest.mark.parametrize(
    ("numeral", "value"),
    [
        ("፩", 1), ("፲", 10), ("፻", 100), ("፳፻፲፱", 2019), ("፼", 10_000),
        ("፸፰፻፩፼፺፪", 78_010_092), ("፼፼", 100_000_000),
    ],
)  # fmt: skip
def test_ethiopic_numerals(numeral, value):
    assert ethiopic_to_int(numeral) == value


def test_not_a_numeral():
    with pytest.raises(ValueError):
        ethiopic_to_int("ሰላም")
