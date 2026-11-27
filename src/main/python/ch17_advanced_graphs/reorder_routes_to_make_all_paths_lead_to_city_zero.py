def min_reorder(n: int, connections: list[list[int]]) -> int:
    """
    @param n:           number of cities
    @param connections: directed roads [from, to]
    @return:            minimum roads to reverse so every city reaches 0
    """
    graph = [[] for _ in range(n)]

    for a, b in connections:
        graph[a].append((a, b))    # forward endpoint
        graph[b].append((a, b))    # backward endpoint

    changes = 0
    visited = [False] * n

    def dfs(city: int) -> None:
        nonlocal changes
        visited[city] = True

        for frm, to in graph[city]:
            neighbor = to if frm == city else frm
            if not visited[neighbor]:
                if frm == city:    # edge points away from 0: must flip
                    changes += 1
                dfs(neighbor)

    dfs(0)
    return changes
