# 17.14 Find Articulation Points

> **Source:** [`src/main/kotlin/graph/articulation_point/FindArticulationPoints.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/articulation_point/FindArticulationPoints.kt)
> **Pattern:** Tarjan's low-link DFS · **Core page**

## The Problem

Given an undirected graph with `n` vertices labeled `0` through `n - 1` and an edge list `edges` where each entry `[u, v]` denotes an undirected edge between `u` and `v`, return the set of all **articulation points** (also called cut vertices): vertices whose removal, together with all incident edges, strictly increases the number of connected components of the graph.

- Constraints: $1 \le n \le 10^5$; $0 \le |E| \le 2 \cdot 10^5$; no self-loops.

## Examples

```
Input:  n = 5, edges = [[0,1],[0,2],[1,2],[2,3],[3,4]]
Output: {2, 3}
Explanation: Removing vertex 2 splits the graph into two components {0, 1} and {3, 4}.
             Removing vertex 3 splits {0, 1, 2} from {4}. Removing 0 or 1 leaves the
             remaining vertices connected through the other triangle edges, and removing
             leaf 4 leaves {0, 1, 2, 3} connected.

Input:  n = 4, edges = [[0,1],[1,2],[2,3],[3,0]]
Output: {}
Explanation: The graph is a 4-cycle. Deleting any single vertex leaves a connected path
             of 3 vertices, so no articulation points exist.
```

<figure>
<img src="../figures/ch17_find_articulation_points.svg" alt="Find Articulation Points diagram"/>
</figure>

## Intuition: Cut-Vertex Characterization via Low-Link Values

Inspect the 5-vertex example `[[0, 1], [0, 2], [1, 2], [2, 3], [3, 4]]`: vertices `{0, 1, 2}` form a triangle with a tail `2 - 3 - 4` attached to vertex `2`. Deleting vertex `0` or `1` leaves the rest of the graph connected because the remaining two triangle vertices still link together; deleting vertex `2` splits `{0, 1}` from `{3, 4}`, and deleting vertex `3` isolates leaf `4`. Notice the subtle difference from bridges: even if vertex `3`'s subtree had an extra edge looping back to `2` itself, deleting `2` would still delete that edge and strand `{3, 4}`, so a child subtree escapes disconnection only if it reaches *strictly above* `2` (for example, to `0` or `1`).

### Why the Baseline Fails

Testing every vertex in a graph with $V = n$ vertices and $E$ edges by deleting it and running BFS or DFS to count connected components takes $O(V \cdot (V + E))$ time. At $n = 10^5$, this quadratic scan becomes intractable.

### The Structural Invariant

Like Tarjan's bridge-finding traversal ([17.10](critical-connections-in-a-network.md)), a single depth-first search records a discovery timestamp `label[u]` for each vertex $u$ and a low-link value `low[u]` (the smallest discovery timestamp reachable from the DFS subtree of $u$ via tree edges and at most one back edge). A vertex $u$ is an articulation point if and only if one of two structural conditions holds:

- **Root rule (`parent == -1`):** $u$ has at least two independent DFS-tree children (`children >= 2`), so removing $u$ separates their subtrees (which cannot have cross edges in an undirected DFS).
- **Non-root rule (`parent != -1`):** $u$ has at least one DFS child $v$ with `low[v] >= label[u]`, meaning the subtree of $v$ cannot bypass $u$ to reach any strict ancestor of $u$.

Physically in `dfs(u, parent)`, after returning from each unvisited tree child `v`, the algorithm updates `low[u] = min(low[u], low[v])` and immediately inserts `u` into `cutVertices` whenever either the root rule (`children >= 2`) or the non-root rule (`low[v] >= label[u]`) triggers:

```kotlin
fun dfs(u: Int, parent: Int) {
    label[u] = low[u] = time++
    var children = 0

    for (v in G[u]) {
        if (v == parent) continue

        if (label[v] == -1) {              // tree edge
            children++
            dfs(v, u)
            low[u] = minOf(low[u], low[v])

            if (parent == -1 && children >= 2) cutVertices.add(u)          // root rule
            if (parent != -1 && low[v] >= label[u]) cutVertices.add(u)     // non-root rule
        } else {
            low[u] = minOf(low[u], label[v])   // back edge: climb
        }
    }
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Whereas a bridge requires strict inequality (`low[v] > label[u]`), an articulation point requires non-strict inequality (`low[v] >= label[u]`): even if `v`'s subtree has a back edge reaching `u` itself, deleting `u` also destroys that back edge and disconnects `v`'s subtree from the rest of the graph.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Do not apply `low[v] >= label[u]` to the DFS root (`parent == -1`), because every child of the root trivially satisfies `low[v] >= 0 == label[root]` even when the root belongs to a cycle. Also update back edges with `label[v]` rather than `low[v]`, because `low[v]` can propagate through an articulation point that is being tested for removal.

</div>

### Intermediate State Progression (`edges = [[0,1], [0,2], [1,2], [2,3], [3,4]]`, Root `0`)

| Step | DFS Event | `label` | `low` | Cut-Vertex Check |
|------|-----------|---------|-------|------------------|
| 1 | Visit `0 -> 1 -> 2` | `[0, 1, 2, -, -]` | `[0, 1, 2, -, -]` | tree edges |
| 2 | Back edge `2 -> 0` | `[0, 1, 2, -, -]` | `[0, 1, 0, -, -]` | `low[2] = min(2, label[0]) = 0` |
| 3 | Visit `2 -> 3 -> 4` | `[0, 1, 2, 3, 4]` | `[0, 1, 0, 3, 4]` | leaf `4` returns `low[4] = 4` |
| 4 | Return `4 -> 3` | `[0, 1, 2, 3, 4]` | `[0, 1, 0, 3, 4]` | `low[4]=4 >= label[3]=3` -> cut vertex `3` |
| 5 | Return `3 -> 2` | `[0, 1, 2, 3, 4]` | `[0, 1, 0, 3, 4]` | `low[3]=3 >= label[2]=2` -> cut vertex `2` |
| 6 | Return `2 -> 1 -> 0` | `[0, 1, 2, 3, 4]` | `[0, 0, 0, 3, 4]` | `low[2]=0 < label[1]=1`; root `0` has `children=1` -> `{2, 3}` |

## Approach 1: Vertex Removal and Connectivity Check ($O(V \cdot (V + E))$)

Deleting each vertex in turn and verifying connectivity via BFS or DFS is straightforward but requires $O(V \cdot (V + E))$ time.

## Approach 2: Tarjan's Low-Link DFS (Optimal)

```kotlin
class FindArticulationPoints {
    private lateinit var G: Array<MutableList<Int>>
    private var time = 0
    private lateinit var label: IntArray
    private lateinit var low: IntArray

    /**
     * @param n           vertex count
     * @param connections undirected edges
     * @return            articulation points
     */
    fun findCutVertices(n: Int, connections: List<List<Int>>): Set<Int> {
        G = Array(n) { mutableListOf() }
        time = 0
        label = IntArray(n) { -1 }
        low = IntArray(n)
        val cutVertices = mutableSetOf<Int>()

        for (edge in connections) {
            val i = edge[0]
            val j = edge[1]
            G[i].add(j)
            G[j].add(i)
        }

        fun dfs(u: Int, parent: Int) {
            label[u] = low[u] = time++
            var children = 0

            for (v in G[u]) {
                if (v == parent) continue

                if (label[v] == -1) {
                    children++
                    dfs(v, u)
                    low[u] = minOf(low[u], low[v])

                    if (parent == -1 && children >= 2) cutVertices.add(u)
                    if (parent != -1 && low[v] >= label[u]) cutVertices.add(u)
                } else {
                    low[u] = minOf(low[u], label[v])
                }
            }
        }

        for (i in 0 until n) if (label[i] == -1) dfs(i, -1)
        return cutVertices
    }
}
```

```java
import java.util.*;

public class FindArticulationPoints {
    private List<Integer>[] g;
    private int[] label, low;
    private int time = 0;

    private void dfs(int u, int parent, Set<Integer> cuts) {
        label[u] = low[u] = time++;
        int children = 0;

        for (int v : g[u]) {
            if (v == parent) continue;

            if (label[v] == -1) {
                children++;
                dfs(v, u, cuts);
                low[u] = Math.min(low[u], low[v]);

                if (parent == -1 && children >= 2) cuts.add(u);
                if (parent != -1 && low[v] >= label[u]) cuts.add(u);
            } else {
                low[u] = Math.min(low[u], label[v]);
            }
        }
    }

    /**
     * @param n           vertex count
     * @param connections undirected edges
     * @return            articulation points
     */
    @SuppressWarnings("unchecked")
    public List<Integer> findCutVertices(int n, List<List<Integer>> connections) {
        g = new ArrayList[n];

        for (int i = 0; i < n; i++) g[i] = new ArrayList<>();
        label = new int[n];
        low = new int[n];
        Arrays.fill(label, -1);

        for (List<Integer> e : connections) {
            g[e.get(0)].add(e.get(1));
            g[e.get(1)].add(e.get(0));
        }

        Set<Integer> cuts = new HashSet<>();

        for (int i = 0; i < n; i++) if (label[i] == -1) dfs(i, -1, cuts);
        return new ArrayList<>(cuts);
    }
}
```

```cpp
#include <vector>
#include <set>

class FindArticulationPoints {
    std::vector<std::vector<int>> g;
    std::vector<int> label, low;
    int time = 0;

    void dfs(int u, int parent, std::set<int>& cuts) {
        label[u] = low[u] = time++;
        int children = 0;

        for (int v : g[u]) {
            if (v == parent) continue;

            if (label[v] == -1) {
                children++;
                dfs(v, u, cuts);
                low[u] = std::min(low[u], low[v]);

                if (parent == -1 && children >= 2) cuts.insert(u);
                if (parent != -1 && low[v] >= label[u]) cuts.insert(u);
            } else {
                low[u] = std::min(low[u], label[v]);
            }
        }
    }

public:
    /**
     * @param n           vertex count
     * @param connections undirected edges
     * @return            articulation points
     */
    std::set<int> findCutVertices(int n, std::vector<std::vector<int>>& connections) {
        g.assign(n, {});
        label.assign(n, -1);
        low.assign(n, 0);

        for (auto& e : connections) {
            g[e[0]].push_back(e[1]);
            g[e[1]].push_back(e[0]);
        }

        std::set<int> cuts;

        for (int i = 0; i < n; i++) if (label[i] == -1) dfs(i, -1, cuts);
        return cuts;
    }
};
```

```python
def find_cut_vertices(n: int, connections: list[list[int]]) -> set[int]:
    """
    @param n:           vertex count
    @param connections: undirected edges
    @return:            articulation points
    """
    graph = [[] for _ in range(n)]

    for u, v in connections:
        graph[u].append(v)
        graph[v].append(u)

    label = [-1] * n
    low = [0] * n
    time = 0
    cuts = set()

    def dfs(u: int, parent: int) -> None:
        nonlocal time
        label[u] = low[u] = time
        time += 1
        children = 0

        for v in graph[u]:
            if v == parent:
                continue

            if label[v] == -1:
                children += 1
                dfs(v, u)
                low[u] = min(low[u], low[v])

                if parent == -1 and children >= 2:
                    cuts.add(u)                     # root rule
                if parent != -1 and low[v] >= label[u]:
                    cuts.add(u)                     # non-root rule
            else:
                low[u] = min(low[u], label[v])      # back edge

    for i in range(n):
        if label[i] == -1:
            dfs(i, -1)

    return cuts
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param n           vertex count
    /// @param connections undirected edges
    /// @return            articulation points
    pub fn find_cut_vertices(n: i32, connections: Vec<Vec<i32>>) -> HashSet<i32> {
        let n = n as usize;
        let mut g = vec![Vec::new(); n];

        for e in &connections {
            g[e[0] as usize].push(e[1] as usize);
            g[e[1] as usize].push(e[0] as usize);
        }

        let mut label = vec![-1; n];
        let mut low = vec![0; n];
        let mut time = 0;
        let mut cuts = HashSet::new();

        fn dfs(u: usize, parent: i32, g: &Vec<Vec<usize>>, label: &mut Vec<i32>,
               low: &mut Vec<i32>, time: &mut i32, cuts: &mut HashSet<i32>) {
            label[u] = *time;
            low[u] = *time;
            *time += 1;
            let mut children = 0;

            for &v in &g[u] {
                if v as i32 == parent { continue; }

                if label[v] == -1 {
                    children += 1;
                    dfs(v, u as i32, g, label, low, time, cuts);
                    low[u] = low[u].min(low[v]);

                    if parent == -1 && children >= 2 { cuts.insert(u as i32); }
                    if parent != -1 && low[v] >= label[u] { cuts.insert(u as i32); }
                } else {
                    low[u] = low[u].min(label[v]);   // back edge
                }
            }
        }

        for i in 0..n {
            if label[i] == -1 { dfs(i, -1, &g, &mut label, &mut low, &mut time, &mut cuts); }
        }

        cuts
    }
}
```

## Dry Run

**Input:** `edges = [[0,1],[0,2],[1,2],[2,3],[3,4]]`.

```
DFS from 0: label[0]=0, low[0]=0.  children: 1, 2
  dfs(1): label=1, low=1.  neighbor 0 (parent).  back to 0: low[0] = min(0, low[1]=1) = 0.
  dfs(2) via 0: label=2, low=2.  neighbor 3:
    dfs(3): label=3, low=3.  neighbor 4:
      dfs(4): label=4, low=4.  no children.
      back: low[3] = min(3, low[4]=4) = 3.  4: low[4]=4 >= label[3]=3 -> cut {3}
    back: low[2] = min(2, low[3]=3) = 2.  3: low[3]=3 >= label[2]=2 -> cut {2, 3}
  back: low[0] = min(0, low[2]=2) = 0.  neighbor 1 (already labeled): low[0] = min(0, label[1]=1) = 0.
  0 has children {1, 2} -> but 0's dfs counted: children=2 -> root rule? parent == -1 -> cut {0, 2, 3}? 
```

**Root-child clarification:** The root rule counts DFS-tree children, not raw graph neighbors; if two neighbors are connected by an edge, the second is visited within the first child's subtree:

```
The edge 1-2 is a back edge between 0's two children — they can reach each other without 0.
So removing 0 does NOT disconnect 1 and 2. The correct DFS order matters:

dfs(0): visit 1 first: dfs(1): neighbors 0(parent), 2:
  dfs(2): neighbors 0 (already labeled -> back edge: low[2] = min(2, label[0]=0) = 0), 1(parent), 3:
    dfs(3): ... cut {3}, then {2} via child 3... 
    low[2] = 0 (via the back edge to 0)
  back to 1: low[1] = min(1, low[2]=0) = 0.
  check at 1: child 2: low[2]=0 >= label[1]=1? NO (0 < 1) -> 1 is NOT a cut.
back to 0: child 1: low[1]=0 >= label[0]=0? root rule instead: children = 1 so far.
  then neighbor 2 (already labeled): low[0] = min(0, label[2]=2) = 0.

children of root 0 = 1 (only 1, since 2 was visited through 1) -> root NOT a cut.

Output: {2, 3} ✓
```

The edge `1–2` ensures that vertex 2 is discovered as a descendant of vertex 1, and its back edge to vertex 0 reduces `low[2]` and `low[1]` to 0. Consequently, neither vertex 0 nor vertex 1 disconnects the graph. The condition `low[v] >= label[u]` holds only for vertex 2 (via child 3) and vertex 3 (via child 4), yielding `{2, 3}`.

## Complexity

**Time.** Single depth-first search:

$$
T(V, E) = O(V + E)
$$

**Space.** Discovery, low-link arrays, and recursion stack:

$$
S(V, E) = O(V)
$$

## Variants and Follow-Ups

- **Critical Connections In A Network** ([17.10](critical-connections-in-a-network.md)): The edge-connectivity counterpart using strict inequality (`>`) without a root exception.
- **Strongly Connected Components** ([6.7](../ch06-graphs/strongly-connected-components.md)): Uses the same low-link formulation on directed graphs.
- **Follow-up question:** *Why do articulation points require `>=` while bridges require `>`?* Removing a bridge leaves both endpoints in the graph, so any back edge to `u` preserves connectivity (`low[v] > label[u]`). Removing a vertex `u` also deletes all edges incident to `u`, so a child subtree must reach strictly above `u` to remain connected (`low[v] >= label[u]`).
