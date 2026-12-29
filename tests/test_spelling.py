import pytest
from hypothesis import given
from hypothesis import strategies as st

from harfidel import RULES, normalize


@pytest.mark.parametrize(
    "variants",
    [
        ("ፀሐይ", "ጸሐይ", "ፀሀይ", "ጸሀይ"),
        ("ዓለም", "ዐለም", "አለም", "ኣለም"),
        ("ሥራ", "ስራ"),
        ("ኃይል", "ሀይል", "ሃይል", "ኀይል"),
        ("ጎንደር", "ጐንደር"),
        ("ሞልቷል", "ሞልቱዋል"),
        ("ኋላ", "ሁዋላ"),
        ("أحمد", "احمد", "أَحْمَد", "أحمـد"),
        ("مدرسة", "مدرسه"),
        ("إلى", "الى", "إلي"),
        ("كتابي", "کتابی"),
        ("٢٠٢٦", "2026", "۲۰۲۶"),
    ],
)
def test_variants_meet(variants):
    assert len({normalize(word) for word in variants}) == 1


@pytest.mark.parametrize(
    ("one", "other"),
    [("ሰላም", "ሠለም"), ("ኸረ", "ሀረ"), ("ሉዓላዊ", "ሏላዊ"), ("كتاب", "كاتب"), ("سؤال", "سوال")],
)
def test_other_words_stay_apart(one, other):
    assert normalize(one) != normalize(other)


def test_different_words_can_meet():
    # The price of matching: "on" and the name Ali, "a ball" and "he hated it".
    assert normalize("على") == normalize("علي")
    assert normalize("كرة") == normalize("كره")


def test_rules_can_be_left_out():
    assert normalize("على", skip={"alef-maksura"}) == "على"
    assert normalize("ፀሐይ", skip="ts") == "ፀሀይ"
    with pytest.raises(ValueError, match="unknown rule: nope"):
        normalize("", skip=["nope"])


def test_every_rule_example_is_true():
    for name, example in RULES.items():
        before, after = example.split(" → ")
        others = set(RULES) - {name}
        targets = after.split()
        for index, piece in enumerate(before.split()):
            result = normalize(piece, skip=others)
            assert result == targets[index if len(targets) > 1 else 0], (name, piece)


def test_a_mark_that_stands_alone_leaves_no_space_behind():
    assert normalize("كتب \u064e") == "كتب"
    assert normalize("كتب \u064e كتب") == "كتب كتب"


def test_a_hamza_typed_as_its_own_sign_joins_its_letter():
    assert normalize("سى\u0654ل") == normalize("سی\u0654ل") == normalize("سئل") == "سئل"


@given(st.text(alphabet="ሀሃሐሑኀኋኸኻሠዐዓኣፀቱዋጐኈ፡።፣:-اأإىةهـکی٢،\u064e\u0610\u0653\u0654\ufe76a \n"))
def test_normalizing_twice_changes_nothing_more(text):
    assert normalize(normalize(text)) == normalize(text)
