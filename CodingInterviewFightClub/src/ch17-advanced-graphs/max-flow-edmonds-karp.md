# 17.1 Max Flow (Edmonds-Karp)

> **Source:** [`src/main/kotlin/graph/flow_network/MaxFlowEdmondsKarp.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/flow_network/MaxFlowEdmondsKarp.kt)
> **Pattern:** BFS augmenting paths · **Core page**

## The Problem

Given a directed graph with `n` vertices labeled `0` through `n - 1` represented as an $n \times n$ capacity matrix `graph` (where `graph[u][v]` is the non-negative capacity of edge $u \to v$), a `source` vertex, and a `sink` vertex, compute the **maximum flow** from `source` to `sink`: the largest total quantity that can be routed from `source` to `sink` while respecting every edge capacity ($0 \le f(u, v) \le \text{graph}[u][v]$) and flow conservation at every intermediate vertex.

- Constraints: small-to-medium directed graphs ($n \le 500$); all capacities are non-negative integers.

## Examples

```
Input:  n = 4, source = 0, sink = 3,
        edges = [(0,1,3), (0,2,2), (1,2,1), (1,3,2), (2,3,3)]
Output: 5
Explanation: Augmenting path 0 -> 1 -> 3 pushes 2 units (bottleneck cap(1,3) = 2),
             0 -> 2 -> 3 pushes 2 units (bottleneck cap(0,2) = 2), and 0 -> 1 -> 2 -> 3
             pushes 1 unit (bottleneck residual cap(0,1) = 1 and cap(1,2) = 1). Total
             flow is 2 + 2 + 1 = 5, which saturates all outgoing edges from source 0.

Input:  n = 4, source = 0, sink = 3,
        edges = [(0,1,10), (1,2,3), (2,3,10)]
Output: 3
Explanation: Every path from source 0 to sink 3 must cross the bottleneck edge 1 -> 2
             of capacity 3. A single augmenting path 0 -> 1 -> 2 -> 3 sends 3 units and
             saturates 1 -> 2, capping the maximum flow at 3.
```

<figure>
<img src="../figures/ch17_max_flow_edmonds_karp.svg" alt="Max Flow (Edmonds-Karp) diagram"/>
</figure>

## Intuition: Residual Graphs and Shortest Augmenting Paths

In the example network from `source = 0` to `sink = 3`, two pipes leave vertex `0`: `0 -> 1` holds capacity `3` and `0 -> 2` holds capacity `2`, so total flow can never exceed `3 + 2 = 5`. Pushing `2` units along `0 -> 1 -> 3` saturates `1 -> 3` while leaving `1` spare unit on `0 -> 1`; pushing `2` units along `0 -> 2 -> 3` leaves `1` spare unit on `2 -> 3`; finally, routing that remaining `1` unit across `0 -> 1 -> 2 -> 3` hits the ceiling of `5`. Whenever an earlier greedy path sends flow through a pipe that another path needs, keeping a "refund" pipe in the reverse direction lets a later search cancel that earlier unit and divert it onto an open branch.

### Why the Baseline Fails

Greedy path augmentation without flow cancellation fails on elementary networks. If an early path pushes flow through an intermediate edge $(1, 2)$ that is needed by two disjoint paths $(0 \to 1 \to 3)$ and $(0 \to 2 \to 3)$, saturating $(1, 2)$ blocks the globally optimal routing unless the algorithm can undo that decision. Even when reverse edges are added, searching for augmenting paths with depth-first search (generic Ford-Fulkerson) can alternate across a tiny bottleneck edge $O(\text{maxflow})$ times on adversarial integer capacities, where $E$ is the number of edges and $\text{maxflow}$ is the maximum flow value, yielding pseudo-polynomial $O(E \cdot \text{maxflow})$ runtime.

### The Structural Invariant

The **residual graph** encodes remaining routing potential at every stage. For each directed edge $(u, v)$ from vertex $u$ to vertex $v$, `residual[u][v]` stores unused forward capacity, while `residual[v][u]` records flow previously pushed from $u$ to $v$ that may be canceled by routing flow backward along $(v, u)$. **Edmonds-Karp** enforces a shortest-path invariant by selecting augmenting paths with breadth-first search (BFS):

1. **Find a shortest augmenting path:** Run BFS from `source` to `sink` using only edges with `residual[u][v] > 0`, selecting a path with the minimum hop count.
2. **Compute the bottleneck:** Walk `parent[]` from `sink` back to `source` to obtain the minimum residual capacity `minCap` along the path.
3. **Augment and record reversal:** For every edge $(u, v)$ on the path, decrement `residual[u][v]` by `minCap` and increment `residual[v][u]` by `minCap`.
4. **Terminate at a saturated cut:** When BFS can no longer reach `sink`, the vertices reachable from `source` form the $S$-side of a minimum $s$-$t$ cut (where $s$ is `source` and $t$ is `sink`) whose total capacity equals the accumulated flow.

In the algorithm, each BFS pass fills `parent[]` with a shortest hop path, saturates at least one bottleneck edge so `residual[u][v]` drops to `0`, and opens its reverse entry `residual[v][u]` for future rerouting.

<div class="callout keyidea">
<span class="label">Key idea</span>

On a network with $V$ vertices and $E$ edges, selecting shortest augmenting paths via BFS guarantees that the residual hop distance from `source` to every vertex is monotonically non-decreasing across iterations. Every edge becomes a bottleneck (critical edge) at most $O(V)$ times, bounding total augmentations by $O(VE)$ and total runtime by $O(VE^2)$ regardless of edge capacity magnitudes.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Always copy the input capacity matrix into a dedicated `residual` matrix before mutating capacities, and ensure `residual[v][u] += minCap` is executed on every augmentation. Omitting the reverse-edge increment breaks optimality whenever an early path must be partially redirected.

</div>

### Intermediate State Progression (`source = 0`, `sink = 3`)

| BFS Pass | Augmenting Path | Bottleneck `minCap` | Updated Residual Edges (fwd / rev) | Total Flow |
|----------|-----------------|---------------------|------------------------------------|------------|
| Init | none | - | `0->1:3, 0->2:2, 1->2:1, 1->3:2, 2->3:3` | `0` |
| Pass 1 | `0 -> 1 -> 3` | `min(3, 2) = 2` | `0->1:1 (rev 2)`, `1->3:0 (rev 2)` | `2` |
| Pass 2 | `0 -> 2 -> 3` | `min(2, 3) = 2` | `0->2:0 (rev 2)`, `2->3:1 (rev 2)` | `4` |
| Pass 3 | `0 -> 1 -> 2 -> 3` | `min(1, 1, 1) = 1` | `0->1:0 (rev 3)`, `1->2:0 (rev 1)`, `2->3:0 (rev 3)` | `5` |
| Pass 4 | none (`S = {0}`) | `0` (halt) | Cut `(S={0}, T={1,2,3})` has capacity `3 + 2 = 5` | `5` |

<figure>
<img src="../figures/ch17_max_flow_edmonds_karp_trace.svg" alt="Max Flow Edmonds-Karp BFS augmenting paths and residual updates trace"/>
</figure>

## Approach 1: Ford-Fulkerson with Depth-First Search

Applying the same residual-graph representation with DFS to locate augmenting paths remains mathematically correct for integer capacities, but its worst-case iteration count scales with the magnitude of the maximum flow rather than strictly with graph dimensions.

## Approach 2: Edmonds-Karp with Breadth-First Search (Optimal for This Scale)

```kotlin
fun maxFlowEdmondsKarp(graph: Array<IntArray>, source: Int, sink: Int): Int {
    val n = graph.size
    val residual = Array(n) { graph[it].copyOf() }   // capacities still available (forward + undo)
    val parent = IntArray(n)
    var flow = 0

    // Minimum capacity along the found path
    fun calculateBottleneck(): Int {
        var v = sink
        var minCap = Int.MAX_VALUE
        while (v != source) {
            val u = parent[v]
            minCap = minOf(minCap, residual[u][v])
            v = u
        }
        return minCap
    }

    // BFS: find any augmenting path (shortest in hops)
    fun findAugmentingPath(): Int {
        parent.fill(-1)
        parent[source] = source
        val queue = ArrayDeque<Int>().apply { add(source) }

        while (queue.isNotEmpty()) {
            val u = queue.removeFirst()
            for (v in residual[u].indices) {
                if (parent[v] == -1 && residual[u][v] > 0) {   // unvisited + usable capacity
                    parent[v] = u
                    if (v == sink) return calculateBottleneck()   // path found
                    queue.add(v)
                }
            }
        }
        return 0                                         // no path: done
    }

    // Push the bottleneck; add reverse (undo) capacity
    fun updateResidual(minCap: Int) {
        var v = sink
        while (v != source) {
            val u = parent[v]
            residual[u][v] -= minCap                     // use up forward capacity
            residual[v][u] += minCap                     // add reverse capacity
            v = u
        }
    }

    while (true) {
        val minCap = findAugmentingPath()
        if (minCap == 0) break
        updateResidual(minCap)
        flow += minCap
    }
    return flow
}
```

```java
import java.util.*;

public class MaxFlowEdmondsKarp {
    /**
     * @param graph  capacity matrix (directed)
     * @param source source node
     * @param sink   sink node
     * @return       maximum flow
     */
    public int maxFlow(int[][] graph, int source, int sink) {
        int n = graph.length;
        int[][] residual = new int[n][];

        for (int i = 0; i < n; i++) residual[i] = graph[i].clone();
        int[] parent = new int[n];
        int flow = 0;

        while (true) {
            Arrays.fill(parent, -1);
            parent[source] = source;
            Deque<Integer> queue = new ArrayDeque<>();
            queue.add(source);

            while (!queue.isEmpty() && parent[sink] == -1) {
                int u = queue.poll();

                for (int v = 0; v < n; v++) {
                    if (parent[v] == -1 && residual[u][v] > 0) {
                        parent[v] = u;
                        queue.add(v);
                    }
                }
            }
            if (parent[sink] == -1) break;               // no augmenting path

            int bottleneck = Integer.MAX_VALUE;          // min capacity along the path

            for (int v = sink; v != source; v = parent[v])
                bottleneck = Math.min(bottleneck, residual[parent[v]][v]);

            for (int v = sink; v != source; v = parent[v]) {
                residual[parent[v]][v] -= bottleneck;    // forward: consume
                residual[v][parent[v]] += bottleneck;    // reverse: undo capacity
            }
            flow += bottleneck;
        }

        return flow;
    }
}
```

```cpp
#include <climits>
#include <queue>
#include <vector>

class MaxFlowEdmondsKarp {
public:
    /**
     * @param graph  capacity matrix (directed)
     * @param source source node
     * @param sink   sink node
     * @return       maximum flow
     */
    int maxFlow(std::vector<std::vector<int>>& graph, int source, int sink) {
        int n = graph.size();
        std::vector<std::vector<int>> residual = graph;
        std::vector<int> parent(n);
        int flow = 0;

        while (true) {
            std::fill(parent.begin(), parent.end(), -1);
            parent[source] = source;
            std::queue<int> q;
            q.push(source);

            while (!q.empty() && parent[sink] == -1) {
                int u = q.front(); q.pop();

                for (int v = 0; v < n; v++) {
                    if (parent[v] == -1 && residual[u][v] > 0) {
                        parent[v] = u;
                        q.push(v);
                    }
                }
            }
            if (parent[sink] == -1) break;               // no augmenting path

            int bottleneck = INT_MAX;                    // min capacity along the path

            for (int v = sink; v != source; v = parent[v])
                bottleneck = std::min(bottleneck, residual[parent[v]][v]);

            for (int v = sink; v != source; v = parent[v]) {
                residual[parent[v]][v] -= bottleneck;    // forward: consume
                residual[v][parent[v]] += bottleneck;    // reverse: undo capacity
            }
            flow += bottleneck;
        }

        return flow;
    }
};
```

```python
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
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param graph  capacity matrix (directed)
    /// @param source source node
    /// @param sink   sink node
    /// @return       maximum flow
    pub fn max_flow(graph: Vec<Vec<i32>>, source: usize, sink: usize) -> i32 {
        let n = graph.len();
        let mut residual = graph.clone();   // capacities still available (forward + undo)
        let mut flow = 0;

        loop {
            let mut parent = vec![usize::MAX; n];
            parent[source] = source;
            let mut q = VecDeque::from([source]);

            while let Some(u) = q.pop_front() {
                for v in 0..n {
                    if parent[v] == usize::MAX && residual[u][v] > 0 {
                        parent[v] = u;
                        q.push_back(v);
                    }
                }
            }
            if parent[sink] == usize::MAX { break; }   // no augmenting path

            let mut bottleneck = i32::MAX;             // min capacity along the path
            let mut v = sink;

            while v != source {
                bottleneck = bottleneck.min(residual[parent[v]][v]);
                v = parent[v];
            }

            let mut v = sink;

            while v != source {
                let u = parent[v];
                residual[u][v] -= bottleneck;          // forward: consume
                residual[v][u] += bottleneck;          // reverse: undo capacity
                v = u;
            }
            flow += bottleneck;
        }

        flow
    }
}
```

## Dry run

**Input:** `0->1:3, 0->2:2, 1->2:1, 1->3:2, 2->3:3`, source 0, sink 3.

```
BFS 1: path 0 -> 1 -> 3, bottleneck = min(3, 2) = 2.
  residual: 0->1:1, 1->0:2 | 1->3:0, 3->1:2.   flow = 2.
BFS 2: path 0 -> 2 -> 3, bottleneck = min(2, 3) = 2.
  residual: 0->2:0, 2->0:2 | 2->3:1, 3->2:2.   flow = 4.
BFS 3: path 0 -> 1 -> 2 -> 3, bottleneck = min(1, 1, 1) = 1.
  residual: 0->1:0, 1->0:3 | 1->2:0, 2->1:1 | 2->3:0, 3->2:3.  flow = 5.
BFS 4: from 0, no positive-capacity edge remains -> parent[sink] = -1 -> stop.

Output: 5 ✓
```

The third augmentation illustrates the role of residual tracking: after the two shortest two-hop paths (`0-1-3` and `0-2-3`) consume part of the network capacity, a three-hop path `0-1-2-3` retains a residual capacity of 1 and is discovered during the third BFS iteration. Simultaneously, the populated reverse edges (such as `1->0: 2`) preserve the ability for subsequent iterations to cancel and reroute flow whenever an earlier path blocks a globally optimal assignment.

## Complexity

**Time.** At most $O(VE)$ augmenting paths are found, and each BFS over an adjacency list takes $O(E)$ time (or $O(V^2)$ for the adjacency matrix representation shown above):

$$
T(V, E) = O(VE^2)
$$

**Space.** Storing the residual capacity matrix and BFS auxiliary arrays requires quadratic space in the number of vertices:

$$
S = O(V^2)
$$

## Variants & follow-ups

- **Maximum Bipartite Matching** ([17.2](maximum-bipartite-matching.md)): specializes the augmenting-path framework to assignment problems, which can equivalently be modeled as a unit-capacity flow network.
- **Min Cut and the Max-Flow Min-Cut Theorem:** upon termination, the set of vertices reachable from `source` in the final residual graph defines a minimum $s$-$t$ cut whose total capacity equals the computed maximum flow.
- **Edge-list Edmonds-Karp variants** (`src/main/kotlin/graph/flow_network/EdmondsKarp*.kt`): implement the same shortest-augmenting-path algorithm over adjacency lists with support for sparse graphs and parallel edges.
- **Interview follow-up:** When asked why reverse edges are necessary, note that a greedy augmenting path can saturate an edge needed by another path in the optimal flow. Recording reverse capacity allows subsequent iterations to cancel flow pushed along $u \to v$ by routing flow along $v \to u$. Without reverse edges, the algorithm can terminate at a suboptimal blocking flow; with them, the residual graph completely characterizes all feasible augmentations.
