# Calculate Graph Diameter

> **Source:** [`src/main/kotlin/graph/CalculateGraphDiameter.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/CalculateGraphDiameter.kt)
> **Pattern:** all-pairs unweighted BFS eccentricity · **Core page**

## The Problem

Given an undirected unweighted graph $G = (V, E)$ represented as an adjacency map from each vertex $u \in V$ to its list of neighbors, compute the **diameter** of $G$: the maximum shortest-path distance over all reachable pairs of vertices $(u, v)$.

Formally, letting $\delta(u, v)$ denote the minimum number of edges on a path from $u$ to $v$:

$$
\operatorname{ecc}(u) = \max_{v \in R(u)} \delta(u, v), \qquad \operatorname{diam}(G) = \max_{u \in V} \operatorname{ecc}(u)
$$

where $R(u)$ is the set of vertices reachable from $u$, and $\operatorname{diam}(G) = 0$ when $V$ is empty or contains no edges.

- Constraints: $0 \le |V| \le 5000$; $0 \le |E| \le 10^4$; unweighted undirected edges.

## Examples

```
Input:  graph = {0: [1], 1: [0, 2], 2: [1, 3], 3: [2]}
Output: 3
Explanation: Path 0 - 1 - 2 - 3 has length 3; eccentricities are [3, 2, 2, 3].

Input:  graph = {0: [1, 2], 1: [0, 2], 2: [0, 1]}
Output: 1
Explanation: Every pair of distinct vertices in the triangle is at distance 1.
```

<figure>
<img src="../figures/ch06_calculate_graph_diameter.svg" alt="Calculate Graph Diameter diagram"/>
</figure>

## Intuition: Eccentricity as Single-Source BFS Depth

Consider the four-vertex path `0 - 1 - 2 - 3`. Running BFS from vertex `1` visits `0` and `2` at distance `1`, then `3` at distance `2`, giving eccentricity `ecc(1) = 2`. Running BFS from vertex `0` visits `1` at distance `1`, `2` at distance `2`, and `3` at distance `3`, giving `ecc(0) = 3`. Across all four starting vertices, the eccentricities are `[3, 2, 2, 3]`, and their maximum is the diameter `3`.

### Why Baseline Approaches Fail

Floyd-Warshall computes all-pairs shortest paths via three nested loops over all $|V|$ vertices, requiring $\Theta(|V|^3)$ time and $\Theta(|V|^2)$ space. On sparse graphs where $|E| = O(|V|)$, $\Theta(|V|^3)$ wastes cubic work checking absent edges. Conversely, the two-BFS trick (pick an arbitrary vertex, find a farthest vertex $a$, then run BFS from $a$) is provably exact on **trees**, yet fails on general graphs with cycles: on a graph formed by attaching a short tail to a cycle, the first BFS can land on a cycle vertex whose farthest neighbor is shorter than the true diameter.

### Structural Invariant

In an unweighted graph, BFS from a fixed source $s \in V$ computes $\delta(s, v)$ for every reachable vertex $v \in R(s)$ in $O(|V| + |E|)$ time. The maximum distance recorded in `distances` equals $\operatorname{ecc}(s)$. Iterating $s$ over every vertex in $V$ evaluates $\max_{s \in V} \operatorname{ecc}(s)$, which by definition equals $\operatorname{diam}(G)$.

<div class="callout keyidea">
<span class="label">Key idea</span>

For general unweighted graphs with cycles, running one BFS per vertex computes all-pairs shortest paths in $O(|V|(|V| + |E|))$ time and $O(|V|)$ working space, beating Floyd-Warshall's $O(|V|^3)$ time whenever $|E| = o(|V|^2)$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

When discovering an unvisited neighbor `it` during BFS, both `distances[it] = distances[u] + 1` and `queue.addLast(it)` are mandatory. The original Kotlin file below omits `queue.addLast(it)` inside the `if (it !in distances)` block, which would restrict BFS to distance-1 neighbors; the Java, C++, Python, and Rust implementations include the enqueue step so multi-hop shortest paths are explored accurately.

</div>

### Intermediate State Progression

Tracing `graph = {0: [1], 1: [0, 2], 2: [1, 3], 3: [2]}`:

| Source `startNode` | BFS `distances` Map | Eccentricity `ecc(startNode)` | `maxNodePairDistance` |
|---|---|---|---|
| `0` | `{0:0, 1:1, 2:2, 3:3}` | `3` | `3` |
| `1` | `{1:0, 0:1, 2:1, 3:2}` | `2` | `3` |
| `2` | `{2:0, 1:1, 3:1, 0:2}` | `2` | `3` |
| `3` | `{3:0, 2:1, 1:2, 0:3}` | `3` | `3` |

## Approach 1: Floyd-Warshall All-Pairs Shortest Paths ($O(|V|^3)$)

Initialize a $|V| \times |V|$ matrix with `0` on the diagonal, `1` for each edge, and $\infty$ elsewhere. Relax every triple $(k, i, j)$ via `dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])`, then take the maximum finite entry. This requires $\Theta(|V|^3)$ time and $\Theta(|V|^2)$ memory regardless of edge density.

## Approach 2: All-Sources BFS Eccentricity (Reference Implementation, Optimal for General Sparse Graphs)

```kotlin
typealias Graphite = MutableMap<Int, List<Int>>

class GraphDiameter {
    fun computeGraphDiameter(graph: Graphite): Int {
        graph ?: return 0

        fun bfsShortestPath(startNode: Int): Map<Int, Int> {
            val distances = mutableMapOf<Int, Int>().apply { this[startNode] = 0 }
            val queue = ArrayDeque<Int>().apply { addFirst(startNode) }

            while (queue.isNotEmpty()) {
                val u = queue.removeFirst()
                graph[u]?.forEach {
                    if (it !in distances) {
                        distances[it] = (( distances[u]?:0 ) + 1)
                    }
                }
            }

            return distances
        }


        var maxNodePairDistance = 0
        for (startNode in graph.keys) {
            // Reset maxNodePairDistance to 0
            val distances = bfsShortestPath(startNode)
            // Find the eccentricity of startNode ( Maximum distance in this BFS run )
            val eccentricity = distances.values.maxOrNull() ?: 0
            maxNodePairDistance = maxOf(maxNodePairDistance, eccentricity)

        }
        return maxNodePairDistance

    }
}
```

```java
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Queue;

public class GraphDiameter {
    public int computeGraphDiameter(Map<Integer, List<Integer>> graph) {
        if (graph == null || graph.isEmpty()) {
            return 0;
        }

        int diameter = 0;

        for (int startNode : graph.keySet()) {
            diameter = Math.max(diameter, bfsEccentricity(graph, startNode));
        }

        return diameter;
    }

    private int bfsEccentricity(Map<Integer, List<Integer>> graph, int startNode) {
        Map<Integer, Integer> distances = new HashMap<>();
        Queue<Integer> queue = new ArrayDeque<>();
        distances.put(startNode, 0);
        queue.offer(startNode);

        int maxDist = 0;

        while (!queue.isEmpty()) {
            int u = queue.poll();
            int distU = distances.get(u);

            List<Integer> neighbors = graph.get(u);
            if (neighbors == null) {
                continue;
            }

            for (int v : neighbors) {
                if (!distances.containsKey(v)) {
                    int nextDist = distU + 1;
                    distances.put(v, nextDist);
                    maxDist = Math.max(maxDist, nextDist);
                    queue.offer(v);
                }
            }
        }

        return maxDist;
    }
}
```

```cpp
#include <algorithm>
#include <queue>
#include <unordered_map>
#include <vector>

class GraphDiameter {
public:
    int computeGraphDiameter(const std::unordered_map<int, std::vector<int>>& graph) {
        if (graph.empty()) {
            return 0;
        }

        auto bfsEccentricity = [&](int startNode) -> int {
            std::unordered_map<int, int> distances;
            std::queue<int> q;
            distances[startNode] = 0;
            q.push(startNode);

            int maxDist = 0;

            while (!q.empty()) {
                int u = q.front();
                q.pop();
                int distU = distances[u];

                auto it = graph.find(u);
                if (it == graph.end()) {
                    continue;
                }

                for (int v : it->second) {
                    if (distances.find(v) == distances.end()) {
                        int nextDist = distU + 1;
                        distances[v] = nextDist;
                        maxDist = std::max(maxDist, nextDist);
                        q.push(v);
                    }
                }
            }

            return maxDist;
        };

        int diameter = 0;

        for (const auto& [startNode, _] : graph) {
            diameter = std::max(diameter, bfsEccentricity(startNode));
        }

        return diameter;
    }
};
```

```python
from collections import deque

def compute_graph_diameter(graph: dict[int, list[int]]) -> int:
    if not graph:
        return 0

    def bfs_eccentricity(start: int) -> int:
        distances = {start: 0}
        queue: deque[int] = deque([start])
        max_dist = 0

        while queue:
            u = queue.popleft()
            dist_u = distances[u]

            for v in graph.get(u, ()):
                if v not in distances:
                    next_dist = dist_u + 1
                    distances[v] = next_dist
                    max_dist = max(max_dist, next_dist)
                    queue.append(v)

        return max_dist

    return max(bfs_eccentricity(node) for node in graph)
```

```rust
use std::collections::{HashMap, VecDeque};

pub fn compute_graph_diameter(graph: &HashMap<i32, Vec<i32>>) -> i32 {
    if graph.is_empty() {
        return 0;
    }

    let mut diameter = 0;

    for &start_node in graph.keys() {
        let mut distances = HashMap::new();
        let mut queue = VecDeque::new();

        distances.insert(start_node, 0);
        queue.push_back(start_node);

        let mut max_dist = 0;

        while let Some(u) = queue.pop_front() {
            let Some(&dist_u) = distances.get(&u) else {
                continue;
            };
            let Some(neighbors) = graph.get(&u) else {
                continue;
            };

            for &v in neighbors {
                if distances.contains_key(&v) {
                    continue;
                }

                let next_dist = dist_u + 1;
                distances.insert(v, next_dist);
                max_dist = max_dist.max(next_dist);
                queue.push_back(v);
            }
        }

        diameter = diameter.max(max_dist);
    }

    diameter
}
```

## Dry Run

**Input:** `graph = {0: [1], 1: [0, 2], 2: [1, 3], 3: [2]}`.

```
BFS(0): q=[0] -> visit 1(d=1) -> visit 2(d=2) -> visit 3(d=3) -> ecc(0) = 3, diameter = 3
BFS(1): q=[1] -> visit 0(d=1), 2(d=1) -> visit 3(d=2)         -> ecc(1) = 2, diameter = 3
BFS(2): q=[2] -> visit 1(d=1), 3(d=1) -> visit 0(d=2)         -> ecc(2) = 2, diameter = 3
BFS(3): q=[3] -> visit 2(d=1) -> visit 1(d=2) -> visit 0(d=3) -> ecc(3) = 3, diameter = 3
return 3
```

## Complexity

**Time.** Let $V = |V|$ and $E = |E|$. Each BFS visits every reachable vertex and edge at most once in $O(V + E)$ time. Running BFS from each of the $V$ vertices gives:

$$
T(V, E) = O\bigl(V \cdot (V + E)\bigr)
$$

**Space.** Each BFS allocates a `distances` map and a FIFO queue holding at most $V$ vertices, which are reclaimed between runs:

$$
S(V) = O(V)
$$

## Variants and Follow-Ups

- **Tree Diameter (Two-BFS Algorithm):** When $G$ is guaranteed to be acyclic and connected, two BFS passes (first from any vertex $s$ to find a farthest vertex $a$, then from $a$ to find the farthest vertex $b$) compute the exact diameter in $O(V)$ time.
- **Weighted Graph Diameter:** Replace each unweighted BFS with Dijkstra's algorithm for non-negative edge weights in $O(V \cdot (V + E) \log V)$ time, or Johnson's algorithm when negative edge weights exist without negative cycles.
- **Disconnected Graphs:** Under the standard convention, the diameter of a disconnected graph is $\infty$; the implementation above returns the maximum finite shortest-path distance across all connected components.
