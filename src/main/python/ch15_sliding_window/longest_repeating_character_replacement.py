def character_replacement(s: str, k: int) -> int:
    """
    @param s: input string (uppercase letters)
    @param k: replacements allowed
    @return:  longest substring that can be made uniform with <= k replacements
    """
    count = {}
    left = 0
    max_count = 0
    best = 0

    for right, c in enumerate(s):
        count[c] = count.get(c, 0) + 1
        max_count = max(max_count, count[c])

        if right - left + 1 - max_count > k:     # window not fixable: shrink once
            count[s[left]] -= 1
            left += 1
        best = max(best, right - left + 1)

    return best
