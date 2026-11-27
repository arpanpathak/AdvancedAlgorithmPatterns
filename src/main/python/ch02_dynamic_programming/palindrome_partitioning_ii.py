def min_cut(s: str) -> int:
    """
    @param s: input string
    @return:  minimum palindrome cuts
    """
    n = len(s)
    is_pal = [[False] * n for _ in range(n)]
    cuts = [0] * n

    for end in range(n):
        best = end

        for start in range(end + 1):
            if s[start] == s[end] and (end - start <= 2 or is_pal[start + 1][end - 1]):
                is_pal[start][end] = True
                best = 0 if start == 0 else min(best, cuts[start - 1] + 1)

        cuts[end] = best

    return cuts[-1]
