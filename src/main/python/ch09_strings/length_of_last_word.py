def length_of_last_word(s: str) -> int:
    """
    @param s: input string
    @return:  length of the last word
    """
    i, length = len(s) - 1, 0

    while i >= 0 and s[i] == " ":
        i -= 1
    while i >= 0 and s[i] != " ":
        length += 1
        i -= 1

    return length
