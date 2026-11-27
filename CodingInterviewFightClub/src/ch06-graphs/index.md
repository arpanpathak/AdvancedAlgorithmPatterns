# Chapter 6: Graphs

<img class="plate" src="../art/ch06-plate.svg" alt="Chapter 06 cover plate">

> **Source:** `src/main/kotlin/graph/` (the biggest folder in the codebase)
>
> **Master idea:** A graph consists of vertices and edges, and each problem reduces to selecting one of a small set of core engines (BFS, DFS, topological sort, Union-Find, Dijkstra, minimum spanning tree, or strongly connected components) paired with an appropriate state representation. Trees from [Chapter 5](../ch05-trees/index.md) form the special case of connected acyclic graphs.
>
> **Prerequisites:** Recursion, level-fenced BFS from [Section 5.2](../ch05-trees/binary-tree-level-order-traversal.md), and modeling search problems in terms of states rather than isolated vertices.

## Problems at a Glance

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 6.1 | Word Ladder | BFS on an implicit graph | $O(n \cdot L \cdot 26)$ | [→](word-ladder.md) |
| 6.2 | Clone Graph | DFS + memo map | $O(V+E)$ | [→](clone-graph.md) |
| 6.3 | Course Schedule II | Kahn's topological sort | $O(V+E)$ | [→](course-schedule-ii.md) |
| 6.4 | Is Graph Bipartite | BFS 2-coloring | $O(V+E)$ | [→](is-graph-bipartite.md) |
| 6.5 | Cheapest Flights With K Stops | Dijkstra + stop budget | $O(E \log E)$ | [→](cheapest-flights-with-k-stops.md) |
| 6.6 | Min Cost To Connect All Points | Kruskal MST + Union-Find | $O(n^2 \log n)$ | [→](min-cost-to-connect-all-points.md) |
| 6.7 | Strongly Connected Components | Kosaraju (two DFS passes) | $O(V+E)$ | [→](strongly-connected-components.md) |
| 6.8 | Alien Dictionary | DFS topo with cycle detection | $O(V+E)$ | [→](alien-dictionary.md) |
| 6.9 | Redundant Connection | Union-Find cycle detection | $O(E \alpha(n))$ | [→](redundant-connection.md) |
| 6.10 | Flood Fill | grid DFS/BFS | $O(mn)$ | [→](flood-fill.md) |
| 6.11 | The Earliest Moment Everyone Became Friends | DSU with a components counter | $O(E \alpha(n))$ | [→](the-earliest-moment-everyone-became-friends.md) |
| 6.12 | Network Delay Time | pure Dijkstra | $O(E \log V)$ | [→](network-delay-time.md) |
| 6.13 | Word Ladder II | BFS distances + DFS paths | $O(26Ln)$ | [→](word-ladder-ii.md) |
| 6.14 | Rotting Oranges | multi-source BFS | $O(mn)$ | [→](rotting-oranges.md) |
| 6.15 | Accounts Merge | Union-Find over emails | $O(E\alpha)$ | [→](accounts-merge.md) |
| 6.16 | Surrounded Regions | border BFS marking | $O(mn)$ | [→](surrounded-regions.md) |
| 6.17 | Max Area Of Island | sink-and-count DFS | $O(mn)$ | [→](max-area-of-island.md) |
| 6.18 | Pacific Atlantic Water Flow | reverse-flow BFS | $O(mn)$ | [→](pacific-atlantic-water-flow.md) |
| 6.19 | Find Length Of Longest Cycle | 3-color DFS + distances | $O(n)$ | [→](find-length-of-longest-cycle.md) |
| 6.20 | Making A Large Island | island IDs + neighbor sum | $O(n^2)$ | [→](making-a-large-island.md) |
| 6.21 | Number Of Islands II | online Union-Find | $O(k\alpha)$ | [→](number-of-islands-ii.md) |
| 6.22 | Island Perimeter | exposed-edge count | $O(mn)$ | [→](island-perimeter.md) |
| 6.23 | N-Coloring Greedy | greedy vertex coloring | $O(V+E)$ | [→](n-coloring-greedy.md) |
| 6.25 | Sliding Puzzle | board-state BFS | $O(6!)$ | [→](sliding-puzzle.md) |
| 6.26 | Shortest Bridge | DFS + multi-source BFS | $O(n^2)$ | [→](shortest-bridge.md) |
| 6.27 | The Maze III | Dijkstra with lexicographic paths | $O(mn \log mn)$ | [→](the-maze-iii.md) |
| 6.28 | Optimize Water Distribution | MST + virtual node | $O((n+e)\log n)$ | [→](optimize-water-distribution.md) |
| 6.29 | Cracking The Safe | de Bruijn / Hierholzer | $O(k^n)$ | [→](cracking-the-safe.md) |
| 6.30 | Shortest Distance From All Buildings | multi-source BFS | $O(BRC)$ | [→](shortest-distance-from-all-buildings.md) |
| 6.31 | Shortest Path With Obstacles Elimination | BFS over (r,c,k) | $O(RCk)$ | [→](shortest-path-in-grid-with-obstacles-elimination.md) |
| 6.32 | Maximum Path Quality | budgeted DFS | $O(2^T)$ | [→](maximum-path-quality-of-a-graph.md) |
| 6.33 | Path With Maximum Probability | max-Dijkstra | $O(e \log n)$ | [→](path-with-maximum-probability.md) |
| 6.34 | Longest Increasing Path In A Matrix | memoized grid DFS | $O(mn)$ | [→](longest-increasing-path-in-a-matrix.md) |
| 6.35 | Shortest Path in Binary Matrix | 8-directional grid BFS | $O(1)$ | [→](shortest-path-in-binary-matrix.md) |
| 6.36 | Maximum Number of Fish in a Grid | 4-directional grid BFS connected-component sum | $O(\min(m, n))$ | [→](maximum-number-of-fish-in-a-grid.md) |
| 6.37 | Calculate Graph Diameter | all-pairs unweighted BFS eccentricity | $O(V + E)$ | [→](calculate-graph-diameter.md) |
| 6.38 | Find Connected Components | graph traversal (DFS and BFS) component partitioning | $O(n)$ | [→](find-connected-components.md) |
| 6.39 | Power Grid Maintenance | Disjoint Set Union with per-component min-heap (lazy deletion) | $O((c + m)\,\alpha(c))$ | [→](power-grid-maintenance.md) |
| 6.40 | Social Network Operations | dynamic connectivity (active-edge rebuild vs. offline segment tree over time with rollback DSU) | $O(\log Q)$ | [→](social-network-operations.md) |

## Additional Topics in the `graph/` Directory

The [`src/main/kotlin/graph/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/graph/) directory covers a broad set of graph algorithms: `topological_sort/` (Course Schedule I and II, Parallel Courses), `scc/` (Kosaraju), `mst/` (Kruskal and Prim on points), `flow_network/` (Edmonds-Karp maximum flow), `tsp/` (Travelling Salesman via Held-Karp), `euler/` (Cracking The Safe), `articulation_point/`, `cycle/`, `components/`, `dag/`, `dp/`, and `greedy/`, together with standalone problems including Word Ladder II, Clone Graph, Bipartite (BFS and DFS variants), Bus Routes, Evaluate Division, Reorder Routes, Minimum Genetic Mutations, Maximum Path Quality, N-Coloring, Chromatic Number, Graph Diameter, and House Robber III.

Additional problem pages are appended to the summary table above as they are completed.
