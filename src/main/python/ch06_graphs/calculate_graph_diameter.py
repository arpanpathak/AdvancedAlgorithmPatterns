from collections import deque

def compute_graph_diameter(graph: dict[int, list[int]]) -> int:
    if not graph:
        return 0

    def bfs_eccentricity(start: int) -> int:
        distances = {start: 0}
        queue: deque[int] = deque([start])
        max_dist = 0

        while queue:
            u = queue.popleft()
            dist_u = distances[u]

            for v in graph.get(u, ()):
                if v not in distances:
                    next_dist = dist_u + 1
                    distances[v] = next_dist
                    max_dist = max(max_dist, next_dist)
                    queue.append(v)

        return max_dist

    return max(bfs_eccentricity(node) for node in graph)
