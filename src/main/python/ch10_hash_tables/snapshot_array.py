from bisect import bisect_right

class SnapshotArray:
    def __init__(self, length: int):
        self.logs = [[(0, 0)] for _ in range(length)]   # (snap, value)
        self.snap_id = 0

    def set(self, index: int, val: int) -> None:
        self.logs[index].append((self.snap_id, val))

    def snap(self) -> int:
        self.snap_id += 1
        return self.snap_id - 1

    def get(self, index: int, snap_id: int) -> int:
        logs = self.logs[index]
        i = bisect_right(logs, (snap_id, float("inf"))) - 1
        return logs[i][1]
