def zero_filled_subarray(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     count of zero-only subarrays
    """
    count = 0
    run = 0

    for num in nums:
        if num == 0:
            run += 1
            count += run
        else:
            run = 0

    return count
