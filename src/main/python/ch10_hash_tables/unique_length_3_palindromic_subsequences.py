def count_palindromic_subsequence(s: str) -> int:
    """
    @param s: input string
    @return:  count of distinct length-3 palindromes
    """
    first, last = {}, {}

    for i, ch in enumerate(s):
        first.setdefault(ch, i)
        last[ch] = i

    count = 0

    for ch in first:
        if last[ch] - first[ch] > 1:
            count += len(set(s[first[ch] + 1:last[ch]]))

    return count
