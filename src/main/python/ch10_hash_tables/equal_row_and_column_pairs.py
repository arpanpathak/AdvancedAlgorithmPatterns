def equal_pairs(grid: list[list[int]]) -> int:
    """
    @param grid: n x n grid
    @return:     count of equal row/column pairs
    """
    rows = {}

    for row in grid:
        rows[tuple(row)] = rows.get(tuple(row), 0) + 1

    count = 0

    for c in range(len(grid)):
        col = tuple(grid[r][c] for r in range(len(grid)))
        count += rows.get(col, 0)

    return count
