class FenwickTree:
    def __init__(self, size: int):
        self.tree = [0] * (size + 1)

    def update(self, index: int, delta: int) -> None:
        i = index

        while i < len(self.tree):
            self.tree[i] += delta
            i += i & -i                    # next ancestor

    def query(self, index: int) -> int:
        total = 0
        i = index

        while i > 0:
            total += self.tree[i]
            i -= i & -i                    # parent

        return total

class SegmentTree:
    def __init__(self, arr: list[int]):
        self.n = len(arr)
        self.tree = [0] * (4 * self.n)
        self._build(arr, 0, self.n - 1, 0)

    def _build(self, arr, left, right, node):
        if left == right:
            self.tree[node] = arr[left]
            return
        mid = (left + right) // 2
        self._build(arr, left, mid, 2 * node + 1)
        self._build(arr, mid + 1, right, 2 * node + 2)
        self.tree[node] = self.tree[2 * node + 1] + self.tree[2 * node + 2]

    def query(self, ql: int, qr: int, left: int = 0, right: int = None, node: int = 0) -> int:
        if right is None:
            right = self.n - 1
        if qr < left or right < ql:
            return 0                        # no overlap
        if ql <= left and right <= qr:
            return self.tree[node]          # full cover
        mid = (left + right) // 2
        return (self.query(ql, qr, left, mid, 2 * node + 1) +
                self.query(ql, qr, mid + 1, right, 2 * node + 2))
