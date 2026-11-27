def island_perimeter(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1 grid
    @return:     island perimeter
    """
    m, n = len(grid), len(grid[0])
    perimeter = 0

    for r in range(m):
        for c in range(n):
            if grid[r][c] == 1:
                perimeter += (
                    (r == 0 or grid[r - 1][c] == 0) +
                    (r == m - 1 or grid[r + 1][c] == 0) +
                    (c == 0 or grid[r][c - 1] == 0) +
                    (c == n - 1 or grid[r][c + 1] == 0)
                )

    return perimeter
