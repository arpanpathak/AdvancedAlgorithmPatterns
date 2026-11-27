def max_sub_array(nums: list[int]) -> int:
    """
    @param nums: input array (may be negative)
    @return:     max sum of a contiguous subarray
    """
    best_ending = best = nums[0]

    for num in nums[1:]:
        best_ending = max(num, best_ending + num)   # carry or restart
        best = max(best, best_ending)

    return best
