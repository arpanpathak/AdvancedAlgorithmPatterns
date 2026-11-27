# 17.6 Reorder Routes To Make All Paths Lead To City Zero

> **Source:** [`src/main/kotlin/graph/ReorderRoutesToMakeAllPathsLeadToCityZero.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/ReorderRoutesToMakeAllPathsLeadToCityZero.kt)
> **Pattern:** directed-edge DFS · **Core page**

## The Problem

Given `n` cities labeled `0` through `n - 1` connected by `n - 1` **directed** one-way roads `connections[i] = [a_i, b_i]` (allowing travel only from `a_i` to `b_i`), whose underlying undirected graph forms a connected **tree**, return the **minimum number of road reversals** required so that every city has a directed path to city `0`. Reversing a road `[a, b]` reorients it to `[b, a]` at unit cost.

- Constraints: $2 \le n \le 5 \times 10^4$; `connections.size == n - 1`; $0 \le a_i, b_i < n$ with $a_i \ne b_i$; the underlying undirected graph is a tree.

## Examples

```
Input:  n = 6, connections = [[0,1],[1,3],[2,3],[4,0],[4,5]]
Output: 3
Explanation: Rooting the tree at city 0, edges [0,1], [1,3], and [4,5] point away from
             city 0 whereas [2,3] and [4,0] already point toward city 0. Reversing those
             3 outward edges creates directed paths 2 -> 3 -> 1 -> 0 and 5 -> 4 -> 0 so
             every city reaches 0, yielding a minimum of 3 reversals.

Input:  n = 3, connections = [[1,0],[2,0]]
Output: 0
Explanation: Both directed roads 1 -> 0 and 2 -> 0 already point directly into city 0.
             Every city can reach city 0 without flipping any edge, so the answer is 0.
```

<figure>
<img src="../figures/ch17_reorder_routes_to_make_all_paths_lead_to_city_zero.svg" alt="Reorder Routes To Make All Paths Lead To City Zero diagram"/>
</figure>

## Intuition: Counting Outward-Directed Edges from the Root

In the example with `n = 6` cities and roads `0 -> 1`, `1 -> 3`, `2 -> 3`, `4 -> 0`, and `4 -> 5`, stand at city `0` and walk outward along the tree ignoring arrow directions. Stepping `0 -> 1` and `1 -> 3` moves in the same direction as the road arrows, meaning traffic flows away from `0` and both roads must be flipped (`changes = 2`); stepping `3 -> 2` moves against `2 -> 3`, so traffic already flows toward `0` (`no flip`). On the other branch, `0 -> 4` moves against `4 -> 0` (`no flip`), while `4 -> 5` follows `4 -> 5` outward and must be flipped (`changes = 3`). Every outward arrow encountered during one walk from `0` is a mandatory reversal.

### Why the Baseline Fails

Running a directed DFS from city `0` using only the original road directions stops immediately at any edge pointing toward `0` (or leaves disconnected subtrees unreachable). Conversely, launching a separate search from each of the $n$ cities to check whether it reaches `0` costs $\Theta(n^2)$ time and still does not identify which edges to flip.

### The Structural Invariant

Because the $n - 1$ roads connecting $n$ cities form an underlying **tree**, there is a unique simple path between every city and city `0`. Rooting the tree at city `0` classifies every edge uniquely as either pointing **toward** `0` or pointing **away** from `0`. Any edge directed away from `0` blocks every vertex in its lower subtree from reaching `0` and cannot be bypassed, so it must be reversed; any edge already directed toward `0` needs no change.

To traverse the entire tree from `0` while remembering each road's true orientation, store the original `[from, to]` edge in the adjacency lists of both endpoints. Physically in the DFS, stepping from `city` to an unvisited `neighbor` evaluates `from == city`: if true, the edge points outward from `0` and increments `changes`; if false, it already points toward `0` and leaves `changes` unchanged.

<div class="callout keyidea">
<span class="label">Key idea</span>

In a tree rooted at `0`, every vertex has a unique path to the root. Therefore, the minimum number of edge reversals equals the exact count of directed edges oriented away from `0` during a single $O(n)$ undirected traversal.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Because each edge is added to both endpoints to make the tree traversable, always maintain a `visited` array (or pass `parent`) to avoid oscillating across the same undirected edge infinitely.

</div>

### Intermediate State Progression (`n = 6`, `connections = [[0,1],[1,3],[2,3],[4,0],[4,5]]`)

| DFS Step (`city -> neighbor`) | Original Edge `[from, to]` | Direction Relative to `0` | `from == city`? | `changes` |
|-------------------------------|----------------------------|---------------------------|-----------------|-----------|
| `0 -> 1` | `[0, 1]` | away from `0` | yes -> flip | `1` |
| `1 -> 3` | `[1, 3]` | away from `0` | yes -> flip | `2` |
| `3 -> 2` | `[2, 3]` | toward `0` | no | `2` |
| `0 -> 4` | `[4, 0]` | toward `0` | no | `2` |
| `4 -> 5` | `[4, 5]` | away from `0` | yes -> flip | `3` |

## Approach 1: Breadth-First Search from City Zero

Performing a BFS from city 0 over the same bidirectional adjacency representation and counting outward-pointing edges produces the identical answer in the same $O(n)$ time and space complexity.

## Approach 2: Depth-First Search Counting Away-Edges (Optimal)

```kotlin
class ReorderRoutesToMakeAllPathsLeadToCityZero {
    /**
     * @param n           number of cities
     * @param connections directed roads [from, to]
     * @return            minimum roads to reverse so every city reaches 0
     */
    fun minReorder(n: Int, connections: Array<IntArray>): Int {
        val graph = Array(n) { mutableListOf<IntArray>() }

        // Build the undirected adjacency, keeping each edge's original direction
        for (edge in connections) {
            graph[edge[0]].add(edge)     // forward endpoint
            graph[edge[1]].add(edge)     // backward endpoint
        }

        var changes = 0
        val visited = BooleanArray(n)

        fun dfs(city: Int) {
            visited[city] = true
            for (edge in graph[city]) {
                val (from, to) = edge
                val neighbor = if (from == city) to else from
                if (!visited[neighbor]) {
                    if (from == city) changes++   // edge points away from 0: must flip
                    dfs(neighbor)
                }
            }
        }

        dfs(0)
        return changes
    }
}
```

```java
import java.util.*;

public class ReorderRoutesToCityZero {
    private List<List<int[]>> graph;
    private int changes = 0;

    /**
     * @param n           number of cities
     * @param connections directed roads [from, to]
     * @return            minimum roads to reverse so every city reaches 0
     */
    public int minReorder(int n, int[][] connections) {
        graph = new ArrayList<>();

        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());

        for (int[] edge : connections) {
            graph.get(edge[0]).add(edge);    // forward endpoint
            graph.get(edge[1]).add(edge);    // backward endpoint
        }

        dfs(0, new boolean[n]);
        return changes;
    }

    private void dfs(int city, boolean[] visited) {
        visited[city] = true;

        for (int[] edge : graph.get(city)) {
            int neighbor = (edge[0] == city) ? edge[1] : edge[0];
            if (!visited[neighbor]) {
                if (edge[0] == city) changes++;   // edge points away from 0: must flip
                dfs(neighbor, visited);
            }
        }
    }
}
```

```cpp
#include <vector>

class ReorderRoutesToCityZero {
    std::vector<std::vector<std::vector<int>>> graph;
    int changes = 0;

    void dfs(int city, std::vector<bool>& visited) {
        visited[city] = true;

        for (auto& edge : graph[city]) {
            int neighbor = (edge[0] == city) ? edge[1] : edge[0];
            if (!visited[neighbor]) {
                if (edge[0] == city) changes++;   // edge points away from 0: must flip
                dfs(neighbor, visited);
            }
        }
    }

public:
    /**
     * @param n           number of cities
     * @param connections directed roads [from, to]
     * @return            minimum roads to reverse so every city reaches 0
     */
    int minReorder(int n, std::vector<std::vector<int>>& connections) {
        graph.assign(n, {});

        for (auto& edge : connections) {
            graph[edge[0]].push_back(edge);    // forward endpoint
            graph[edge[1]].push_back(edge);    // backward endpoint
        }
        std::vector<bool> visited(n, false);
        dfs(0, visited);
        return changes;
    }
};
```

```python
def min_reorder(n: int, connections: list[list[int]]) -> int:
    """
    @param n:           number of cities
    @param connections: directed roads [from, to]
    @return:            minimum roads to reverse so every city reaches 0
    """
    graph = [[] for _ in range(n)]

    for a, b in connections:
        graph[a].append((a, b))    # forward endpoint
        graph[b].append((a, b))    # backward endpoint

    changes = 0
    visited = [False] * n

    def dfs(city: int) -> None:
        nonlocal changes
        visited[city] = True

        for frm, to in graph[city]:
            neighbor = to if frm == city else frm
            if not visited[neighbor]:
                if frm == city:    # edge points away from 0: must flip
                    changes += 1
                dfs(neighbor)

    dfs(0)
    return changes
```

```rust
impl Solution {
    /// @param n           number of cities
    /// @param connections directed roads [from, to]
    /// @return            minimum roads to reverse so every city reaches 0
    pub fn min_reorder(n: i32, connections: Vec<Vec<i32>>) -> i32 {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];          // (from, to) per endpoint

        for e in &connections {
            let (a, b) = (e[0] as usize, e[1] as usize);
            graph[a].push((a, b));                   // forward endpoint
            graph[b].push((a, b));                   // backward endpoint
        }

        let mut visited = vec![false; n];
        let mut changes = 0;

        fn dfs(city: usize, graph: &Vec<Vec<(usize, usize)>>, visited: &mut Vec<bool>, changes: &mut i32) {
            visited[city] = true;

            for &(frm, to) in &graph[city] {
                let neighbor = if frm == city { to } else { frm };
                if !visited[neighbor] {
                    if frm == city { *changes += 1; }   // edge points away from 0: must flip
                    dfs(neighbor, graph, visited, changes);
                }
            }
        }

        dfs(0, &graph, &mut visited, &mut changes);
        changes
    }
}
```

## Dry run

**Input:** `n = 6`, `connections = [[0,1],[1,3],[2,3],[4,0],[4,5]]`.

```
undirected adjacency (each edge stored at both endpoints):
  0: [0->1], [4->0]    1: [0->1], [1->3]    2: [2->3]
  3: [1->3], [2->3]    4: [4->0], [4->5]    5: [4->5]

dfs(0):
  edge [0->1]: from==0 (away) -> changes=1.  dfs(1).
    edge [0->1]: neighbor 0 visited -> skip.
    edge [1->3]: from==1 (away) -> changes=2.  dfs(3).
      edge [1->3]: neighbor 1 visited.
      edge [2->3]: from==2, neighbor 2 -> not visited; from!=3? at city 3, edge [2->3]: from=2 != 3 -> toward 0 -> no flip.  dfs(2).
        edge [2->3]: neighbor 3 visited.
  edge [4->0] at city 0: from==4 != 0 -> toward 0 -> no flip.  dfs(4).
    edge [4->0]: neighbor 0 visited.
    edge [4->5]: from==4 (away) -> changes=3.  dfs(5).
      edge [4->5]: neighbor 4 visited.

Output: 3 ✓
```

The orientation test `from == city` cleanly distinguishes edge directions during traversal: at city 3, the incident edge `[2 -> 3]` has `from = 2 != 3`, indicating that it already points toward root 0 and needs no reversal. Every outward-pointing edge (`0 -> 1`, `1 -> 3`, and `4 -> 5`) is counted exactly once, and the uniqueness of tree paths guarantees that each reversal is required.

## Complexity

**Time.** A single depth-first traversal visits each of the $n$ vertices and $n - 1$ edges once:

$$
T(n) = O(n)
$$

**Space.** Storing the bidirectional adjacency lists, `visited` array, and recursion stack requires linear space:

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **Minimum Edges to Reverse to Reach Destination:** generalizes this idea to arbitrary directed graphs by assigning weight 0 to original edges and weight 1 to reversed edges, then solving via 0-1 BFS.
- **Evaluate Division** ([17.7](evaluate-division.md)): applies the same bidirectional traversal over directed edges carrying orientation-dependent semantics (multiplicative ratios and their reciprocals instead of reversal costs).
- **Interview follow-up:** When asked why counting outward edges suffices, explain that because the road network is a tree, every city has a unique simple path to city 0, and every edge along that path must be oriented toward city 0. Any outward edge disconnects its entire subtree from city 0, and reversing it restores connectivity, making the count both necessary and sufficient.
