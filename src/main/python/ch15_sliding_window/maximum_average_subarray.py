def find_max_average(nums: list[int], k: int) -> float:
    """
    @param nums: input array
    @param k:    window size
    @return:     maximum average of any length-k subarray
    """
    window_sum = 0
    max_average = float("-inf")          # not 0: negative windows must count

    for i, num in enumerate(nums):
        window_sum += num                # the entering element

        if i >= k - 1:                   # window is full
            max_average = max(max_average, window_sum / k)
            window_sum -= nums[i - k + 1]   # the leaving element

    return max_average
