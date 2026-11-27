from collections import deque

def shortest_distance(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1/2 grid
    @return:      min total distance or -1
    """
    rows, cols = len(grid), len(grid[0])
    total = [[0] * cols for _ in range(rows)]
    dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))
    marker = 0
    buildings = 0

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                buildings += 1
                queue = deque([(r, c)])
                dist = 1

                while queue:
                    for _ in range(len(queue)):
                        cr, cc = queue.popleft()

                        for dr, dc in dirs:
                            nr, nc = cr + dr, cc + dc

                            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == marker:
                                grid[nr][nc] = marker - 1
                                total[nr][nc] += dist
                                queue.append((nr, nc))

                    dist += 1

                marker -= 1

    best = float("inf")

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == marker:
                best = min(best, total[r][c])

    return -1 if best == float("inf") else best
