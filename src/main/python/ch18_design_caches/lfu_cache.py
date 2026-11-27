from collections import OrderedDict

class LFUCache:
    """@param capacity: max entries before eviction"""

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.vals = {}                       # key -> value
        self.freq = {}                       # key -> count
        self.lists = {1: OrderedDict()}      # count -> keys (LRU order)
        self.min = 1

    def _bump(self, key: int) -> None:
        count = self.freq[key]
        self.freq[key] = count + 1
        del self.lists[count][key]           # leave the old bucket
        if count == self.min and not self.lists[count]:
            self.min += 1                    # min bucket emptied: raise it
        self.lists.setdefault(count + 1, OrderedDict())[key] = None   # new bucket

    def get(self, key: int) -> int:
        """@return: value, or -1 if absent (and bumps the key's frequency)"""
        if key not in self.vals:
            return -1
        self._bump(key)
        return self.vals[key]

    def put(self, key: int, value: int) -> None:
        """@param key: key to store  @param value: value to store"""
        if self.capacity <= 0:
            return
        if key in self.vals:
            self.vals[key] = value
            self._bump(key)                  # update + bump frequency
            return
        if len(self.vals) >= self.capacity:  # evict: LRU of the min bucket
            evict = next(iter(self.lists[self.min]))
            del self.lists[self.min][evict]
            del self.vals[evict], self.freq[evict]
        self.vals[key] = value
        self.freq[key] = 1
        self.min = 1
        self.lists[1][key] = None
