class AutocompleteSystem:
    """@param sentences: history sentences  @param times: usage counts"""

    def __init__(self, sentences: list[str], times: list[int]):
        self.trie = {}
        self.prefix = ""

        for sentence, t in zip(sentences, times):
            self._append(sentence, t)

    def _append(self, sentence: str, hotness: int) -> None:
        node = self.trie

        for c in sentence:
            node = node.setdefault(c, {})
        node.setdefault("count", 0)
        node["count"] += hotness               # accumulate usage
        node["is_sentence"] = True

    def _collect(self, node: dict, sentence: str) -> list[tuple[str, int]]:
        out = []
        if node.get("is_sentence"):
            out.append((sentence, node["count"]))
        for c, child in node.items():
            if c not in ("count", "is_sentence"):
                out.extend(self._collect(child, sentence + c))

        return out

    def input(self, c: str) -> list[str]:
        """@param c: next typed character ('#' commits and resets)"""
        if c == "#":                           # commit the sentence and reset
            self._append(self.prefix, 1)
            self.prefix = ""
            return []

        self.prefix += c
        node = self.trie

        for ch in self.prefix:
            if ch not in node:
                return []                      # no sentences with this prefix
            node = node[ch]

        candidates = self._collect(node, self.prefix)
        candidates.sort(key=lambda x: (-x[1], x[0]))   # hotness desc, lexicographic tie-break
        return [s for s, _ in candidates[:3]]
