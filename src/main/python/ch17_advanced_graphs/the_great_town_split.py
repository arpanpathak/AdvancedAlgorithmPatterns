def min_difference(n: int, edges: list[list[int]], pops: list[int]) -> int:
    """
    @param n:     region count
    @param edges: tree edges (0-based)
    @param pops:  region populations
    @return:      minimum population difference after one cut
    """
    children = [[] for _ in range(n)]

    for u, v in edges:
        children[u].append(v)
        children[v].append(u)

    total = sum(pops)
    min_diff = float("inf")

    def dfs(node, parent):
        nonlocal min_diff
        total_sum = pops[node]

        for child in children[node]:
            if child != parent:
                total_sum += dfs(child, node)

        if parent != -1:
            min_diff = min(min_diff, abs(total - 2 * total_sum))

        return total_sum

    dfs(0, -1)
    return min_diff
