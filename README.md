<p align="center">
  <img src="assets/banner.svg" alt="harfidel: clean, match, convert and count Amharic and Arabic text" width="100%">
</p>

[![CI](https://github.com/HamudS/harfidel/actions/workflows/ci.yml/badge.svg)](https://github.com/HamudS/harfidel/actions/workflows/ci.yml)

A Python toolkit for Arabic and Amharic text. It cleans up messy text, matches words that are spelled in different ways, writes Amharic in Latin letters and back, and splits and counts words.

The name joins two words for "letter": Arabic **ḥarf** (حرف) and Amharic **fidel** (ፊደል). They share the f.

It is pure Python with no dependencies.

## Install

Needs Python 3.10 or newer.

```bash
pip install git+https://github.com/HamudS/harfidel
```

## One word, many spellings

<img src="assets/variants.svg" alt="Four spellings of the Amharic word for sun, and four of the Arabic name Ahmad, each become one" width="100%">

Amharic has several letters for one sound, and Arabic writers often leave out a hamza or a mark. A search for one spelling misses the others. `normalize` gives them all the same key.

```python
from harfidel import normalize

normalize("ፀሐይ") == normalize("ጸሀይ")  # True
normalize("أَحْمَد")  # 'احمد'
normalize("ሞልቱዋል")  # 'ሞልቷል'
```

The key is for comparing, not for reading: it is often not the correct spelling. Matching also has a price, because some different words meet. على (on) and علي (Ali) become one, and so do كرة (a ball) and كره (he hated). Leave out any rule that costs you too much:

```python
from harfidel import normalize

normalize("على") == normalize("علي")  # True
normalize("على", skip={"alef-maksura"}) == normalize("علي", skip={"alef-maksura"})  # False
```

<details>
<summary><b>All the rules</b></summary>

| Rule | Example | |
| --- | --- | --- |
| `marks` | كَتَبَ → كتب | Short vowels and other marks |
| `stretch` | هـ → ه | The stretch in the Hijri year sign. `clean` removes all others |
| `alef` | أ إ آ ٱ → ا | |
| `teh-marbuta` | ة → ه | |
| `alef-maksura` | ى → ي | |
| `keyboard` | ک ی → ك ي | Look-alike letters from Persian and Urdu keyboards |
| `h` | ሐ ኀ ሃ → ሀ | Every order. ኸ alone stays, because it is said *hä* |
| `s` | ሠ → ሰ | Every order |
| `glottal` | ዐ ዓ ኣ → አ | Every order |
| `ts` | ፀ → ጸ | Every order |
| `rounded` | ጐ ኰ ቈ → ጎ ኮ ቆ | |
| `wa` | ቱዋ → ቷ | |
| `digits` | ٢٠٢٦ → 2026 | |

</details>

## Amharic in Latin letters, and back

<img src="assets/conversion.svg" alt="The Amharic word for sun in three Latin forms: one to read, one to store and one to type" width="100%">

```python
from harfidel import to_ethiopic, to_latin

to_latin("ትምህርት ቤት")  # 'timhirt bet'
to_latin("ፀሐይ", "exact")  # 'ḍäḥäyə'
to_ethiopic("ḍäḥäyə")  # 'ፀሐይ'
to_ethiopic("selam lehulu", "typed")  # 'ሰላም ለሁሉ'
```

| Style | Direction | Reversible |
| --- | --- | --- |
| `simple` | to Latin | **No** |
| `exact` | both ways | **Yes, letter for letter** |
| `typed` | to Ethiopic | Not needed: it reads what you type |

**What `simple` loses.** ፀሐይ and ጸሀይ both become `ts'ehay`, so nobody can tell which one it was. ä and e are both written `e`. The script doesn't show whether a sixth-order letter is said with its short vowel or without, so that is a guess from the shape of the word: ትምህርት gives `timhirt`, but ክርስቶስ gives `kirsitos` where people say *kristos*. Doubled consonants aren't written in the script, so አዲስ gives `adis`.

**What `exact` promises.** Every letter in the main Ethiopic block has its own form, and `to_ethiopic(to_latin(text, "exact"))` returns the same text, whatever is in it. Latin letters that were already there are kept apart in `‹ ›`:

```python
from harfidel import to_ethiopic, to_latin

to_latin("AI ነው።", "exact")  # '‹AI› näwə።'
to_ethiopic("‹AI› näwə።")  # 'AI ነው።'
```

<details>
<summary><b>The letters, and how to type them</b></summary>

| | `exact` | `simple` | `typed` | | | `exact` | `simple` | `typed` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ሀ | h | h | h | | ከ | k | k | k |
| ለ | l | l | l | | ኸ | x | h | K |
| ሐ | ḥ | h | H | | ወ | w | w | w |
| መ | m | m | m | | ዐ | ʿ | ' | \` and a vowel |
| ሠ | ś | s | \`s | | ዘ | z | z | z |
| ረ | r | r | r | | ዠ | ž | zh | Z |
| ሰ | s | s | s | | የ | y | y | y |
| ሸ | š | sh | x | | ደ | d | d | d |
| ቀ | q | k' | q | | ጀ | ǧ | j | j |
| በ | b | b | b | | ገ | g | g | g |
| ቨ | v | v | v | | ጠ | ṭ | t' | T |
| ተ | t | t | t | | ጨ | č̣ | ch' | C |
| ቸ | č | ch | c | | ጰ | p̣ | p' | P |
| ኀ | ḫ | h | \`h | | ጸ | ṣ | ts' | S |
| ነ | n | n | n | | ፀ | ḍ | ts' | \`S |
| ኘ | ñ | ny | N | | ፈ | f | f | f |
| አ | ʾ | ' | a vowel | | ፐ | p | p | p |

| Order | ሰ | ሱ | ሲ | ሳ | ሴ | ስ | ሶ | ሷ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `exact` | sä | su | si | sa | se | sə | so | sʷa |
| `simple` | se | su | si | sa | se | s or si | so | swa |
| `typed` | se | su | si | sa | sE | s | so | sWa |

</details>

## Count and split

<img src="assets/count.svg" alt="Word counts for a short Amharic text and a short Arabic text, with spelling variants counted together" width="100%">

```python
from harfidel import count_words, sentences, words

count_words("ፀሐይ ጸሀይ ፀሐይ")[0].spellings  # {'ፀሐይ': 2, 'ጸሀይ': 1}
words("ት/ቤቱ በ2019 ዓ.ም. ተከፈተ።")  # ['ት/ቤቱ', 'በ', 'ዓ.ም.', 'ተከፈተ']
sentences("هل أنت بخير؟ نعم! ሰላም። ዋጋው 3.5 ነው።")  # ['هل أنت بخير؟', 'نعم!', 'ሰላም።', 'ዋጋው 3.5 ነው።']
```

`tokenize` gives the same pieces with their kind, script and place in the text.

## Clean

`clean` repairs what copying, typing and old software leave behind, and keeps every word's spelling. It fixes invisible characters, stretched letters (جمـــيل), letters saved as fixed shapes by PDF files, extra spaces, and ። typed as `፡፡` or `::`.

```python
from harfidel import clean, strip_marks

clean("ሰላም፡ለዓለም፡፡")  # 'ሰላም ለዓለም።'
clean("ﻣﺮﺣﺒـــﺎ   بكم ، ﷺ")  # 'مرحبا بكم، ﷺ'
strip_marks("مُدَرِّسَةٌ")  # 'مدرسة'
```

## On the command line

Every tool takes a text, a file with `-f`, or standard input.

```console
$ harfidel latin መጽሐፍ
mets'haf
$ harfidel latin --exact መጽሐፍ
mäṣəḥäfə
$ harfidel ethiopic selam lehulu
ሰላም ለሁሉ
$ harfidel normalize ዓለም
አለም
$ harfidel sentences -f examples/madrasa_ar.txt
ذَهَبَ أحمد إلى المدرسة صباحًا.
المدرسه قريبة من البيت، وفي المدرسة مكتبة كبيرة.
قرأ احمد كتابًا عن النيل.
قال أَحمد: هذا كتاب جميل!
ثم رجع الى البيت.
```

There are also `clean`, `tokens` and `count`. `tokens` and `count` can print JSON with `--json`.

## Limits

- It works on letters, not grammar. Arabic والكتاب and Amharic ለቤቱ each count as one word, with their attached parts.
- The Arabic rules are for Arabic. Don't use `normalize` on Persian or Urdu, where those letters differ.
- `rounded` and `wa` follow common Amharic spelling variation, not a published standard.
- Tigrinya letters convert exactly, but the spelling rules and `simple` follow Amharic. In Tigrinya, some of the letters that Amharic merged are still different sounds.
- Letters from the Ethiopic supplement and extended blocks, used by other languages, are left as they are.
- `typed` follows the main letters of SERA, not the whole standard.

## Other tools

There are good tools for these languages already. For Amharic, [etnltk](https://pypi.org/project/etnltk/), [amseg](https://pypi.org/project/amseg/) and [amharic-text-processor](https://pypi.org/project/amharic-text-processor/) clean and split text, and the last two also convert it to Latin letters. For Arabic, [PyArabic](https://pypi.org/project/PyArabic/) handles letters and marks, and [CAMeL Tools](https://github.com/CAMeL-Lab/camel_tools) goes much deeper, into grammar and dialects.

harfidel is small, treats both scripts in one place, and has a Latin form that is tested to come back unchanged.

## Sources

- Arabic rules: the normalization in [Apache Lucene](https://lucene.apache.org/core/8_5_1/analyzers-common/org/apache/lucene/analysis/ar/ArabicNormalizer.html) and [CAMeL Tools](https://camel-tools.readthedocs.io/en/latest/api/utils/normalize.html).
- Amharic letters with one sound: [Belay et al., 2021](https://www.inf.uni-hamburg.de/en/inst/ab/lt/publications/2021-belayetal-ict4da-amharicnorm.pdf).
- Ethiopic punctuation, abbreviations and numerals: [Ethiopic Layout Requirements](https://www.w3.org/TR/elreq/), W3C.
- `exact` letters: the transliteration used in Ethiopian studies, with [r12a's Amharic notes](https://r12a.github.io/scripts/ethi/am). ʾɛ for ኧ is this project's own choice.
- `typed` keys: the [SERA FAQ](http://abyssiniagateway.net/fidel/sera-faq_2.html).

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
mypy
```

The tests run every example in this readme.

## License

MIT
