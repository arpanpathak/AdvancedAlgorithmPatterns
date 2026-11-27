def remove_duplicates(nums: list[int]) -> int:
    """
    @param nums: sorted array (mutated)
    @return:     new length with <= 2 of each value
    """
    index = 0
    count = 1

    for i in range(1, len(nums)):
        count = count + 1 if nums[i] == nums[i - 1] else 1

        if count <= 2:
            index += 1
            nums[index] = nums[i]

    return index + 1
