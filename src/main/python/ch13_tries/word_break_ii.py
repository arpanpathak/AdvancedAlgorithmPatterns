def word_break(s: str, word_dict: list[str]) -> list[str]:
    """
    @param s:        the string to segment
    @param word_dict: dictionary words
    @return:         all sentences formed by valid segmentations
    """
    words = set(word_dict)
    result = []

    def backtrack(i: int, cur: list[str]) -> None:
        if i == len(s):
            result.append(" ".join(cur))
            return

        for j in range(i, len(s)):
            prefix = s[i:j + 1]
            if prefix in words:
                cur.append(prefix)
                backtrack(j + 1, cur)
                cur.pop()                       # undo

    backtrack(0, [])
    return result
