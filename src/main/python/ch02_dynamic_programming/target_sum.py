def find_target_sum_ways(nums: list[int], target: int) -> int:
    """
    @param nums:   input values
    @param target: target expression sum
    @return:       number of +/- assignments reaching target
    """
    from functools import lru_cache

    @lru_cache(None)
    def ways(i: int, s: int) -> int:
        if i == len(nums):
            return 1 if s == target else 0

        return ways(i + 1, s + nums[i]) + ways(i + 1, s - nums[i])

    return ways(0, 0)
