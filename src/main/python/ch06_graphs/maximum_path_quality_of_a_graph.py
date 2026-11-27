def maximal_path_quality(values: list[int], edges: list[list[int]], max_time: int) -> int:
    """
    @param values:   node values
    @param edges:    undirected weighted edges
    @param max_time: budget
    @return:         max collected quality
    """
    graph = [[] for _ in range(len(values))]

    for u, v, t in edges:
        graph[u].append((v, t))
        graph[v].append((u, t))

    best = 0
    visited = [False] * len(values)
    visited[0] = True

    def dfs(node: int, time: int, quality: int) -> None:
        nonlocal best
        if time > max_time:
            return

        if node == 0:
            best = max(best, quality)

        for nxt, t in graph[node]:
            nt = time + t
            if nt > max_time:
                continue

            if not visited[nxt]:
                visited[nxt] = True
                dfs(nxt, nt, quality + values[nxt])
                visited[nxt] = False
            else:
                dfs(nxt, nt, quality)

    dfs(0, 0, values[0])
    return best
