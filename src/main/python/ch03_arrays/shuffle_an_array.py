import random

class Solution:
    """@param nums: the array to shuffle and reset"""

    def __init__(self, nums: list[int]):
        self.original = nums[:]

    def reset(self) -> list[int]:
        return self.original[:]

    def shuffle(self) -> list[int]:
        a = self.original[:]

        for i in range(len(a) - 1, 0, -1):
            j = random.randint(0, i)        # uniform in [0, i]
            a[i], a[j] = a[j], a[i]

        return a
