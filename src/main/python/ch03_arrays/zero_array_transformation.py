def is_zero_array(nums: list[int], queries: list[list[int]]) -> bool:
    """
    @param nums:    target array
    @param queries: [l, r] decrement ranges
    @return:        true iff nums can be zeroed
    """
    n = len(nums)
    diff = [0] * (n + 1)

    for l, r in queries:
        diff[l] += 1
        if r + 1 < n:
            diff[r + 1] -= 1

    total = 0

    for i in range(n):
        total += diff[i]
        if total < nums[i]:
            return False

    return True
