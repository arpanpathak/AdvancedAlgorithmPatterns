def length_of_longest_substring(s: str) -> int:
    """
    @param s: input string
    @return:  length of the longest substring with no repeated characters
    """
    last_index = {}
    start = 0
    best = 0

    for i, c in enumerate(s):
        if c in last_index:
            start = max(start, last_index[c] + 1)   # jump past the repeat
        best = max(best, i - start + 1)
        last_index[c] = i                           # remember for the future

    return best
