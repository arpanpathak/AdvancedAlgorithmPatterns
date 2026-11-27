import random

class Solution:
    def __init__(self, nums: list[int]):
        self.map = {}

        for i, num in enumerate(nums):
            self.map.setdefault(num, []).append(i)

    def pick(self, target: int) -> int:
        indices = self.map[target]
        return random.choice(indices)
