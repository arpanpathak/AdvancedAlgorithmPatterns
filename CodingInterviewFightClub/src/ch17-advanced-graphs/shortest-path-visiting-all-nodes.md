# 17.5 Shortest Path Visiting All Nodes

> **Source:** [`src/main/kotlin/graph/tsp/ShortestPathVisitingAllNodes.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/tsp/ShortestPathVisitingAllNodes.kt)
> **Pattern:** BFS over bitmask states · **Core page**

## The Problem

Given an unweighted, undirected, connected graph of `n` nodes labeled `0` through `n - 1` represented as an adjacency list `graph` (where `graph[i]` contains all neighbors adjacent to node `i`), return the minimum number of edges traversed by a **walk that visits every node at least once**. The walk may begin and end at any vertex, and both vertices and edges may be revisited any number of times (returning `0` when $n = 1$).

- Constraints: $1 \le n \le 12$ (matching the $n \cdot 2^n$ bitmask state space); `graph[i]` contains no self-loops or duplicate neighbors; the graph is connected.

## Examples

```
Input:  graph = [[1,2,3],[0],[0],[0]]
Output: 4
Explanation: In this 4-node star centered at hub 0, touching all three leaves requires
             revisiting hub 0. The walk 1 -> 0 -> 2 -> 0 -> 3 visits {0, 1, 2, 3} in
             4 edges, and no 3-edge walk can reach all three degree-1 leaves.

Input:  graph = [[1],[0,2,4],[1,3,4],[2],[1,2]]
Output: 4
Explanation: Starting at node 0, the simple path 0 -> 1 -> 4 -> 2 -> 3 visits all 5
             nodes without revisiting any vertex, using n - 1 = 4 edges, which achieves
             the theoretical lower bound for 5 nodes.
```

<figure>
<img src="../figures/ch17_shortest_path_visiting_all_nodes.svg" alt="Shortest Path Visiting All Nodes diagram"/>
</figure>

## Intuition: Multi-Source BFS Over Bitmask States

Consider the 4-node star graph `[[1, 2, 3], [0], [0], [0]]`, where hub `0` connects to leaves `1`, `2`, and `3`. To touch every node starting at leaf `1`, a walk must cross hub `0` twice (`1 -> 0 -> 2 -> 0 -> 3`, length `4`). On the first visit to `0`, the walk has only seen `{0, 1}` (bitmask `0011`); on the second visit to `0`, it has seen `{0, 1, 2}` (bitmask `0111`). Tracking `(node, mask)` rather than `node` alone lets the search pass through hub `0` again whenever it brings a new leaf along, while blocking pointless back-and-forth loops that leave `mask` unchanged.

### Why the Baseline Fails

Standard BFS deduplicates strictly by vertex (`visited[node]`), which fails here because optimal walks frequently revisit vertices (for example, the hub vertex `0` in a star graph `1 -> 0 -> 2 -> 0 -> 3`). Conversely, omitting `visited` permits infinite cycles between adjacent vertices.

### The Structural Invariant

This problem shares the subset-tracking structure of Held-Karp ([17.4](travelling-salesman-held-karp.md)), but every edge has unit weight and vertices may be revisited. Let $n$ be the number of vertices and let `mask` be an $n$-bit integer whose $i$-th bit is `1` if vertex $i$ has been visited so far. Augmenting the BFS state to `(node, mask)` resolves both issues:

- Revisiting `node` with a *strictly larger* `mask` enters a genuinely new state with fewer remaining unvisited vertices.
- Revisiting `node` with the *exact same* `mask` represents a wasted cycle and is pruned by `visited[node][mask]`.

Seeding the initial queue with `(i, 1 << i, 0)` for every starting vertex $i$ ($0 \le i < n$) runs a **multi-source BFS** that evaluates every starting vertex in parallel. Because all transitions cost `1`, the first popped state with `mask == (1 << n) - 1` (all $n$ bits set) is guaranteed to have the global minimum step count. Physically in the queue, every edge step `(node, mask) -> (neighbor, mask | (1 << neighbor))` checks `visited[neighbor][newMask]` to prune redundant cycles immediately and advances `steps` by `1` in strict BFS layer order. With $n \le 12$, the state graph has at most $12 \times 2^{12} = 49{,}152$ states.

<div class="callout keyidea">
<span class="label">Key idea</span>

Indexing `visited[node][mask]` by both current position and visited subset allows walks to backtrack through hub vertices whenever doing so expands the visited set, while strictly bounding total visited states to $n \cdot 2^n$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Mark `visited[neighbor][newMask] = true` at *enqueue* time rather than at dequeue time. Deferring the mark until dequeue allows multiple states at the same BFS layer to enqueue identical `(neighbor, newMask)` states, causing exponential queue blowup on dense graphs.

</div>

### Intermediate State Progression (`graph = [[1,2,3], [0], [0], [0]]`, `target = 1111`)

| Steps | Frontier States `(node, mask)` (Representative Optimal Branch) | Transition Taken | New `mask` |
|-------|---------------------------------------------------------------|------------------|------------|
| `0` | `(0, 0001)`, `(1, 0010)`, `(2, 0100)`, `(3, 1000)` | start at `1` | `0010` |
| `1` | `(0, 0011)` | `1 -> 0` | `0011` |
| `2` | `(2, 0111)` | `0 -> 2` | `0111` |
| `3` | `(0, 0111)` | `2 -> 0` (revisit hub with larger mask) | `0111` |
| `4` | `(3, 1111)` | `0 -> 3` -> `mask == target` -> return `4` | `1111` |

## Approach 1: All-Pairs Shortest Paths with Held-Karp DP ($O(n^2 \cdot 2^n)$)

Computing all-pairs shortest distances (via Floyd-Warshall) and then running bitmask dynamic programming over `dp[mask][node]` solves the same problem, including weighted variants, but requires more code and higher asymptotic overhead than BFS in the unweighted case.

## Approach 2: Multi-Source BFS Over `(node, mask)` States (Optimal)

```kotlin
class ShortestPathVisitingAllNodes {
    data class State(val node: Int, val mask: Int, val steps: Int)

    /**
     * @param graph adjacency list
     * @return      shortest path length visiting every node
     */
    fun shortestPathLength(graph: Array<IntArray>): Int {
        val n = graph.size
        val target = (1 shl n) - 1
        val visited = Array(n) { BooleanArray(target + 1) }
        val queue = ArrayDeque<State>().apply {
            (0 until n).forEach { i ->
                add(State(i, 1 shl i, 0))          // every node can start the walk
                visited[i][1 shl i] = true
            }
        }

        while (queue.isNotEmpty()) {
            val (node, mask, steps) = queue.removeFirst()
            if (mask == target) return steps        // visited everything: done

            graph[node].forEach { neighbor ->
                val newMask = mask or (1 shl neighbor)
                if (!visited[neighbor][newMask]) {
                    visited[neighbor][newMask] = true
                    queue.add(State(neighbor, newMask, steps + 1))
                }
            }
        }
        return -1                                   // unreachable (graph is connected in practice)
    }
}
```

```java
import java.util.*;

public class ShortestPathVisitingAllNodes {
    /**
     * @param graph adjacency list
     * @return      shortest path length visiting every node
     */
    public int shortestPathLength(int[][] graph) {
        int n = graph.length;
        int target = (1 << n) - 1;
        boolean[][] visited = new boolean[n][target + 1];
        Deque<int[]> queue = new ArrayDeque<>();     // {node, mask, steps}

        for (int i = 0; i < n; i++) {                // every node can start the walk
            queue.add(new int[]{i, 1 << i, 0});
            visited[i][1 << i] = true;
        }

        while (!queue.isEmpty()) {
            int[] state = queue.poll();
            int node = state[0], mask = state[1], steps = state[2];
            if (mask == target) return steps;        // visited everything: done

            for (int next : graph[node]) {
                int newMask = mask | (1 << next);
                if (!visited[next][newMask]) {
                    visited[next][newMask] = true;
                    queue.add(new int[]{next, newMask, steps + 1});
                }
            }
        }

        return -1;
    }
}
```

```cpp
#include <queue>
#include <vector>

class ShortestPathVisitingAllNodes {
public:
    /**
     * @param graph adjacency list
     * @return      shortest path length visiting every node
     */
    int shortestPathLength(std::vector<std::vector<int>>& graph) {
        int n = graph.size();
        int target = (1 << n) - 1;
        std::vector<std::vector<bool>> visited(n, std::vector<bool>(target + 1, false));
        std::queue<std::vector<int>> q;              // {node, mask, steps}

        for (int i = 0; i < n; i++) {                // every node can start the walk
            q.push({i, 1 << i, 0});
            visited[i][1 << i] = true;
        }

        while (!q.empty()) {
            auto state = q.front(); q.pop();
            int node = state[0], mask = state[1], steps = state[2];
            if (mask == target) return steps;        // visited everything: done

            for (int next : graph[node]) {
                int newMask = mask | (1 << next);
                if (!visited[next][newMask]) {
                    visited[next][newMask] = true;
                    q.push({next, newMask, steps + 1});
                }
            }
        }

        return -1;
    }
};
```

```python
from collections import deque

def shortest_path_length(graph: list[list[int]]) -> int:
    """
    @param graph: adjacency list
    @return:      shortest path length visiting every node
    """
    n = len(graph)
    target = (1 << n) - 1
    visited = [[False] * (target + 1) for _ in range(n)]
    q = deque()

    for i in range(n):                       # every node can start the walk
        q.append((i, 1 << i, 0))
        visited[i][1 << i] = True

    while q:
        node, mask, steps = q.popleft()
        if mask == target:
            return steps                     # visited everything: done

        for nxt in graph[node]:
            new_mask = mask | (1 << nxt)
            if not visited[nxt][new_mask]:
                visited[nxt][new_mask] = True
                q.append((nxt, new_mask, steps + 1))

    return -1
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param graph adjacency list
    /// @return      shortest path length visiting every node
    pub fn shortest_path_length(graph: Vec<Vec<i32>>) -> i32 {
        let n = graph.len();
        let target = (1usize << n) - 1;
        let mut visited = vec![vec![false; target + 1]; n];
        let mut q: VecDeque<(usize, usize, i32)> = VecDeque::new();

        for i in 0..n {                      // every node can start the walk
            q.push_back((i, 1usize << i, 0));
            visited[i][1usize << i] = true;
        }

        while let Some((node, mask, steps)) = q.pop_front() {
            if mask == target { return steps; }   // visited everything: done

            for &nxt in &graph[node] {
                let nxt = nxt as usize;
                let new_mask = mask | (1usize << nxt);
                if !visited[nxt][new_mask] {
                    visited[nxt][new_mask] = true;
                    q.push_back((nxt, new_mask, steps + 1));
                }
            }
        }
        -1
    }
}
```


## Dry run

**Input:** `graph = [[1,2,3],[0],[0],[0]]` (star: center 0, leaves 1,2,3). `n = 4`, `target = 1111 (15)`.

```
seeds: (0,0001,0), (1,0010,0), (2,0100,0), (3,1000,0)

Level 0 pops:
(0,0001,0) -> push (1,0011,1), (2,0101,1), (3,1001,1)
(1,0010,0) -> (0,0011,1) already visited (from seed 0) -> skip
(2,0100,0) -> (0,0101,1) new.  (3,1000,0) -> (0,1001,1) new.

Level 1 pops (steps=1 states, in order):
(1,0011,1): (0,0011,1) visited.
(2,0101,1): (0,0101,1) visited.
(3,1001,1): (0,1001,1) visited.
(0,0101,1): push (1,0111,2), (3,1101,2)   (2,0101,2) visited
(0,1001,1): push (1,1011,2), (2,1101,2)   (3,1001,2) visited

Level 2 pops (steps=2):
(1,0111,2): (0,0111,3) new.
(2,0111,2): (0,0111,3) visited.
(3,1101,2): (0,1101,3) new.
(1,1011,2): (0,1011,3) new.
(2,1101,2): (0,1101,3) visited.

Level 3 pops (steps=3):
(0,0111,3): push (1,0111,3) visited, (2,0111,3) visited, (3,1111,4) NEW! mask == target.

Output: 4 ✓   (e.g., walk 2 -> 0 -> 1 -> 0 -> 3)
```

State deduplication prunes redundant search branches throughout the traversal: `(0, 0111, 3)` is reached from both `(1, 0111, 2)` and `(2, 0111, 2)`, and the second arrival is discarded immediately. When `(3, 1111, 4)` is generated, it is the first state to attain the full bitmask; because BFS dequeues states in non-decreasing step order, 4 is guaranteed to be the minimum possible path length.

## Complexity

**Time.** There are $n \cdot 2^n$ states, each examining edges incident to its current vertex (with average degree $\bar{d}$, bounded by $O(n)$):

$$
T(n) = O(n \cdot 2^n \cdot \bar{d}) = O(n^2 \cdot 2^n)
$$

**Space.** Storing the `visited` table and the BFS queue requires space proportional to the number of states:

$$
S(n) = O(n \cdot 2^n)
$$

## Variants & follow-ups

- **Travelling Salesman (Held-Karp)** ([17.4](travelling-salesman-held-karp.md)): employs the same `(mask, node)` bitmask state representation on weighted graphs where each vertex is visited once, using dynamic programming rather than unweighted BFS.
- **Minimum Genetic Mutations and Word Ladder** ([6.1](../ch06-graphs/word-ladder.md)): apply BFS over implicit state graphs where states are strings rather than `(node, mask)` pairs.
- **Interview follow-up:** When asked why standard single-vertex BFS is insufficient, explain that because revisits are permitted, the future cost from a vertex depends on which vertices have already been covered rather than on the current vertex alone. Augmenting the state to `(node, mask)` captures the exact history needed for optimality, and the resulting $n \cdot 2^n$ state space directly explains the constraint $n \le 12$.
