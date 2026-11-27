# 6.9 Redundant Connection

> **Source:** [`src/main/kotlin/graph/mst/FindRedundentConnections.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/mst/FindRedundentConnections.kt)
> **Pattern:** Union-Find cycle detection · **Core page**

## The Problem

Given an undirected graph on `n` vertices labeled `1` through `n` that started as a tree and had one additional edge added between two existing vertices, return the redundant edge `[u, v]` that can be removed so the remaining graph is a tree of `n` vertices. The graph is given as an array `edges` of length `n`, where `edges[i] = [u, v]` denotes an undirected edge between `u` and `v`. If multiple edges could be removed to restore a tree, return the edge that appears **last** in the input array `edges`.

- Constraints: $3 \le n \le 1000$; $|\text{edges}| = n$; $1 \le u < v \le n$; no repeated edges or self-loops; the graph is connected.

## Examples

```
Input:  edges = [[1,2],[1,3],[2,3]]
Output: [2,3]
Explanation: Edges [1,2] and [1,3] connect vertices 1, 2, and 3 into a tree.
             Adding [2,3] closes the cycle 1 - 2 - 3 - 1. Removing any of the
             three edges restores a tree, and [2,3] appears last in the input.

Input:  edges = [[1,2],[2,3],[3,4],[1,4],[1,5]]
Output: [1,4]
Explanation: Edges [1,2], [2,3], [3,4], and [1,4] form the unique 4-cycle
             1 - 2 - 3 - 4 - 1, while [1,5] is a tree branch outside the cycle.
             Removing [1,5] would disconnect vertex 5, so the redundant edge must
             belong to the cycle; among those four edges, [1,4] appears last.
```

<figure>
<img src="../figures/ch06_redundant_connection.svg" alt="Redundant Connection diagram"/>
</figure>

## Intuition: The Redundant Edge Joins Two Already-Connected Vertices

Picture building the graph from `edges = [[1,2],[1,3],[2,3]]` one edge at a time, starting with three isolated vertices `1`, `2`, and `3`. Adding `[1,2]` merges `1` and `2` into one connected group, and adding `[1,3]` attaches `3` to that same group. When `[2,3]` arrives, vertices `2` and `3` already belong to the same group via the path `2 -> 1 -> 3`, so inserting `[2,3]` closes the cycle and marks it immediately as the redundant edge to return.

### Why Baseline Approaches Fail

Testing each incoming edge `(u, v)` (joining endpoint vertices `u` and `v`) by running a depth-first search (DFS) or breadth-first search (BFS) over the previously inserted edges to check whether `u` and `v` are already connected requires $O(n)$ traversal per edge on a graph of $n$ vertices, resulting in $O(n^2)$ total time. Alternatively, building the full adjacency list, locating the cycle via DFS, and scanning the input edges in reverse order to pick the last cycle edge achieves $O(n)$ time, but introduces graph-construction overhead, parent tracking, and explicit cycle reconstruction.

### Structural Invariant

A tree on $n$ vertices has $n - 1$ edges and zero cycles. Adding one extra edge creates a connected graph with $n$ edges and exactly one simple cycle $C$. When edges `(u, v)` are processed sequentially in input order, each edge either merges two disjoint connected components (reducing the component count by $1$) or connects two vertices that already belong to the same component. Because the graph contains only one cycle $C$, the unique edge whose endpoints already share a connected component is simultaneously the first edge that closes $C$ and the last edge of $C$ in input order: every other edge of $C$ must have been inserted earlier to establish the existing path between its endpoints. In the algorithm, this condition maps directly to checking whether `find(u) == find(v)` before updating the `parent` pointer; the first edge that satisfies the equality is returned immediately.

<div class="callout keyidea">
<span class="label">Key idea</span>

A Disjoint Set Union (Union-Find) data structure maintains connected components dynamically in $O(\alpha(n))$ amortized time per operation, where $\alpha(n)$ is the inverse Ackermann function (at most $4$ for any practical graph size). An edge `(u, v)` closes the unique cycle if and only if `find(u) == find(v)` prior to merging, resolving both cycle detection and the last-in-input requirement in a single forward pass.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Vertex labels are 1-indexed from `1` through `n` (with $n \le 1000$), so the `parent` array must be allocated with size $n + 1$ (or `1001`) to avoid out-of-bounds access. Without path compression (`parent[x] = find(parent[x])`), unbalanced merges can produce linear-height trees and degrade worst-case query time from $O(\alpha(n))$ to $O(n)$.

</div>

### Intermediate State Progression

Tracing `edges = [[1,2],[2,3],[3,4],[1,4],[1,5]]` (a 4-cycle followed by a non-cycle edge `[1,5]`):

| Step | Edge `(u, v)` | `find(u)` | `find(v)` | Action | `parent[1..5]` (after step) |
|---|---|---|---|---|---|
| Init | None | None | None | Initialize every vertex as its own root | `[1, 2, 3, 4, 5]` |
| 1 | `[1, 2]` | `1` | `2` | Distinct roots: set `parent[2] = 1` | `[1, 1, 3, 4, 5]` |
| 2 | `[2, 3]` | `1` | `3` | Distinct roots: set `parent[3] = 1` | `[1, 1, 1, 4, 5]` |
| 3 | `[3, 4]` | `1` | `4` | Distinct roots: set `parent[4] = 1` | `[1, 1, 1, 1, 5]` |
| 4 | `[1, 4]` | `1` | `1` | Same root: cycle detected, return `[1, 4]` | `[1, 1, 1, 1, 5]` |

The incremental connectivity check reduces to a four-line loop:

```
for (u, v) in edges:
    if find(u) == find(v): return [u, v]     # already in the same component: this edge closes a cycle
    union(u, v)
```

**Why does the first cycle-closing edge satisfy the last-in-input requirement?** Because the graph contains exactly one cycle, all edges belonging to that cycle appear before or at the position of the edge that completes it. Scanning edges in input order identifies the unique edge whose endpoints already share a connected component, which is necessarily the last edge of the cycle in input order. Removing it restores an acyclic spanning tree.

**Why use Union-Find rather than DFS?** Incremental connectivity maintenance ("merge two components, or detect that they are already merged") is the exact operation Union-Find provides, matching Kruskal's algorithm in [6.6](min-cost-to-connect-all-points.md). Running a DFS per edge requires $O(n^2)$ time, whereas Union-Find runs in amortized $O(\alpha(n))$ time per edge.

**Path compression (`parent[x] = find(parent[x])`):** The recursive `find` operation flattens each traversed path directly to the component root, keeping subsequent lookups near constant time. Allocating a parent array of size $1001$ accommodates 1-indexed vertex labels $1$ to $n$.

## Approach 1: DFS per Edge ($O(n^2)$)

For each edge, run a depth-first search to check whether its endpoints are already connected by the remaining edges. This approach is correct but takes $O(n^2)$ time.

## Approach 2: Incremental Union-Find (Reference Implementation, Optimal)

```kotlin
class FindRedundentConnections {
    /**
     * @param edges tree + one extra edge
     * @return      the redundant edge
     */
    fun findRedundantConnection(edges: Array<IntArray>): IntArray {
        val parent = IntArray(1001) { it }       // node labels 1..n

        fun find(x: Int): Int {
            if (parent[x] != x) parent[x] = find(parent[x])   // path compression
            return parent[x]
        }

        fun union(x: Int, y: Int): Boolean {
            val rootX = find(x)
            val rootY = find(y)
            if (rootX == rootY) return false     // already connected: this edge closes a cycle
            parent[rootY] = rootX
            return true
        }

        for ((u, v) in edges) {
            if (!union(u, v)) return intArrayOf(u, v)   // the redundant edge
        }
        return intArrayOf()
    }
}
```

```java
public class FindRedundantConnection {
    private int[] parent;

    private int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    private boolean union(int x, int y) {
        int rootX = find(x), rootY = find(y);
        if (rootX == rootY) return false;        // already connected: cycle
        parent[rootY] = rootX;
        return true;
    }

    /**
     * @param edges tree + one extra edge
     * @return      the redundant edge
     */
    public int[] findRedundantConnection(int[][] edges) {
        parent = new int[1001];

        for (int i = 0; i < parent.length; i++) parent[i] = i;

        for (int[] e : edges) {
            if (!union(e[0], e[1])) return e;   // the redundant edge
        }

        return new int[0];
    }
}
```

```cpp
#include <vector>

class FindRedundantConnection {
    std::vector<int> parent;

    int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    bool union_(int x, int y) {
        int rx = find(x), ry = find(y);
        if (rx == ry) return false;              // already connected: cycle
        parent[ry] = rx;
        return true;
    }

public:
    /**
     * @param edges tree + one extra edge
     * @return      the redundant edge
     */
    std::vector<int> findRedundantConnection(std::vector<std::vector<int>>& edges) {
        parent.resize(1001);

        for (int i = 0; i < 1001; i++) parent[i] = i;

        for (auto& e : edges) {
            if (!union_(e[0], e[1])) return e;  // the redundant edge
        }

        return {};
    }
};
```

```python
def find_redundant_connection(edges: list[list[int]]) -> list[int]:
    """
    @param edges: tree + one extra edge
    @return:      the redundant edge
    """
    parent = list(range(1001))

    def find(x: int) -> int:
        if parent[x] != x:
            parent[x] = find(parent[x])      # path compression

        return parent[x]

    def union(x: int, y: int) -> bool:
        rx, ry = find(x), find(y)
        if rx == ry:
            return False                     # already connected: cycle
        parent[ry] = rx
        return True

    for u, v in edges:
        if not union(u, v):
            return [u, v]                    # the redundant edge

    return []
```

```rust
impl Solution {
    /// @param edges tree + one extra edge
    /// @return      the redundant edge
    pub fn find_redundant_connection(edges: Vec<Vec<i32>>) -> Vec<i32> {
        let mut parent: Vec<usize> = (0..1001).collect();

        fn find(parent: &mut Vec<usize>, x: usize) -> usize {
            if parent[x] != x {
                let root = find(parent, parent[x]);
                parent[x] = root;            // path compression
            }
            parent[x]
        }

        for e in &edges {
            let (u, v) = (e[0] as usize, e[1] as usize);
            let (ru, rv) = (find(&mut parent, u), find(&mut parent, v));
            if ru == rv {
                return e.clone();            // the redundant edge
            }
            parent[rv] = ru;
        }
        vec![]
    }
}
```

## Dry Run

**Input:** `edges = [[1,2],[1,3],[2,3]]`.

```
parent = [0,1,2,3,...]

edge [1,2]: find(1)=1, find(2)=2.  differ -> parent[2]=1.  ok.
edge [1,3]: find(1)=1, find(3)=3.  differ -> parent[3]=1.  ok.
edge [2,3]: find(2): parent[2]=1 -> root 1.  find(3): parent[3]=1 -> root 1.
            SAME root -> return [2,3] ✓
```

The final edge closes the triangle: vertices $1$, $2$, and $3$ already belong to a single component after the first two edges, so the endpoints of `[2,3]` share root $1$. During `find(2)` and `find(3)`, path compression links each queried vertex directly to root $1$.

## Complexity

**Time.** Let $E$ be the number of input edges (equal to the number of vertices $n$) and $\alpha(n)$ be the inverse Ackermann function. Near-constant amortized work per edge with path compression gives:

$$
T(E) = O(E \cdot \alpha(n))
$$

Each of the $E$ input edges executes two `find` traversals (flattening visited nodes directly to their component root) and at most one `parent` pointer assignment.

**Space.** Storing one representative pointer per vertex for $n$ vertices requires:

$$
S = O(n)
$$

The `parent` array holds $n + 1$ integers (sized to `1001` under the problem constraint $n \le 1000$), and the recursive `find` stack depth stays near constant under path compression.

## Variants and Follow-Ups

- **Kruskal's MST** ([6.6](min-cost-to-connect-all-points.md)): uses the same `union` rejection predicate to skip cycle-forming edges while constructing a minimum spanning tree.
- **Redundant Connection II (directed):** the directed counterpart requires tracking vertex in-degrees and parent pointers to distinguish a vertex with two parents from a pure directed cycle.
- **Interview follow-up:** "Why does the first cycle-closing edge equal the last redundant edge in input order?" Each processed edge either merges two distinct components or connects two vertices already in the same component. Because the graph has exactly one cycle, precisely one edge encounters two vertices in the same component. Since all other edges of the cycle were already processed earlier in the input, that edge is simultaneously the first cycle-closing edge and the last cycle edge in input order, requiring no backtracking.
