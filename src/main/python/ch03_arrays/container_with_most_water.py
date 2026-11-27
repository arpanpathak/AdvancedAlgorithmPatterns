def max_area(height: list[int]) -> int:
    """
    @param height: wall heights
    @return:       maximum water a pair of walls can hold
    """
    start, end = 0, len(height) - 1
    best = 0

    while start < end:
        best = max(best, min(height[start], height[end]) * (end - start))

        if height[start] <= height[end]:
            start += 1                         # move the shorter wall
        else:
            end -= 1

    return best
