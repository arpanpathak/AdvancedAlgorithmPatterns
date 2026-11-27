class MyHashMap:
    """@param key: non-negative key"""

    def __init__(self):
        self.size = 10007                       # prime: spreads keys evenly
        self.buckets = [[] for _ in range(self.size)]   # chaining

    def _hash(self, key: int) -> int:
        return key % self.size

    def put(self, key: int, value: int) -> None:
        bucket = self.buckets[self._hash(key)]

        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)        # update existing
                return
        bucket.append((key, value))             # append new

    def get(self, key: int) -> int:
        for k, v in self.buckets[self._hash(key)]:
            if k == key:
                return v

        return -1

    def remove(self, key: int) -> None:
        bucket = self.buckets[self._hash(key)]

        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                return
