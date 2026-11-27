def first_missing_positive(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     smallest positive integer missing from nums
    """
    n = len(nums)

    for i in range(n):                       # sanitize non-positives
        if nums[i] <= 0:
            nums[i] = n + 1

    for i in range(n):                       # mark presence via the sign
        v = abs(nums[i])
        if 1 <= v <= n and nums[v - 1] > 0:
            nums[v - 1] = -nums[v - 1]

    for i in range(n):                       # first unmarked cell
        if nums[i] > 0:
            return i + 1

    return n + 1
