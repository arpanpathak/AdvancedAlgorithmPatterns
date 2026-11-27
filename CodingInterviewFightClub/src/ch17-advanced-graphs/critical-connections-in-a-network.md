# 17.10 Critical Connections In A Network (Tarjan Bridges)

> **Source:** [`src/main/kotlin/graph/articulation_point/CriticalConnectionsInANetwork.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/articulation_point/CriticalConnectionsInANetwork.kt)
> **Pattern:** Tarjan's bridge-finding DFS · **Core page**

## The Problem

Given `n` servers labeled `0` through `n - 1` and a list of undirected network links `connections` where `connections[i] = [u, v]`, return all **critical connections** (bridges): edges whose removal disconnects the network by increasing the number of connected components. Critical connections may be returned in any order, and each pair `[u, v]` may list its endpoints in either order.

- Constraints: $2 \le n \le 10^5$; $n - 1 \le \text{connections.length} \le 10^5$; no self-loops or duplicate edges; the initial graph is connected.

## Examples

```
Input:  n = 4, connections = [[0,1],[1,2],[2,0],[1,3]]
Output: [[1,3]]
Explanation: Servers {0, 1, 2} form a triangle cycle, so removing any of [0,1], [1,2],
             or [2,0] still leaves all four servers connected through the other two
             cycle edges. Removing [1,3] isolates server 3 from {0, 1, 2}, making [1,3]
             the only critical connection.

Input:  n = 4, connections = [[0,1],[1,2],[2,3]]
Output: [[0,1],[1,2],[2,3]]
Explanation: The network is a simple path (tree) containing no cycles. Removing any
             edge splits the vertices into two disconnected components, so every edge
             is a bridge.
```

<figure>
<img src="../figures/ch17_critical_connections_in_a_network.svg" alt="Critical Connections In A Network diagram"/>
</figure>

## Intuition: Bridge Condition via Back Edges

Examine the 4-server network `[[0, 1], [1, 2], [2, 0], [1, 3]]`. Servers `0`, `1`, and `2` form a triangle, so cutting any single cable among them still leaves a backup path around the other two sides of the triangle. By contrast, server `3` hangs off server `1` with no extra cable reaching back to `{0, 1, 2}`; cutting `[1, 3]` strands server `3` completely. During a DFS walk `0 -> 1 -> 2` (discovery times `0, 1, 2`), the shortcut cable `2 -> 0` lets `2` reach timestamp `0`, proving the triangle edges are safe; when DFS visits `3` (timestamp `3`), `3` has no shortcut back to any timestamp `<= 1`, flagging `[1, 3]` as a bridge.

### Why the Baseline Fails

Testing whether each edge is a bridge in a graph with $V = n$ vertices and $E$ edges by deleting it and running a full BFS or DFS connectivity check requires $O(E \cdot (V + E))$ time. With $n \le 10^5$ servers and a comparable number of edges, this reaches $10^{10}$ operations and exceeds linear-time budgets.

### The Structural Invariant

Under **Tarjan's bridge-finding algorithm**, a single depth-first search assigns each vertex $u$ a discovery timestamp `label[u]` and computes `low[u]`: the smallest discovery timestamp reachable from the DFS subtree rooted at $u$ by traversing any number of tree edges followed by at most one back edge. For any DFS tree edge `(u, v)` connecting parent $u$ to child $v$, because an undirected DFS produces only tree edges and back edges (never cross edges), `(u, v)` is a bridge if and only if:

$$
\text{low}[v] > \text{label}[u]
$$

In the recursion, as soon as `dfs(v, u)` returns, the parent checks `label[u] < low[v]` to record `[u, v]` in `result` and then pulls `low[u]` down to `min(low[u], low[v])` to propagate any cycle reach upward. If `low[v] <= label[u]`, some vertex inside `v`'s subtree has a back edge reaching `u` or an ancestor of `u`, forming a cycle that bypasses `(u, v)`. Only when `low[v] > label[u]` does no alternate path exit `v`'s subtree, proving `(u, v)` is a critical connection. This adapts the low-link mechanism of Tarjan's strongly connected components algorithm ([6.7](../ch06-graphs/strongly-connected-components.md)) to undirected graphs.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every non-bridge edge lies on at least one cycle, which manifests in a DFS spanning tree as a back edge connecting a descendant in `v`'s subtree to `u` or an ancestor of `u`. Maintaining `low[u]` in post-order detects all bridges in a single $O(V + E)$ traversal.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Skip the immediate DFS parent (`if (neighbour == parent) continue`) so the undirected tree edge `(u, v)` is not mistaken for a back edge from `v` back to `u`. On back edges to already visited ancestors, update with `min(low[node], label[neighbour])` rather than `low[neighbour]`.

</div>

### Intermediate State Progression (`n = 4`, `[[0,1], [1,2], [2,0], [1,3]]`)

| Step | DFS Action | `label` | `low` | Bridge Check (`low[v] > label[u]`) |
|------|------------|---------|-------|------------------------------------|
| 1 | Visit `0 -> 1 -> 2` | `[0, 1, 2, -]` | `[0, 1, 2, -]` | descending tree edges |
| 2 | Back edge `2 -> 0` | `[0, 1, 2, -]` | `[0, 1, 0, -]` | `low[2] = min(2, label[0]) = 0` |
| 3 | Return `2 -> 1` | `[0, 1, 2, -]` | `[0, 0, 0, -]` | `low[2]=0 <= label[1]=1` (cycle) |
| 4 | Visit `1 -> 3` | `[0, 1, 2, 3]` | `[0, 0, 0, 3]` | leaf `3` has no back edges |
| 5 | Return `3 -> 1` | `[0, 1, 2, 3]` | `[0, 0, 0, 3]` | `low[3]=3 > label[1]=1` -> bridge `[1, 3]` |
| 6 | Return `1 -> 0` | `[0, 1, 2, 3]` | `[0, 0, 0, 3]` | `low[1]=0 <= label[0]=0` (cycle) |

<figure>
<img src="../figures/ch17_critical_connections_in_a_network_trace.svg" alt="Critical Connections Tarjan discovery time vs low-link trace"/>
</figure>

## Approach 1: Edge Removal and Connectivity Check ($O(E \cdot (V + E))$)

Removing each edge in turn and verifying graph connectivity via BFS or DFS is correct but quadratic on sparse graphs and $O(E \cdot V)$ in general.

## Approach 2: Tarjan's Single-Pass DFS (Optimal)

```kotlin
class CriticalConnectionsInANetwork {
    private lateinit var G: Array<MutableList<Int>>
    private lateinit var result: MutableList<List<Int>>
    private var depth = 0
    private lateinit var label: IntArray       // discovery time
    private lateinit var low: IntArray         // lowest label reachable from the subtree
    private lateinit var visited: BooleanArray

    /**
     * @param n           number of servers
     * @param connections undirected edges
     * @return            all bridges (critical connections)
     */
    fun criticalConnections(n: Int, connections: List<List<Int>>): List<List<Int>> {
        G = Array(n) { mutableListOf() }
        result = mutableListOf()
        depth = 0
        label = IntArray(n)
        low = IntArray(n)
        visited = BooleanArray(n)

        for (edge in connections) {
            G[edge[0]].add(edge[1])
            G[edge[1]].add(edge[0])
        }

        dfs(0, -1)
        return result
    }

    private fun dfs(node: Int, parent: Int) {
        visited[node] = true
        label[node] = depth
        low[node] = depth
        depth++

        for (neighbour in G[node]) {
            if (neighbour == parent) continue

            if (!visited[neighbour]) {
                dfs(neighbour, node)

                // Subtree cannot reach above node: (node, neighbour) is a bridge
                if (label[node] < low[neighbour]) {
                    result.add(listOf(node, neighbour))
                }
                low[node] = minOf(low[node], low[neighbour])   // absorb subtree reach
            } else {
                low[node] = minOf(low[node], label[neighbour]) // back edge reach
            }
        }
    }
}
```

```java
import java.util.*;

public class CriticalConnectionsInANetwork {
    private List<List<Integer>> graph;
    private List<List<Integer>> result;
    private int[] label, low;
    private boolean[] visited;
    private int depth;

    /**
     * @param n           number of servers
     * @param connections undirected edges
     * @return            all bridges (critical connections)
     */
    public List<List<Integer>> criticalConnections(int n, List<List<Integer>> connections) {
        graph = new ArrayList<>();

        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());
        for (List<Integer> e : connections) {
            graph.get(e.get(0)).add(e.get(1));
            graph.get(e.get(1)).add(e.get(0));
        }

        result = new ArrayList<>();
        label = new int[n]; low = new int[n];
        visited = new boolean[n];
        depth = 0;

        dfs(0, -1);
        return result;
    }

    private void dfs(int node, int parent) {
        visited[node] = true;
        label[node] = low[node] = depth++;

        for (int next : graph.get(node)) {
            if (next == parent) continue;

            if (!visited[next]) {
                dfs(next, node);

                if (label[node] < low[next]) {             // bridge!
                    result.add(List.of(node, next));
                }
                low[node] = Math.min(low[node], low[next]);
            } else {
                low[node] = Math.min(low[node], label[next]);   // back edge
            }
        }
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class CriticalConnectionsInANetwork {
    std::vector<std::vector<int>> graph;
    std::vector<std::vector<int>> result;
    std::vector<int> label, low;
    std::vector<bool> visited;
    int depth = 0;

    void dfs(int node, int parent) {
        visited[node] = true;
        label[node] = low[node] = depth++;

        for (int next : graph[node]) {
            if (next == parent) continue;

            if (!visited[next]) {
                dfs(next, node);

                if (label[node] < low[next]) {             // bridge!
                    result.push_back({node, next});
                }
                low[node] = std::min(low[node], low[next]);
            } else {
                low[node] = std::min(low[node], label[next]);   // back edge
            }
        }
    }

public:
    /**
     * @param n           number of servers
     * @param connections undirected edges
     * @return            all bridges (critical connections)
     */
    std::vector<std::vector<int>> criticalConnections(int n,
                                                      std::vector<std::vector<int>>& connections) {
        graph.assign(n, {});

        for (auto& e : connections) {
            graph[e[0]].push_back(e[1]);
            graph[e[1]].push_back(e[0]);
        }
        label.assign(n, 0); low.assign(n, 0);
        visited.assign(n, false);

        dfs(0, -1);
        return result;
    }
};
```

```python
def critical_connections(n: int, connections: list[list[int]]) -> list[list[int]]:
    """
    @param n:           number of servers
    @param connections: undirected edges
    @return:            all bridges (critical connections)
    """
    graph = [[] for _ in range(n)]

    for u, v in connections:
        graph[u].append(v)
        graph[v].append(u)

    label = [0] * n
    low = [0] * n
    visited = [False] * n
    result = []
    depth = 0

    def dfs(node: int, parent: int) -> None:
        nonlocal depth
        visited[node] = True
        label[node] = low[node] = depth
        depth += 1

        for nxt in graph[node]:
            if nxt == parent:
                continue

            if not visited[nxt]:
                dfs(nxt, node)

                if label[node] < low[nxt]:           # subtree can't reach above: bridge
                    result.append([node, nxt])
                low[node] = min(low[node], low[nxt])
            else:
                low[node] = min(low[node], label[nxt])   # back edge reach

    dfs(0, -1)
    return result
```

```rust
impl Solution {
    /// @param n           number of servers
    /// @param connections undirected edges
    /// @return            all bridges (critical connections)
    pub fn critical_connections(n: i32, connections: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];

        for c in &connections {
            graph[c[0] as usize].push(c[1] as usize);
            graph[c[1] as usize].push(c[0] as usize);
        }

        let (mut label, mut low) = (vec![0usize; n], vec![0usize; n]);
        let mut visited = vec![false; n];
        let mut depth = 0usize;
        let mut result: Vec<Vec<i32>> = Vec::new();

        fn dfs(node: usize, parent: usize, graph: &Vec<Vec<usize>>, label: &mut Vec<usize>,
               low: &mut Vec<usize>, visited: &mut Vec<bool>, depth: &mut usize,
               result: &mut Vec<Vec<i32>>) {
            visited[node] = true;
            label[node] = *depth;
            low[node] = *depth;
            *depth += 1;

            for &nxt in &graph[node] {
                if nxt == parent { continue; }

                if !visited[nxt] {
                    dfs(nxt, node, graph, label, low, visited, depth, result);

                    if label[node] < low[nxt] {        // subtree can't reach above: bridge
                        result.push(vec![node as i32, nxt as i32]);
                    }
                    low[node] = low[node].min(low[nxt]);
                } else {
                    low[node] = low[node].min(label[nxt]);   // back edge reach
                }
            }
        }

        dfs(0, usize::MAX, &graph, &mut label, &mut low, &mut visited, &mut depth, &mut result);
        result
    }
}
```

### Compact Variant: `CriticalConnectionsInANetworkShortCode.kt`

[Section 17.10](../ch17-advanced-graphs/critical-connections-in-a-network.md) presents the full class implementation; the compact variant reduces the bridge DFS to its minimal form:

```kotlin
// sketch of the short-code shape (CriticalConnectionsInANetworkShortCode.kt)
// label/low arrays + one dfs() that emits a bridge when label[node] < low[neighbor]
// — the same algorithm as 17.10, with the class scaffolding stripped to the essentials
```

This variant demonstrates that the core algorithm requires roughly 15 lines, eliminating mutable class fields for the result list and depth counter by passing state through recursion.

## Dry Run

**Input:** `n = 4`, `connections = [[0,1],[1,2],[2,0],[1,3]]`.

```
dfs(0): label[0]=low[0]=0.  neighbors: 1.
  dfs(1): label[1]=low[1]=1.  neighbors: 0 (parent, skip), 2, 3.
    dfs(2): label[2]=low[2]=2.  neighbors: 1 (parent, skip), 0.
      0 is visited (back edge) -> low[2] = min(2, label[0]=0) = 0.
    back in dfs(1): low[1] = min(1, low[2]=0) = 0.  label[1]=1 < low[2]=0? NO -> not a bridge.
    dfs(3): label[3]=low[3]=3.  neighbor 1 (parent, skip).
    back in dfs(1): label[1]=1 < low[3]=3? YES -> bridge [1,3].  low[1]=min(0,3)=0.
  back in dfs(0): label[0]=0 < low[1]=0? NO -> not a bridge.

Output: [[1,3]] ✓
```

The propagation of `low` governs the result: the back edge from vertex 2 to vertex 0 reduces `low[2]` to 0, which propagates upward to vertex 1. Consequently, all cycle edges (`0-1`, `1-2`, `2-0`) fail the `label < low` test. Only the subtree at vertex 3 remains confined (`low[3] = 3 > label[1] = 1`), identifying `1-3` as the sole bridge.

## Complexity

**Time.** Single depth-first traversal:

$$
T(V, E) = O(V + E)
$$

**Space.** Discovery, low-link, and visited arrays plus the recursion stack:

$$
S(V) = O(V)
$$

## Variants and Follow-Ups

- **Articulation Points** (`graph/articulation_point/FindArticulationPoints.kt`): Applies the same low-link framework to *vertices* rather than edges, with distinct rules for the DFS root and non-root vertices.
- **Strongly Connected Components** ([6.7](../ch06-graphs/strongly-connected-components.md)): Applies Tarjan's low-link invariant to directed graphs.
- **Follow-up question:** *Why does a back edge update with `label[neighbor]` instead of `low[neighbor]`?* Because `low[neighbor]` may incorporate cycles reachable from other branches, using it overstates how far up the single back edge reaches. Comparing against the discovery timestamp `label[neighbor]` maintains the exact definition of `low` as the minimum label reachable via tree edges and at most one back edge.
