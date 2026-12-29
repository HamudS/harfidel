import pytest
from hypothesis import given
from hypothesis import strategies as st

from harfidel import clean, strip_marks


@pytest.mark.parametrize(
    ("messy", "tidy"),
    [
        ("ﻣﺮﺣﺒﺎ", "مرحبا"),
        ("ﻻ", "لا"),
        ("ﷲ", "الله"),
        ("كَتَبَ", "كَتَبَ"),
        ("جمـــيل", "جميل"),
        ("a\u200fb\u200b", "ab"),
        ("نعم ، شكرا", "نعم، شكرا"),
        ("ሰላም፡፡", "ሰላም።"),
        ("ሰላም ::", "ሰላም።"),
        ("ሰላም፡ለዓለም።", "ሰላም ለዓለም።"),
        ("ቃል ፡ ቃል", "ቃል ቃል"),
        ("ማስታወሻ፡- ነገ", "ማስታወሻ፦ ነገ"),
        ("  a \t b \r\n\n\n\n c ", "a b\n\nc"),
    ],
)
def test_clean(messy, tidy):
    assert clean(messy) == tidy


@pytest.mark.parametrize(
    "text", ["ﷺ", "﷽", "1447 هـ", "ስም፡ አበበ", "std::vector", "می\u200cروم", "👩\u200d🏫"]
)
def test_clean_leaves_alone(text):
    assert clean(text) == text


def test_marks_stored_as_fixed_shapes_bring_no_extra_characters():
    assert clean("كﹷتب") == "كَتب"


def test_a_stretch_inside_a_letter_leaves_the_letter_whole():
    assert clean("ا\u0640\u0653") == "آ"


@given(st.text() | st.text(alphabet="ሀለ፡።፣፦:-هبـاﻻﹶﷺ\u064e\u0653\u200f،a1 \n\r"))
def test_cleaning_twice_changes_nothing_more(text):
    assert clean(clean(text)) == clean(text)


def test_strip_marks():
    assert strip_marks("مُدَرِّسَةٌ") == "مدرسة"
    assert strip_marks("الرَّحْمٰنِ") == "الرحمن"
    assert strip_marks("آمَنَ أَحمد") == "آمن أحمد"
