def min_cost_connect_points(points: list[list[int]]) -> int:
    """
    @param points: points[i] = [x, y] coordinates
    @return:       minimum total Manhattan distance to connect all points
    """
    n = len(points)
    edges = []

    for i in range(n):
        for j in range(i + 1, n):
            w = abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1])
            edges.append((w, i, j))
    edges.sort()

    parent = list(range(n))
    rank = [0] * n

    def find(x: int) -> int:
        if parent[x] != x:
            parent[x] = find(parent[x])        # path compression

        return parent[x]

    def unite(x: int, y: int) -> bool:
        rx, ry = find(x), find(y)
        if rx == ry:
            return False
        if rank[rx] < rank[ry]:                # union by rank
            parent[rx] = ry
        elif rank[rx] > rank[ry]:
            parent[ry] = rx
        else:
            parent[ry] = rx
            rank[rx] += 1

        return True

    cost = taken = 0

    for w, i, j in edges:
        if unite(i, j):
            cost += w
            taken += 1
            if taken == n - 1:                 # MST has exactly n-1 edges
                break

    return cost
