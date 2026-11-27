def permute_unique(nums: list[int]) -> list[list[int]]:
    """
    @param nums: array with possible duplicates
    @return:     all unique permutations
    """
    result = []

    def backtrack(index: int) -> None:
        if index == len(nums):
            result.append(nums[:])
            return

        seen = set()                            # values already placed at this slot

        for i in range(index, len(nums)):
            if nums[i] in seen:
                continue                        # duplicate subtree
            seen.add(nums[i])

            nums[index], nums[i] = nums[i], nums[index]
            backtrack(index + 1)
            nums[index], nums[i] = nums[i], nums[index]   # undo

    backtrack(0)
    return result
