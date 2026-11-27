from collections import deque

def shortest_path_binary_matrix(grid: list[list[int]]) -> int:
    n, m = len(grid), len(grid[0])
    if grid[0][0] == 1 or grid[n - 1][m - 1] == 1:
        return -1

    directions = (
        (-1, 0), (1, 0), (0, -1), (0, 1),
        (-1, -1), (-1, 1), (1, -1), (1, 1),
    )

    grid[0][0] = 2
    queue: deque[tuple[int, int, int]] = deque([(0, 0, 1)])

    while queue:
        row, col, dist = queue.popleft()
        if row == n - 1 and col == m - 1:
            return dist

        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] == 0:
                grid[nr][nc] = 2
                queue.append((nr, nc, dist + 1))

    return -1
