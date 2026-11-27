def garden_no_adj(n: int, paths: list[list[int]]) -> list[int]:
    """
    @param n:     vertex count
    @param paths: undirected edges (1-based)
    @return:      a valid 4-coloring
    """
    graph = [[] for _ in range(n)]

    for u, v in paths:
        graph[u - 1].append(v - 1)
        graph[v - 1].append(u - 1)

    colors = [0] * n

    for i in range(n):
        used = {colors[nb] for nb in graph[i] if colors[nb]}

        for c in range(1, 5):
            if c not in used:
                colors[i] = c
                break

    return colors
