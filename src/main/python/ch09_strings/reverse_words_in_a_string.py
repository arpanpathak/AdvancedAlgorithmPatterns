def reverse_words(s: str) -> str:
    """
    @param s: input string with words separated by spaces
    @return:  the words in reverse order, single-spaced
    """
    return " ".join(s.split()[::-1])       # split() with no args splits on any whitespace
