class Trie:
    """@param word: word to insert"""

    class _Node:
        def __init__(self):
            self.children = {}
            self.is_word = False

    def __init__(self):
        self.root = self._Node()

    def insert(self, word: str) -> None:
        node = self.root

        for c in word:
            if c not in node.children:
                node.children[c] = self._Node()
            node = node.children[c]
        node.is_word = True                      # mark the path as a word

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.is_word    # exists as a word

    def starts_with(self, prefix: str) -> bool:
        return self._walk(prefix) is not None       # path exists; no is_word needed

    def _walk(self, s: str):
        node = self.root

        for c in s:
            if c not in node.children:
                return None
            node = node.children[c]

        return node
