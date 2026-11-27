def min_time(n: int, edges: list[list[int]], has_apple: list[bool]) -> int:
    """
    @param n:         node count
    @param edges:     tree edges
    @param has_apple: apple flags
    @return:          minimum traversal time
    """
    graph = [[] for _ in range(n)]

    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)

    def dfs(node: int, parent: int) -> int:
        total = 0

        for child in graph[node]:
            if child == parent:
                continue

            child_time = dfs(child, node)

            if child_time > 0 or has_apple[child]:
                total += child_time + 2

        return total

    return dfs(0, -1)
