import random

class RandomizedSet:
    def __init__(self):
        self.list = []
        self.index = {}

    def insert(self, val: int) -> bool:
        """@return: true if newly inserted, false if already present"""
        if val in self.index:
            return False                     # already present
        self.index[val] = len(self.list)
        self.list.append(val)
        return True

    def remove(self, val: int) -> bool:
        """@return: true if removed, false if absent"""
        if val not in self.index:
            return False                     # absent
        pos = self.index[val]
        last = self.list[-1]
        self.list[pos] = last                # last element fills the hole
        self.index[last] = pos               # ...and its index follows
        self.list.pop()                      # pop the back
        del self.index[val]
        return True

    def get_random(self) -> int:
        """@return: a uniformly random existing value"""
        return random.choice(self.list)
