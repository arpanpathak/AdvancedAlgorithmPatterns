from collections import deque

def max_flow(graph: list[list[int]], source: int, sink: int) -> int:
    """
    @param graph:  capacity matrix (directed)
    @param source: source node
    @param sink:   sink node
    @return:       maximum flow
    """
    n = len(graph)
    residual = [row[:] for row in graph]   # capacities still available (forward + undo)
    flow = 0

    while True:
        parent = [-1] * n
        parent[source] = source
        q = deque([source])

        while q and parent[sink] == -1:
            u = q.popleft()

            for v in range(n):
                if parent[v] == -1 and residual[u][v] > 0:
                    parent[v] = u
                    q.append(v)

        if parent[sink] == -1:
            break                            # no augmenting path

        bottleneck = float("inf")            # min capacity along the path
        v = sink

        while v != source:
            bottleneck = min(bottleneck, residual[parent[v]][v])
            v = parent[v]

        v = sink

        while v != source:
            u = parent[v]
            residual[u][v] -= bottleneck    # forward: consume
            residual[v][u] += bottleneck    # reverse: undo capacity
            v = u
        flow += bottleneck

    return flow
