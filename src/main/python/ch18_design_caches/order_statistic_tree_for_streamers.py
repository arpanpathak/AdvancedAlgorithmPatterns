from typing import Optional

class _Node:
    __slots__ = ("score", "id", "left", "right", "size")

    def __init__(self, score: int, streamer_id: str) -> None:
        self.score = score
        self.id = streamer_id
        self.left: Optional["_Node"] = None
        self.right: Optional["_Node"] = None
        self.size = 1

class LeaderboardOrderedStatisticsTree:
    def __init__(self) -> None:
        self._scores: dict[str, int] = {}
        self._root: Optional[_Node] = None

    def update_score(self, streamer_id: str, new_score: int) -> None:
        old_score = self._scores.get(streamer_id)
        if old_score is not None:
            self._root = self._delete(self._root, old_score, streamer_id)
        self._scores[streamer_id] = new_score
        self._root = self._insert(self._root, new_score, streamer_id)

    def get_streamer_at_rank(self, k: int) -> Optional[str]:
        return self._find_kth_largest(self._root, k)

    @staticmethod
    def _size(node: Optional[_Node]) -> int:
        return node.size if node is not None else 0

    def _insert(self, node: Optional[_Node], score: int, streamer_id: str) -> _Node:
        if node is None:
            return _Node(score, streamer_id)

        if (score, streamer_id) < (node.score, node.id):
            node.left = self._insert(node.left, score, streamer_id)
        else:
            node.right = self._insert(node.right, score, streamer_id)

        node.size = self._size(node.left) + self._size(node.right) + 1
        return node

    def _delete(self, node: Optional[_Node], score: int, streamer_id: str) -> Optional[_Node]:
        if node is None:
            return None

        target = (score, streamer_id)
        current = (node.score, node.id)
        if target < current:
            node.left = self._delete(node.left, score, streamer_id)
        elif target > current:
            node.right = self._delete(node.right, score, streamer_id)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            succ = node.right

            while succ.left is not None:
                succ = succ.left
            node.score, node.id = succ.score, succ.id
            node.right = self._delete(node.right, succ.score, succ.id)

        node.size = self._size(node.left) + self._size(node.right) + 1
        return node

    def _find_kth_largest(self, node: Optional[_Node], k: int) -> Optional[str]:
        if node is None or k <= 0 or k > node.size:
            return None

        right_size = self._size(node.right)
        if k == right_size + 1:
            return node.id
        if k <= right_size:
            return self._find_kth_largest(node.right, k)

        return self._find_kth_largest(node.left, k - right_size - 1)
