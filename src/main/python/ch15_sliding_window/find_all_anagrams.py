def find_anagrams(s: str, p: str) -> list[int]:
    """
    @param s: haystack string
    @param p: anagram pattern
    @return:  start indices of p-anagram windows
    """
    result = []
    if len(s) < len(p):
        return result

    from collections import Counter
    p_count = Counter(p)
    window = Counter(s[:len(p)])

    for i in range(len(p), len(s) + 1):
        if window == p_count:
            result.append(i - len(p))

        if i < len(s):
            window[s[i]] += 1
            window[s[i - len(p)]] -= 1
            if window[s[i - len(p)]] == 0:
                del window[s[i - len(p)]]

    return result
