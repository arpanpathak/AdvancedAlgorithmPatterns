def combination_sum3(k: int, n: int) -> list[list[int]]:
    """
    @param k: how many numbers
    @param n: target sum
    @return:  all k distinct 1..9 numbers summing to n
    """
    result = []

    def dfs(start: int, remaining: int, cur: list[int]) -> None:
        if len(cur) == k and remaining == 0:
            result.append(cur[:])
            return

        for i in range(start, 10):
            if remaining - i < 0:
                break                       # prune: too big
            cur.append(i)
            dfs(i + 1, remaining - i, cur)
            cur.pop()                       # undo

    dfs(1, n, [])
    return result
