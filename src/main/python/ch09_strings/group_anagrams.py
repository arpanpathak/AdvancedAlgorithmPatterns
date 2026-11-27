def group_anagrams(strs: list[str]) -> list[list[str]]:
    """
    @param strs: array of words
    @return:     words grouped by anagram class
    """
    buckets: dict[tuple[int, ...], list[str]] = {}

    for word in strs:
        count = [0] * 26

        for c in word:
            count[ord(c) - ord('a')] += 1
        key = tuple(count)                     # canonical form: the counts
        buckets.setdefault(key, []).append(word)

    return list(buckets.values())
