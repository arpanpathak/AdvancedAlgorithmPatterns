def subsets_with_dup(nums: list[int]) -> list[list[int]]:
    """
    @param nums: array with possible duplicates
    @return:     all distinct subsets
    """
    nums.sort()
    result = []

    def backtrack(start: int, current: list[int]) -> None:
        result.append(current[:])

        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue

            current.append(nums[i])
            backtrack(i + 1, current)
            current.pop()

    backtrack(0, [])
    return result
