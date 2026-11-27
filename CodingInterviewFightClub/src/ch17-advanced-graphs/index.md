# Chapter 17: Advanced Graphs

<img class="plate" src="../art/ch17-plate.svg" alt="Chapter 17 cover plate">

> **Source:** `src/main/kotlin/graph/flow_network/`, `src/main/kotlin/graph/tsp/`, `src/main/kotlin/tree/mst/`, and the `graph/` root
>
> **Core theme:** Beyond basic reachability via BFS and DFS (covered in Chapter 6), this chapter addresses graph optimization problems: **flow networks** (maximizing throughput through a capacitated graph), **bipartite matching** (optimal assignment under conflict constraints), **minimum spanning trees** (connecting all vertices at minimum total weight), **the Travelling Salesman Problem** (minimum-cost Hamiltonian cycles), and **state-space BFS** techniques (bitmask states and edge-labeled traversals).
>
> **Prerequisites:** BFS and DFS from [Chapter 6](../ch06-graphs/index.md), dynamic programming from [Chapter 2](../ch02-dynamic-programming/index.md) (Held-Karp), bitmasks from [Chapter 16](../ch16-bit-manipulation/index.md), and priority queues from [Chapter 7](../ch07-heaps/index.md) (Prim's algorithm).

## Problems at a Glance

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 17.1 | Max Flow (Edmonds-Karp) | BFS augmenting paths | $O(VE^2)$ | [→](max-flow-edmonds-karp.md) |
| 17.2 | Maximum Bipartite Matching | Kuhn's augmenting path | $O(VE)$ | [→](maximum-bipartite-matching.md) |
| 17.3 | Min Cost To Connect All Points | Prim's MST | $O(n^2 \log n)$ | [→](min-cost-to-connect-all-points-prims.md) |
| 17.4 | Travelling Salesman (Held-Karp) | bitmask DP | $O(n^2 2^n)$ | [→](travelling-salesman-held-karp.md) |
| 17.5 | Shortest Path Visiting All Nodes | BFS over bitmask states | $O(n \cdot 2^n)$ | [→](shortest-path-visiting-all-nodes.md) |
| 17.6 | Reorder Routes To City Zero | directed-edge DFS | $O(n)$ | [→](reorder-routes-to-make-all-paths-lead-to-city-zero.md) |
| 17.7 | Evaluate Division | edge-labeled graph BFS | $O(Q \cdot E)$ | [→](evaluate-division.md) |
| 17.8 | Bellman-Ford | V-1 relaxations + cycle check | $O(VE)$ | [→](bellman-ford.md) |
| 17.9 | Reconstruct Itinerary | Hierholzer (Eulerian path) | $O(E \log E)$ | [→](reconstruct-itinerary.md) |
| 17.10 | Critical Connections In A Network | Tarjan bridges | $O(V+E)$ | [→](critical-connections-in-a-network.md) |
| 17.11 | Walls And Gates | multi-source BFS distances | $O(mn)$ | [→](walls-and-gates.md) |
| 17.12 | Bus Routes | stop→bus two-layer BFS | $O(BS)$ | [→](bus-routes.md) |
| 17.13 | Minimum Genetic Mutations | 4-neighbor BFS, bank as visited | $O(n)$ | [→](minimum-genetic-mutations.md) |
| 17.14 | Find Articulation Points | Tarjan low-link | $O(V+E)$ | [→](find-articulation-points.md) |
| 17.15 | Longest Path Different Adjacent | char-constrained tree DP | $O(n)$ | [→](longest-path-with-different-adjacent-characters.md) |
| 17.17 | Floyd-Warshall | all-pairs DP | $O(n^3)$ | [→](floyd-warshall.md) |
| 17.18 | Maximum Vacation Days | week-by-week DP | $O(c^2w)$ | [→](maximum-vacation-days.md) |
| 17.19 | Valid Arrangement of Pairs | Hierholzer's algorithm for directed Eulerian path | $O(m)$ | [→](valid-arrangement-of-pairs.md) |
| 17.20 | Prim's Algorithm for Minimum Spanning Tree | greedy MST growth with min-heap (cut property) | $O(\log E) = O(\log V)$ | [→](prims-algorithm.md) |

## Additional Implementations in `graph/`

The `flow_network/` directory also contains several Edmonds-Karp variants and `BipartileMatching.kt` (the same Kuhn's algorithm as Section 17.2). The `tsp/` directory includes `ShortestPathVisitingAllNodes.kt` (Section 17.5), brute-force and top-down TSP variants, and `TravellingSalesmanRecursiveDP.kt`. The `tree/mst/` directory provides the Kruskal variant of Section 17.3 (covered in [Section 6.6](../ch06-graphs/min-cost-to-connect-all-points.md)). The `graph/` directory additionally contains implementations for articulation points, strongly connected components, topological sorting, chromatic number, and related algorithms.

Additional pages are appended to the summary table as they are completed.
