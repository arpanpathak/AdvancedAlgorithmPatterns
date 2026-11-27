def suggested_products(products: list[str], search_word: str) -> list[list[str]]:
    """
    @param products:   product catalog
    @param search_word: typed character by character
    @return:           top-3 lexicographic matches for each prefix of search_word
    """
    trie = {}

    for word in products:                    # build the trie
        node = trie

        for c in word:
            node = node.setdefault(c, {})
        node["#"] = True                     # word-end marker

    def collect(node, prefix: str) -> list[str]:
        words = []
        if "#" in node:
            words.append(prefix)             # this path is a word
        for c in sorted(k for k in node if k != "#"):
            words.extend(collect(node[c], prefix + c))

        return words

    result = []
    prefix = ""
    node = trie

    for c in search_word:
        prefix += c
        node = node.get(c, {})               # if missing, node becomes empty -> no matches
        result.append(collect(node, prefix)[:3])    # top 3

    return result
