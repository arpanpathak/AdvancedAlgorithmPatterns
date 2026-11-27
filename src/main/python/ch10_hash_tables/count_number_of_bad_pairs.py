from collections import defaultdict

def count_bad_pairs(nums: list[int]) -> int:
    freq: dict[int, int] = defaultdict(int)
    good_pairs = 0

    for i, val in enumerate(nums):
        key = val - i
        good_pairs += freq[key]
        freq[key] += 1

    n = len(nums)
    total_pairs = n * (n - 1) // 2
    return total_pairs - good_pairs
