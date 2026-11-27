import heapq

class MedianFinder:
    """@param num: integer to add to the stream"""

    def __init__(self):
        self.lower = []          # max-heap: negate values (largest lower on top)
        self.upper = []          # min-heap: smallest upper on top

    def add_num(self, num: int) -> None:
        heapq.heappush(self.upper, num)                    # stage into the upper half
        heapq.heappush(self.lower, -heapq.heappop(self.upper))   # its smallest -> lower half

        if len(self.upper) < len(self.lower):              # rebalance
            heapq.heappush(self.upper, -heapq.heappop(self.lower))

    def find_median(self) -> float:
        """@return: the median of all numbers seen so far"""
        if len(self.upper) > len(self.lower):
            return self.upper[0]                           # odd count

        return (-self.lower[0] + self.upper[0]) / 2.0      # even count -> average of middles
