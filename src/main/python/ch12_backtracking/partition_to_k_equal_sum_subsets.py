def can_partition_k_subsets(nums: list[int], k: int) -> bool:
    """
    @param nums: input array
    @param k:    number of equal-sum subsets
    @return:     true iff nums partitions into k equal-sum subsets
    """
    total = sum(nums)
    if total % k != 0:
        return False                         # equal sums need an integer target

    target = total // k
    nums.sort(reverse=True)                  # big-first: fail fast on impossible elements
    used = [False] * len(nums)

    def backtrack(start: int, cur: int, remaining: int) -> bool:
        if remaining == 0:
            return True
        if cur == target:
            return backtrack(0, 0, remaining - 1)    # this subset is complete

        for i in range(start, len(nums)):
            if not used[i] and cur + nums[i] <= target:
                used[i] = True
                if backtrack(i + 1, cur + nums[i], remaining):
                    return True
                used[i] = False                        # undo

        return False

    return backtrack(0, 0, k)
