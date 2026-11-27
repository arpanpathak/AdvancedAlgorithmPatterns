def str_str(haystack: str, needle: str) -> int:
    """
    @param haystack: the string to search in
    @param needle:   the pattern to find
    @return:         first index of needle in haystack, or -1
    """
    if not needle:
        return 0

    def build_lps(p: str) -> list[int]:
        lps = [0] * len(p)
        i, j = 0, 1

        while j < len(p):
            if p[j] == p[i]:
                i += 1
                lps[j] = i
                j += 1
            elif i != 0:
                i = lps[i - 1]
            else:
                lps[j] = 0
                j += 1

        return lps

    lps = build_lps(needle)
    i = j = 0

    while i < len(haystack):
        if haystack[i] == needle[j]:
            i += 1
            j += 1
        elif j > 0:
            j = lps[j - 1]              # fall back
        else:
            i += 1                      # mismatch at the start

        if j == len(needle):
            return i - j                # pattern found

    return -1
