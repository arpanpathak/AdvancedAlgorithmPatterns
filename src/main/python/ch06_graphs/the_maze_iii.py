import heapq

def find_shortest_way(maze: list[list[int]], ball: list[int], hole: list[int]) -> str:
    """
    @param maze: 0/1 maze
    @param ball: start cell
    @param hole: target cell
    @return:     shortest path directions, or "impossible"
    """
    m, n = len(maze), len(maze[0])
    dirs = ((1, 0, "d"), (0, -1, "l"), (0, 1, "r"), (-1, 0, "u"))

    pq = [(0, ball[0], ball[1], "")]
    best = {}

    while pq:
        dist, x, y, path = heapq.heappop(pq)

        if (x, y) == (hole[0], hole[1]):
            return path
        if best.get((x, y), (float("inf"), "")) < (dist, path):
            continue

        for dr, dc, d in dirs:
            nx, ny, nd = x, y, dist

            while 0 <= nx + dr < m and 0 <= ny + dc < n and maze[nx + dr][ny + dc] == 0:
                nx += dr
                ny += dc
                nd += 1

                if (nx, ny) == (hole[0], hole[1]):
                    break

            if (nd, path + d) < best.get((nx, ny), (float("inf"), "")):
                best[(nx, ny)] = (nd, path + d)
                heapq.heappush(pq, (nd, nx, ny, path + d))

    return "impossible"
