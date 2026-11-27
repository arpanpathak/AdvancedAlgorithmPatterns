def remove_duplicates(nums: list[int]) -> int:
    """
    @param nums: sorted array (modified in place)
    @return:     new length with unique prefix
    """
    write = 0

    for i in range(1, len(nums)):
        if nums[write] != nums[i]:
            write += 1
            nums[write] = nums[i]

    return write + 1
