def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    """
    @param candidates: distinct positive numbers (unlimited use each)
    @param target:     sum to reach
    @return:           all combinations summing to target
    """
    result = []
    current = []

    def dfs(start: int, remaining: int) -> None:
        if remaining == 0:
            result.append(current[:])            # valid combination
            return
        if remaining < 0 or start >= len(candidates):
            return

        current.append(candidates[start])
        dfs(start, remaining - candidates[start])   # include: same index (repetition allowed)
        current.pop()
        dfs(start + 1, remaining)                   # exclude: next index

    dfs(0, target)
    return result
