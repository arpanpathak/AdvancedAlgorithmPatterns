# 6.28 Optimize Water Distribution In A Village

> **Source**: [`src/main/kotlin/graph/mst/OptimizeWaterDistributionInAVillage.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/mst/OptimizeWaterDistributionInAVillage.kt)
> **Pattern**: MST with a virtual node · **Core page**

## The Problem

A village contains `n` houses labeled `1` through `n`. Each house `i` ($1 \le i \le n$) can obtain water either by digging a well directly inside house `i` at cost `wells[i - 1]` or by receiving water through a path of bidirectional pipes from another watered house. The array `pipes` lists available bidirectional pipes, where `pipes[j] = [u, v, cost]` connects houses `u` and `v` at cost `cost` (multiple candidate pipes may exist between the same pair of houses). Return the **minimum total cost** required to supply water to all `n` houses.

- Constraints: $1 \le n \le 10^4$; $|\text{wells}| = n$; $0 \le |\text{pipes}| \le 10^4$; $1 \le u, v \le n$; $0 \le \text{wells}[i], \text{cost} \le 10^5$.

## Examples

```
Input:  n = 3, wells = [1,2,2], pipes = [[1,2,1],[2,3,1]]
Output: 3
Explanation: Digging a well at house 1 (cost 1) and laying pipes 1-2 (cost 1)
             and 2-3 (cost 1) supplies all 3 houses at total cost 1 + 1 + 1 = 3,
             which is cheaper than digging wells at every house (1 + 2 + 2 = 5).

Input:  n = 2, wells = [1,1], pipes = [[1,2,5]]
Output: 2
Explanation: Laying pipe 1-2 costs 5, whereas digging independent wells at house 1
             (cost 1) and house 2 (cost 1) supplies both houses at total cost 1 + 1 = 2.
```

<figure>
<img src="../figures/ch06_optimize_water_distribution.svg" alt="Optimize Water Distribution In A Village diagram"/>
</figure>

## Intuition: Modeling Wells with a Virtual Source Vertex

Consider the example village with $n = 3$ houses, well costs `wells = [1, 2, 2]`, and bidirectional pipes `pipes = [[1, 2, 1], [2, 3, 1]]`. Digging an individual well at every house costs $1 + 2 + 2 = 5$. Instead, digging one well at house `1` (cost `1`) and laying pipes `1-2` (cost `1`) and `2-3` (cost `1`) supplies all three houses for a total cost of $1 + 1 + 1 = 3$.

Let $n$ denote the number of houses and $e = |\text{pipes}|$ denote the number of candidate bidirectional pipes. Standard minimum spanning tree algorithms operate solely on edge weights, whereas this problem couples *vertex costs* (digging a well inside house $i \in \{1, \dots, n\}$ at cost `wells[i - 1]`) with *edge costs* (connecting two houses via a pipe). Selecting the single cheapest well and running an MST over pipes fails whenever the village graph is disconnected or when digging a second well in an isolated cluster is cheaper than laying a costly connecting pipe. Conversely, enumerating all $2^n - 1$ non-empty subsets of well locations and computing a minimum spanning forest for each subset requires exponential time, which is intractable for $n \le 10^4$.

Vertex costs and edge costs unify cleanly into a single minimum spanning tree problem ([Section 6.6](min-cost-to-connect-all-points.md)) by introducing a **virtual vertex `0`** representing the groundwater source. Adding an edge `(0, i)` with weight `wells[i - 1]` for every house $i$ reduces the task to finding an MST over all $n + 1$ vertices and $n + e$ undirected edges. Inside Prim's priority queue `pq`, each house's well edge from `0` competes directly against incoming pipe edges from already watered neighbors, so popping the minimum-cost frontier edge automatically chooses whichever option is cheaper.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Virtual super-source bijection:** Every valid water-supply configuration (a forest of pipes where each connected component has at least one well) corresponds in a cost-preserving bijection to a spanning tree of the augmented $(n + 1)$-vertex graph rooted at virtual vertex `0`, where each component's chosen well becomes the unique edge linking that component to `0`. Running Prim's algorithm from vertex `0` over the $n$ virtual well edges and $e$ pipe edges therefore selects the globally optimal mix of wells and pipes in $O((n + e) \log n)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two implementation details require care: (1) adding only outgoing edges `0 -> i` from the virtual vertex works because Prim's algorithm starts at `0`, marking `0` visited immediately so incoming edges to `0` are never needed (starting Prim's at any house `1..n` would require undirected virtual edges); (2) checking `if (visited[node]) continue` after popping from the min-heap is mandatory because multiple candidate edges to the same house (both its well edge from `0` and incident pipe edges) may sit in the priority queue simultaneously.

</div>

Tracing Prim's algorithm on `n = 3, wells = [1, 2, 2], pipes = [[1, 2, 1], [2, 3, 1]]` shows how the virtual edges compete directly with pipes in the min-heap:

| Step | Popped `(node, cost)` | Already Visited? | Newly Pushed Edges | `visited` Set | `totalCost` |
| :--- | :---: | :---: | :--- | :--- | :---: |
| 1 | `(0, 0)` | No | `(1, 1)`, `(2, 2)`, `(3, 2)` | `{0}` | 0 |
| 2 | `(1, 1)` (well at 1) | No | `(2, 1)` (pipe `1-2`) | `{0, 1}` | 1 |
| 3 | `(2, 1)` (pipe `1-2`) | No | `(3, 1)` (pipe `2-3`) | `{0, 1, 2}` | 2 |
| 4 | `(3, 1)` (pipe `2-3`) | No | None (neighbors visited) | `{0, 1, 2, 3}` | 3 |
| 5 | `(2, 2)`, `(3, 2)` | Yes (skipped) | None | `{0, 1, 2, 3}` | 3 |

The graph construction feeds directly into Prim's priority-queue loop:

```kotlin
val graph = List(n + 1) { mutableListOf<Edge>() }
wells.forEachIndexed { i, cost -> graph[0].add(Edge(i + 1, cost)) }
pipes.forEach { (u, v, cost) -> graph[u].add(Edge(v, cost)); graph[v].add(Edge(u, cost)) }

// Prim's with pq
```

## Approach 1: Prim's Algorithm with a Virtual Vertex (Optimal)

```kotlin
class OptimizeWaterDistributionInAVillage {
    private data class Edge(val node: Int, val cost: Int)

    /**
     * @param n     house count
     * @param wells well costs
     * @param pipes pipe edges
     * @return      min water cost
     */
    fun minCostToSupplyWater(n: Int, wells: IntArray, pipes: Array<IntArray>): Int {
        val graph = List(n + 1) { mutableListOf<Edge>() }
        val visited = BooleanArray(n + 1)
        val pq = PriorityQueue<Edge>(compareBy { it.cost })

        wells.forEachIndexed { i, cost -> graph[0].add(Edge(i + 1, cost)) }
        pipes.forEach { (u, v, cost) ->
            graph[u].add(Edge(v, cost))
            graph[v].add(Edge(u, cost))
        }

        var totalCost = 0
        pq.offer(Edge(0, 0))

        while (pq.isNotEmpty()) {
            val (node, cost) = pq.poll()
            if (visited[node]) continue

            visited[node] = true
            totalCost += cost

            for (edge in graph[node]) {
                if (!visited[edge.node]) pq.offer(edge)
            }
        }
        return totalCost
    }
}
```

```java
import java.util.*;

public class OptimizeWaterDistribution {
    private static class Edge {
        int node, cost;
        Edge(int node, int cost) { this.node = node; this.cost = cost; }
    }

    /**
     * @param n     house count
     * @param wells well costs
     * @param pipes pipe edges
     * @return      min water cost
     */
    public int minCostToSupplyWater(int n, int[] wells, int[][] pipes) {
        List<List<Edge>> graph = new ArrayList<>();

        for (int i = 0; i <= n; i++) graph.add(new ArrayList<>());

        for (int i = 0; i < n; i++) graph.get(0).add(new Edge(i + 1, wells[i]));
        for (int[] p : pipes) {
            graph.get(p[0]).add(new Edge(p[1], p[2]));
            graph.get(p[1]).add(new Edge(p[0], p[2]));
        }

        PriorityQueue<Edge> pq = new PriorityQueue<>((a, b) -> a.cost - b.cost);
        boolean[] visited = new boolean[n + 1];
        pq.offer(new Edge(0, 0));

        int total = 0;

        while (!pq.isEmpty()) {
            Edge e = pq.poll();
            if (visited[e.node]) continue;

            visited[e.node] = true;
            total += e.cost;

            for (Edge next : graph.get(e.node)) {
                if (!visited[next.node]) pq.offer(next);
            }
        }

        return total;
    }
}
```

```cpp
#include <vector>
#include <queue>

class OptimizeWaterDistribution {
    struct Edge { int node, cost; };
    struct Cmp { bool operator()(const Edge& a, const Edge& b) { return a.cost > b.cost; } };

public:
    /**
     * @param n     house count
     * @param wells well costs
     * @param pipes pipe edges
     * @return      min water cost
     */
    int minCostToSupplyWater(int n, std::vector<int>& wells, std::vector<std::vector<int>>& pipes) {
        std::vector<std::vector<Edge>> graph(n + 1);

        for (int i = 0; i < n; i++) graph[0].push_back({i + 1, wells[i]});
        for (auto& p : pipes) {
            graph[p[0]].push_back({p[1], p[2]});
            graph[p[1]].push_back({p[0], p[2]});
        }

        std::priority_queue<Edge, std::vector<Edge>, Cmp> pq;
        std::vector<bool> visited(n + 1, false);
        pq.push({0, 0});

        int total = 0;

        while (!pq.empty()) {
            auto e = pq.top(); pq.pop();
            if (visited[e.node]) continue;

            visited[e.node] = true;
            total += e.cost;

            for (auto& next : graph[e.node]) {
                if (!visited[next.node]) pq.push(next);
            }
        }

        return total;
    }
};
```

```python
import heapq

def min_cost_to_supply_water(n: int, wells: list[int], pipes: list[list[int]]) -> int:
    """
    @param n:     house count
    @param wells: well costs
    @param pipes: pipe edges
    @return:      min water cost
    """
    graph = [[] for _ in range(n + 1)]

    for i, cost in enumerate(wells, start=1):
        graph[0].append((i, cost))
    for u, v, cost in pipes:
        graph[u].append((v, cost))
        graph[v].append((u, cost))

    pq = [(0, 0)]
    visited = [False] * (n + 1)
    total = 0

    while pq:
        cost, node = heapq.heappop(pq)
        if visited[node]:
            continue

        visited[node] = True
        total += cost

        for nxt, c in graph[node]:
            if not visited[nxt]:
                heapq.heappush(pq, (c, nxt))

    return total
```

```rust
use std::collections::BinaryHeap;
use std::cmp::Reverse;

impl Solution {
    /// @param n     house count
    /// @param wells well costs
    /// @param pipes pipe edges
    /// @return      min water cost
    pub fn min_cost_to_supply_water(n: i32, wells: Vec<i32>, pipes: Vec<Vec<i32>>) -> i32 {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n + 1];

        for (i, &cost) in wells.iter().enumerate() {
            graph[0].push((i + 1, cost));
        }

        for p in &pipes {
            graph[p[0] as usize].push((p[1] as usize, p[2]));
            graph[p[1] as usize].push((p[0] as usize, p[2]));
        }

        let mut pq: BinaryHeap<Reverse<(i32, usize)>> = BinaryHeap::new();
        let mut visited = vec![false; n + 1];
        pq.push(Reverse((0, 0)));

        let mut total = 0;

        while let Some(Reverse((cost, node))) = pq.pop() {
            if visited[node] { continue; }

            visited[node] = true;
            total += cost;

            for &(nxt, c) in &graph[node] {
                if !visited[nxt] { pq.push(Reverse((c, nxt))); }
            }
        }

        total
    }
}
```

## Dry Run

**Input:** `n = 3`, `wells = [1,2,2]`, `pipes = [[1,2,1],[2,3,1]]`.

```
graph[0] = [(1, 1), (2, 2), (3, 2)]   (virtual well edges)
graph[1] = [(2, 1)]
graph[2] = [(1, 1), (3, 1)]
graph[3] = [(2, 1)]

init:   visited = {}            totalCost = 0   pq = [(0, 0)]

step 1: pop (node=0, cost=0) -> visit 0, totalCost = 0
        push (1, 1), (2, 2), (3, 2)
        pq = [(1, 1), (2, 2), (3, 2)]

step 2: pop (node=1, cost=1) -> visit 1 (well at house 1), totalCost = 1
        push (2, 1)
        pq = [(2, 1), (2, 2), (3, 2)]

step 3: pop (node=2, cost=1) -> visit 2 (pipe 1-2), totalCost = 2
        push (3, 1)
        pq = [(3, 1), (2, 2), (3, 2)]

step 4: pop (node=3, cost=1) -> visit 3 (pipe 2-3), totalCost = 3
        all neighbors of 3 already visited
        pq = [(2, 2), (3, 2)]

step 5: pop (2, 2) -> visited[2] is true, skip
        pop (3, 2) -> visited[3] is true, skip
        pq = []

return totalCost = 3
```

## Complexity

**Time.** Let $n$ be the number of houses and $e = |\text{pipes}|$ be the number of bidirectional pipes. Prim's algorithm with a binary min-heap over $n + 1$ vertices and $n + e$ edges runs in:

$$
T(n, e) = O((n + e) \log n)
$$

In the algorithm, each of the $n$ virtual well edges and $2e$ directed pipe entries is pushed onto and popped from the priority queue `pq` at most once, with each heap operation taking logarithmic time in the number of vertices.

**Space.** Storing the adjacency list, visited array, and priority queue requires:

$$
S(n, e) = O(n + e)
$$

The adjacency list `graph` stores $n + 2e$ edge records, the `visited` boolean array holds $n + 1$ entries, and `pq` holds at most $O(n + e)$ frontier candidates at once.

## Variants & Follow-Ups

- **Min Cost To Connect All Points** ([6.6](min-cost-to-connect-all-points.md)): Minimum spanning tree construction on a dense geometric graph.
- **Modeling question:** *Why does introducing a virtual vertex solve the well-versus-pipe tradeoff?* Representing each well as an edge from super-source `0` to house `i` converts vertex weights into edge weights. Any spanning tree of the augmented $(n + 1)$-vertex graph connects every house to `0` through at least one well edge and zero or more pipe edges, so a minimum spanning tree automatically selects the optimal combination of wells and pipes.
