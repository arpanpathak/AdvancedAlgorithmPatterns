def stone_game(piles: list[int]) -> bool:
    """
    @param piles: stone piles
    @return:      true iff the first player can win
    """
    from functools import lru_cache

    @lru_cache(None)
    def solve(i: int, j: int) -> int:
        if i > j:
            return 0

        return max(piles[i] - solve(i + 1, j), piles[j] - solve(i, j - 1))

    return solve(0, len(piles) - 1) > 0
