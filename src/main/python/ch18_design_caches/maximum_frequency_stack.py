from collections import defaultdict, deque

class FreqStack:
    def __init__(self):
        self.freq = defaultdict(int)
        self.groups = defaultdict(deque)
        self.max_freq = 0

    def push(self, val: int) -> None:
        self.freq[val] += 1
        count = self.freq[val]
        self.max_freq = max(self.max_freq, count)
        self.groups[count].append(val)

    def pop(self) -> int:
        value = self.groups[self.max_freq].pop()
        self.freq[value] -= 1

        if not self.groups[self.max_freq]:
            self.max_freq -= 1

        return value
