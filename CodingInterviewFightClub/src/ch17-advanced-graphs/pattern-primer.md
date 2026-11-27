# 17.0 Pattern Primer: Flow, Matching, MST, and State-Space BFS

Whereas Chapter 6 addresses graph reachability, this chapter addresses optimization on graphs through four foundational algorithmic mechanisms.

<figure>
<img src="../figures/ch17_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Advanced graph optimization reduces to four structural invariants: residual augmenting paths for flow and matching, the cut property for minimum spanning trees, subset compression via bitmasks for Hamiltonian tours, and augmented vertex states for constrained shortest paths.

</div>

## The Augmenting-Path Mechanism (Flow and Matching)

Picture a water-pipe network carrying 4 units of flow from a source to a sink, where one more 1-unit path opens up only if an earlier pipe reroutes 1 unit onto a spare branch. Both maximum flow and maximum bipartite matching operate on this single iterative invariant: locate a path that strictly improves the objective, update flow or assignments along that path, and repeat until no augmenting path remains.

- **Maximum Flow** ([17.1](max-flow-edmonds-karp.md)): Maintains a residual graph whose forward edges record unused capacity and whose backward edges record reversible flow. Breadth-first search locates a shortest augmenting path; the bottleneck capacity is subtracted from forward edges and added to backward edges, allowing subsequent iterations to redirect flow. On a graph with $V$ vertices and $E$ edges, selecting shortest augmenting paths via BFS yields the Edmonds-Karp algorithm in $O(VE^2)$ time.
- **Bipartite Matching** ([17.2](maximum-bipartite-matching.md)): For each vertex on the left partition, attempts to assign an adjacent vertex on the right partition. If the candidate is already matched, a recursive search attempts to reassign the displaced vertex, forming an augmenting path of reassignments. On bipartite graphs, Kuhn's algorithm implements this directly without constructing an explicit flow network.

## The Minimum Spanning Tree Cut Property (Prim and Kruskal)

Suppose five cities must be wired together and the cheapest cable leaving city `0` has length `4` to city `1`. Because city `0` must attach to the rest of the network by at least one cable, picking that cheapest `4`-unit cable can never hurt an optimal solution. By the cut property, the minimum-weight edge crossing any partition of the vertices belongs to some minimum spanning tree. Prim's algorithm grows a single connected component by repeatedly selecting the minimum-weight frontier edge via a min-heap ([17.3](min-cost-to-connect-all-points-prims.md)), whereas Kruskal's algorithm sorts all edges by weight and merges components with disjoint-set union ([6.6](../ch06-graphs/min-cost-to-connect-all-points.md)). Both algorithms follow from the same exchange argument: any spanning tree omitting the minimum crossing edge can be modified to include it without increasing total weight.

## Bitmask Dynamic Programming over Subsets (TSP)

Consider a tour over $n = 4$ cities: whether a partial route visits cities `{0, 1, 2}` in the order `0 -> 1 -> 2` or `0 -> 2 -> 1`, once it ends at city `2`, the remaining unvisited city `{3}` is identical, so only the cheaper prefix needs to be kept. Finding an optimal Hamiltonian tour over $n$ vertices spans $n!$ permutations, yet only $2^n$ vertex subsets exist. The **Held-Karp** algorithm ([17.4](travelling-salesman-held-karp.md)) defines `dp[mask][city]` as the minimum cost to visit exactly the vertices in bitmask `mask` and terminate at `city`, transitioning by appending one unvisited vertex. The bitmask represents a subset (as introduced in [Chapter 16](../ch16-bit-manipulation/index.md)), reducing complexity from $O(n!)$ to $O(n^2 2^n)$ by collapsing permutation histories into subset states.

## State-Space Breadth-First Search

Several graph problems require a richer state than a vertex identifier alone. [Section 17.5](shortest-path-visiting-all-nodes.md) tracks `(node, visited_mask)` so that the set of visited vertices forms part of the BFS state. [Section 17.6](reorder-routes-to-make-all-paths-lead-to-city-zero.md) and [Section 17.7](evaluate-division.md) attach directional or multiplicative labels to edges that the traversal must evaluate. Whenever a problem asks to visit all nodes, maintain ratios, or account for edge orientations, the search state must encode additional metadata beyond the vertex identifier.

## Complexity Summary

Let $V$ denote the number of vertices, $E$ the number of edges, and $n$ the number of points or cities in dense complete-graph formulations:

- **Maximum flow (Edmonds-Karp):** $O(VE^2)$, with each BFS taking $O(E)$ time across at most $O(VE)$ augmentations.
- **Bipartite matching (Kuhn's algorithm):** $O(VE)$, executing one $O(E)$ DFS per vertex in the left partition.
- **Minimum spanning tree:** $O(E \log V)$ with a binary heap, or $O(n^2)$ for dense Prim's algorithm.
- **TSP bitmask DP:** $O(n^2 2^n)$, exponential in $n$ but strictly asymptotically superior to $O(n!)$.
- **State-space BFS:** $O(\text{states})$, where the state count equals the product of vertices and reachable masks.
