def find_missing_ranges(nums: list[int], lower: int, upper: int) -> list[list[int]]:
    """
    @param nums:  sorted numbers
    @param lower: lower bound
    @param upper: upper bound
    @return:      missing ranges
    """
    result = []
    pointer = lower

    for num in nums:
        if num > pointer:
            result.append([pointer, num - 1])
        pointer = num + 1

    if pointer <= upper:
        result.append([pointer, upper])

    return result
