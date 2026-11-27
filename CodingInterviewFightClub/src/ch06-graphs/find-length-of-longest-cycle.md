# 6.19 Find Length Of Longest Cycle

> **Source:** [`src/main/kotlin/graph/cycle/FindLengthOfLongestCycle.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/cycle/FindLengthOfLongestCycle.kt)
> **Pattern:** DFS with 3-color states + distance map · **Core page**

## The Problem

Given a directed functional graph of $n$ vertices labeled `0` through `n - 1` represented by an integer array `edges`, where `edges[i]` denotes the unique outgoing neighbor of vertex `i` (or `-1` if vertex `i` has no outgoing edge), determine the length of the longest directed cycle in the graph. The length of a directed cycle is the number of directed edges (equivalently, distinct vertices) forming the cycle. If no directed cycle exists, return `-1`.

- Constraints: $2 \le n \le 10^5$; $-1 \le \text{edges}[i] < n$; $\text{edges}[i] \ne i$ (no self-loops).

## Examples

```
Input:  edges = [3,3,4,2,3]
Output: 3
Explanation: The directed edges are 0 -> 3, 1 -> 3, 2 -> 4, 3 -> 2, and 4 -> 3.
             Vertices 2, 4, and 3 form the directed cycle 2 -> 4 -> 3 -> 2 of
             length 3. Vertices 0 and 1 feed into vertex 3 without belonging to any
             cycle, so the maximum cycle length is 3.

Input:  edges = [2,-1,3,1]
Output: -1
Explanation: The directed edges form the acyclic path 0 -> 2 -> 3 -> 1, and vertex 1
             has no outgoing edge (edges[1] = -1). Because no directed cycle exists,
             the function returns -1.
```

<figure>
<img src="../figures/ch06_find_length_of_longest_cycle.svg" alt="Find Length Of Longest Cycle diagram"/>
</figure>

## Intuition: Three-Color Depth-First Search with a Distance Ledger

Consider the example `edges = [3, 3, 4, 2, 3]`, where each vertex has at most one outgoing arrow (`0 -> 3 -> 2 -> 4 -> 3` and `1 -> 3`). Starting a walk at vertex `0` with step counter `0` visits `0` (step `0`), `3` (step `1`), `2` (step `2`), and `4` (step `3`), before following `4 -> 3` back to vertex `3` at step `4`. Because vertex `3` is still active on the current walk, subtracting its first entry step from the current step yields `4 - 1 = 3`, the exact length of the cycle `3 -> 2 -> 4 -> 3`. Later, when a new walk starts at vertex `1` and steps into `3`, vertex `3` is already permanently finished, so the walk stops immediately instead of misreading `3` as another cycle.

**Why per-vertex traversal fails.** Running an independent path walk or Floyd's two-pointer cycle detector from each vertex $i \in \{0, \dots, n - 1\}$ (for a graph of $n$ vertices) without global visitation state repeatedly re-traverses shared tails and cycles. On a directed chain of length $n - 1$ terminating in a self-loop, starting from every vertex $k$ steps away from the loop inspects $\sum_{k=1}^{n} k = \Theta(n^2)$ edges, because each new launch walks down the same downstream prefix again; this becomes infeasible when $n = 10^5$.

**Structural invariant.** Because every vertex in a functional graph has out-degree at most one, each weakly connected component is a pseudotree containing at most one directed cycle. Any traversal starting from an unvisited vertex follows a deterministic path that terminates at a sink (`-1`), merges into a previously completed component, or closes a cycle by revisiting a vertex on the active recursion stack. Partitioning vertices into three states (`UNVISITED`, `VISITING`, `VISITED`), as used in [6.8](alien-dictionary.md), paired with a step-index map `distances` (where `distances[node]` stores the step count at which active vertex `node` was first entered) preserves a clean invariant: re-entering a `VISITING` vertex `node` at step `currentDist` closes the component's unique cycle with exact edge count `currentDist - distances[node]`, updating `maxCycle` and immediately unwinding the active path.

<div class="callout keyidea">
<span class="label">Key idea</span>

Out-degree $\le 1$ guarantees that every weakly connected component contains at most one directed cycle. Recording entry step indices for active (`VISITING`) vertices yields the exact cycle length via `currentDist - distances[node]` upon encountering a back-edge, while returning immediately on `VISITED` vertices bounds total work to $O(n)$.

</div>

<div class="callout warn">
<span class="label">Warning</span>

A two-state boolean visited array cannot distinguish a back-edge into the active path (`VISITING`) from a cross-edge merging into an already completed component (`VISITED`). In `edges = [3, 3, 4, 2, 3]`, starting from vertex `1` reaches vertex `3` after component `{0, 3, 2, 4}` has finished; treating `3` as an active back-edge would falsely compute a cycle length from stale distances. In addition, recursive DFS on a chain of length $n = 10^5$ can exhaust a bounded call stack, so production implementations often use an iterative loop with a monotonically increasing global timestamp array.

</div>

**State progression on `edges = [3, 3, 4, 2, 3]`.** The table below traces the color transitions and entry distances across both DFS launches:

| Step | Call | Prior State | Updated State / `distances` | Action / `maxCycle` |
| --- | --- | --- | --- | --- |
| 1 | `dfs(0, 0)` | `0: UNVISITED` | `0: VISITING`, `dist[0] = 0` | Follow `0 -> 3` |
| 2 | `dfs(3, 1)` | `3: UNVISITED` | `3: VISITING`, `dist[3] = 1` | Follow `3 -> 2` |
| 3 | `dfs(2, 2)` | `2: UNVISITED` | `2: VISITING`, `dist[2] = 2` | Follow `2 -> 4` |
| 4 | `dfs(4, 3)` | `4: UNVISITED` | `4: VISITING`, `dist[4] = 3` | Follow `4 -> 3` |
| 5 | `dfs(3, 4)` | `3: VISITING` | Unchanged | Back-edge: `4 - 1 = 3`, `maxCycle = 3`, return |
| 6 | Unwind `4, 2, 3, 0` | `VISITING` | `4, 2, 3, 0 -> VISITED` | Component closed |
| 7 | `dfs(1, 0)` | `1: UNVISITED` | `1: VISITING`, `dist[1] = 0` | Follow `1 -> 3` |
| 8 | `dfs(3, 1)` | `3: VISITED` | Unchanged | Cross-edge into completed component: return |
| 9 | Unwind `1` | `1: VISITING` | `1 -> VISITED` | Done; return `3` |

Pairing this three-color state machine with the distance ledger translates directly into the following recursive routine:

```kotlin
enum class Color { UNVISITED, VISITING, VISITED }

fun dfs(node: Int, currentDist: Int) {
    when (nodeStates[node]) {
        Color.VISITED -> return
        Color.VISITING -> {
            val cycleLength = currentDist - distances[node]!!   // how long since we saw it
            maxCycle = maxOf(maxCycle, cycleLength)
            return
        }
        Color.UNVISITED -> {
            nodeStates[node] = Color.VISITING
            distances[node] = currentDist
            if (edges[node] != -1) dfs(edges[node], currentDist + 1)
            nodeStates[node] = Color.VISITED
        }
    }
}
```

**Measuring cycle length with `currentDist - distances[node]`.** Each recursive transition `dfs(edges[node], currentDist + 1)` increments the step counter before inspecting the destination vertex. When the traversal re-enters a vertex marked `VISITING`, `distances[node]` holds the step index of its first entry, while `currentDist` holds the step index after traversing the closing edge back into `node`. Their difference is therefore the exact number of edges in the cycle.

**Early termination on `VISITED` vertices.** Once a vertex is marked `VISITED`, every vertex reachable from it has already been explored, and any cycle reachable from its component has already been measured. Returning immediately upon encountering a `VISITED` vertex prevents redundant traversals and bounds total work to linear time.

## Approach 1: Per-Vertex Floyd Cycle Detection

Running the two-pointer Floyd cycle-detection algorithm from [4.2](../ch04-linked-lists/linked-list-cycle.md) independently from each starting vertex identifies every cycle without auxiliary color tables, but re-traversing shared paths degrades worst-case time complexity to $O(n^2)$.

## Approach 2: Three-Color Depth-First Search with Distance Tracking (Optimal)

```kotlin
class FindLengthOfLongestCycle {
    enum class Color { UNVISITED, VISITING, VISITED }

    /**
     * @param edges functional graph edges
     * @return      longest cycle length, or -1
     */
    fun longestCycle(edges: IntArray): Int {
        val nodeStates = edges.indices.associateWith { Color.UNVISITED }.toMutableMap()
        val distances = mutableMapOf<Int, Int>()
        var maxCycle = -1

        fun dfs(node: Int, currentDist: Int) {
            when (nodeStates[node]) {
                Color.VISITED -> return
                Color.VISITING -> {
                    val cycleLength = currentDist - distances[node]!!
                    maxCycle = maxOf(maxCycle, cycleLength)
                    return
                }
                Color.UNVISITED -> {
                    nodeStates[node] = Color.VISITING
                    distances[node] = currentDist
                    if (edges[node] != -1) dfs(edges[node], currentDist + 1)
                    nodeStates[node] = Color.VISITED
                }
            }
        }

        for (i in edges.indices) if (nodeStates[i] == Color.UNVISITED) dfs(i, 0)
        return maxCycle
    }
}
```

```java
import java.util.*;

public class FindLengthOfLongestCycle {
    private int[] color;   // 0 unvisited, 1 visiting, 2 visited
    private Map<Integer, Integer> dist = new HashMap<>();
    private int best = -1;

    private void dfs(int node, int d, int[] edges) {
        if (color[node] == 2) return;

        if (color[node] == 1) {
            best = Math.max(best, d - dist.get(node));
            return;
        }

        color[node] = 1;
        dist.put(node, d);
        if (edges[node] != -1) dfs(edges[node], d + 1, edges);
        color[node] = 2;
    }

    /**
     * @param edges functional graph edges
     * @return      longest cycle length, or -1
     */
    public int longestCycle(int[] edges) {
        color = new int[edges.length];
        best = -1;

        for (int i = 0; i < edges.length; i++) if (color[i] == 0) dfs(i, 0, edges);
        return best;
    }
}
```

```cpp
#include <vector>
#include <unordered_map>
#include <algorithm>

class FindLengthOfLongestCycle {
    std::vector<int> color;                  // 0, 1, 2
    std::unordered_map<int, int> dist;
    int best = -1;

    void dfs(int node, int d, std::vector<int>& edges) {
        if (color[node] == 2) return;

        if (color[node] == 1) {
            best = std::max(best, d - dist[node]);
            return;
        }

        color[node] = 1;
        dist[node] = d;
        if (edges[node] != -1) dfs(edges[node], d + 1, edges);
        color[node] = 2;
    }

public:
    /**
     * @param edges functional graph edges
     * @return      longest cycle length, or -1
     */
    int longestCycle(std::vector<int>& edges) {
        color.assign(edges.size(), 0);
        best = -1;

        for (int i = 0; i < (int)edges.size(); i++) if (color[i] == 0) dfs(i, 0, edges);
        return best;
    }
};
```

```python
def longest_cycle(edges: list[int]) -> int:
    """
    @param edges: functional graph edges
    @return:      longest cycle length, or -1
    """
    color = [0] * len(edges)      # 0 unvisited, 1 visiting, 2 visited
    dist = {}
    best = -1

    def dfs(node: int, d: int) -> None:
        nonlocal best
        if color[node] == 2:
            return
        if color[node] == 1:
            best = max(best, d - dist[node])
            return

        color[node] = 1
        dist[node] = d
        if edges[node] != -1:
            dfs(edges[node], d + 1)
        color[node] = 2

    for i in range(len(edges)):
        if color[i] == 0:
            dfs(i, 0)

    return best
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param edges functional graph edges
    /// @return      longest cycle length, or -1
    pub fn longest_cycle(edges: Vec<i32>) -> i32 {
        let n = edges.len();
        let mut color = vec![0u8; n];        // 0, 1, 2
        let mut dist: HashMap<usize, i32> = HashMap::new();
        let mut best = -1;

        fn dfs(node: usize, d: i32, edges: &Vec<i32>, color: &mut Vec<u8>,
               dist: &mut HashMap<usize, i32>, best: &mut i32) {
            if color[node] == 2 { return; }
            if color[node] == 1 {
                *best = (*best).max(d - dist[&node]);
                return;
            }

            color[node] = 1;
            dist.insert(node, d);
            if edges[node] != -1 {
                dfs(edges[node] as usize, d + 1, edges, color, dist, best);
            }
            color[node] = 2;
        }

        for i in 0..n {
            if color[i] == 0 { dfs(i, 0, &edges, &mut color, &mut dist, &mut best); }
        }

        best
    }
}
```

## Dry Run

**Input:** `edges = [3, 3, 4, 2, 3]`.

```
Edges: 0 -> 3, 1 -> 3, 2 -> 4, 3 -> 2, 4 -> 3.

dfs(0, 0): mark 0 VISITING, distances[0] = 0 -> call dfs(3, 1)
dfs(3, 1): mark 3 VISITING, distances[3] = 1 -> call dfs(2, 2)
dfs(2, 2): mark 2 VISITING, distances[2] = 2 -> call dfs(4, 3)
dfs(4, 3): mark 4 VISITING, distances[4] = 3 -> call dfs(3, 4)
dfs(3, 4): node 3 is VISITING!
  cycleLength = currentDist - distances[3] = 4 - 1 = 3
  maxCycle = max(-1, 3) = 3 -> return

Unwind: mark 4 VISITED, 2 VISITED, 3 VISITED, 0 VISITED.

dfs(1, 0): mark 1 VISITING, distances[1] = 0 -> call dfs(3, 1)
dfs(3, 1): node 3 is VISITED -> return immediately
Unwind: mark 1 VISITED.

Output: 3.
```

Because `currentDist` is incremented to `4` upon following the closing edge `4 -> 3` into `dfs(3, 4)`, the expression `currentDist - distances[3]` computes `4 - 1 = 3`, accounting for all three edges (`3 -> 2`, `2 -> 4`, and `4 -> 3`) in the cycle. On the second example `edges = [2, -1, 3, 1]`, every path terminates at `-1` without revisiting a `VISITING` vertex, so `maxCycle` remains `-1`.

## Complexity

**Time.** Across all $n$ vertices, each vertex transitions from `UNVISITED` to `VISITING` to `VISITED` at most once, and each outgoing edge is inspected at most once:

$$
T(n) = O(n)
$$

In the algorithm, every recursive `dfs` call either advances to an `UNVISITED` vertex for the first time or returns immediately upon hitting a `VISITING` back-edge or a `VISITED` vertex, so no vertex is expanded twice.

**Space.** The color table, distance map, and recursion stack each require linear memory in $n$ in the worst case (a single chain of length $n$):

$$
S(n) = O(n)
$$

This bound corresponds to storing one state and one entry step per vertex plus up to $n$ active frames on the call stack when following a long path.

## Variants and Follow-Ups

The three-color state machine generalizes directly to arbitrary directed graphs, as seen in **Course Schedule II** ([6.3](course-schedule-ii.md)), where any back-edge to a `VISITING` vertex detects a cycle that invalidates topological ordering. In single-chain structures with constant extra space, **Linked List Cycle** ([4.2](../ch04-linked-lists/linked-list-cycle.md)) replaces the color and distance tables with Floyd's slow and fast pointers.

In algorithmic discussions, a frequent point of analysis is why subtracting entry distances gives the exact cycle length without an explicit off-by-one adjustment. Because the recursive call increments `currentDist` on every edge traversal before checking the destination's color, `currentDist` upon re-entry already includes the closing edge, making `currentDist - distances[node]` equal to the exact edge count of the cycle. An alternative iterative implementation replaces the recursion stack with an explicit loop and a monotonically increasing global timestamp array, avoiding stack overflow when $n = 10^5$.
