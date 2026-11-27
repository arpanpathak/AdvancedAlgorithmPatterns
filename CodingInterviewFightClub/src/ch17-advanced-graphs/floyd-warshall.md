# 17.17 Floyd-Warshall

> **Source**: [`src/main/kotlin/graph/dp/FloydWarshallAlgorithm.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/dp/FloydWarshallAlgorithm.kt)
> **Pattern**: all-pairs shortest paths · **Core page**

## The Problem

Given a weighted directed graph with `n` vertices labeled `0` through `n - 1` represented as an $n \times n$ adjacency matrix `graph`, where `graph[i][j]` is the weight of the directed edge $i \to j$ (`0` when $i = j$, and `INF` when no direct edge exists), compute an $n \times n$ matrix `dist` where `dist[i][j]` is the shortest-path distance from vertex `i` to vertex `j` (or `INF` if `j` is unreachable from `i`). Edge weights may be negative provided the graph contains no negative-weight cycle.

- Constraints: $1 \le n \le 500$; edge weights fit within 32-bit signed integers.

## Examples

```
Input:  graph = [[0,5,INF,10],[INF,0,3,INF],[INF,INF,0,1],[INF,INF,INF,0]]
Output: [[0,5,8,9],[INF,0,3,4],[INF,INF,0,1],[INF,INF,INF,0]]
Explanation: The direct edge 0 -> 3 costs 10, but routing through vertices 1 and 2 via
             0 -> 1 -> 2 -> 3 costs 5 + 3 + 1 = 9. Likewise, 0 -> 1 -> 2 costs
             5 + 3 = 8 and 1 -> 2 -> 3 costs 3 + 1 = 4. Unreachable pairs remain INF.

Input:  graph = [[0,4,INF],[INF,0,-2],[1,INF,0]]
Output: [[0,4,2],[-1,0,-2],[1,5,0]]
Explanation: Path 0 -> 1 -> 2 yields 4 + (-2) = 2; path 1 -> 2 -> 0 yields -2 + 1 = -1;
             path 2 -> 0 -> 1 yields 1 + 4 = 5. The only cycle 0 -> 1 -> 2 -> 0 has
             weight 4 + (-2) + 1 = 3 > 0, so all shortest paths are well-defined.
```

<figure>
<img src="../figures/ch17_floyd_warshall.svg" alt="Floyd-Warshall diagram"/>
</figure>

## Intuition: Dynamic Programming over Allowed Intermediate Vertices

Look at the 4-vertex example with direct edges `0 -> 1` (`5`), `0 -> 3` (`10`), `1 -> 2` (`3`), and `2 -> 3` (`1`). Initially, the only known route from `0` to `3` is the direct edge of cost `10`, and `0` cannot reach `2` at all (`INF`). Unlock vertex `1` as an allowed layover: now `0 -> 1 -> 2` opens with cost `5 + 3 = 8`. Next, unlock vertex `2` as an allowed layover: combining the newly unlocked `0 -> 2` (`8`) with `2 -> 3` (`1`) lowers `0 -> 3` from `10` to `9` (`0 -> 1 -> 2 -> 3`). Unlocking one intermediate vertex `k` at a time lets every multi-hop shortcut assemble piece by piece from already shortest subpaths.

### Why the Baseline Fails

Running Bellman-Ford from every vertex in a graph with $V = n$ vertices and $E$ edges computes all-pairs shortest paths with negative edges in $O(V^2 E)$ time, which degrades to $O(V^4)$ on dense graphs where $E = \Theta(V^2)$. Repeated Dijkstra achieves $O(VE \log V)$ only when all edge weights are non-negative.

### The Structural Invariant

**Floyd-Warshall** decomposes all-pairs shortest paths by restricting which **intermediate vertices** a path may use. For source vertex $i$, destination vertex $j$, and intermediate-vertex index $k \in \{0, \dots, n - 1\}$, define `dist[k][i][j]` as the shortest distance from $i$ to $j$ using only intermediate vertices from $\{0, \dots, k\}$. When vertex $k$ is added to the allowed set, an optimal path either avoids $k$ or splits at $k$ into two subpaths that use only intermediates in $\{0, \dots, k - 1\}$:

$$
\text{dist}[k][i][j] = \min\bigl(\text{dist}[k - 1][i][j],\; \text{dist}[k - 1][i][k] + \text{dist}[k - 1][k][j]\bigr)
$$

In the triple nested loop, stage $k$ scans every pair `(i, j)` and overwrites `dist[i][j]` in place whenever the two-leg route `dist[i][k] + dist[k][j]` improves on the best path known before vertex $k$ was unlocked. Because neither `dist[i][k]` nor `dist[k][j]` changes during stage $k$ (assuming no negative cycles), the 3D table collapses in-place to a 2D matrix:

```kotlin
val dist = Array(n) { i -> IntArray(n) { j -> graph[i][j] } }

for (k in 0 until n) {            // k = allowed intermediate
    for (i in 0 until n) {
        for (j in 0 until n) {
            if (dist[i][k] < INF && dist[k][j] < INF) {
                dist[i][j] = minOf(dist[i][j], dist[i][k] + dist[k][j])
            }
        }
    }
}
return dist
```

<div class="callout keyidea">
<span class="label">Key idea</span>

The intermediate vertex `k` must be the outermost loop. Placing `k` outside `(i, j)` guarantees that every subproblem `dist[i][k]` and `dist[k][j]` already incorporates all optimal paths through `{0, ..., k - 1}` before stage `k` combines them (see [Section 17.0](../ch17-advanced-graphs/pattern-primer.md)).

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Guard every relaxation with `dist[i][k] < INF && dist[k][j] < INF`. Without this check, adding `INF + INF` overflows signed integers, and adding `INF + negativeWeight` produces a finite value strictly smaller than `INF`, creating phantom paths through unreachable vertices.

</div>

### Intermediate State Progression (`graph = [[0,5,INF,10], [INF,0,3,INF], [INF,INF,0,1], [INF,INF,INF,0]]`)

| Stage `k` | Allowed Intermediates | Newly Relaxed Entries | Key Path Discovered |
|-----------|-----------------------|-----------------------|---------------------|
| Init | $\emptyset$ | none | Direct edges only: `0->1 (5)`, `0->3 (10)`, `1->2 (3)`, `2->3 (1)` |
| `k = 0` | `{0}` | none | No vertex has an incoming edge to `0` |
| `k = 1` | `{0, 1}` | `dist[0][2]: INF -> 8` | `0 -> 1 -> 2` (`5 + 3 = 8`) |
| `k = 2` | `{0, 1, 2}` | `dist[0][3]: 10 -> 9`, `dist[1][3]: INF -> 4` | `0 -> 1 -> 2 -> 3` (`8 + 1 = 9`), `1 -> 2 -> 3` (`3 + 1 = 4`) |
| `k = 3` | `{0, 1, 2, 3}` | none | All-pairs matrix converged |

## Approach 1: Repeated Dijkstra ($O(V \cdot E \log V)$)

Running Dijkstra's algorithm from every source computes all-pairs shortest paths efficiently on sparse graphs, but it fails when negative edge weights are present.

## Approach 2: Floyd-Warshall Dynamic Programming (Optimal for Dense Graphs)

```kotlin
object FloydWarshallAlgorithm {
    const val INF = 1_000_000_000

    /**
     * @param graph weighted adjacency matrix
     * @return      all-pairs shortest distances
     */
    fun floydWarshall(graph: Array<IntArray>): Array<IntArray> {
        val n = graph.size
        val dist = Array(n) { i -> IntArray(n) { j -> graph[i][j] } }

        for (k in 0 until n) {
            for (i in 0 until n) {
                for (j in 0 until n) {
                    if (dist[i][k] < INF && dist[k][j] < INF) {
                        dist[i][j] = minOf(dist[i][j], dist[i][k] + dist[k][j])
                    }
                }
            }
        }
        return dist
    }
}
```

```java
public class FloydWarshall {
    /**
     * @param graph weighted adjacency matrix
     * @return      all-pairs shortest distances
     */
    public int[][] floydWarshall(int[][] graph) {
        int n = graph.length;
        int INF = 1_000_000_000;
        int[][] dist = new int[n][n];

        for (int i = 0; i < n; i++) System.arraycopy(graph[i], 0, dist[i], 0, n);

        for (int k = 0; k < n; k++)
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                    if (dist[i][k] < INF && dist[k][j] < INF)
                        dist[i][j] = Math.min(dist[i][j], dist[i][k] + dist[k][j]);
        return dist;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class FloydWarshall {
public:
    /**
     * @param graph weighted adjacency matrix
     * @return      all-pairs shortest distances
     */
    std::vector<std::vector<int>> floydWarshall(std::vector<std::vector<int>>& graph) {
        int n = graph.size();
        const int INF = 1e9;
        auto dist = graph;

        for (int k = 0; k < n; k++)
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                    if (dist[i][k] < INF && dist[k][j] < INF)
                        dist[i][j] = std::min(dist[i][j], dist[i][k] + dist[k][j]);
        return dist;
    }
};
```

```python
def floyd_warshall(graph: list[list[int]]) -> list[list[int]]:
    """
    @param graph: weighted adjacency matrix
    @return:      all-pairs shortest distances
    """
    INF = 10**9
    n = len(graph)
    dist = [row[:] for row in graph]

    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] < INF and dist[k][j] < INF:
                    dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])

    return dist
```

```rust
impl Solution {
    /// @param graph weighted adjacency matrix
    /// @return      all-pairs shortest distances
    pub fn floyd_warshall(graph: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let n = graph.len();
        let inf = 1_000_000_000;
        let mut dist = graph;

        for k in 0..n {
            for i in 0..n {
                for j in 0..n {
                    if dist[i][k] < inf && dist[k][j] < inf {
                        dist[i][j] = dist[i][j].min(dist[i][k] + dist[k][j]);
                    }
                }
            }
        }

        dist
    }
}
```

## Dry Run

**Input:** the example matrix above.

```
dist0: [[0,5,INF,10],[INF,0,3,INF],[INF,INF,0,1],[INF,INF,INF,0]]
k=0: no changes (no path through 0 improves).
k=1: [2][0]? INF.  [0][2] = min(INF, 5+3) = 8.  [0][3] = min(10, 5+INF) = 10.  [2][3]? INF.
k=2: [0][3] = min(10, 8+1) = 9.  [1][3] = min(INF, 3+1) = 4.
k=3: nothing.
Output: [[0,5,8,9],[INF,0,3,4],[INF,INF,0,1],[INF,INF,INF,0]] ✓
```

After stage `k = 2`, `dist[0][3]` reflects the path $0 \to 1 \to 2 \to 3$, discovered incrementally as each intermediate vertex enters the allowed set. This progressive expansion ensures correctness.

## Complexity

**Time.** Three nested loops of length $n$:

$$
T(n) = O(n^3)
$$

**Space.** The $n \times n$ distance matrix:

$$
S(n) = O(n^2)
$$

## Variants and Follow-Ups

- **Bellman-Ford** ([17.8](bellman-ford.md)): Single-source shortest paths supporting negative edge weights.
- **Dijkstra's Algorithm** ([6.5](../ch06-graphs/cheapest-flights-with-k-stops.md)): Single-source shortest paths for non-negative edge weights.
- **Follow-up question:** *Why must `k` be the outermost loop?* Relaxing through vertex `k` depends on all shortest paths through $\{0, \dots, k-1\}$ having already been computed. Placing `i` or `j` outermost violates this subproblem ordering and can miss multi-hop shortest paths.
