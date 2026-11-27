class Node:
    __slots__ = ("peak", "lazy", "left", "right")
    def __init__(self):
        self.peak = 0
        self.lazy = 0
        self.left = None
        self.right = None

class MyCalendarTwo:
    def __init__(self):
        self.root = Node()
        self.MIN, self.MAX = 0, 1_000_000_000

    def book(self, startTime: int, endTime: int) -> bool:
        end = endTime - 1

        if self._query(self.root, self.MIN, self.MAX, startTime, end) >= 2:
            return False

        self._update(self.root, self.MIN, self.MAX, startTime, end, 1)
        return True

    def _push(self, node: Node) -> None:
        if node.lazy == 0:
            return
        if not node.left:
            node.left = Node()
        if not node.right:
            node.right = Node()
        node.left.peak += node.lazy
        node.left.lazy += node.lazy
        node.right.peak += node.lazy
        node.right.lazy += node.lazy
        node.lazy = 0

    def _query(self, node: Node, lo: int, hi: int, ql: int, qr: int) -> int:
        if ql <= lo and hi <= qr:
            return node.peak
        self._push(node)
        mid = lo + (hi - lo) // 2
        best = 0
        if ql <= mid and node.left:
            best = max(best, self._query(node.left, lo, mid, ql, qr))
        if qr > mid and node.right:
            best = max(best, self._query(node.right, mid + 1, hi, ql, qr))

        return best

    def _update(self, node: Node, lo: int, hi: int, ql: int, qr: int, v: int) -> None:
        if ql <= lo and hi <= qr:
            node.peak += v
            node.lazy += v
            return
        self._push(node)
        mid = lo + (hi - lo) // 2
        if ql <= mid:
            if not node.left:
                node.left = Node()
            self._update(node.left, lo, mid, ql, qr, v)
        if qr > mid:
            if not node.right:
                node.right = Node()
            self._update(node.right, mid + 1, hi, ql, qr, v)
        node.peak = max(node.left.peak if node.left else 0,
                        node.right.peak if node.right else 0)
