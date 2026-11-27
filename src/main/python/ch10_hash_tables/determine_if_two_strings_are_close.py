def close_strings(word1: str, word2: str) -> bool:
    """
    @param word1: first string
    @param word2: second string
    @return:      true iff the strings are close
    """
    if len(word1) != len(word2):
        return False

    from collections import Counter
    f1, f2 = Counter(word1), Counter(word2)

    return set(f1.keys()) == set(f2.keys()) and sorted(f1.values()) == sorted(f2.values())
