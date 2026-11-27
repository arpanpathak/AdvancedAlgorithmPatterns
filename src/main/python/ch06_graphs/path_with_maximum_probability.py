import heapq

def max_probability(n: int, edges: list[list[int]], succ_prob: list[float],
                    start_node: int, end_node: int) -> float:
    """
    @param n:          node count
    @param edges:      undirected edges
    @param succ_prob:  edge probabilities
    @param start_node: start
    @param end_node:   end
    @return:           max path probability
    """
    graph = [[] for _ in range(n)]

    for (u, v), p in zip(edges, succ_prob):
        graph[u].append((v, p))
        graph[v].append((u, p))

    probs = [0.0] * n
    pq = [(-1.0, start_node)]
    probs[start_node] = 1.0

    while pq:
        neg_p, node = heapq.heappop(pq)
        p = -neg_p

        if node == end_node:
            return p

        for nxt, ep in graph[node]:
            np = p * ep
            if np > probs[nxt]:
                probs[nxt] = np
                heapq.heappush(pq, (-np, nxt))

    return 0.0
