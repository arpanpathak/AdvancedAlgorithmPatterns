# Prim's Algorithm for Minimum Spanning Tree

> **Source:** [`src/main/kotlin/graph/mst/PrimsAlgorithm.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/mst/PrimsAlgorithm.kt)
> **Pattern:** greedy MST growth with min-heap (cut property) · **Core page**

## The Problem

Given a connected, undirected, weighted graph $G = (V, E, w)$ represented as an adjacency list and a designated starting vertex `startVertex`, compute the total weight of a **Minimum Spanning Tree (MST)** of $G$: an acyclic subgraph spanning all $|V|$ vertices with minimum possible sum of edge weights. If $G$ is disconnected and no spanning tree exists, return `-1`.

- Constraints: $1 \le |V| \le 10^5$; $0 \le |E| \le 2 \cdot 10^5$; edge weights may be any 32-bit integers (non-negative in standard network routing).

## Examples

```
Input:  edges = [(0,1,10), (0,2,6), (0,3,5), (1,3,15), (2,3,4)], startVertex = 0
Output: 19
Explanation: The MST selects edges (0,3) [5], (3,2) [4], and (0,1) [10],
             spanning {0, 1, 2, 3} with total weight 5 + 4 + 10 = 19.

Input:  edges = [(0,1,3), (2,3,5)], startVertex = 0
Output: -1
Explanation: Vertices {2, 3} are unreachable from 0, so no spanning tree exists.
```

<figure>
<img src="../figures/ch17_prims_algorithm.svg" alt="Prim's Algorithm diagram"/>
</figure>

## Intuition: Growing a Tree Across the Cheapest Cut Edge

Consider the 4-vertex graph with edges `(0,1,10)`, `(0,2,6)`, `(0,3,5)`, `(1,3,15)`, `(2,3,4)` starting from vertex `0`:
1. Begin with `inMST = {0}`. The frontier edges leaving `{0}` are `(0,3,5)`, `(0,2,6)`, and `(0,1,10)`.
2. Pick the lightest frontier edge `(0,3,5)`. Now `inMST = {0, 3}`, total weight `5`. Adding `3`'s outgoing edges puts `(3,2,4)` and `(3,1,15)` into the min-heap.
3. The lightest edge in the heap is `(3,2,4)`, connecting `2` into `inMST = {0, 3, 2}`, total weight `9`.
4. Next, the heap pops `(0,2,6)`, which is skipped because `2` is already in `inMST`.
5. Next, the heap pops `(0,1,10)`, adding `1` into `inMST = {0, 3, 2, 1}`, total weight `19`. All `4` vertices are spanned.

### Why Baseline Approaches Fail

Enumerating all spanning trees of $G$ fails catastrophically: by Cayley's formula, a complete graph $K_n$ has $n^{n - 2}$ distinct spanning trees. Even the array-based variant of Prim's algorithm (scanning all $|V|$ vertices at every step to find the minimum key) runs in $\Theta(|V|^2)$ time, which is optimal for dense graphs ($|E| = \Theta(|V|^2)$) but too slow on sparse graphs where $|V| = 10^5$ and $|E| = O(|V|)$.

### Structural Invariant (Cut Property)

Let $S \subsetneq V$ be the set of vertices currently in `inMST`, and let $\delta(S) = \{(u, v) \in E \mid u \in S,\ v \notin S\}$ be the cut separating $S$ from $V \setminus S$.

**Cut Property:** If $e^{\star} = (u, v) \in \delta(S)$ has minimum weight among all edges crossing the cut $(S, V \setminus S)$, then there exists a Minimum Spanning Tree of $G$ containing $e^{\star}$.

*Proof sketch (exchange argument):* Suppose an MST $T$ does not contain $e^{\star}$. Adding $e^{\star}$ to $T$ creates a unique cycle that must cross the cut $(S, V \setminus S)$ at some other edge $e' \in \delta(S)$. By minimality of $e^{\star}$, $w(e^{\star}) \le w(e')$. Replacing $e'$ with $e^{\star}$ yields a spanning tree $T' = (T \setminus \{e'\}) \cup \{e^{\star}\}$ with $w(T') \le w(T)$, so $T'$ is also an MST containing $e^{\star}$.

Prim's min-heap holds candidate edges whose tail is in $S$. Skipping any popped edge whose destination is already in $S$ ensures that the first accepted edge popped from the heap is the globally lightest edge in $\delta(S)$. By induction, after $|V| - 1$ accepted edges (plus the initial zero-weight seed for `startVertex`), `totalWeight` equals the exact MST weight.

<div class="callout keyidea">
<span class="label">Key idea</span>

Using a lazy min-heap (allowing stale edges whose destination is later absorbed into `inMST`, and discarding them upon pop via `if (current.dest in inMST) continue`) avoids decrease-key bookkeeping while achieving $O((|V| + |E|) \log |E|)$ time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Always check `inMST.size != graph.size` after the heap drains to detect disconnected graphs. Also ensure every isolated vertex is registered as a key in `graph`; otherwise `graph.size` would undercount $|V|$ and misreport a partial forest as a valid spanning tree.

</div>

### Intermediate State Progression

Tracing `edges = [(0,1,10), (0,2,6), (0,3,5), (1,3,15), (2,3,4)]`, `startVertex = 0`:

| Popped `(dest, weight)` | Already in `inMST`? | `inMST` After Step | `totalWeight` | Newly Pushed Frontier Edges |
|---|---|---|---|---|
| `(0, 0)` | No | `{0}` | `0` | `(1,10), (2,6), (3,5)` |
| `(3, 5)` | No | `{0, 3}` | `5` | `(1,15), (2,4)` |
| `(2, 4)` | No | `{0, 3, 2}` | `9` | None (neighbors `0, 3` in MST) |
| `(2, 6)` | Yes (skip) | `{0, 3, 2}` | `9` | None |
| `(1, 10)` | No | `{0, 3, 2, 1}` | `19` | None |
| `(1, 15)` | Yes (skip) | `{0, 3, 2, 1}` | `19` | None |

## Approach 1: Array-Based Prim's Algorithm ($O(|V|^2)$)

Maintain `minEdge[v]` (lightest known edge weight connecting vertex `v` to `inMST`) and linearly scan all $|V|$ vertices at each iteration to pick the unvisited vertex with smallest `minEdge[v]`. This runs in $O(|V|^2)$ time and $O(|V|)$ auxiliary space, making it strong on dense graphs ($|E| \approx |V|^2$) but suboptimal on sparse graphs.

## Approach 2: Min-Heap Prim's Algorithm (Reference Implementation, Optimal for Sparse Graphs)

```kotlin
import java.util.PriorityQueue

data class Node(val dest: Int, val weight: Int, val src: Int? = null)

class Graph {
    private val graph = mutableMapOf<Int, MutableList<Node>>()

    fun addEdge(source: Int, dest: Int, weight: Int) {
        graph.computeIfAbsent(source) { mutableListOf() }.add(Node(dest, weight))
        graph.computeIfAbsent(dest) { mutableListOf() }.add(Node(source, weight)) // For undirected graph
    }

    fun primsAlgorithm(startVertex: Int): Int {
        val minHeap = PriorityQueue<Node>(compareBy { it.weight })
        val inMST = mutableSetOf<Int>()
        var totalWeight = 0

        // Start by adding a pseudo-edge for the start vertex with zero weight
        minHeap.add(Node(startVertex, 0))

        while (minHeap.isNotEmpty()) {
            val current = minHeap.poll()

            // If current destination is already included in MST, skip it
            if (current.dest in inMST) continue

            // Add current vertex to MST
            inMST.add(current.dest)
            totalWeight += current.weight

            // Add all adjacent edges to the heap if their destinations are not yet in MST
            graph[current.dest]?.forEach {
                if (it.dest !in inMST) {
                    minHeap.add(it)
                }
            }
        }

        // Ensure all vertices are included in the MST to confirm the graph is connected
        if (inMST.size != graph.size) {
            println("The graph is not connected, and thus, a spanning tree cannot be formed.")
            return -1
        }

        return totalWeight
    }
}

fun main() {
    val graph = Graph()
    graph.addEdge(0, 1, 10)
    graph.addEdge(0, 2, 6)
    graph.addEdge(0, 3, 5)
    graph.addEdge(1, 3, 15)
    graph.addEdge(2, 3, 4)

    val totalWeight = graph.primsAlgorithm(0)
    if (totalWeight != -1) {
        println("Total weight of the minimum spanning tree: $totalWeight")
    }
}
```

```java
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.Set;

public class PrimsAlgorithm {
    public record Edge(int dest, int weight) {}

    private final Map<Integer, List<Edge>> graph = new HashMap<>();

    public void addEdge(int source, int dest, int weight) {
        graph.computeIfAbsent(source, k -> new ArrayList<>()).add(new Edge(dest, weight));
        graph.computeIfAbsent(dest, k -> new ArrayList<>()).add(new Edge(source, weight));
    }

    public int primsAlgorithm(int startVertex) {
        PriorityQueue<Edge> minHeap = new PriorityQueue<>(Comparator.comparingInt(Edge::weight));
        Set<Integer> inMst = new HashSet<>();
        int totalWeight = 0;

        minHeap.offer(new Edge(startVertex, 0));

        while (!minHeap.isEmpty()) {
            Edge current = minHeap.poll();
            if (!inMst.add(current.dest())) {
                continue;
            }

            totalWeight += current.weight();

            for (Edge next : graph.getOrDefault(current.dest(), Collections.emptyList())) {
                if (!inMst.contains(next.dest())) {
                    minHeap.offer(next);
                }
            }
        }

        return inMst.size() == graph.size() ? totalWeight : -1;
    }
}
```

```cpp
#include <functional>
#include <queue>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

class PrimsGraph {
    std::unordered_map<int, std::vector<std::pair<int, int>>> graph;

public:
    void addEdge(int source, int dest, int weight) {
        graph[source].emplace_back(dest, weight);
        graph[dest].emplace_back(source, weight);
    }

    int primsAlgorithm(int startVertex) const {
        using HeapEntry = std::pair<int, int>; // (weight, dest)
        std::priority_queue<HeapEntry, std::vector<HeapEntry>, std::greater<HeapEntry>> minHeap;
        std::unordered_set<int> inMst;
        int totalWeight = 0;

        minHeap.emplace(0, startVertex);

        while (!minHeap.empty()) {
            auto [weight, dest] = minHeap.top();
            minHeap.pop();

            if (!inMst.insert(dest).second) {
                continue;
            }

            totalWeight += weight;

            auto it = graph.find(dest);
            if (it == graph.end()) {
                continue;
            }

            for (auto [nextDest, nextWeight] : it->second) {
                if (inMst.find(nextDest) == inMst.end()) {
                    minHeap.emplace(nextWeight, nextDest);
                }
            }
        }

        return inMst.size() == graph.size() ? totalWeight : -1;
    }
};
```

```python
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
```

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet};

pub struct PrimsGraph {
    graph: HashMap<i32, Vec<(i32, i32)>>,
}

impl PrimsGraph {
    pub fn new() -> Self {
        Self {
            graph: HashMap::new(),
        }
    }

    pub fn add_edge(&mut self, source: i32, dest: i32, weight: i32) {
        self.graph.entry(source).or_default().push((dest, weight));
        self.graph.entry(dest).or_default().push((source, weight));
    }

    pub fn prims_algorithm(&self, start_vertex: i32) -> i32 {
        let mut min_heap: BinaryHeap<Reverse<(i32, i32)>> = BinaryHeap::new();
        let mut in_mst = HashSet::new();
        let mut total_weight = 0;

        min_heap.push(Reverse((0, start_vertex)));

        while let Some(Reverse((weight, dest))) = min_heap.pop() {
            if !in_mst.insert(dest) {
                continue;
            }

            total_weight += weight;

            let Some(neighbors) = self.graph.get(&dest) else {
                continue;
            };

            for &(next_dest, next_weight) in neighbors {
                if !in_mst.contains(&next_dest) {
                    min_heap.push(Reverse((next_weight, next_dest)));
                }
            }
        }

        if in_mst.len() == self.graph.len() {
            total_weight
        } else {
            -1
        }
    }
}
```

## Dry Run

**Input:** `edges = [(0,1,10), (0,2,6), (0,3,5), (1,3,15), (2,3,4)]`, `startVertex = 0`.

```
heap=[(0,0)]              -> pop (0,0):  inMST={0},       total=0,  push (5,3),(6,2),(10,1)
heap=[(5,3),(6,2),(10,1)] -> pop (5,3):  inMST={0,3},     total=5,  push (4,2),(15,1)
heap=[(4,2),(6,2),...]    -> pop (4,2):  inMST={0,3,2},   total=9
heap=[(6,2),(10,1),(15,1)]-> pop (6,2):  2 in inMST -> skip
heap=[(10,1),(15,1)]      -> pop (10,1): inMST={0,3,2,1}, total=19
heap=[(15,1)]             -> pop (15,1): 1 in inMST -> skip
inMST.size == 4 == graph.size -> return 19
```

## Complexity

**Time.** Let $V = |V|$ and $E = |E|$. Each undirected edge is inserted into the min-heap at most twice (once from each endpoint), so the heap performs at most $2E$ insertions and $2E$ extractions, each costing $O(\log E) = O(\log V)$ time:

$$
T(V, E) = O\bigl((V + E) \log V\bigr)
$$

**Space.** Storing the adjacency list takes $O(V + E)$ space, `inMST` takes $O(V)$ space, and the lazy min-heap holds at most $O(E)$ entries:

$$
S(V, E) = O(V + E)
$$

## Variants and Follow-Ups

- **Min Cost to Connect All Points (Prim's)** ([min-cost-to-connect-all-points-prims.md](min-cost-to-connect-all-points-prims.md)): applies Prim's algorithm to a complete Manhattan-distance graph where the $O(V^2)$ array variant outperforms the heap variant.
- **Optimize Water Distribution in a Village** ([../ch06-graphs/optimize-water-distribution.md](../ch06-graphs/optimize-water-distribution.md)): introduces a virtual supersource vertex connected to every node by its well-drilling cost, reducing the problem to a single MST computation.
- **Kruskal's Algorithm Comparison:** Kruskal's sorts all edges in $O(E \log E)$ time and merges components via Union-Find; prefer Kruskal's when edges arrive as an edge list or when finding a minimum spanning *forest* on a disconnected graph, and prefer Prim's when an adjacency list is already built or the graph is dense.
