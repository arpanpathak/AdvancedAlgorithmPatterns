from collections import deque

def oranges_rotting(grid: list[list[int]]) -> int:
    """
    @param grid: 0=empty, 1=fresh, 2=rotten
    @return:      minutes until no fresh orange, or -1
    """
    rows, cols = len(grid), len(grid[0])
    queue = deque()
    fresh = 0

    for r in range(rows):                       # seed sources, count fresh
        for c in range(cols):
            if grid[r][c] == 2:
                queue.append((r, c))
            elif grid[r][c] == 1:
                fresh += 1

    if fresh == 0:
        return 0

    minutes = 0

    while queue:
        for _ in range(len(queue)):             # one minute = one full level
            r, c = queue.popleft()

            for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                    grid[nr][nc] = 2            # rot it
                    fresh -= 1
                    queue.append((nr, nc))
        minutes += 1

    return minutes - 1 if fresh == 0 else -1
