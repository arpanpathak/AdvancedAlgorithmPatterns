def check(nums: list[int]) -> bool:
    """
    @param nums: input array
    @return:     true iff sorted and rotated
    """
    count = sum(1 for i in range(len(nums)) if nums[i] > nums[(i + 1) % len(nums)])
    return count <= 1
