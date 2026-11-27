def word_break(s: str, word_dict: list[str]) -> bool:
    """
    @param s:        string to segment
    @param word_dict: dictionary of allowed words
    @return:         true iff s can be split into dictionary words
    """
    trie = {}

    for word in word_dict:                       # build the trie
        node = trie

        for c in word:
            node = node.setdefault(c, {})
        node["#"] = True                         # word-end marker

    from functools import lru_cache

    @lru_cache(None)
    def can_segment(i: int) -> bool:
        if i == len(s):
            return True                          # empty suffix: yes
        node = trie

        for j in range(i, len(s)):
            if s[j] not in node:
                break                            # no word can start here
            node = node[s[j]]
            if "#" in node and can_segment(j + 1):
                return True

        return False

    return can_segment(0)
