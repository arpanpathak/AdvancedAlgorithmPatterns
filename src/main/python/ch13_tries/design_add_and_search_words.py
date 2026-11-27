class WordDictionary:
    """@param word: word to add (lowercase)"""

    class _Node:
        def __init__(self):
            self.children = {}
            self.is_end = False

    def __init__(self):
        self.root = self._Node()

    def add_word(self, word: str) -> None:
        node = self.root

        for c in word:
            if c not in node.children:
                node.children[c] = self._Node()
            node = node.children[c]
        node.is_end = True

    def search(self, word: str) -> bool:
        """@param word: pattern to match ('.' matches any letter)"""

        def dfs(i: int, node: "WordDictionary._Node") -> bool:
            if i == len(word):
                return node.is_end              # whole pattern consumed
            c = word[i]
            if c == ".":                        # wildcard: branch
                return any(dfs(i + 1, child) for child in node.children.values())
            child = node.children.get(c)
            return child is not None and dfs(i + 1, child)   # normal character: walk

        return dfs(0, self.root)
