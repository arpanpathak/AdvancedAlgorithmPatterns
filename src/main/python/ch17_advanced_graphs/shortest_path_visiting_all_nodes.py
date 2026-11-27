from collections import deque

def shortest_path_length(graph: list[list[int]]) -> int:
    """
    @param graph: adjacency list
    @return:      shortest path length visiting every node
    """
    n = len(graph)
    target = (1 << n) - 1
    visited = [[False] * (target + 1) for _ in range(n)]
    q = deque()

    for i in range(n):                       # every node can start the walk
        q.append((i, 1 << i, 0))
        visited[i][1 << i] = True

    while q:
        node, mask, steps = q.popleft()
        if mask == target:
            return steps                     # visited everything: done

        for nxt in graph[node]:
            new_mask = mask | (1 << nxt)
            if not visited[nxt][new_mask]:
                visited[nxt][new_mask] = True
                q.append((nxt, new_mask, steps + 1))

    return -1
