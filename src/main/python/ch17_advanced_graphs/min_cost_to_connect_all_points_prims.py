import heapq

def min_cost_connect_points(points: list[list[int]]) -> int:
    """
    @param points: points[i] = [x, y]
    @return:       minimum cost to connect all points
    """
    n = len(points)
    remaining = set(range(n))
    pq = [(0, 0)]                      # (weight, dest): seed the tree at point 0
    total = 0

    while remaining:
        weight, dest = heapq.heappop(pq)
        if dest not in remaining:
            continue                   # stale entry: already in the tree
        remaining.remove(dest)
        total += weight                # cheapest crossing edge: take it

        for other in remaining:
            d = abs(points[dest][0] - points[other][0]) + abs(points[dest][1] - points[other][1])
            heapq.heappush(pq, (d, other))     # extend the frontier

    return total
