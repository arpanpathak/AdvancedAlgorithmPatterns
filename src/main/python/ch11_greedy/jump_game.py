def can_jump(nums: list[int]) -> bool:
    """
    @param nums: nums[i] = max jump length from index i
    @return:     true iff index n-1 is reachable from index 0
    """
    max_reach = 0

    for i, jump in enumerate(nums):
        if i > max_reach:            # index i is unreachable
            return False
        max_reach = max(max_reach, i + jump)
        if max_reach >= len(nums) - 1:
            return True

    return True
