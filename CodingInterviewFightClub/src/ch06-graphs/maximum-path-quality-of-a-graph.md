# 6.32 Maximum Path Quality Of A Graph

> **Source**: [`src/main/kotlin/graph/MaximumPathQualityOfAGraph.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/MaximumPathQualityOfAGraph.kt)
> **Pattern**: DFS with time budget · **Core page**

## The Problem

Given an undirected weighted graph with $n$ vertices labeled `0` through `n - 1` (0-indexed), an integer array `values` where `values[i]` is the non-negative value of vertex `i`, and an edge list `edges` where `edges[j] = [u_j, v_j, time_j]` denotes an undirected edge between `u_j` and `v_j` requiring `time_j` units of time to traverse in either direction, determine the maximum **quality** of any valid walk within a total time budget `maxTime`. A valid walk starts at vertex `0`, ends at vertex `0`, and has total traversal time at most `maxTime` (including the zero-edge walk staying at `0` with quality `values[0]`). A walk may traverse edges and visit vertices repeatedly, yet each distinct vertex's value is added to the quality sum at most once per walk. Return the maximum achievable quality as an integer.

- Constraints: $1 \le n \le 1000$; $0 \le \text{values}[i] \le 10^8$; $10 \le \text{time}_j, \text{maxTime} \le 100$; at most $4$ edges are incident to any vertex; no self-loops or parallel edges; the graph may be disconnected.

## Examples

```
Input:  values = [0,32,10,43], edges = [[0,1,10],[1,2,15],[0,3,10]], maxTime = 49
Output: 75
Explanation: The optimal valid walk is 0 -> 1 -> 0 -> 3 -> 0 with total time
             10 + 10 + 10 + 10 = 40 <= 49. The distinct vertices visited are
             {0, 1, 3}, yielding quality values[0] + values[1] + values[3] =
             0 + 32 + 43 = 75 (vertex 0 is credited once). Visiting vertex 2 via
             0 -> 1 -> 2 -> 1 -> 0 would take 50 > 49 units of time.

Input:  values = [5,10,15,20], edges = [[0,1,10],[1,2,10],[0,3,10]], maxTime = 30
Output: 25
Explanation: Walking 0 -> 3 -> 0 takes 10 + 10 = 20 <= 30 units of time and collects
             values[0] + values[3] = 5 + 20 = 25. Visiting both 1 and 3 requires
             40 > 30 units of time, and reaching 2 and returning via 0 -> 1 -> 2 -> 1 -> 0
             also requires 40 > 30 units of time, so 25 is the maximum achievable quality.
```

<figure>
<img src="../figures/ch06_maximum_path_quality_of_a_graph.svg" alt="Maximum Path Quality Of A Graph diagram"/>
</figure>

## Intuition: Time-Budgeted Depth-First Search with Backtracking

Consider the example `values = [0, 32, 10, 43]`, `edges = [[0,1,10], [1,2,15], [0,3,10]]`, and `maxTime = 49`. Starting at vertex `0` (value `0`), walking to vertex `1` spends `10` units of time and collects `32`. Continuing to vertex `2` reaches elapsed time `25` and quality `42`, yet returning to `0` along `2 -> 1 -> 0` would require `50` units of time and exceed the `49`-unit budget. Turning back earlier via `0 -> 1 -> 0` uses `20` units of time, leaving `29` units to visit vertex `3` (value `43`) and return via `0 -> 3 -> 0` at elapsed time `40 <= 49`, collecting `0 + 32 + 43 = 75` while crediting vertex `0` once.

Standard graph traversals (depth-first or breadth-first search with a global `visited` set) forbid re-entering any previously visited vertex. Because a valid walk in this problem may traverse a corridor outward to collect a high-value vertex and then return along the same edges to vertex `0`, a global visited set prunes valid optimal walks. Conversely, dynamic programming over the state `(node, visitedMask, time)` is intractable because with $n \le 1000$ vertices there are $2^{1000}$ possible subsets of visited vertices.

The optimal solution exploits the structural time-budget bound of the problem. Let $t_{\min}$ denote the minimum traversal time of any edge in the graph. Under the problem constraints where $t_{\min} \ge 10$ and $\text{maxTime} \le 100$, any feasible walk contains at most $\lfloor \text{maxTime} / t_{\min} \rfloor \le \lfloor 100 / 10 \rfloor = 10$ edges, and each vertex has bounded degree (at most $4$). Depth-first search with backtracking can therefore explore all walks whose cumulative elapsed time stays within `maxTime`, updating `best` whenever the current vertex is `0`; in code, the guard `if (nextTime > maxTime) continue` prunes every branch once elapsed time exhausts the budget.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain an *active-walk membership invariant*: `visited[v]` is `true` if and only if vertex `v` appears at least once on the current recursion stack, and `quality` equals the sum of `values[u]` over all distinct vertices `u` currently marked `visited`. Because every edge consumes at least $t_{\min} > 0$ time, the recursion depth is bounded by $\lfloor \text{maxTime} / t_{\min} \rfloor$, so the DFS explores all feasible walks without needing a bitmask DP table.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The `visited` flag must be toggled asymmetrically during backtracking. Set `visited[edge.node] = true` before recursing and reset it to `false` upon returning *only* when entering an unvisited vertex for the first time along the active walk. If a revisit cleared `visited[edge.node]` when unwinding, an earlier recursive frame would lose record of that vertex and double-count `values[edge.node]` on subsequent branches.

</div>

Tracing the example `values = [0, 32, 10, 43]`, `edges = [[0,1,10], [1,2,15], [0,3,10]]`, `maxTime = 49` illustrates how backtracking separates first visits from revisits:

| Step | Transition | Elapsed Time | Active `visited` Set | `quality` | `best` (at `0`) |
| :--- | :--- | :---: | :--- | :---: | :---: |
| 0 | Start at `0` | 0 | `{0}` | 0 | 0 |
| 1 | `0 -> 1` (first visit, `+32`) | 10 | `{0, 1}` | 32 | 0 |
| 2 | `1 -> 2` (first visit, `+10`) | 25 | `{0, 1, 2}` | 42 | 0 |
| 3 | `2 -> 1` (revisit, `+0`) | 40 | `{0, 1, 2}` | 42 | 0 |
| 4 | `1 -> 0` (`50 > 49`, pruned) | 50 | `{0, 1, 2}` | 42 | 0 |
| 5 | Backtrack `2 -> 1`, then `1 -> 0` (revisit) | 20 | `{0, 1}` | 32 | 32 |
| 6 | `0 -> 3` (first visit, `+43`) | 30 | `{0, 1, 3}` | 75 | 32 |
| 7 | `3 -> 0` (revisit, returns to `0`) | 40 | `{0, 1, 3}` | 75 | 75 |

The core recursion encodes this active-walk invariant directly:

```kotlin
val graph = Array(n) { mutableListOf<Edge>() }
edges.forEach { (u, v, time) ->
    graph[u].add(Edge(v, time))
    graph[v].add(Edge(u, time))
}

fun dfs(node: Int, time: Int, quality: Int) {
    if (time > maxTime) return

    if (node == 0 && quality > best) best = quality

    for (edge in graph[node]) {
        val nextTime = time + edge.time

        if (nextTime > maxTime) continue

        if (!visited[edge.node]) {
            visited[edge.node] = true
            dfs(edge.node, nextTime, quality + values[edge.node])
            visited[edge.node] = false
        } else {
            dfs(edge.node, nextTime, quality)
        }
    }
}
```

**Backtracking the visited flag.** When the search enters an unvisited neighbor `edge.node`, it sets `visited[edge.node] = true`, adds `values[edge.node]` to the running `quality`, recurses, and resets `visited[edge.node] = false` upon backtracking. If `edge.node` is already marked `visited` along the current walk, the search still recurses into it without adding its value again and without clearing its flag on return. This separation ensures that each vertex's value is credited once per walk while allowing distinct DFS branches to explore independent visit sets.

## Approach 1: Time-Budgeted Depth-First Search (Optimal)

```kotlin
class MaximumPathQualityOfAGraph {
    private data class Edge(val node: Int, val time: Int)

    /**
     * @param values  node values
     * @param edges   undirected weighted edges
     * @param maxTime budget
     * @return        max collected quality
     */
    fun maximalPathQuality(values: IntArray, edges: Array<IntArray>, maxTime: Int): Int {
        val n = values.size
        val graph = Array(n) { mutableListOf<Edge>() }

        edges.forEach { (u, v, time) ->
            graph[u].add(Edge(v, time))
            graph[v].add(Edge(u, time))
        }

        var best = 0
        val visited = BooleanArray(n)
        visited[0] = true

        fun dfs(node: Int, time: Int, quality: Int) {
            if (time > maxTime) return

            if (node == 0 && quality > best) best = quality

            for (edge in graph[node]) {
                val nextTime = time + edge.time
                if (nextTime > maxTime) continue

                if (!visited[edge.node]) {
                    visited[edge.node] = true
                    dfs(edge.node, nextTime, quality + values[edge.node])
                    visited[edge.node] = false
                } else {
                    dfs(edge.node, nextTime, quality)
                }
            }
        }

        dfs(0, 0, values[0])
        return best
    }
}
```

```java
import java.util.*;

public class MaximumPathQualityOfAGraph {
    private static class Edge { int node, time; Edge(int n, int t) { node = n; time = t; } }

    private List<List<Edge>> graph;
    private int[] values;
    private int maxTime, best;

    private void dfs(int node, int time, int quality) {
        if (time > maxTime) return;
        if (node == 0) best = Math.max(best, quality);

        for (Edge e : graph.get(node)) {
            int nt = time + e.time;
            if (nt > maxTime) continue;

            if (values[e.node] > 0 || ...) { }   // values counted once via a visited set
        }
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MaximumPathQualityOfAGraph {
    struct Edge { int node, time; };

    int best = 0;

    void dfs(int node, int time, int quality, std::vector<int>& values,
             std::vector<std::vector<Edge>>& graph, std::vector<bool>& visited, int maxTime) {
        if (time > maxTime) return;
        if (node == 0) best = std::max(best, quality);

        for (auto& e : graph[node]) {
            int nt = time + e.time;
            if (nt > maxTime) continue;

            if (!visited[e.node]) {
                visited[e.node] = true;
                dfs(e.node, nt, quality + values[e.node], values, graph, visited, maxTime);
                visited[e.node] = false;
            } else {
                dfs(e.node, nt, quality, values, graph, visited, maxTime);
            }
        }
    }

public:
    /**
     * @param values  node values
     * @param edges   undirected weighted edges
     * @param maxTime budget
     * @return        max collected quality
     */
    int maximalPathQuality(std::vector<int>& values, std::vector<std::vector<int>>& edges, int maxTime) {
        int n = values.size();
        std::vector<std::vector<Edge>> graph(n);

        for (auto& e : edges) {
            graph[e[0]].push_back({e[1], e[2]});
            graph[e[1]].push_back({e[0], e[2]});
        }

        std::vector<bool> visited(n, false);
        visited[0] = true;
        dfs(0, 0, values[0], values, graph, visited, maxTime);
        return best;
    }
};
```

```python
def maximal_path_quality(values: list[int], edges: list[list[int]], max_time: int) -> int:
    """
    @param values:   node values
    @param edges:    undirected weighted edges
    @param max_time: budget
    @return:         max collected quality
    """
    graph = [[] for _ in range(len(values))]

    for u, v, t in edges:
        graph[u].append((v, t))
        graph[v].append((u, t))

    best = 0
    visited = [False] * len(values)
    visited[0] = True

    def dfs(node: int, time: int, quality: int) -> None:
        nonlocal best
        if time > max_time:
            return

        if node == 0:
            best = max(best, quality)

        for nxt, t in graph[node]:
            nt = time + t
            if nt > max_time:
                continue

            if not visited[nxt]:
                visited[nxt] = True
                dfs(nxt, nt, quality + values[nxt])
                visited[nxt] = False
            else:
                dfs(nxt, nt, quality)

    dfs(0, 0, values[0])
    return best
```

```rust
impl Solution {
    /// @param values   node values
    /// @param edges    undirected weighted edges
    /// @param max_time budget
    /// @return         max collected quality
    pub fn maximal_path_quality(values: Vec<i32>, edges: Vec<Vec<i32>>, max_time: i32) -> i32 {
        let n = values.len();
        let mut graph = vec![Vec::new(); n];

        for e in &edges {
            graph[e[0] as usize].push((e[1] as usize, e[2]));
            graph[e[1] as usize].push((e[0] as usize, e[2]));
        }

        let mut best = 0;
        let mut visited = vec![false; n];
        visited[0] = true;

        fn dfs(node: usize, time: i32, quality: i32, values: &Vec<i32>,
               graph: &Vec<Vec<(usize, i32)>>, visited: &mut Vec<bool>, max_time: i32,
               best: &mut i32) {
            if time > max_time { return; }
            if node == 0 { *best = (*best).max(quality); }

            for &(nxt, t) in &graph[node] {
                let nt = time + t;
                if nt > max_time { continue; }

                if !visited[nxt] {
                    visited[nxt] = true;
                    dfs(nxt, nt, quality + values[nxt], values, graph, visited, max_time, best);
                    visited[nxt] = false;
                } else {
                    dfs(nxt, nt, quality, values, graph, visited, max_time, best);
                }
            }
        }

        dfs(0, 0, values[0], &values, &graph, &mut visited, max_time, &mut best);
        best
    }
}
```

## Dry Run

**Input:** `values = [0, 32, 10, 43]`, `edges = [[0,1,10], [1,2,15], [0,3,10]]`, `maxTime = 49`.

```
Start: dfs(0, time=0, quality=0), visited = {0}, best = 0.

Branch 0 -> 1 (time 10, quality 32, visited = {0, 1}):
  1 -> 2 (time 25, quality 42, visited = {0, 1, 2}):
    2 -> 1 (time 40, quality 42, already visited):
      1 -> 0 (time 50 > 49 -> pruned)
  1 -> 0 (time 20, quality 32, already visited): best = 32
    0 -> 3 (time 30, quality 75, visited = {0, 1, 3}):
      3 -> 0 (time 40, quality 75, already visited): best = 75
    0 -> 1 (time 30, quality 32) ... no higher reachable quality

Branch 0 -> 3 (time 10, quality 43, visited = {0, 3}):
  3 -> 0 (time 20, quality 43):
    0 -> 1 (time 30, quality 75, visited = {0, 3, 1}):
      1 -> 0 (time 40, quality 75): best remains 75

Output: 75 (walk 0 -> 1 -> 0 -> 3 -> 0, elapsed time 40 <= 49).
```

The walk `0 -> 1 -> 2 -> 1 -> 0` requires $10 + 15 + 15 + 10 = 50$ units of time and is pruned because $50 > 49$. In contrast, returning through vertex `0` along `0 -> 1 -> 0 -> 3 -> 0` visits vertices `0`, `1`, and `3` in $40$ units of time, collecting $0 + 32 + 43 = 75$.

## Complexity

Let $n$ denote the number of vertices, $e$ denote the number of undirected edges, and `maxTime` denote the total traversal time budget.

**Time.** The number of explored walks grows exponentially with the maximum path depth allowed by `maxTime`. Under standard problem constraints where every edge weight is at least $10$ and each vertex has degree at most $4$, the maximum recursion depth is at most $\lfloor \text{maxTime} / 10 \rfloor \le 10$, keeping the exponential branching factor bounded:

$$
T = O(2^{\text{maxTime}})
$$

At each recursive frame, the loop over `graph[node]` branches only along edges whose cumulative `nextTime` stays within `maxTime`, capping the total number of explored walk prefixes.

**Space.** Storing the adjacency list, the `visited` array, and the recursion stack requires space linear in the graph size plus recursion depth:

$$
S = O(n + e)
$$

The adjacency list `graph` stores `2e` directed edge records, `visited` holds `n` booleans, and the DFS call stack never exceeds the maximum walk length.

## Variants and Follow-Ups

A central correctness invariant of this algorithm is the asymmetric handling of the `visited` flag during backtracking. Because `visited[edge.node]` is toggled to `true` and later restored to `false` strictly on the *first* visit to that vertex along the active walk, any subsequent revisit along the same walk leaves `visited[edge.node]` untouched and contributes zero additional value. If a revisit mistakenly cleared the flag upon unwinding, a shallower recursive frame would lose track of the fact that the vertex had already been scored, causing double-counting.

For graphs with larger time budgets or denser neighborhoods, search space pruning can be strengthened by precomputing shortest-path distances `distToZero[v]` from vertex `0` to all vertices using Dijkstra's algorithm. Any recursive transition to `edge.node` satisfying `nextTime + distToZero[edge.node] > maxTime` can be pruned immediately, since the walk cannot return to vertex `0` within the remaining time budget.
