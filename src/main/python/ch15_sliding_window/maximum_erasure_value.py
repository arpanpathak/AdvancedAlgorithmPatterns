def maximum_unique_subarray(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     max sum of a subarray with all distinct elements
    """
    seen = set()
    total = best = 0
    start = 0

    for num in nums:
        while num in seen:               # shrink past the duplicate
            total -= nums[start]
            seen.remove(nums[start])
            start += 1
        total += num
        best = max(best, total)
        seen.add(num)

    return best
