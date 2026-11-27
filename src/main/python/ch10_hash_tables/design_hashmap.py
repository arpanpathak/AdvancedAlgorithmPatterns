class MyHashMap:
    """open addressing over a fixed array"""

    def __init__(self):
        self.table = [None] * 1000001       # key bounds

    def put(self, key: int, value: int) -> None:
        self.table[key] = value             # direct index

    def get(self, key: int) -> int:
        v = self.table[key]
        return v if v is not None else -1

    def remove(self, key: int) -> None:
        self.table[key] = None
