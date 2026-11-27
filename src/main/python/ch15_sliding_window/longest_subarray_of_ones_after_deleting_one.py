def longest_subarray(nums: list[int]) -> int:
    """
    @param nums: binary array
    @return:     longest subarray of 1s after deleting one element
    """
    zeros = 0
    start = 0
    best = 0

    for i, num in enumerate(nums):
        zeros += 1 - num

        while zeros > 1:
            zeros -= 1 - nums[start]
            start += 1

        best = max(best, i - start)

    return best
