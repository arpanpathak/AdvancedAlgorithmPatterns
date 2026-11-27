import threading
from collections import OrderedDict

class ShardedLruCache:
    """@param total_capacity: total entries  @param shard_count: power of 2"""

    def __init__(self, total_capacity: int, shard_count: int = 16):
        assert shard_count > 0 and (shard_count & (shard_count - 1)) == 0
        self.shard_count = shard_count
        base, rem = divmod(total_capacity, shard_count)
        self.shards = [_Shard(base + (1 if i < rem else 0)) for i in range(shard_count)]

    def _shard_of(self, key):
        h = hash(key)                        # Python ints hash to themselves
        h ^= h >> 16                         # spread
        return self.shards[h & (self.shard_count - 1)]   # power-of-2 mask

    def get(self, key): return self._shard_of(key).get(key)
    def put(self, key, value): self._shard_of(key).put(key, value)
    def remove(self, key): return self._shard_of(key).remove(key)

class _Shard:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.lock = threading.Lock()
        self.cache = OrderedDict()           # access-order by move_to_end

    def get(self, key):
        with self.lock:
            if key not in self.cache:
                return None
            self.cache.move_to_end(key)      # refresh recency
            return self.cache[key]

    def put(self, key, value):
        with self.lock:
            if key in self.cache:
                self.cache.move_to_end(key)  # refresh recency on update
            self.cache[key] = value

            while len(self.cache) > self.capacity:
                self.cache.popitem(last=False)   # auto-evict the LRU (head)

    def remove(self, key):
        with self.lock:
            return self.cache.pop(key, None)
