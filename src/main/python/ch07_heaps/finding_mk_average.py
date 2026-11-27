from collections import deque
from sortedcontainers import SortedList   # balanced ordered list

class MKAverage:
    def __init__(self, m: int, k: int):
        self.m, self.k = m, k
        self.window = deque()
        self.low = SortedList()     # k smallest
        self.high = SortedList()    # k largest
        self.mid = SortedList()     # the middle
        self.mid_sum = 0

    def add_element(self, num: int) -> None:
        self.window.append(num)

        if len(self.low) < self.k or num <= self.low[-1]:
            self.low.add(num)
        elif len(self.high) < self.k or num >= self.high[0]:
            self.high.add(num)
        else:
            self.mid.add(num)
            self.mid_sum += num

        if len(self.window) > self.m:
            oldest = self.window.popleft()
            if oldest in self.low:
                self.low.remove(oldest)
            elif oldest in self.high:
                self.high.remove(oldest)
            else:
                self.mid.remove(oldest)
                self.mid_sum -= oldest

        self._rebalance()

    def _rebalance(self):
        while len(self.low) > self.k:
            x = self.low.pop(-1)
            self.mid.add(x)
            self.mid_sum += x
        while len(self.high) > self.k:
            x = self.high.pop(0)
            self.mid.add(x)
            self.mid_sum += x
        while len(self.low) < self.k and self.mid:
            x = self.mid.pop(0)
            self.mid_sum -= x
            self.low.add(x)
        while len(self.high) < self.k and self.mid:
            x = self.mid.pop(-1)
            self.mid_sum -= x
            self.high.add(x)

    def calculate_mk_average(self) -> int:
        if len(self.window) < self.m:
            return -1

        return self.mid_sum // (self.m - 2 * self.k)
