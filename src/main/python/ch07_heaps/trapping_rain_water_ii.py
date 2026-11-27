import heapq

def trap_rain_water(height_map: list[list[int]]) -> int:
    """
    @param height_map: m x n matrix of ground heights
    @return:           total water volume trapped
    """
    if not height_map or not height_map[0]:
        return 0

    rows, cols = len(height_map), len(height_map[0])
    visited = [[False] * cols for _ in range(rows)]
    pq = []                                        # (height, r, c) min-heap

    for r in range(rows):                          # seed the boundary
        for c in (0, cols - 1):
            heapq.heappush(pq, (height_map[r][c], r, c))
            visited[r][c] = True
    for c in range(1, cols - 1):
        for r in (0, rows - 1):
            heapq.heappush(pq, (height_map[r][c], r, c))
            visited[r][c] = True

    water = 0

    while pq:
        h, r, c = heapq.heappop(pq)                # the weakest wall now

        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc]:
                visited[nr][nc] = True
                water += max(0, h - height_map[nr][nc])
                heapq.heappush(pq, (max(h, height_map[nr][nc]), nr, nc))

    return water
