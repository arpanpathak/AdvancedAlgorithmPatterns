from collections import OrderedDict

class LRUCache:
    """@param capacity: max entries before eviction"""

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()          # insertion order = recency (tail = most recent)

    def get(self, key: int) -> int:
        """@return: value, or -1 if absent (and marks the key recently used)"""
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)         # refresh recency
        return self.cache[key]

    def put(self, key: int, value: int) -> None:
        """@param key: key to store  @param value: value to store"""
        if key in self.cache:
            self.cache.move_to_end(key)     # refresh recency on update
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)  # evict the LRU (the head)
