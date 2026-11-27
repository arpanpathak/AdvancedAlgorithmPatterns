def strongly_connected_components(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    """
    @param n:     number of vertices (0..n-1)
    @param edges: directed edges (from, to)
    @return:      the strongly connected components
    """
    adj = [[] for _ in range(n)]
    rev_adj = [[] for _ in range(n)]

    for u, v in edges:
        adj[u].append(v)
        rev_adj[v].append(u)            # transpose, built up front

    visited = [False] * n
    finish_order: list[int] = []

    def fill_order(v: int) -> None:     # Pass 1: finish order
        visited[v] = True

        for nxt in adj[v]:
            if not visited[nxt]:
                fill_order(nxt)
        finish_order.append(v)          # finished -> record

    for v in range(n):
        if not visited[v]:
            fill_order(v)

    visited = [False] * n
    components: list[list[int]] = []

    def dfs_transposed(v: int, comp: list[int]) -> None:
        visited[v] = True
        comp.append(v)

        for nxt in rev_adj[v]:
            if not visited[nxt]:
                dfs_transposed(nxt, comp)

    for v in reversed(finish_order):    # Pass 2: walk the transpose
        if not visited[v]:
            comp: list[int] = []
            dfs_transposed(v, comp)
            components.append(comp)

    return components
