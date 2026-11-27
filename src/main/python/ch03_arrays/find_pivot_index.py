def pivot_index(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     leftmost pivot index, or -1
    """
    total = sum(nums)
    prefix = 0

    for i, num in enumerate(nums):
        if prefix == total - prefix - num:
            return i
        prefix += num

    return -1
