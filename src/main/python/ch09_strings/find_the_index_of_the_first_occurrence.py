def str_str(haystack: str, needle: str) -> int:
    """
    @param haystack: the string to search in
    @param needle:   the pattern to find
    @return:         first index of needle in haystack, or -1
    """
    if not needle:
        return 0
    if len(haystack) < len(needle):
        return -1

    base, mod = 26, 1_000_000_007
    m = len(needle)

    target = 0
    window = 0
    power = 1

    for i in range(m):
        target = (target * base + ord(needle[i]) - ord("a")) % mod
        window = (window * base + ord(haystack[i]) - ord("a")) % mod
        if i < m - 1:
            power = power * base % mod

    def matches(start: int) -> bool:
        return haystack[start:start + m] == needle     # confirm (collision guard)

    if window == target and matches(0):
        return 0

    for i in range(m, len(haystack)):
        window = (window - (ord(haystack[i - m]) - ord("a")) * power % mod + mod) % mod
        window = (window * base + ord(haystack[i]) - ord("a")) % mod

        start = i - m + 1
        if window == target and matches(start):
            return start

    return -1
