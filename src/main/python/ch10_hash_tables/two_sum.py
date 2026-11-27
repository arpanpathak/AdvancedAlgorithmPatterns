def two_sum(nums: list[int], target: int) -> list[int]:
    """
    @param nums:   array of integers (exactly one solution exists)
    @param target: desired sum
    @return:       indices of the two elements summing to target
    """
    seen = {}                                  # value -> index (already visited)

    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return [seen[complement], i]
        seen[num] = i

    return []
