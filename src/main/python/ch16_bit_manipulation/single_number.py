def single_number(nums: list[int]) -> int:
    """
    @param nums: every element appears twice except one
    @return:     the element that appears once
    """
    xor = 0

    for num in nums:
        xor ^= num                   # pairs cancel, singleton survives

    return xor
