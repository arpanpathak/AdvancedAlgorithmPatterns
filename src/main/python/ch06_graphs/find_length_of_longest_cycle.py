def longest_cycle(edges: list[int]) -> int:
    """
    @param edges: functional graph edges
    @return:      longest cycle length, or -1
    """
    color = [0] * len(edges)      # 0 unvisited, 1 visiting, 2 visited
    dist = {}
    best = -1

    def dfs(node: int, d: int) -> None:
        nonlocal best
        if color[node] == 2:
            return
        if color[node] == 1:
            best = max(best, d - dist[node])
            return

        color[node] = 1
        dist[node] = d
        if edges[node] != -1:
            dfs(edges[node], d + 1)
        color[node] = 2

    for i in range(len(edges)):
        if color[i] == 0:
            dfs(i, 0)

    return best
