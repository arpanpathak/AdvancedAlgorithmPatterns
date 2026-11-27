from bisect import bisect_left

def min_abs_difference(nums: list[int], goal: int) -> int:
    """
    @param nums: input array
    @param goal: target sum
    @return:     min |subsequence sum - goal|
    """
    def generate(start: int, end: int) -> list[int]:
        sums = []
        count = end - start

        for mask in range(1 << count):
            total = 0

            for i in range(count):
                if mask & (1 << i):
                    total += nums[start + i]
            sums.append(total)

        return sums

    left = set(generate(0, len(nums) // 2))
    right = sorted(generate(len(nums) // 2, len(nums)))

    best = float("inf")

    for l in left:
        target = goal - l
        idx = bisect_left(right, target)

        for c in (idx - 1, idx, idx + 1):
            if 0 <= c < len(right):
                best = min(best, abs(goal - (l + right[c])))

    return best
