# 6.12 Network Delay Time

> **Source:** [`src/main/kotlin/graph/greedy/NetworkDelayTime.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/greedy/NetworkDelayTime.kt)
> **Pattern:** pure Dijkstra · **Core page**

## The Problem

Given a directed weighted network of `n` nodes labeled `1` through `n`, a list of directed edges `times` where `times[i] = [u, v, w]` indicates that a signal takes `w` milliseconds to travel from source node `u` to target node `v`, and a starting node `k` (`1 <= k <= n`), send a signal from `k` at time `0`. The signal propagates simultaneously along all outgoing edges. Return the **minimum time required for all `n` nodes to receive the signal**, or `-1` if at least one node cannot be reached from `k`.

- Constraints: $1 \le k \le n \le 100$; $1 \le |\text{times}| \le 6000$; $1 \le u, v \le n$ with $u \ne v$; $0 \le w \le 100$ (non-negative edge weights fitting in `Int`).

## Examples

```
Input:  times = [[2,1,1],[2,3,1],[3,4,1]], n = 4, k = 2
Output: 2
Explanation: The signal starts at node 2 at time 0. Along directed edges 2->1 and 2->3,
             nodes 1 and 3 both receive the signal at time 1. From node 3, edge 3->4
             delivers the signal to node 4 at time 1 + 1 = 2. All 4 nodes are reached,
             so the completion time is max(0, 1, 1, 2) = 2.

Input:  times = [[1,2,1]], n = 2, k = 2
Output: -1
Explanation: The single edge 1->2 is directed from node 1 to node 2. Starting from k = 2,
             no outgoing edges exist, so node 1 is unreachable and the result is -1.
```

<figure>
<img src="../figures/ch06_network_delay_time.svg" alt="Network Delay Time diagram"/>
</figure>

## Intuition: Maximum Shortest-Path Distance via Dijkstra's Algorithm

Picture a radio pulse leaving source node `k = 2` at time `0` ms in the example `times = [[2,1,1],[2,3,1],[3,4,1]]` with `n = 4` nodes. The pulse travels along both outgoing links in parallel, reaching node `1` at `1` ms and node `3` at `1` ms. From node `3`, the signal continues along edge `3 -> 4` (weight `1` ms) and arrives at node `4` at `1 + 1 = 2` ms. Because every node receives the pulse along its fastest incoming path, the entire network has heard the broadcast as soon as the slowest reachable node (node `4`, at `2` ms) receives it.

Let $V = n$ denote the number of nodes and $E = |\text{times}|$ denote the number of directed edges. Unweighted breadth-first search fails on weighted graphs because it expands vertices in order of hop count rather than cumulative latency: a 1-hop edge of weight `100` ms would be settled before a 3-hop path of total weight `3` ms. Exhaustive path enumeration via depth-first search fails in exponential $O(V!)$ time on dense graphs with overlapping subpaths, while Bellman-Ford ($O(V \cdot E)$) and Floyd-Warshall ($O(V^3)$) perform unnecessary relaxation passes when all edge weights are non-negative.

Because the signal propagates concurrently along all outgoing edges in a non-negatively weighted directed graph, the time at which all nodes have received the signal equals the **maximum shortest-path distance** from the source `k` to any node in $\{1, \dots, n\}$. Dijkstra's algorithm computes all single-source shortest paths in $O(E \log V)$ time (whereas [Section 6.5](cheapest-flights-with-k-stops.md) adds a hop-count budget).

<div class="callout keyidea">
<span class="label">Key idea</span>

**Greedy settlement invariant:** Let $w(u, v)$ denote the non-negative travel time of directed edge `(u, v)`, `dist[u]` denote the shortest tentative arrival time recorded for vertex $u$, and $\delta(k, u)$ denote the true shortest-path distance from source `k` to $u$. When every edge weight satisfies $w(u, v) \ge 0$, extracting the unsettled vertex $u$ with minimum tentative distance `dist[u]` from the min-heap guarantees that `dist[u]` equals $\delta(k, u)$. Any alternative path to $u$ must exit the settled set through some frontier vertex $x$ with $\text{dist}[x] \ge \text{dist}[u]$ and traverse non-negative remaining edges, so it cannot improve upon `dist[u]`. Under parallel signal broadcast, completion time is:

$$
\text{delay} = \max_{1 \le v \le n} \delta(k, v)
$$

(or `-1` if any vertex remains unreachable). In the algorithm, each non-stale `pq.poll()` permanently settles vertex `u` at `time == dists[u]`, increments `visitedCount`, updates `maxDelay = maxOf(maxDelay, time)`, and relaxes every outgoing edge `(u, v)` by pushing `(dists[u] + weight, v)` onto the heap whenever a shorter arrival time is discovered.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Standard binary heaps do not support $O(\log V)$ decrease-key by reference, so each relaxation pushes a new `(dist[v], v)` pair onto the priority queue. Omitting the stale-entry guard `if (time > dists[u]) continue` causes superseded heap entries to increment `visitedCount` multiple times and re-scan outgoing adjacency lists, corrupting both the reachability check (`visitedCount == n`) and the asymptotic bound. Furthermore, if any edge carried a negative weight, a later relaxation could lower an already-settled vertex's distance and break Dijkstra's invariant.

</div>

Tracing Dijkstra's algorithm on `times = [[2,1,1], [2,3,1], [3,4,1]]`, `n = 4`, `k = 2` shows how each heap extraction settles one vertex permanently:

| Step | Popped `(time, u)` | Stale? | Relaxations Performed | `dist[1..4]` After | Heap After | `visitedCount` | `maxDelay` |
| :--- | :---: | :---: | :--- | :--- | :--- | :---: | :---: |
| Init | None | N/A | Seed source `k = 2` | `[INF, 0, INF, INF]` | `[(0, 2)]` | 0 | 0 |
| 1 | `(0, 2)` | No | `2->1 (1)`, `2->3 (1)` | `[1, 0, 1, INF]` | `[(1, 1), (1, 3)]` | 1 | 0 |
| 2 | `(1, 1)` | No | None (no outgoing edges) | `[1, 0, 1, INF]` | `[(1, 3)]` | 2 | 1 |
| 3 | `(1, 3)` | No | `3->4 (2)` | `[1, 0, 1, 2]` | `[(2, 4)]` | 3 | 1 |
| 4 | `(2, 4)` | No | None (no outgoing edges) | `[1, 0, 1, 2]` | `[]` | 4 | 2 |

<figure>
<img src="../figures/ch06_network_delay_time_trace.svg" alt="Network Delay Time Dijkstra Relaxation Trace"/>
</figure>

The algorithm is summarized in the following loop:

```
dist[k] = 0; pq = [(0, k)]
while pq not empty:
    (time, u) = pq.poll()
    if time > dist[u]: continue          # stale entry
    for (v, weight) in adj[u]:
        if dist[u] + weight < dist[v]:
            dist[v] = dist[u] + weight
            pq.add((dist[v], v))
answer = max(dist[1..n]); -1 if any is INF
```

**Lazy deletion (`if (time > dists[u]) continue`):** Pushing a new pair on every relaxation and discarding stale entries upon extraction follows the priority-queue discipline used in [Section 7.1](../ch07-heaps/top-k-frequent-elements.md). Tracking `maxDelay` and `visitedCount` inline verifies full reachability via `visitedCount == n`.

## Approach 1: Bellman-Ford and Floyd-Warshall ($O(n \cdot E)$ / $O(n^3)$)

Both Bellman-Ford ([Section 17.8](../ch17-advanced-graphs/bellman-ford.md)) and Floyd-Warshall (`graph/dp/FloydWarshallAlgorithm.kt`) are valid for $n \le 100$, but Dijkstra's algorithm with a binary heap achieves better asymptotic performance when edge weights are non-negative.

## Approach 2: Dijkstra's Algorithm with Lazy Deletion (Optimal)

```kotlin
class NetworkDelayTime {
    data class State(val time: Int, val node: Int)

    /**
     * @param times directed [u, v, weight] edges
     * @param n     node count (1-indexed)
     * @param k     source node
     * @return      time for all nodes to receive the signal, or -1
     */
    fun networkDelayTime(times: Array<IntArray>, n: Int, k: Int): Int {
        val adj = times.groupBy({ it[0] }, { it[1] to it[2] })

        val dists = IntArray(n + 1) { Int.MAX_VALUE }.apply { this[k] = 0 }
        val pq = PriorityQueue<State>(compareBy { it.time })
        pq.add(State(0, k))

        var maxDelay = 0
        var visitedCount = 0

        while (pq.isNotEmpty()) {
            val (time, u) = pq.poll()

            if (time > dists[u]) continue        // stale entry: a better path was found

            visitedCount++
            maxDelay = maxOf(maxDelay, time)     // this node is settled at its final time

            adj[u]?.forEach { (v, weight) ->
                val newTime = dists[u] + weight
                if (newTime < dists[v]) {        // relaxation
                    dists[v] = newTime
                    pq.add(State(newTime, v))
                }
            }
        }
        return if (visitedCount == n) maxDelay else -1
    }
}
```

```java
import java.util.*;

public class NetworkDelayTime {
    /**
     * @param times directed [u, v, weight] edges
     * @param n     node count (1-indexed)
     * @param k     source node
     * @return      time for all nodes to receive the signal, or -1
     */
    public int networkDelayTime(int[][] times, int n, int k) {
        List<int[]>[] adj = new List[n + 1];

        for (int i = 1; i <= n; i++) adj[i] = new ArrayList<>();
        for (int[] t : times) adj[t[0]].add(new int[]{t[1], t[2]});

        int[] dist = new int[n + 1];
        Arrays.fill(dist, Integer.MAX_VALUE);
        dist[k] = 0;

        PriorityQueue<int[]> pq = new PriorityQueue<>(Comparator.comparingInt(a -> a[0]));
        pq.offer(new int[]{0, k});

        int visited = 0, maxDelay = 0;

        while (!pq.isEmpty()) {
            int[] top = pq.poll();
            int time = top[0], u = top[1];

            if (time > dist[u]) continue;        // stale entry

            visited++;
            maxDelay = Math.max(maxDelay, time);

            for (int[] e : adj[u]) {
                int v = e[0], w = e[1];
                if (dist[u] + w < dist[v]) {     // relaxation
                    dist[v] = dist[u] + w;
                    pq.offer(new int[]{dist[v], v});
                }
            }
        }

        return visited == n ? maxDelay : -1;
    }
}
```

```cpp
#include <queue>
#include <vector>
#include <climits>

class NetworkDelayTime {
public:
    /**
     * @param times directed [u, v, weight] edges
     * @param n     node count (1-indexed)
     * @param k     source node
     * @return      time for all nodes to receive the signal, or -1
     */
    int networkDelayTime(std::vector<std::vector<int>>& times, int n, int k) {
        std::vector<std::vector<std::pair<int,int>>> adj(n + 1);

        for (auto& t : times) adj[t[0]].push_back({t[1], t[2]});

        std::vector<int> dist(n + 1, INT_MAX);
        dist[k] = 0;

        auto cmp = [](auto& a, auto& b) { return a.first > b.first; };
        std::priority_queue<std::pair<int,int>, std::vector<std::pair<int,int>>, decltype(cmp)> pq(cmp);
        pq.push({0, k});

        int visited = 0, maxDelay = 0;

        while (!pq.empty()) {
            auto [time, u] = pq.top(); pq.pop();

            if (time > dist[u]) continue;        // stale entry

            visited++;
            maxDelay = std::max(maxDelay, time);

            for (auto& [v, w] : adj[u]) {
                if (dist[u] + w < dist[v]) {     // relaxation
                    dist[v] = dist[u] + w;
                    pq.push({dist[v], v});
                }
            }
        }

        return visited == n ? maxDelay : -1;
    }
};
```

```python
import heapq

def network_delay_time(times: list[list[int]], n: int, k: int) -> int:
    """
    @param times: directed [u, v, weight] edges
    @param n:     node count (1-indexed)
    @param k:     source node
    @return:      time for all nodes to receive the signal, or -1
    """
    adj = {}

    for u, v, w in times:
        adj.setdefault(u, []).append((v, w))

    dist = {i: float("inf") for i in range(1, n + 1)}
    dist[k] = 0
    pq = [(0, k)]

    visited = 0
    max_delay = 0

    while pq:
        time, u = heapq.heappop(pq)

        if time > dist[u]:
            continue                        # stale entry

        visited += 1
        max_delay = max(max_delay, time)

        for v, w in adj.get(u, []):
            if dist[u] + w < dist[v]:       # relaxation
                dist[v] = dist[u] + w
                heapq.heappush(pq, (dist[v], v))

    return max_delay if visited == n else -1
```

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    /// @param times directed [u, v, weight] edges
    /// @param n     node count (1-indexed)
    /// @param k     source node
    /// @return      time for all nodes to receive the signal, or -1
    pub fn network_delay_time(times: Vec<Vec<i32>>, n: i32, k: i32) -> i32 {
        let mut adj: HashMap<i32, Vec<(i32, i32)>> = HashMap::new();

        for t in &times { adj.entry(t[0]).or_default().push((t[1], t[2])); }

        let mut dist: HashMap<i32, i32> = (1..=n).map(|i| (i, i32::MAX)).collect();
        dist.insert(k, 0);
        let mut pq = BinaryHeap::new();
        pq.push((Reverse(0), k));

        let (mut visited, mut max_delay) = (0, 0);

        while let Some((Reverse(time), u)) = pq.pop() {
            if time > dist[&u] { continue; }        // stale entry

            visited += 1;
            max_delay = max_delay.max(time);

            if let Some(edges) = adj.get(&u) {
                for &(v, w) in edges {
                    if dist[&u] + w < dist[&v] {    // relaxation
                        dist.insert(v, dist[&u] + w);
                        pq.push((Reverse(dist[&u] + w), v));
                    }
                }
            }
        }
        if visited == n { max_delay } else { -1 }
    }
}
```

## Dry Run

**Input:** `times = [[2,1,1],[2,3,1],[3,4,1]]`, `n = 4`, `k = 2`.

```
adj:   2 -> [(1, 1), (3, 1)],  3 -> [(4, 1)]
init:  dists = [_, INF, 0, INF, INF]   pq = [(0, 2)]   visited = 0   maxDelay = 0

step 1: pop (0, 2) -> settle node 2    visited = 1   maxDelay = 0
        relax 2->1: 0 + 1 < INF -> dists[1] = 1, push (1, 1)
        relax 2->3: 0 + 1 < INF -> dists[3] = 1, push (1, 3)
        pq = [(1, 1), (1, 3)]

step 2: pop (1, 1) -> settle node 1    visited = 2   maxDelay = 1
        no outgoing edges
        pq = [(1, 3)]

step 3: pop (1, 3) -> settle node 3    visited = 3   maxDelay = 1
        relax 3->4: 1 + 1 < INF -> dists[4] = 2, push (2, 4)
        pq = [(2, 4)]

step 4: pop (2, 4) -> settle node 4    visited = 4   maxDelay = 2
        no outgoing edges
        pq = []

visited == n (4 == 4) -> return maxDelay = 2
```

Under parallel propagation, nodes `1` and `3` both receive the signal at `1` ms, and node `4` receives it at `2` ms. The variable `maxDelay` records the final settlement time across all reachable nodes. Although no stale entries are encountered in this example, the stale-entry check bounds the number of edge-relaxation loops to at most one per vertex on general graphs with multiple relaxations.

## Complexity

Let $V = n$ denote the number of nodes and $E = |\text{times}|$ denote the number of directed edges.

**Time.** At most $E$ edge relaxations push entries into the priority queue, each taking $O(\log V)$ time:

$$
T(V, E) = O(E \log V)
$$

Each successful relaxation pushes one `(newTime, v)` entry onto the binary min-heap, and stale entries are discarded in $O(1)$ time upon extraction without re-scanning `adj[u]`.

**Space.** Storing the distance table and the priority queue (plus the adjacency list of size $O(V + E)$) requires $O(V)$ auxiliary distance state:

$$
S(V) = O(V)
$$

The `dists` array allocates one slot per node, while the adjacency list and any duplicate heap entries occupy up to $O(V + E)$ total memory.

## Variants & Follow-Ups

- **Cheapest Flights With K Stops** ([6.5](cheapest-flights-with-k-stops.md)): Shortest-path search augmented with a stop-count dimension (`dist[u][k]`).
- **Path With Maximum Probability** (`probability/PathWithMaximumProbability.kt`): Dijkstra's algorithm maximizing path probability (equivalently minimizing negative log-probabilities).
- **Bellman-Ford algorithm** ([17.8](../ch17-advanced-graphs/bellman-ford.md)): A relaxation-based alternative that supports negative edge weights and detects negative cycles.
- **Correctness question:** *Why cannot unweighted BFS solve this problem?* Unweighted BFS minimizes hop count rather than total weight; a 1-hop path of weight `100` ms is worse than a 3-hop path of total weight `3` ms. Ordering the frontier by cumulative weight in a min-heap ensures that each vertex is settled in non-decreasing distance order, making its first settlement final when all weights are non-negative.
