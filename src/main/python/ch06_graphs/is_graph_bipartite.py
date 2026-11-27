from collections import deque

def is_bipartite(graph: list[list[int]]) -> bool:
    """
    @param graph: adjacency list of an undirected graph
    @return:      true iff the graph can be split into two independent sets
    """
    color = [0] * len(graph)        # 0 = unseen, 1/-1 = sides

    for start in range(len(graph)):
        if color[start] != 0:
            continue                # component already colored
        color[start] = 1

        queue = deque([start])

        while queue:
            cur = queue.popleft()

            for n in graph[cur]:
                if color[n] == color[cur]:
                    return False    # CONFLICT
                if color[n] == 0:
                    color[n] = -color[cur]   # paint the other side
                    queue.append(n)

    return True
