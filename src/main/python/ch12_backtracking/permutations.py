def permute(nums: list[int]) -> list[list[int]]:
    """
    @param nums: array of distinct integers
    @return:     every permutation of nums
    """
    result = []

    def backtrack(start: int) -> None:
        if start == len(nums) - 1:           # one element left: a complete permutation
            result.append(nums[:])
            return

        for i in range(start, len(nums)):
            nums[start], nums[i] = nums[i], nums[start]   # swap: choose for position start
            backtrack(start + 1)                          # fix the rest
            nums[start], nums[i] = nums[i], nums[start]   # swap back: undo

    backtrack(0)
    return result
