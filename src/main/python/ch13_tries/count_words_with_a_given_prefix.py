def prefix_count(words: list[str], prefix: str) -> int:
    """
    @param words:  word list
    @param prefix: prefix to count
    @return:       number of words with the given prefix
    """
    trie = {}

    for word in words:                       # build the trie with per-node counts
        node = trie

        for c in word:
            if c not in node:
                node[c] = {}
            node = node[c]
            node["count"] = node.get("count", 0) + 1   # this word passes through here

    node = trie

    for c in prefix:
        if c not in node:
            return 0                         # prefix absent
        node = node[c]

    return node.get("count", 0)
