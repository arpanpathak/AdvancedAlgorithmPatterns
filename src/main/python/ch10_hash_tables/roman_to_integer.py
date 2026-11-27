def roman_to_int(s: str) -> int:
    """
    @param s: a valid Roman numeral
    @return:  the integer value
    """
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}

    total = 0
    prev = 0

    for c in reversed(s):            # right to left
        cur = values[c]
        if cur >= prev:
            total += cur             # normal: add
        else:
            total -= cur             # subtractive: subtract
        prev = cur

    return total
