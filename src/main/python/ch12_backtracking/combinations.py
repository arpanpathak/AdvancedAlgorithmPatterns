def combine(n: int, k: int) -> list[list[int]]:
    """
    @param n: upper bound
    @param k: combination size
    @return:  all k-combinations of 1..n
    """
    result = []

    def backtrack(start: int, current: list[int]) -> None:
        if len(current) == k:
            result.append(current[:])
            return

        for i in range(start, n + 1):
            current.append(i)
            backtrack(i + 1, current)
            current.pop()

    backtrack(1, [])
    return result
