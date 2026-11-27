from collections import deque

def pacific_atlantic(heights: list[list[int]]) -> list[list[int]]:
    """
    @param heights: elevation grid
    @return:        cells draining to both oceans
    """
    rows, cols = len(heights), len(heights[0])
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def bfs(starts):
        reach = [[False] * cols for _ in range(rows)]
        queue = deque(starts)

        for r, c in starts:
            reach[r][c] = True

        while queue:
            r, c = queue.popleft()

            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if (0 <= nr < rows and 0 <= nc < cols and
                        not reach[nr][nc] and heights[nr][nc] >= heights[r][c]):
                    reach[nr][nc] = True
                    queue.append((nr, nc))

        return reach

    pacific = bfs([(r, 0) for r in range(rows)] + [(0, c) for c in range(cols)])
    atlantic = bfs([(r, cols - 1) for r in range(rows)] + [(rows - 1, c) for c in range(cols)])

    return [[r, c] for r in range(rows) for c in range(cols)
            if pacific[r][c] and atlantic[r][c]]
