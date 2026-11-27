def cherry_pickup(grid: list[list[int]]) -> int:
    """
    @param grid: cherry grid (1 cherry, 0 empty, -1 blocked)
    @return:     max cherries collected on the round trip
    """
    n = len(grid)
    from functools import lru_cache

    @lru_cache(None)
    def dfs(row: int, c1: int, c2: int) -> int:
        row2 = row + c1 - c2
        if row >= n or c1 >= n or row2 >= n or c2 >= n:
            return float("-inf")
        if grid[row][c1] == -1 or grid[row2][c2] == -1:
            return float("-inf")
        if row == n - 1 and c1 == n - 1 and c2 == n - 1:
            return grid[n - 1][n - 1]

        cherries = grid[row][c1] + (0 if c1 == c2 else grid[row2][c2])
        cherries += max(
            dfs(row + 1, c1, c2), dfs(row + 1, c1, c2 + 1),
            dfs(row + 1, c1 + 1, c2), dfs(row + 1, c1 + 1, c2 + 1),
        )
        return cherries

    return max(0, dfs(0, 0, 0))
