# 6.0 Pattern Primer: The Seven Engines

A **graph** is a pair $G = (V, E)$ consisting of a set of *vertices* $V$ and a set of *edges* $E$ connecting pairs of vertices. A tree is a connected acyclic graph, so the structures examined in [Chapter 5](../ch05-trees/index.md) form a special case. General graphs introduce three structural properties that trees exclude:

1. **Cycles:** A vertex can be reached along multiple distinct paths, making explicit *visited* tracking mandatory to guarantee termination.
2. **Multiple connected components:** Traversal must iterate over every unvisited starting vertex rather than assuming a single root reaches the entire graph.
3. **Weighted and directed edges:** Path cost can differ from hop count, and reachability from $u$ to $v$ does not imply reachability from $v$ to $u$.

<figure>
<img src="../figures/ch06_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Almost every graph algorithm problem reduces to two orthogonal choices: selecting the appropriate traversal or connectivity engine from the seven core families below, and defining the state representation passed into that engine.

</div>

This chapter is organized around **seven core engines**:

| # | Engine | Problem Class | Cost | Core Sections |
|---|--------|---------------|------|---------------|
| 1 | BFS (unweighted) | Shortest hop count; level grouping | $O(V+E)$ | 6.1, 6.2 (BFS variant), 6.4 |
| 2 | DFS | Existence, reachability, cloning, finish-order | $O(V+E)$ | 6.2, 6.7 |
| 3 | Topological sort | Valid linear order of a DAG; cycle detection | $O(V+E)$ | 6.3 |
| 4 | 2-coloring (BFS/DFS) | Bipartiteness testing | $O(V+E)$ | 6.4 |
| 5 | Dijkstra (and variants) | Minimum-cost path with non-negative weights | $O(E \log V)$ | 6.5 |
| 6 | Union-Find (DSU) | Dynamic connectivity; Kruskal MST | $O(\alpha(V))$ per op | 6.6 |
| 7 | SCC (Kosaraju / Tarjan) | Strongly connected components | $O(V+E)$ | 6.7 |

## Representation: Adjacency List vs. Adjacency Matrix

- **Adjacency list** (`Map<V, List<V>>` or `Array<MutableList<Int>>`): Requires $O(V+E)$ memory and iterates over a vertex's neighbors in $O(\deg(v))$ time. It is the standard default for sparse and moderately dense graphs and is used throughout this chapter.
- **Adjacency matrix** ($V \times V$ boolean or weight table): Requires $O(V^2)$ memory and supports $O(1)$ edge-existence queries. It is preferable for dense graphs where algorithms repeatedly test whether a specific edge $(u, v)$ exists, such as Floyd-Warshall.

## BFS vs. DFS: The Primary Traversal Fork

- **BFS** (FIFO queue): Explores vertices in expanding layers of distance. Because vertices are discovered in non-decreasing order of hop count, the first time a vertex is reached yields its shortest unweighted path from the source (as in Section 6.1).
- **DFS** (LIFO stack or recursion): Explores deeply along each branch before backtracking. It is well suited to graph cloning, exhaustive path enumeration, and algorithms that require processing descendants before ancestors (the post-order traversal from [Section 5.0](../ch05-trees/pattern-primer.md) reappears as finish-order in Section 6.7).

Both traversals require visited tracking, which frequently carries auxiliary semantics beyond a boolean flag. A `Boolean` array records whether a vertex has been seen; an `IntArray` of distances records both visitation and shortest distance; a color array records visitation together with partition membership (Section 6.4) or recursion-stack status (Section 6.8, Section 6.19).

## Modeling States Rather Than Vertices

A recurring technique in graph problems is that the unit pushed onto a queue or priority queue is a **state** tuple `(vertex, extra_info)` rather than a bare vertex:

- Word Ladder enqueues `(word, level)`, where `level` directly tracks the transformation length.
- Cheapest Flights With K Stops enqueues `(city, cost, stops)`, carrying both accumulated cost and remaining stop budget.

The auxiliary field typically captures the quantity being optimized or constrained (distance, remaining budget, or bitmask of visited resources). When a queue stores bare vertices while the problem constrains an additional resource, expanding the state space to include that resource resolves the ambiguity.

## Implicit Graphs

In many problems, the graph is never materialized in memory. Vertices are domain objects (such as strings in Section 6.1 or board configurations in Section 6.25), and edges are generated lazily from a transition rule (such as changing a single character). Materializing all edges explicitly can cost $O(n^2)$ time and space, whereas generating neighbors on demand keeps space at $O(n)$ and evaluates transitions only for reachable states. Whenever connectivity is defined by a local transformation rule, an implicit graph representation is appropriate.

## Complexity Intuition

Every linear traversal engine (BFS, DFS, topological sort, 2-coloring, and Kosaraju SCC) runs in $O(V+E)$ time: each vertex is processed a constant number of times, and iterating over its incident edges sums to $O(E)$ across the graph. Weighted shortest-path engines introduce a logarithmic priority-queue factor, yielding $O(E \log V)$, while sorting-based minimum spanning tree algorithms (Kruskal) incur a one-time $O(E \log E)$ sort. Disjoint Set Union (Union-Find) with path compression and union by rank achieves $O(\alpha(V))$ amortized time per operation, where $\alpha(V)$ is the inverse Ackermann function, which satisfies $\alpha(V) \le 4$ for all practical input sizes. Identifying the exact definitions of $V$ and $E$ in terms of the input parameters is essential to stating accurate bounds.
