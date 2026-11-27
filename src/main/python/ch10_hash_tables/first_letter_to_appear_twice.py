def repeated_character(s: str) -> str:
    """
    @param s: input string
    @return:  first repeated letter
    """
    seen = 0

    for ch in s:
        bit = 1 << (ord(ch) - ord("a"))

        if seen & bit:
            return ch
        seen |= bit

    return " "
