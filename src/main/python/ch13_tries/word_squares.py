def word_squares(words: list[str]) -> list[list[str]]:
    """
    @param words: unique words of equal length
    @return:      all word squares
    """
    trie = {}

    for idx, word in enumerate(words):
        node = trie

        for c in word:
            node = node.setdefault(c, {})
            node.setdefault("indices", []).append(idx)   # every prefix-node remembers this word

    n = len(words[0])
    result = []

    def backtrack(square: list[str]) -> None:
        if len(square) == n:                 # all rows chosen: a valid square
            result.append(square[:])
            return

        prefix = "".join(row[len(square)] for row in square)   # the column of chosen rows

        node = trie

        for c in prefix:
            if c not in node:
                return                       # no word fits: prune
            node = node[c]

        for idx in node.get("indices", []):
            square.append(words[idx])
            backtrack(square)
            square.pop()                     # undo

    for word in words:
        backtrack([word])

    return result
