def find_cut_vertices(n: int, connections: list[list[int]]) -> set[int]:
    """
    @param n:           vertex count
    @param connections: undirected edges
    @return:            articulation points
    """
    graph = [[] for _ in range(n)]

    for u, v in connections:
        graph[u].append(v)
        graph[v].append(u)

    label = [-1] * n
    low = [0] * n
    time = 0
    cuts = set()

    def dfs(u: int, parent: int) -> None:
        nonlocal time
        label[u] = low[u] = time
        time += 1
        children = 0

        for v in graph[u]:
            if v == parent:
                continue

            if label[v] == -1:
                children += 1
                dfs(v, u)
                low[u] = min(low[u], low[v])

                if parent == -1 and children >= 2:
                    cuts.add(u)                     # root rule
                if parent != -1 and low[v] >= label[u]:
                    cuts.add(u)                     # non-root rule
            else:
                low[u] = min(low[u], label[v])      # back edge

    for i in range(n):
        if label[i] == -1:
            dfs(i, -1)

    return cuts
