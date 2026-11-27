from collections import defaultdict
import heapq

class PrimsGraph:
    def __init__(self) -> None:
        self.graph: dict[int, list[tuple[int, int]]] = defaultdict(list)

    def add_edge(self, source: int, dest: int, weight: int) -> None:
        self.graph[source].append((dest, weight))
        self.graph[dest].append((source, weight))

    def prims_algorithm(self, start_vertex: int) -> int:
        min_heap: list[tuple[int, int]] = [(0, start_vertex)]
        in_mst: set[int] = set()
        total_weight = 0

        while min_heap:
            weight, dest = heapq.heappop(min_heap)
            if dest in in_mst:
                continue

            in_mst.add(dest)
            total_weight += weight

            for next_dest, next_weight in self.graph.get(dest, ()):
                if next_dest not in in_mst:
                    heapq.heappush(min_heap, (next_weight, next_dest))

        return total_weight if len(in_mst) == len(self.graph) else -1
