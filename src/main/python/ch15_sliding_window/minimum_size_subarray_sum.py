def min_sub_array_len(target: int, nums: list[int]) -> int:
    """
    @param target: minimum sum required
    @param nums:   positive integers
    @return:       minimum window length with sum >= target, or 0
    """
    start = 0
    total = 0
    min_len = float("inf")

    for i, num in enumerate(nums):
        total += num                            # expand

        while total >= target:                  # valid: record and shrink
            min_len = min(min_len, i - start + 1)
            total -= nums[start]                # shrink
            start += 1

    return min_len if min_len != float("inf") else 0
