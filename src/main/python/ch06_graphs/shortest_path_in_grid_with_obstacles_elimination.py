from collections import deque

def shortest_path(grid: list[list[int]], k: int) -> int:
    """
    @param grid: 0/1 grid
    @param k:    max obstacle eliminations
    @return:     shortest path length or -1
    """
    rows, cols = len(grid), len(grid[0])
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))

    visited = [[-1] * cols for _ in range(rows)]
    queue = deque([(0, 0, 0, k)])
    visited[0][0] = k

    while queue:
        r, c, steps, remaining = queue.popleft()

        if (r, c) == (rows - 1, cols - 1):
            return steps

        for dr, dc in dirs:
            nr, nc = r + dr, c + dc

            if 0 <= nr < rows and 0 <= nc < cols:
                nk = remaining - grid[nr][nc]
                if nk >= 0 and nk > visited[nr][nc]:
                    visited[nr][nc] = nk
                    queue.append((nr, nc, steps + 1, nk))

    return -1
