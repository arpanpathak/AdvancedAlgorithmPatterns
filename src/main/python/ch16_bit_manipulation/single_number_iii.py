def single_number(nums: list[int]) -> list[int]:
    """
    @param nums: every element appears twice except two
    @return:     the two elements that appear once
    """
    xor = 0

    for num in nums:
        xor ^= num                          # a xor b

    lowbit = xor & -xor                     # rightmost set bit where a and b differ
    a = b = 0

    for num in nums:
        if num & lowbit:
            a ^= num                        # group with the bit set
        else:
            b ^= num                        # group without it

    return [a, b]
