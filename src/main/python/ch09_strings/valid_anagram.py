def is_anagram(s: str, t: str) -> bool:
    """
    @param s: first string
    @param t: second string
    @return:  true iff t is an anagram of s
    """
    if len(s) != len(t):
        return False

    count = [0] * 26

    for i in range(len(s)):
        count[ord(s[i]) - ord('a')] += 1     # s contributes +1
        count[ord(t[i]) - ord('a')] -= 1     # t contributes -1

    return all(c == 0 for c in count)
