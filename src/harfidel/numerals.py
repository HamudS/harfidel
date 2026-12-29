"""Read Ethiopic numerals."""

import re

ETHIOPIC_NUMBER = re.compile("[፩-፼]+")


def ethiopic_to_int(text: str) -> int:
    """Convert an Ethiopic numeral such as ``፳፻፲፱`` to a number (2019).

    There is no zero and no place value. Signs for 1 to 9 and 10 to 90 add up to a value
    below 100, which ፻ multiplies by 100 and ፼ by 10,000. A multiplier with nothing in
    front of it counts as one.
    """
    if not ETHIOPIC_NUMBER.fullmatch(text):
        raise ValueError(f"not an Ethiopic numeral: {text!r}")
    total = group = small = 0
    for char in text:
        offset = ord(char) - ord("፩")
        if offset < 9:
            small += offset + 1
        elif offset < 18:
            small += (offset - 8) * 10
        elif char == "፻":
            group += (small or 1) * 100
            small = 0
        else:
            total = (total + group + small or 1) * 10_000
            group = small = 0
    return total + group + small
