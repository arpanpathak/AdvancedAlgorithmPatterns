def max_product(nums: list[int]) -> int:
    """
    @param nums: the integer array (may contain negatives and zeros)
    @return:     the maximum product of any contiguous non-empty subarray
    """
    max_end = min_end = result = nums[0]

    for x in nums[1:]:
        new_max = max(x, max_end * x, min_end * x)   # start fresh / extend max / flip min
        new_min = min(x, max_end * x, min_end * x)
        max_end, min_end = new_max, new_min
        result = max(result, max_end)

    return result
