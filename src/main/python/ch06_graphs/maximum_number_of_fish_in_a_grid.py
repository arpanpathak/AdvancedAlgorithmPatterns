from collections import deque

def find_max_fish(grid: list[list[int]]) -> int:
    rows, cols = len(grid), len(grid[0])
    directions = ((1, 0), (0, 1), (-1, 0), (0, -1))
    max_fish = 0

    def bfs(start_r: int, start_c: int) -> int:
        total = grid[start_r][start_c]
        grid[start_r][start_c] = 0
        queue: deque[tuple[int, int]] = deque([(start_r, start_c)])

        while queue:
            r, c = queue.popleft()

            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] > 0:
                    total += grid[nr][nc]
                    grid[nr][nc] = 0
                    queue.append((nr, nc))

        return total

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] > 0:
                max_fish = max(max_fish, bfs(r, c))

    return max_fish
