import random

class RandomPickWithWeight:
    """
    @param w: the positive weights; index i must be picked with probability w[i] / sum(w)
    """
    def __init__(self, w: list[int]) -> None:
        self.prefix_sum: list[int] = []
        acc = 0

        for weight in w:
            acc += weight
            self.prefix_sum.append(acc)
        self.total = acc

    """
    @return: a random index i with probability proportional to w[i]
    """
    def pick_index(self) -> int:
        r = random.randrange(self.total)          # [0, total)
        start, end = 0, len(self.prefix_sum)

        while start < end:
            mid = start + (end - start) // 2
            if self.prefix_sum[mid] > r:
                end = mid
            else:
                start = mid + 1

        return start
