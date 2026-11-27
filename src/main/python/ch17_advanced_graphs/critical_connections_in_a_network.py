def critical_connections(n: int, connections: list[list[int]]) -> list[list[int]]:
    """
    @param n:           number of servers
    @param connections: undirected edges
    @return:            all bridges (critical connections)
    """
    graph = [[] for _ in range(n)]

    for u, v in connections:
        graph[u].append(v)
        graph[v].append(u)

    label = [0] * n
    low = [0] * n
    visited = [False] * n
    result = []
    depth = 0

    def dfs(node: int, parent: int) -> None:
        nonlocal depth
        visited[node] = True
        label[node] = low[node] = depth
        depth += 1

        for nxt in graph[node]:
            if nxt == parent:
                continue

            if not visited[nxt]:
                dfs(nxt, node)

                if label[node] < low[nxt]:           # subtree can't reach above: bridge
                    result.append([node, nxt])
                low[node] = min(low[node], low[nxt])
            else:
                low[node] = min(low[node], label[nxt])   # back edge reach

    dfs(0, -1)
    return result
