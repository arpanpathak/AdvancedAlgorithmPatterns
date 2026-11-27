import heapq

def min_cost_to_supply_water(n: int, wells: list[int], pipes: list[list[int]]) -> int:
    """
    @param n:     house count
    @param wells: well costs
    @param pipes: pipe edges
    @return:      min water cost
    """
    graph = [[] for _ in range(n + 1)]

    for i, cost in enumerate(wells, start=1):
        graph[0].append((i, cost))
    for u, v, cost in pipes:
        graph[u].append((v, cost))
        graph[v].append((u, cost))

    pq = [(0, 0)]
    visited = [False] * (n + 1)
    total = 0

    while pq:
        cost, node = heapq.heappop(pq)
        if visited[node]:
            continue

        visited[node] = True
        total += cost

        for nxt, c in graph[node]:
            if not visited[nxt]:
                heapq.heappush(pq, (c, nxt))

    return total
