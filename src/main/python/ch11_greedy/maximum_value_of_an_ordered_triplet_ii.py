def maximum_triplet_value(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     max (nums[i] - nums[j]) * nums[k]
    """
    best = max_value = max_diff = 0

    for k in nums:
        best = max(best, max_diff * k)

        max_diff = max(max_diff, max_value - k)
        max_value = max(max_value, k)

    return best
