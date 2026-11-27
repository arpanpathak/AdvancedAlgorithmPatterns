def remove_element(nums: list[int], val: int) -> int:
    """
    @param nums: array (mutated)
    @param val:  value to remove
    @return:     new length
    """
    i = 0

    for j, num in enumerate(nums):
        if num != val:
            nums[i] = num
            i += 1

    return i
