def bellman_ford(vertices: int, edges: list[tuple[int, int, int]], source: int):
    """
    @param vertices: node count
    @param edges:    weighted edges (negative allowed)
    @param source:   start node
    @return:         (distances, has_negative_cycle)
    """
    dist = [float("inf")] * vertices
    dist[source] = 0

    for _ in range(vertices - 1):                    # V-1 relaxations
        for u, v, w in edges:
            if dist[u] != float("inf") and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w

    has_negative_cycle = any(                        # V-th pass
        dist[u] != float("inf") and dist[u] + w < dist[v]

        for u, v, w in edges
    )
    return dist, has_negative_cycle
