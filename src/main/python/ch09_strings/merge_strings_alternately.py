def merge_alternately(word1: str, word2: str) -> str:
    """
    @param word1: first string
    @param word2: second string
    @return:      alternating merge
    """
    return "".join(
        (word1[i] if i < len(word1) else "") + (word2[i] if i < len(word2) else "")

        for i in range(max(len(word1), len(word2)))
    )
