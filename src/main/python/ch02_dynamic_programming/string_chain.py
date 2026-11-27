def longest_str_chain(words: list[str]) -> int:
    """
    @param words: input words
    @return:      longest chain length
    """
    dp = {}
    best = 1

    for word in sorted(words, key=len):
        cur = 1

        for i in range(len(word)):
            prev = word[:i] + word[i + 1:]
            cur = max(cur, dp.get(prev, 0) + 1)
        dp[word] = cur
        best = max(best, cur)

    return best
