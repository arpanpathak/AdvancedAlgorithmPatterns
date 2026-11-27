class TrieNode:
    def __init__(self):
        self.children = {}
        self.word = None

def find_words(board: list[list[str]], words: list[str]) -> list[str]:
    """
    @param board: letter grid
    @param words: dictionary
    @return:      all words found on the board
    """
    root = TrieNode()

    for w in words:
        node = root

        for ch in w:
            node = node.children.setdefault(ch, TrieNode())
        node.word = w

    m, n = len(board), len(board[0])
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    result = []

    def dfs(r, c, node, path):
        if not (0 <= r < m and 0 <= c < n):
            return

        ch = board[r][c]
        if ch == "#":
            return

        nxt = node.children.get(ch)
        if nxt is None:
            return

        if nxt.word:
            result.append(path + ch)
            nxt.word = None

        board[r][c] = "#"

        for dr, dc in dirs:
            dfs(r + dr, c + dc, nxt, path + ch)
        board[r][c] = ch

    for r in range(m):
        for c in range(n):
            dfs(r, c, root, "")

    return result
