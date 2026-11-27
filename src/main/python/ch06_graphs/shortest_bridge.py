from collections import deque

def shortest_bridge(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1 grid with two islands
    @return:     min water cells to flip
    """
    n = len(grid)
    dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))
    queue = deque()

    def dfs(x, y):
        if not (0 <= x < n and 0 <= y < n) or grid[x][y] != 1:
            return
        grid[x][y] = 2
        queue.append((x, y))

        for dx, dy in dirs:
            dfs(x + dx, y + dy)

    for i in range(n):
        for j in range(n):
            if grid[i][j] == 1:
                dfs(i, j)
                break
        else:
            continue
        break

    distance = 0

    while queue:
        for _ in range(len(queue)):
            x, y = queue.popleft()

            for dx, dy in dirs:
                nx, ny = x + dx, y + dy
                if not (0 <= nx < n and 0 <= ny < n):
                    continue

                if grid[nx][ny] == 1:
                    return distance
                if grid[nx][ny] == 0:
                    grid[nx][ny] = 2
                    queue.append((nx, ny))

        distance += 1

    return -1
