def max_vowels(s: str, k: int) -> int:
    """
    @param s: input string
    @param k: window length
    @return:  max vowels in any k-substring
    """
    vowels = set("aeiou")
    count = best = 0

    for i, ch in enumerate(s):
        if ch in vowels:
            count += 1

        if i >= k - 1:
            best = max(best, count)
            if s[i - k + 1] in vowels:
                count -= 1

    return best
