# 6.33 Path With Maximum Probability

> **Source**: [`src/main/kotlin/probability/PathWithMaximumProbability.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/probability/PathWithMaximumProbability.kt)
> **Pattern**: max-Dijkstra · **Core page**

## The Problem

Given an undirected weighted graph of `n` vertices (indexed `0` to `n - 1`) where each edge `i` connects `edges[i] = [u, v]` with traversal success probability `succProb[i]` in `[0, 1]`, determine the **maximum probability** of reaching vertex `end` from vertex `start`. The probability of a path is the product of the probabilities of its constituent edges. Return `0.0` if no path connects `start` to `end`.

- Constraints: $2 \le n \le 10^4$; $0 \le |\text{edges}| = |\text{succProb}| \le 2 \cdot 10^4$; $0 \le \text{start}, \text{end} < n$ with $\text{start} \ne \text{end}$; $0 \le \text{succProb}[i] \le 1$; at most one undirected edge exists between any two vertices.

## Examples

```
Input:  n = 3, edges = [[0,1],[1,2],[0,2]], succProb = [0.5,0.5,0.2], start = 0, end = 2
Output: 0.25
Explanation: Two simple paths connect vertex 0 to vertex 2: the direct edge 0 -> 2
             succeeds with probability 0.2, while the two-hop path 0 -> 1 -> 2
             succeeds with probability 0.5 * 0.5 = 0.25. The maximum probability is 0.25.

Input:  n = 3, edges = [[0,1]], succProb = [0.5], start = 0, end = 2
Output: 0.0
Explanation: Vertex 2 has no incident edges and is unreachable from vertex 0,
             so no path connects start = 0 to end = 2 and the result is 0.0.
```

<figure>
<img src="../figures/ch06_path_with_maximum_probability.svg" alt="Path With Maximum Probability diagram"/>
</figure>

## Intuition: Dijkstra with a Max-Heap over Probabilities

Consider the example graph with $n = 3$ vertices, edges `[[0, 1], [1, 2], [0, 2]]`, success probabilities `[0.5, 0.5, 0.2]`, `start = 0`, and `end = 2`. Two paths connect `0` to `2`: the direct 1-hop edge `0 -> 2` succeeds with probability `0.2`, whereas the 2-hop path `0 -> 1 -> 2` succeeds with probability $0.5 \times 0.5 = 0.25$. Fewer hops can yield a strictly worse probability, so the traversal must prioritize cumulative path probability rather than hop count.

### Why Baseline Approaches Fail

Let $n$ denote the number of vertices and $e = |\text{edges}|$ denote the number of undirected edges. Enumerating all simple paths between `start` and `end` via depth-first search requires $O(n!)$ time in dense graphs. Standard unweighted breadth-first search minimizes hop count and returns the suboptimal `0.2` path on the example graph. Relaxing all $e$ edges for $n - 1$ rounds (Bellman-Ford) produces the exact answer, but its $O(n \cdot e)$ worst-case complexity is too slow when $n \le 10^4$.

### Structural Invariant

Let $p_e \in [0, 1]$ denote the success probability of an edge $e$, and let $P \in [0, 1]$ denote the accumulated probability of a partial path from `start`. Because $0 \le p_e \le 1$, extending any path with an additional edge is monotonically non-increasing: $P \cdot p_e \le P$. For any path $\pi$ from `start` to `end`, applying the strictly decreasing transformation $w(e) = -\ln p_e \ge 0$ converts maximizing the path product $\prod_{e \in \pi} p_e$ into minimizing the path sum $\sum_{e \in \pi} w(e)$ over non-negative edge weights.

Because of this monotonicity, Dijkstra's greedy settling invariant holds directly on raw probabilities using a max-heap: when the highest-probability frontier vertex $u$ is popped from `pq` with probability `prob`, no unsettled frontier vertex has probability exceeding `prob`, and multiplying along any further edges can only keep the product at or below `prob`. Physically, each popped vertex `node` relaxes its neighbors by computing `nextProb = prob * edge.probability` and pushing `(edge.neighbor, nextProb)` into `pq` whenever `nextProb` strictly improves `probs[edge.neighbor]`; the first time `end` is popped from the max-heap, its probability is provably optimal and the loop returns immediately.

<div class="callout keyidea">
<span class="label">Key idea</span>

Operating directly on probabilities $p_e \in [0, 1]$ with a max-heap and relaxation rule `nextProb = prob * edge.probability` is mathematically isomorphic to non-negative-weight Dijkstra under $w(e) = -\ln p_e$, while avoiding transcendental logarithm evaluations and $\ln(0)$ singularities.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Because binary heaps do not support decrease-key (or increase-key) in place, relaxing a vertex pushes a new entry while leaving stale lower-probability entries in the heap. Checking `nextProb > probs[edge.neighbor]` prevents cyclic re-expansion, and early termination on `node == end` is valid only upon popping from the priority queue, never during neighbor relaxation.

</div>

### Intermediate State Progression

Tracing `n = 3, edges = [[0,1],[1,2],[0,2]], succProb = [0.5,0.5,0.2], start = 0, end = 2`:

| Step | Popped `(node, prob)` | Neighbor Relaxations | `probs` Array `[0, 1, 2]` | Max-Heap State (after step) |
|---|---|---|---|---|
| Init | None | Seed `probs[0] = 1.0` | `[1.0, 0.0, 0.0]` | `[(0, 1.0)]` |
| 1 | `(0, 1.0)` | `1`: $1.0 \times 0.5 = 0.5 > 0.0$; `2`: $1.0 \times 0.2 = 0.2 > 0.0$ | `[1.0, 0.5, 0.2]` | `[(1, 0.5), (2, 0.2)]` |
| 2 | `(1, 0.5)` | `0`: $0.25 \le 1.0$ (skip); `2`: $0.5 \times 0.5 = 0.25 > 0.2$ (update) | `[1.0, 0.5, 0.25]` | `[(2, 0.25), (2, 0.2)]` |
| 3 | `(2, 0.25)` | `node == end` (early return) | `[1.0, 0.5, 0.25]` | Return `0.25` |

The core max-heap Dijkstra loop mirrors standard shortest-path relaxation:

```kotlin
data class Edge(val neighbor: Int, val probability: Double)

val graph = Array(n) { mutableListOf<Edge>() }
edges.forEachIndexed { i, (u, v) ->
    graph[u].add(Edge(v, succProb[i]))
    graph[v].add(Edge(u, succProb[i]))
}

val probs = DoubleArray(n) { 0.0 }
val pq = PriorityQueue<Pair<Int, Double>>(compareByDescending { it.second })
probs[start] = 1.0
pq.add(start to 1.0)

while (pq.isNotEmpty()) {
    val (node, prob) = pq.poll()
    if (node == end) return prob

    for (edge in graph[node]) {
        val nextProb = prob * edge.probability
        if (nextProb > probs[edge.neighbor]) {
            probs[edge.neighbor] = nextProb
            pq.add(edge.neighbor to nextProb)
        }
    }
}
return 0.0
```

## Approach 1: Max-Dijkstra (Reference Implementation, Optimal)

```kotlin
import java.util.*

class PathWithMaximumProbability {
    /**
     * @param n            node count
     * @param edges        undirected edges
     * @param succProb     edge probabilities
     * @param start_node   start
     * @param end_node     end
     * @return             max path probability
     */
    fun maxProbability(n: Int, edges: Array<IntArray>, succProb: DoubleArray,
                       start_node: Int, end_node: Int): Double {
        val graph = Array(n) { mutableListOf<Edge>() }
        edges.forEachIndexed { i, (u, v) ->
            graph[u].add(Edge(v, succProb[i]))
            graph[v].add(Edge(u, succProb[i]))
        }

        val probs = DoubleArray(n) { 0.0 }
        val pq = PriorityQueue<Pair<Int, Double>>(compareByDescending { it.second })
        probs[start_node] = 1.0
        pq.add(start_node to 1.0)

        while (pq.isNotEmpty()) {
            val (node, prob) = pq.poll()
            if (node == end_node) return prob

            for (edge in graph[node]) {
                val nextProb = prob * edge.probability
                if (nextProb > probs[edge.neighbor]) {
                    probs[edge.neighbor] = nextProb
                    pq.add(edge.neighbor to nextProb)
                }
            }
        }
        return 0.0
    }

    private data class Edge(val neighbor: Int, val probability: Double)
}
```

```java
import java.util.*;

public class PathWithMaximumProbability {
    private static class Edge { int to; double p; Edge(int t, double p) { to = t; p = p; } }

    /**
     * @param n          node count
     * @param edges      undirected edges
     * @param succProb   edge probabilities
     * @param start_node start
     * @param end_node   end
     * @return           max path probability
     */
    public double maxProbability(int n, int[][] edges, double[] succProb,
                                 int start_node, int end_node) {
        List<List<Edge>> graph = new ArrayList<>();

        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());

        for (int i = 0; i < edges.length; i++) {
            graph.get(edges[i][0]).add(new Edge(edges[i][1], succProb[i]));
            graph.get(edges[i][1]).add(new Edge(edges[i][0], succProb[i]));
        }

        double[] probs = new double[n];
        PriorityQueue<Edge> pq = new PriorityQueue<>((a, b) -> Double.compare(b.p, a.p));
        probs[start_node] = 1.0;
        pq.offer(new Edge(start_node, 1.0));

        while (!pq.isEmpty()) {
            Edge cur = pq.poll();
            if (cur.to == end_node) return cur.p;

            for (Edge e : graph.get(cur.to)) {
                double np = cur.p * e.p;
                if (np > probs[e.to]) {
                    probs[e.to] = np;
                    pq.offer(new Edge(e.to, np));
                }
            }
        }

        return 0.0;
    }
}
```

```cpp
#include <vector>
#include <queue>

class PathWithMaximumProbability {
    struct Edge { int to; double p; };
    struct Cmp { bool operator()(const Edge& a, const Edge& b) { return a.p < b.p; } };

public:
    /**
     * @param n          node count
     * @param edges      undirected edges
     * @param succProb   edge probabilities
     * @param start_node start
     * @param end_node   end
     * @return           max path probability
     */
    double maxProbability(int n, std::vector<std::vector<int>>& edges,
                          std::vector<double>& succProb, int start_node, int end_node) {
        std::vector<std::vector<Edge>> graph(n);

        for (int i = 0; i < (int)edges.size(); i++) {
            graph[edges[i][0]].push_back({edges[i][1], succProb[i]});
            graph[edges[i][1]].push_back({edges[i][0], succProb[i]});
        }

        std::vector<double> probs(n, 0.0);
        std::priority_queue<Edge, std::vector<Edge>, Cmp> pq;
        probs[start_node] = 1.0;
        pq.push({start_node, 1.0});

        while (!pq.empty()) {
            auto cur = pq.top(); pq.pop();
            if (cur.to == end_node) return cur.p;

            for (auto& e : graph[cur.to]) {
                double np = cur.p * e.p;
                if (np > probs[e.to]) {
                    probs[e.to] = np;
                    pq.push({e.to, np});
                }
            }
        }

        return 0.0;
    }
};
```

```python
import heapq

def max_probability(n: int, edges: list[list[int]], succ_prob: list[float],
                    start_node: int, end_node: int) -> float:
    """
    @param n:          node count
    @param edges:      undirected edges
    @param succ_prob:  edge probabilities
    @param start_node: start
    @param end_node:   end
    @return:           max path probability
    """
    graph = [[] for _ in range(n)]

    for (u, v), p in zip(edges, succ_prob):
        graph[u].append((v, p))
        graph[v].append((u, p))

    probs = [0.0] * n
    pq = [(-1.0, start_node)]
    probs[start_node] = 1.0

    while pq:
        neg_p, node = heapq.heappop(pq)
        p = -neg_p

        if node == end_node:
            return p

        for nxt, ep in graph[node]:
            np = p * ep
            if np > probs[nxt]:
                probs[nxt] = np
                heapq.heappush(pq, (-np, nxt))

    return 0.0
```

```rust
use std::collections::BinaryHeap;
use std::cmp::Ordering;

#[derive(PartialEq)]
struct State { p: f64, node: usize }
impl Eq for State {}
impl PartialOrd for State { fn partial_cmp(&self, o: &Self) -> Option<Ordering> { self.p.partial_cmp(&o.p) } }
impl Ord for State { fn cmp(&self, o: &Self) -> Ordering { self.p.partial_cmp(&o.p).unwrap() } }

impl Solution {
    /// @param n          node count
    /// @param edges      undirected edges
    /// @param succ_prob  edge probabilities
    /// @param start_node start
    /// @param end_node   end
    /// @return           max path probability
    pub fn max_probability(n: i32, edges: Vec<Vec<i32>>, succ_prob: Vec<f64>,
                           start_node: i32, end_node: i32) -> f64 {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];

        for (i, e) in edges.iter().enumerate() {
            graph[e[0] as usize].push((e[1] as usize, succ_prob[i]));
            graph[e[1] as usize].push((e[0] as usize, succ_prob[i]));
        }

        let mut probs = vec![0.0; n];
        let mut pq: BinaryHeap<State> = BinaryHeap::new();
        probs[start_node as usize] = 1.0;
        pq.push(State { p: 1.0, node: start_node as usize });

        while let Some(cur) = pq.pop() {
            if cur.node == end_node as usize { return cur.p; }

            for &(nxt, ep) in &graph[cur.node] {
                let np = cur.p * ep;
                if np > probs[nxt] {
                    probs[nxt] = np;
                    pq.push(State { p: np, node: nxt });
                }
            }
        }
        0.0
    }
}
```

## Dry Run

**Input:** the example graph (`n = 3`, `edges = [[0,1],[1,2],[0,2]]`, `succProb = [0.5,0.5,0.2]`, `start = 0`, `end = 2`).

```
start 0: pq (1.0, 0).  relax: 1: 0.5, 2: 0.2.
pop (0.5, 1): relax 2: 0.5*0.5 = 0.25 > 0.2 -> 0.25.  relax 0: 0.5*0.5 = 0.25 < 1.
pop (0.25, 2): end -> return 0.25 ✓
```

## Complexity

**Time.** Let $n$ be the number of vertices and $e = |\text{edges}|$ be the number of undirected edges. Max-Dijkstra with a binary heap runs in:

$$
T(n, e) = O(e \log n)
$$

Each undirected edge can trigger at most two improving relaxations and priority-queue insertions, and each max-heap sift takes $O(\log e) = O(\log n)$ time on a simple graph.

**Space.** Storing the adjacency list, best-probability table, and priority queue requires:

$$
S(n, e) = O(n + e)
$$

The adjacency list `graph` stores $2e$ directed edge entries, the `probs` array stores $n$ floating-point values, and `pq` holds at most $O(e)$ frontier entries.

## Variants and Follow-Ups

- **Network Delay Time** ([6.12](network-delay-time.md)): the additive min-heap counterpart to this algorithm.
- **Interview follow-up:** "Why is greedy extraction from a max-heap valid under multiplication?" Because every edge probability satisfies $0 \le p \le 1$, extending a path can never increase its probability. Consequently, the highest-probability frontier entry cannot be improved by any longer path through remaining vertices, preserving the greedy invariant of Dijkstra's algorithm.
