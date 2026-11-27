def two_sum(numbers: list[int], target: int) -> list[int]:
    """
    @param numbers: the 1-indexed sorted array
    @param target:  the sum to find
    @return:        the 1-based indices [i, j] of the two numbers, or empty if none
    """
    start, end = 0, len(numbers) - 1

    while start < end:
        s = numbers[start] + numbers[end]
        if s == target:
            return [start + 1, end + 1]
        if s < target:
            start += 1          # need a bigger sum -> advance left
        else:
            end -= 1            # need a smaller sum -> retreat right

    return []
