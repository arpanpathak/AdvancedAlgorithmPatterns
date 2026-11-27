def find_error_nums(nums: list[int]) -> list[int]:
    """
    @param nums: array with one duplicate
    @return:     [duplicate, missing]
    """
    seen = set()
    duplicate = -1
    actual_sum = 0

    for num in nums:
        if num in seen:
            duplicate = num
        seen.add(num)
        actual_sum += num

    expected = len(nums) * (len(nums) + 1) // 2
    missing = expected - (actual_sum - duplicate)

    return [duplicate, missing]
