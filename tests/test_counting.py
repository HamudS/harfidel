from harfidel import count_words


def test_spellings_are_counted_together():
    top = count_words("ፀሐይ ጸሀይ ፀሐይ ጸሐይ ሰማይ")[0]
    assert (top.word, top.count) == ("ፀሐይ", 4)
    assert top.spellings == {"ፀሐይ": 2, "ጸሀይ": 1, "ጸሐይ": 1}


def test_grouping_can_be_turned_off_or_narrowed():
    assert len(count_words("ፀሐይ ጸሀይ", group=False)) == 2
    assert len(count_words("على علي")) == 1
    assert len(count_words("على علي", skip="alef-maksura")) == 2


def test_only_words_are_counted():
    assert [entry.word for entry in count_words("5 ሰላም። ፳፻ https://example.com")] == ["ሰላም"]
    assert count_words("") == []


def test_latin_words_ignore_case():
    assert count_words("Selam selam")[0].count == 2
