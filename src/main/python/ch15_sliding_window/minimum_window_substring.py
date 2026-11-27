def min_window(s: str, t: str) -> str:
    """
    @param s: source string
    @param t: target characters
    @return:  minimum window of s containing all of t
    """
    from collections import Counter

    target = Counter(t)
    window = Counter()
    left = 0
    formed = 0
    best = (0, float("inf"))

    for right, c in enumerate(s):
        window[c] += 1
        if window[c] == target[c]:           # crossed the target
            formed += 1

        while formed == len(target):         # window is valid: try to shrink
            if right - left < best[1] - best[0]:
                best = (left, right)
            out = s[left]
            if window[out] == target[out]:   # fell below
                formed -= 1
            window[out] -= 1
            left += 1

    l, r = best
    return "" if r == float("inf") else s[l:r + 1]
