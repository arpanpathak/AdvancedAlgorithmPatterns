def array_sign(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     sign of the product (1, -1, 0)
    """
    negatives = 0

    for num in nums:
        if num == 0:
            return 0
        if num < 0:
            negatives += 1

    return 1 if negatives % 2 == 0 else -1
