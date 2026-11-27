def first_uniq_char(s: str) -> int:
    """
    @param s: input string
    @return:  index of the first character that appears exactly once, -1 if none
    """
    from collections import Counter

    count = Counter(s)                       # frequency map

    for i, c in enumerate(s):
        if count[c] == 1:                    # first index with count 1
            return i

    return -1
