def max_area_of_island(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1 grid
    @return:      max island area
    """
    rows, cols = len(grid), len(grid[0])
    best = 0

    def dfs(r: int, c: int) -> int:
        if r < 0 or c < 0 or r >= rows or c >= cols or grid[r][c] == 0:
            return 0

        grid[r][c] = 0                    # sink: visited
        return 1 + dfs(r + 1, c) + dfs(r - 1, c) + dfs(r, c + 1) + dfs(r, c - 1)

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                best = max(best, dfs(r, c))

    return best
