def check_inclusion(s1: str, s2: str) -> bool:
    """
    @param s1: the pattern (letters to match)
    @param s2: the string to search
    @return:   true iff s2 has a window that is a permutation of s1
    """
    target = [0] * 26
    window = [0] * 26

    for c in s1:
        target[ord(c) - ord("a")] += 1

    for i, c in enumerate(s2):
        window[ord(c) - ord("a")] += 1
        if i >= len(s1):
            window[ord(s2[i - len(s1)]) - ord("a")] -= 1    # leave the window
        if window == target:                                # anagram window found
            return True

    return False
