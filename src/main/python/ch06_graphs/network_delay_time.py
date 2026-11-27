import heapq

def network_delay_time(times: list[list[int]], n: int, k: int) -> int:
    """
    @param times: directed [u, v, weight] edges
    @param n:     node count (1-indexed)
    @param k:     source node
    @return:      time for all nodes to receive the signal, or -1
    """
    adj = {}

    for u, v, w in times:
        adj.setdefault(u, []).append((v, w))

    dist = {i: float("inf") for i in range(1, n + 1)}
    dist[k] = 0
    pq = [(0, k)]

    visited = 0
    max_delay = 0

    while pq:
        time, u = heapq.heappop(pq)

        if time > dist[u]:
            continue                        # stale entry

        visited += 1
        max_delay = max(max_delay, time)

        for v, w in adj.get(u, []):
            if dist[u] + w < dist[v]:       # relaxation
                dist[v] = dist[u] + w
                heapq.heappush(pq, (dist[v], v))

    return max_delay if visited == n else -1
