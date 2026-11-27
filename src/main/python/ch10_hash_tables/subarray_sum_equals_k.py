def subarray_sum(nums: list[int], k: int) -> int:
    """
    @param nums: input array (may contain negatives)
    @param k:    target subarray sum
    @return:     number of contiguous subarrays with sum == k
    """
    freq = {0: 1}                      # the empty prefix
    count = 0
    total = 0

    for num in nums:
        total += num
        count += freq.get(total - k, 0)   # earlier prefixes completing a k-sum window
        freq[total] = freq.get(total, 0) + 1

    return count
