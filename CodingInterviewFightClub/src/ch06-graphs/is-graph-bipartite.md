# 6.4 Is Graph Bipartite

> **Source:** [`src/main/kotlin/graph/IsBipartileGraph.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/IsBipartileGraph.kt)
> **Pattern:** BFS 2-coloring · **Core page**

## The Problem

Given an undirected graph represented as an adjacency list, return `true` if the graph is **bipartite**: its vertex set can be partitioned into two disjoint independent sets such that every edge connects a vertex in one set to a vertex in the other (equivalently, no edge connects two vertices within the same set).

- Constraints: $1 \le V \le 100$; the graph may be disconnected; no self-loops are present.

## Examples

```
Input:  graph = [[1,3],[0,2],[1,3],[0,2]]      (even cycle 0-1-2-3-0)
Output: true    (partition {0,2} | {1,3}: every edge crosses the partition)

Input:  graph = [[1,2,3],[0,2],[0,1,3],[0,2]]  (triangle 0-1-2 plus edges to 3)
Output: false   (the triangle forms an odd cycle, so the graph is not bipartite)
```

<figure>
<img src="../figures/ch06_is_graph_bipartite.svg" alt="Is Graph Bipartite diagram"/>
</figure>

## Intuition: Two-Coloring via Breadth-First Search

Consider the two example graphs side by side. On the 4-cycle `0-1-2-3-0`, assigning vertex `0` to color `A` immediately forces its neighbors `1` and `3` to take color `B`, which in turn forces vertex `2` to take color `A`; every edge now connects an `A` vertex (`{0, 2}`) to a `B` vertex (`{1, 3}`), proving the graph is bipartite. On the second example, which contains the triangle `0-1-2`, assigning `0` to `A` forces both `1` and `2` to take `B`; when BFS dequeues `1` and inspects edge `(1, 2)`, both endpoints already hold `B`, immediately exposing a conflict and proving no valid two-way partition exists.

**Why exhaustive partitioning fails.** For an undirected graph $G = (V, E)$ with $V$ vertices and $E$ edges, testing bipartiteness by enumerating every candidate vertex subset $U \subseteq V$ and verifying that all edges in $E$ cross between $U$ and its complement $V \setminus U$ evaluates $2^V$ candidate partitions at $O(E)$ work each. That brute-force search checks every edge once per subset assignment, and even at the constraint ceiling $V = 100$, evaluating $2^{100} \approx 1.27 \times 10^{30}$ partitions is computationally intractable.

**Structural invariant.** By König's theorem, an undirected graph $G = (V, E)$ is bipartite if and only if it is 2-colorable, which holds if and only if $G$ contains no odd-length cycle. Once a single seed vertex in a connected component receives a color, the color of every other vertex in that component is uniquely forced by the parity of its path length from the seed: every edge must connect opposite colors. If BFS encounters any edge `(cur, n)` connecting the dequeued vertex `cur` to a neighbor `n` that already shares `cur`'s color, that edge closes an odd cycle and proves no valid bipartition exists.

<div class="callout keyidea">
<span class="label">Key idea</span>

Replacing the boolean `visited` array in BFS with a three-state color table (`NONE`, `A`, `B`) constructs the unique valid 2-coloring of each connected component up to color swap. Every vertex is colored once and every edge is verified once, deciding bipartiteness in $O(V + E)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The input graph may contain multiple disconnected components. Launching BFS only from vertex `0` leaves other components unexamined and misses odd cycles outside vertex `0`'s component. The outer loop must iterate over all $v \in \{0, \dots, V - 1\}$ and launch BFS from every vertex whose color is still `NONE`. Furthermore, assigning the opposite color at enqueue time (rather than at dequeue time) prevents the same vertex from being enqueued multiple times.

</div>

**State progression on `graph = [[1,3],[0,2],[1,3],[0,2]]` (even cycle) and `[[1,2,3],[0,2],[0,1,3],[0,2]]` (triangle).** Using `0` for `NONE` and `1`/`-1` for the two partitions:

| Example | Step | Dequeued `cur` | Neighbor `n` Checked | `color` Array | Queue After Step | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| Even cycle | 1 | Seed `0` | None | `[1, 0, 0, 0]` | `[0]` | Start component |
| Even cycle | 2 | `0` (`1`) | `1 -> -1`, `3 -> -1` | `[1, -1, 0, -1]` | `[1, 3]` | Color neighbors |
| Even cycle | 3 | `1` (`-1`) | `0` (`1`, ok), `2 -> 1` | `[1, -1, 1, -1]` | `[3, 2]` | Color `2` |
| Even cycle | 4 | `3` (`-1`), `2` (`1`) | All opposite | `[1, -1, 1, -1]` | `[]` | Return `true` |
| Triangle | 1 | Seed `0` | None | `[1, 0, 0, 0]` | `[0]` | Start component |
| Triangle | 2 | `0` (`1`) | `1, 2, 3 -> -1` | `[1, -1, -1, -1]` | `[1, 2, 3]` | Color neighbors |
| Triangle | 3 | `1` (`-1`) | `0` (`1`, ok), `2` (`-1`) | `[1, -1, -1, -1]` | `[2, 3]` | Conflict on `(1, 2)`: return `false` |

During BFS on each connected component, the algorithm extends standard traversal (as described in the [pattern primer](pattern-primer.md)) through three transitions:

- Assign an initial color to the starting vertex and enqueue it.
- For each neighbor of the dequeued vertex: if its color is `NONE`, assign it the opposite color and enqueue it; if its color matches the current vertex, a conflict has occurred and the algorithm returns `false`.
- If the neighbor already holds the opposite color, the edge is consistent and requires no further action.

**Handling disconnected graphs.** Because the input graph may contain multiple connected components, the outer loop iterates over every vertex index. Each uncolored vertex initiates a fresh BFS for its component. A graph is bipartite if and only if every connected component is independently 2-colorable.

**Graph-theoretic characterization.** A graph is bipartite if and only if it contains **no odd-length cycle**. Any odd cycle forces two adjacent vertices to receive the same color under alternating assignment. BFS 2-coloring provides a constructive decision procedure: it either produces a valid bipartition or detects an edge witnessing an odd cycle.

## Approach 1: BFS Two-Coloring (Optimal)

```kotlin
class IsBipartileGraph {
    enum class Color { A, B, NONE }

    /**
     * @param graph adjacency list of an undirected graph
     * @return      true iff the graph can be split into two independent sets
     */
    fun isBipartite(graph: Array<IntArray>): Boolean {
        val assignedColors = Array<Color>(graph.size) { Color.NONE }

        fun bfs(i: Int): Boolean {
            if (assignedColors[i] == Color.A) return true   // this component already verified
            assignedColors[i] = Color.B
            val q = ArrayDeque<Int>()
            q.addLast(i)

            while (q.isNotEmpty()) {
                val cur = q.removeFirst()
                val curColor = assignedColors[cur]
                for (n in graph[cur]) {
                    when (assignedColors[n]) {
                        curColor -> return false            // CONFLICT: same-side edge
                        Color.NONE -> {
                            q.addLast(n)
                            assignedColors[n] = if (curColor == Color.A) Color.B else Color.A
                        }
                        else -> {}                          // opposite color: consistent
                    }
                }
            }
            return true
        }

        for (i in graph.indices) {
            if (!bfs(i)) return false
        }
        return true
    }
}
```

```java
import java.util.*;

public class IsGraphBipartite {
    private static final int NONE = 0, A = 1, B = 2;

    /**
     * @param graph adjacency list of an undirected graph
     * @return      true iff the graph can be split into two independent sets
     */
    public boolean isBipartite(int[][] graph) {
        int[] color = new int[graph.length];            // 0 = unseen, 1/2 = sides

        for (int i = 0; i < graph.length; i++) {
            if (color[i] != NONE) continue;             // component already colored
            color[i] = A;

            Queue<Integer> q = new LinkedList<>();
            q.offer(i);

            while (!q.isEmpty()) {
                int cur = q.poll();

                for (int n : graph[cur]) {
                    if (color[n] == color[cur]) return false;   // CONFLICT
                    if (color[n] == NONE) {
                        color[n] = color[cur] == A ? B : A;     // paint the other side
                        q.offer(n);
                    }
                }
            }
        }

        return true;
    }
}
```

```cpp
#include <queue>
#include <vector>

class IsGraphBipartite {
public:
    /**
     * @param graph adjacency list of an undirected graph
     * @return      true iff the graph can be split into two independent sets
     */
    bool isBipartite(std::vector<std::vector<int>>& graph) {
        std::vector<int> color(graph.size(), 0);        // 0 = unseen, 1/-1 = sides

        for (int i = 0; i < (int)graph.size(); i++) {
            if (color[i] != 0) continue;                // component already colored
            color[i] = 1;

            std::queue<int> q;
            q.push(i);

            while (!q.empty()) {
                int cur = q.front();
                q.pop();

                for (int n : graph[cur]) {
                    if (color[n] == color[cur]) return false;   // CONFLICT
                    if (color[n] == 0) {
                        color[n] = -color[cur];                 // paint the other side
                        q.push(n);
                    }
                }
            }
        }

        return true;
    }
};
```

```python
from collections import deque

def is_bipartite(graph: list[list[int]]) -> bool:
    """
    @param graph: adjacency list of an undirected graph
    @return:      true iff the graph can be split into two independent sets
    """
    color = [0] * len(graph)        # 0 = unseen, 1/-1 = sides

    for start in range(len(graph)):
        if color[start] != 0:
            continue                # component already colored
        color[start] = 1

        queue = deque([start])

        while queue:
            cur = queue.popleft()

            for n in graph[cur]:
                if color[n] == color[cur]:
                    return False    # CONFLICT
                if color[n] == 0:
                    color[n] = -color[cur]   # paint the other side
                    queue.append(n)

    return True
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param graph adjacency list of an undirected graph
    /// @return      true iff the graph can be split into two independent sets
    pub fn is_bipartite(graph: Vec<Vec<i32>>) -> bool {
        let mut color = vec![0i32; graph.len()];    // 0 = unseen, 1/-1 = sides

        for start in 0..graph.len() {
            if color[start] != 0 {
                continue;                           // component already colored
            }
            color[start] = 1;

            let mut queue = VecDeque::new();
            queue.push_back(start);

            while let Some(cur) = queue.pop_front() {
                for &next in &graph[cur] {
                    let n = next as usize;
                    if color[n] == color[cur] {
                        return false;               // CONFLICT
                    }
                    if color[n] == 0 {
                        color[n] = -color[cur];     // paint the other side
                        queue.push_back(n);
                    }
                }
            }
        }

        true
    }
}
```

> **Implementation note:** The Kotlin reference implementation seeds each unvisited component with color `B` (skipping vertices already colored `A`), which is symmetric to seeding with `A`. The Java, C++, Python, and Rust implementations encode the two partitions as `1` and `-1`, allowing the opposite color to be computed directly via negation (`-color[cur]`).

### Functional Variant: `IsBipartileBFSFunctional.kt`

The same algorithm from [6.4](../ch06-graphs/is-graph-bipartite.md) can be structured functionally in Kotlin using `buildList` to assemble neighbor frontiers and a `withDefault` map to track vertex colors:

```kotlin
// sketch of the functional shape (IsBipartileBFSFunctional.kt)
// color: Map<Int, Int> withDefault { -1 }
// BFS per component: queue of nodes; color[node] set on first visit;
// conflict detected when a neighbor has the same color.
// The neighbor generation uses buildList { ... } instead of a mutable loop.
```

In this formulation, explicit mutable list construction is replaced by `buildList`, while the underlying two-coloring invariant and asymptotic complexity remain identical.

## Dry Run

**Input 1:** Even cycle `graph = [[1,3],[0,2],[1,3],[0,2]]` (`0-1-2-3-0`).

```
color: [0,0,0,0]
start 0: color[0]=1.  queue=[0]
pop 0: neighbors 1,3 -> NONE, assign -1 each.  queue=[1,3], color=[1,-1,0,-1]
pop 1: neighbor 0 (color 1, opposite -> skip); neighbor 2 (NONE -> assign 1).
       queue=[3,2], color=[1,-1,1,-1]
pop 3: neighbor 0 (color 1, opposite -> skip); neighbor 2 (color 1, opposite -> skip).
pop 2: neighbors 1,3 (color -1, opposite -> skip).
queue empty -> component verified.  color=[1,-1,1,-1]
Remaining vertices 1, 2, 3 are already colored -> skip.
Return true  (partition: {0,2} = 1, {1,3} = -1)
```

**Input 2:** Triangle `graph = [[1,2,3],[0,2],[0,1,3],[0,2]]` starting from vertex `0`.

```
start 0: color[0]=1.  queue=[0]
pop 0: assign 1,2,3 as -1.  queue=[1,2,3]
pop 1: neighbor 0 (-1 vs 1: opposite, consistent); neighbor 2 -> color[2] == color[1] == -1 (conflict)
Return false  (edge 1-2 joins two vertices already forced into the same partition)
```

The conflict witnesses the odd cycle `0-1-2-0`, whose three vertices cannot be validly 2-colored.

## Complexity

**Time.** For a graph with $V$ vertices and $E$ undirected edges, each vertex is enqueued once across all component traversals, and each edge is examined from both endpoints:

$$
T(V, E) = O(V + E)
$$

In the algorithm, each vertex receives a color once at enqueue time and is popped from the BFS queue once, while each adjacency-list entry performs a single constant-time color comparison to detect conflicts or assign the opposite color.

**Space.** The `color` array and the BFS queue each store at most $V$ entries:

$$
S(V, E) = O(V)
$$

This memory holds one partition state per vertex and at most one frontier of unexpanded vertices in the queue at any time.

## Variants and Follow-Ups

- **DFS 2-coloring ([`src/main/kotlin/graph/IsBipartileGraphDfs.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/IsBipartileGraphDfs.kt), `IsBipartileGraphBFSFunctional.kt`):** Uses the same color array with recursive DFS in place of a queue; the repository includes BFS, DFS, and functional implementations.
- **Possible Bipartition:** Determines whether $N$ individuals can be partitioned into two groups given mutual dislike pairs; this reduces directly to bipartiteness testing on the conflict graph.
- **Chromatic Number ([`src/main/kotlin/graph/ChromaticNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/ChromaticNumber.kt)):** Generalizes 2-coloring to $k$ colors, where bipartite graphs correspond to the $k = 2$ case.
- **Cycle parity proof:** Alternating two colors around a cycle of length $L$ returns to the starting vertex with the same color if and only if $L$ is even. An odd $L$ forces the starting vertex to hold both colors simultaneously, yielding a contradiction.
