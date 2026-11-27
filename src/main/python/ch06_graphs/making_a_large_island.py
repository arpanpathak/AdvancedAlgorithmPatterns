def largest_island(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1 grid (mutated with island IDs)
    @return:      max island area after flipping one 0
    """
    n = len(grid)
    dirs = ((0, 1), (0, -1), (1, 0), (-1, 0))
    sizes = {}
    best = 0
    island_id = 2

    def dfs(r, c, iid):
        if not (0 <= r < n and 0 <= c < n) or grid[r][c] != 1:
            return 0
        grid[r][c] = iid
        return 1 + sum(dfs(r + dr, c + dc, iid) for dr, dc in dirs)

    for r in range(n):
        for c in range(n):
            if grid[r][c] == 1:
                size = dfs(r, c, island_id)
                sizes[island_id] = size
                best = max(best, size)
                island_id += 1

    for r in range(n):
        for c in range(n):
            if grid[r][c] == 0:
                seen = set()

                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] > 1:
                        seen.add(grid[nr][nc])
                best = max(best, 1 + sum(sizes[i] for i in seen))

    return best
