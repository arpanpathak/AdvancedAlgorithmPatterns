# 17.8 Bellman-Ford

> **Source:** [`src/main/kotlin/graph/dp/BellmanFordAlgorithm.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/dp/BellmanFordAlgorithm.kt)
> **Pattern:** V-1 relaxations + negative-cycle check · **Core page**

## The Problem

Given a weighted directed graph with `vertices` nodes labeled `0` through `vertices - 1`, a list of directed edges `(from, to, weight)` whose weights may be **negative**, and a `source` vertex, compute the shortest-path distances from `source` to every vertex and detect whether a **negative-weight cycle** is reachable from `source`. Unreachable vertices retain distance `INF` (`Int.MAX_VALUE`). Return `(distances, hasNegativeCycle)`.

- Constraints: $1 \le \text{vertices} \le 10^3$; edge weights fit within 32-bit signed integers (`Int`).

## Examples

```
Input:  vertices = 4, edges = [(0,1,4), (0,2,5), (1,2,-3), (2,3,4), (3,1,-6)], source = 0
Output: hasNegativeCycle = true
Explanation: The cycle 1 -> 2 -> 3 -> 1 is reachable from source 0 via 0 -> 1 and has
             total weight -3 + 4 + (-6) = -5 < 0. Each traversal around this cycle
             decreases path cost by 5, so no finite shortest path exists to {1, 2, 3}.

Input:  vertices = 4, edges = [(0,1,4), (0,2,5), (1,2,-3), (2,3,2)], source = 0
Output: distances = [0, 4, 1, 3], hasNegativeCycle = false
Explanation: From source 0, dist[0] = 0 and dist[1] = 4 via 0 -> 1. The path 0 -> 1 -> 2
             costs 4 + (-3) = 1 (beating the direct edge 0 -> 2 of weight 5), and
             0 -> 1 -> 2 -> 3 costs 1 + 2 = 3. The 4th pass performs no relaxations,
             confirming no negative cycle exists.
```

<figure>
<img src="../figures/ch17_bellman_ford.svg" alt="Bellman-Ford diagram"/>
</figure>

## Intuition: $V-1$ Relaxation Passes and Cycle Detection

Consider the 4-vertex example starting at `source = 0` with edges `(0, 1, 4)`, `(0, 2, 5)`, `(1, 2, -3)`, `(2, 3, 4)`, and `(3, 1, -6)`. Starting from `dist = [0, INF, INF, INF]`, pass 1 discovers `0 -> 1` (`4`), then uses the negative edge `1 -> 2` (`-3`) to lower `dist[2]` from `5` to `1`, reaches `3` at `5`, and loops back via `3 -> 1` (`-6`) to pull `dist[1]` down to `-1`. Because the cycle `1 -> 2 -> 3 -> 1` sums to `-3 + 4 - 6 = -5`, every extra pass shrinks the distances on that cycle by another `5`. On any graph without a negative cycle, a shortest path over `4` vertices can use at most `3` edges, so distances must stop changing after pass `3`; seeing `dist[2]` drop again on pass `4` (`-14 < -9`) proves a negative cycle exists.

### Why the Baseline Fails

Dijkstra's algorithm ([6.5](../ch06-graphs/cheapest-flights-with-k-stops.md)) settles each popped vertex permanently under the assumption that extending a longer path can never produce a smaller total distance. A single negative-weight edge breaks that monotonicity invariant: an unsettled path can later drop below a previously settled vertex's distance, causing Dijkstra's algorithm to output incorrect distances or re-enter vertices exponentially many times if re-relaxation is permitted.

### The Structural Invariant

Let $V$ be the number of vertices, $E$ the number of directed edges, and `dist[u]` the best known distance from `source` to vertex $u$. **Bellman-Ford** abandons greedy vertex settlement and instead relaxes every directed edge $(u, v)$ with weight $w$ across **$V - 1$ full passes**:

$$
\text{if } dist[u] \neq \infty \text{ and } dist[u] + w < dist[v] \text{ then } dist[v] \leftarrow dist[u] + w
$$

In the algorithm, each pass scans the entire edge list and overwrites `dist[v]` whenever routing through edge $(u, v)$ beats the best path known to $v$ so far. By induction on the pass index $k$ ($1 \le k \le V - 1$), after pass $k$, `dist[v]` is bounded above by the weight of the shortest path from `source` to $v$ using at most $k$ edges. Because every simple path in a $V$-vertex graph contains at most $V - 1$ edges, all shortest-path distances converge by the end of pass $V - 1$ whenever no reachable negative-weight cycle exists. Running one final scan on pass $V$ therefore acts as a cycle detector: if any edge still satisfies `dist[u] + w < dist[v]`, the algorithm immediately flags `hasNegativeCycle = true`.

<div class="callout keyidea">
<span class="label">Key idea</span>

If no negative-weight cycle is reachable from `source`, every shortest path is simple and uses at most $V - 1$ edges, so $V - 1$ passes of global edge relaxation guarantee exact convergence. Any edge that still relaxes on the $V$-th pass proves the existence of a reachable negative-weight cycle.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Always guard every relaxation with `dist[u] != Int.MAX_VALUE`. Evaluating `Int.MAX_VALUE + w` for positive `w` overflows 32-bit signed integers into large negative values, producing phantom relaxations from unreachable vertices.

</div>

### Intermediate State Progression (`V = 4`, `source = 0`)

| Pass | `dist[0]` | `dist[1]` | `dist[2]` | `dist[3]` | Key Relaxations |
|------|-----------|-----------|-----------|-----------|-----------------|
| Init | `0` | `INF` | `INF` | `INF` | `dist[0] = 0` |
| Pass 1 | `0` | `-1` | `1` | `5` | `0->1 (4)`, `1->2 (1)`, `2->3 (5)`, `3->1 (-1)` |
| Pass 2 | `0` | `-6` | `-4` | `0` | `1->2 (-4)`, `2->3 (0)`, `3->1 (-6)` |
| Pass 3 (`V-1`) | `0` | `-11` | `-9` | `-5` | `1->2 (-9)`, `2->3 (-5)`, `3->1 (-11)` |
| Pass 4 (`V`) | `0` | `-11` | `-14` | `-5` | `1->2` still improves (`-14 < -9`) -> negative cycle detected |

<figure>
<img src="../figures/ch17_bellman_ford_trace.svg" alt="Bellman-Ford pass-by-pass relaxation and negative-cycle detection trace"/>
</figure>

## Approach 1: Dijkstra's Algorithm (Invalid with Negative Weights)

The priority-queue traversal in [Section 6.5](../ch06-graphs/cheapest-flights-with-k-stops.md) relies on non-negative edge weights so that settled vertices cannot be improved later. Negative edges violate this invariant.

## Approach 2: $V-1$ Relaxations with Cycle Check (Optimal)

```kotlin
object BellmanFordAlgorithm {
    data class Edge(val from: Int, val to: Int, val weight: Int)

    /**
     * @param vertices node count
     * @param edges    weighted edges (negative allowed)
     * @param source   start node
     * @return         (distances, hasNegativeCycle)
     */
    fun bellmanFord(vertices: Int, edges: List<Edge>, source: Int): Pair<IntArray, Boolean> {
        val dist = IntArray(vertices) { Int.MAX_VALUE }.apply { this[source] = 0 }

        // V-1 full relaxations: after pass k, all paths of length <= k are exact
        repeat(vertices - 1) {
            edges.forEach { (u, v, w) ->
                if (dist[u] != Int.MAX_VALUE && dist[u] + w < dist[v]) {
                    dist[v] = dist[u] + w
                }
            }
        }

        // One more pass: any relaxation now proves a negative cycle
        val hasNegativeCycle = edges.any { (u, v, w) ->
            dist[u] != Int.MAX_VALUE && dist[u] + w < dist[v]
        }

        return dist to hasNegativeCycle
    }
}
```

```java
import java.util.*;

public class BellmanFord {
    public record Edge(int from, int to, int weight) {}

    /**
     * @param vertices node count
     * @param edges    weighted edges (negative allowed)
     * @param source   start node
     * @return         (distances, hasNegativeCycle)
     */
    public Object[] bellmanFord(int vertices, List<Edge> edges, int source) {
        int[] dist = new int[vertices];
        Arrays.fill(dist, Integer.MAX_VALUE);
        dist[source] = 0;

        for (int pass = 0; pass < vertices - 1; pass++) {       // V-1 relaxations
            for (Edge e : edges) {
                if (dist[e.from()] != Integer.MAX_VALUE
                        && dist[e.from()] + e.weight() < dist[e.to()]) {
                    dist[e.to()] = dist[e.from()] + e.weight();
                }
            }
        }

        boolean negativeCycle = false;                           // V-th pass

        for (Edge e : edges) {
            if (dist[e.from()] != Integer.MAX_VALUE
                    && dist[e.from()] + e.weight() < dist[e.to()]) {
                negativeCycle = true;
                break;
            }
        }

        return new Object[]{dist, negativeCycle};
    }
}
```

```cpp
#include <climits>
#include <vector>

class BellmanFord {
    struct Edge { int from, to, weight; };

public:
    /**
     * @param vertices node count
     * @param edges    weighted edges (negative allowed)
     * @param source   start node
     * @return         (distances, hasNegativeCycle)
     */
    std::pair<std::vector<int>, bool> bellmanFord(int vertices,
                                                  std::vector<Edge>& edges, int source) {
        std::vector<int> dist(vertices, INT_MAX);
        dist[source] = 0;

        for (int pass = 0; pass < vertices - 1; pass++) {       // V-1 relaxations
            for (auto& e : edges) {
                if (dist[e.from] != INT_MAX && dist[e.from] + e.weight < dist[e.to]) {
                    dist[e.to] = dist[e.from] + e.weight;
                }
            }
        }

        bool negativeCycle = false;                              // V-th pass

        for (auto& e : edges) {
            if (dist[e.from] != INT_MAX && dist[e.from] + e.weight < dist[e.to]) {
                negativeCycle = true;
                break;
            }
        }

        return {dist, negativeCycle};
    }
};
```

```python
def bellman_ford(vertices: int, edges: list[tuple[int, int, int]], source: int):
    """
    @param vertices: node count
    @param edges:    weighted edges (negative allowed)
    @param source:   start node
    @return:         (distances, has_negative_cycle)
    """
    dist = [float("inf")] * vertices
    dist[source] = 0

    for _ in range(vertices - 1):                    # V-1 relaxations
        for u, v, w in edges:
            if dist[u] != float("inf") and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w

    has_negative_cycle = any(                        # V-th pass
        dist[u] != float("inf") and dist[u] + w < dist[v]

        for u, v, w in edges
    )
    return dist, has_negative_cycle
```

```rust
impl Solution {
    // (No LeetCode container; the algorithm is shown in the Kotlin/Java/C++ blocks.)
}
```

## Dry Run

**Input:** `vertices = 4`, edges `(0,1,4), (0,2,5), (1,2,-3), (2,3,4), (3,1,-6)`, `source = 0`.

```
dist = [0, INF, INF, INF]

pass 1: (0,1,4): dist[1]=4.  (0,2,5): dist[2]=5.  (1,2,-3): 4-3=1 < 5 -> dist[2]=1.
        (2,3,4): 1+4=5 -> dist[3]=5.  (3,1,-6): 5-6=-1 < 4 -> dist[1]=-1.
pass 2: (1,2,-3): -1-3=-4 < 1 -> dist[2]=-4.  (2,3,4): -4+4=0 < 5 -> dist[3]=0.
        (3,1,-6): 0-6=-6 < -1 -> dist[1]=-6.
pass 3: (1,2,-3): -6-3=-9 < -4 -> dist[2]=-9.  (2,3,4): -9+4=-5 < 0 -> dist[3]=-5.
        (3,1,-6): -5-6=-11 < -6 -> dist[1]=-11.
pass 4 (the check): (1,2,-3): -11-3=-14 < -9 -> STILL IMPROVING.

Result: negative cycle detected ✓   (cycle 1->2->3->1 sums to -3+4-6 = -5 < 0)
```

Across the four passes, distances continue decreasing through both pass 3 and pass 4. This ongoing reduction identifies a negative-weight cycle, where relaxation never converges. In the absence of such a cycle, pass 4 would yield no further improvements because all simple shortest paths are bounded by $V-1$ edges.

## Complexity

**Time.** $V$ passes over $E$ edges:

$$
T(V, E) = O(V \cdot E)
$$

**Space.** The distance array:

$$
S(V) = O(V)
$$

## Variants and Follow-Ups

- **Floyd-Warshall** (`graph/dp/FloydWarshallAlgorithm.kt`): All-pairs shortest paths applying the relaxation principle over an adjacency matrix in $O(V^3)$ time.
- **Cheapest Flights With K Stops** ([6.5](../ch06-graphs/cheapest-flights-with-k-stops.md)): A bounded variant of Bellman-Ford performing $k+1$ relaxation passes to restrict paths to at most $k$ intermediate stops.
- **Follow-up question:** *Why does the extra pass detect negative cycles?* After $V-1$ passes, every simple shortest path is finalized, since any path with more than $V-1$ edges must repeat a vertex. An improvement on the $V$-th pass therefore implies a walk containing a cycle whose net weight is negative; a non-negative cycle could not reduce the distance. Thus, an improvement on the $V$-th pass occurs if and only if a reachable negative-weight cycle exists.
