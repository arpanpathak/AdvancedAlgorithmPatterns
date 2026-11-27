def floyd_warshall(graph: list[list[int]]) -> list[list[int]]:
    """
    @param graph: weighted adjacency matrix
    @return:      all-pairs shortest distances
    """
    INF = 10**9
    n = len(graph)
    dist = [row[:] for row in graph]

    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] < INF and dist[k][j] < INF:
                    dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])

    return dist
