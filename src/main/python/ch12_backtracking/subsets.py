def subsets(nums: list[int]) -> list[list[int]]:
    """
    @param nums: array of distinct integers
    @return:     every subset of nums (the power set)
    """
    result = []
    current = []

    def backtrack(start: int) -> None:
        result.append(current[:])              # record this node: it IS a subset

        for i in range(start, len(nums)):
            current.append(nums[i])            # include nums[i]
            backtrack(i + 1)
            current.pop()                      # undo

    backtrack(0)
    return result
