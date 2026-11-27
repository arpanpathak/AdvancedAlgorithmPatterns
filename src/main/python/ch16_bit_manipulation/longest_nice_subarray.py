def longest_nice_subarray(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     longest nice subarray
    """
    left = 0
    mask = 0
    best = 0

    for right, num in enumerate(nums):
        while mask & num:
            mask ^= nums[left]
            left += 1

        mask |= num
        best = max(best, right - left + 1)

    return best
