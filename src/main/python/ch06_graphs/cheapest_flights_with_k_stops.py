import heapq

def find_cheapest_price(n: int, flights: list[list[int]], src: int, dst: int, k: int) -> int:
    """
    @param n:       number of cities (0..n-1)
    @param flights: flights[i] = [from, to, price]
    @param src:     departure city
    @param dst:     arrival city
    @param k:       max intermediate stops allowed
    @return:        cheapest price with at most k stops, or -1
    """
    graph: dict[int, list[tuple[int, int]]] = {}

    for frm, to, price in flights:
        graph.setdefault(frm, []).append((to, price))

    min_cost = [float("inf")] * n
    pq = [(0, src, 0)]                 # (cost, city, legs taken)
    min_cost[src] = 0

    while pq:
        cost, node, stops = heapq.heappop(pq)

        if stops > k + 1 or cost > min_cost[node]:
            continue
        min_cost[node] = cost

        if node == dst:
            return cost

        for nxt, price in graph.get(node, []):
            heapq.heappush(pq, (cost + price, nxt, stops + 1))

    return -1
