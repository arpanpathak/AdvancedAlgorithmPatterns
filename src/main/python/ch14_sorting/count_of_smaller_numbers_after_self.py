class Fenwick:
    def __init__(self, size: int):
        self.tree = [0] * (size + 1)

    def update(self, i: int, delta: int) -> None:
        while i < len(self.tree):
            self.tree[i] += delta
            i += i & -i

    def query(self, i: int) -> int:
        total = 0

        while i > 0:
            total += self.tree[i]
            i -= i & -i

        return total

def count_smaller(nums: list[int]) -> list[int]:
    """
    @param nums: input array
    @return:     count of smaller elements to the right for each position
    """
    rank = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}
    bit = Fenwick(len(rank))
    result = [0] * len(nums)

    for i in range(len(nums) - 1, -1, -1):
        r = rank[nums[i]]
        result[i] = bit.query(r - 1)     # strictly smaller
        bit.update(r, 1)

    return result
