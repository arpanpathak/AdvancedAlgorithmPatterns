from collections import defaultdict

class DetectSquares:
    def __init__(self):
        self.counts = defaultdict(int)

    def add(self, point: list[int]) -> None:
        self.counts[tuple(point)] += 1

    def count(self, point: list[int]) -> int:
        x, y = point
        total = 0

        for (px, py), c in self.counts.items():
            if x != px and y != py and abs(x - px) == abs(y - py):
                total += c * self.counts[(x, py)] * self.counts[(px, y)]

        return total
