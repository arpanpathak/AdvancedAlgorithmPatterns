from sortedcontainers import SortedSet
# or a plain set + heap; the standard solution uses heap + lazy deletion

class NumberContainers:
    def __init__(self):
        self.index_to_number = {}
        self.number_to_indices = {}

    def change(self, index: int, number: int) -> None:
        if index in self.index_to_number:
            old = self.index_to_number[index]
            self.number_to_indices[old].discard(index)

        self.index_to_number[index] = number
        self.number_to_indices.setdefault(number, set()).add(index)

    def find(self, number: int) -> int:
        s = self.number_to_indices.get(number)
        return min(s) if s else -1
