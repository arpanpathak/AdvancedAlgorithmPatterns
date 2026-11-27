# Valid Arrangement of Pairs

> **Source:** [`src/main/kotlin/graph/euler/circuit/path/ValidArrangementOfPairs.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/euler/circuit/path/ValidArrangementOfPairs.kt)
> **Pattern:** Hierholzer's algorithm for directed Eulerian path · **Core page**

## The Problem

Given a 0-indexed 2D integer array `pairs` where `pairs[i] = [start_i, end_i]`, return any valid rearrangement of `pairs` such that for every index $i$ with $1 \le i < \text{pairs.length}$:

$$
\text{pairs}[i - 1][1] = \text{pairs}[i][0]
$$

Every input is guaranteed to admit at least one valid arrangement.

- Constraints: $1 \le \text{pairs.length} \le 10^5$; $0 \le \text{start}_i, \text{end}_i \le 10^9$; no two pairs are identical.

## Examples

```
Input:  pairs = [[5,1],[4,5],[11,9],[9,4]]
Output: [[11,9],[9,4],[4,5],[5,1]]
Explanation: 11 -> 9 -> 4 -> 5 -> 1 chains every pair endpoint to the next start.

Input:  pairs = [[1,3],[3,2],[2,1]]
Output: [[1,3],[3,2],[2,1]]
Explanation: The graph is a directed Eulerian circuit; any vertex may start the tour.
```

<figure>
<img src="../figures/ch17_valid_arrangement_of_pairs.svg" alt="Valid Arrangement of Pairs diagram"/>
</figure>

## Intuition: Chaining Every Directed Edge Exactly Once

Treat each pair `[u, v]` as a directed edge $u \to v$ in a directed graph $G = (V, E)$. A valid arrangement of all $m = |E|$ pairs is a walk that traverses every directed edge **exactly once**, which is the exact definition of a **directed Eulerian path** (or circuit).

Consider `pairs = [[5,1],[4,5],[11,9],[9,4]]`. Computing `deg(v) = outDegree(v) - inDegree(v)` gives `deg(11) = +1`, `deg(9) = 0`, `deg(4) = 0`, `deg(5) = 0`, `deg(1) = -1`. Because vertex `11` has one more outgoing edge than incoming edge, any Eulerian path must start at `11` and end at `1`. When a graph has branches and side cycles (for example, `11 -> 9 -> 4 -> 9 -> 4 -> 5 -> 1`), greedily walking forward can reach dead-end `1` before exploring a side cycle at `9`. **Hierholzer's algorithm** resolves this with a stack: whenever the current vertex has no unused outgoing edges left, record it into `itinerary` (post-order) and backtrack to splice in any unvisited cycles on the stack.

### Why Baseline Approaches Fail

Backtracking over unused edges from the start vertex tries permutations of outgoing edges whenever a vertex has out-degree greater than $1$. On a graph with $k$ nested cycles sharing a hub vertex, backtracking explores $\Omega(k!)$ orderings before assembling a valid chain, timing out well before $m = 10^5$.

### Structural Invariant

By Euler's theorem for directed graphs, a weakly connected directed graph admits an Eulerian path if and only if either:
1. Every vertex satisfies $\text{out}(v) - \text{in}(v) = 0$ (an Eulerian circuit, where any vertex with $\text{out}(v) > 0$ is a valid start), or
2. Exactly one vertex $s$ satisfies $\text{out}(s) - \text{in}(s) = +1$, one vertex $t$ satisfies $\text{out}(t) - \text{in}(t) = -1$, and all other vertices satisfy $\text{out}(v) - \text{in}(v) = 0$ (an Eulerian path from $s$ to $t$).

Hierholzer's iterative stack maintains a trail of vertices `stack` whose unused incident cycles have not yet been spliced. When `current = stack.last()` has no remaining outgoing edges, popping `current` onto `itinerary` appends vertices in **reverse Eulerian order**. Reversing `itinerary` (equivalently reading consecutive pairs `(itinerary[i + 1], itinerary[i])` from the end back to `0`) produces a valid arrangement of all $m$ edges.

<div class="callout keyidea">
<span class="label">Key idea</span>

Hierholzer's algorithm never undoes an edge choice. Each edge is removed from its adjacency deque in $O(1)$ time and pushed onto the stack once; post-order popping automatically splices side cycles into the main trail in linear time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Do not assume vertex `pairs[0][0]` is always the start vertex: if a vertex with `outDegree - inDegree == 1` exists, starting anywhere else gets stuck before traversing all edges. Only fall back to `pairs[0][0]` when no vertex has degree difference `+1` (the Eulerian circuit case). Also prefer an iterative stack over recursive DFS, since a chain of $10^5$ pairs will overflow the call stack.

</div>

### Intermediate State Progression

Tracing `pairs = [[5,1],[4,5],[11,9],[9,4]]` (`start = 11`):

| Step | Action | `stack` (Bottom to Top) | `itinerary` (Reverse Path) |
|---|---|---|---|
| Init | Push `start = 11` | `[11]` | `[]` |
| 1 | Consume `11 -> 9` | `[11, 9]` | `[]` |
| 2 | Consume `9 -> 4` | `[11, 9, 4]` | `[]` |
| 3 | Consume `4 -> 5` | `[11, 9, 4, 5]` | `[]` |
| 4 | Consume `5 -> 1` | `[11, 9, 4, 5, 1]` | `[]` |
| 5 | `1` has no edges -> pop | `[11, 9, 4, 5]` | `[1]` |
| 6 | Pop `5, 4, 9, 11` | `[]` | `[1, 5, 4, 9, 11]` |

Reading `(itinerary[i + 1], itinerary[i])` for `i = 3..0` emits `[[11,9],[9,4],[4,5],[5,1]]`.

## Approach 1: Edge-Permutation Backtracking ($O(m!)$)

Pick the start vertex via degree balance and run recursive backtracking over all unused outgoing edges until all $m$ edges are placed. Whenever a wrong branch hits a dead end before exhausting all edges, undo and try the next outgoing edge. This exhibits factorial worst-case behavior on high-degree cycle hubs.

## Approach 2: Iterative Hierholzer's Algorithm (Reference Implementation, Optimal)

```kotlin
class ValidArrangementOfPairs {
    fun validArrangement(pairs: Array<IntArray>): Array<IntArray> {
        val graph = mutableMapOf<Int, ArrayDeque<Int>>()
        val degree = mutableMapOf<Int, Int>().withDefault { 0 }

        // Build graph and track degree difference (out - in)
        pairs.forEach { (u, v) ->
            graph.getOrPut(u) { ArrayDeque() }.add(v)
            degree[u] = degree.getValue(u) + 1
            degree[v] = degree.getValue(v) - 1
        }

        // Find start node (outDegree > inDegree)
        val start = degree.keys.firstOrNull { degree.getValue(it) == 1 } ?: pairs[0][0]

        val path = mutableListOf<IntArray>()
        val stack = ArrayDeque<Int>().apply { addLast(start) }
        val itinerary = mutableListOf<Int>()

        // Hierholzer's algorithm
        while (stack.isNotEmpty()) {
            val current = stack.last()
            if (graph.containsKey(current) && graph[current]!!.isNotEmpty()) {
                val next = graph[current]!!.removeFirst()
                stack.addLast(next)
            } else {
                itinerary.add(stack.removeLast())
            }
        }

        // Build result pairs
        for (i in itinerary.size - 2 downTo 0) {
            path.add(intArrayOf(itinerary[i + 1], itinerary[i]))
        }

        return path.toTypedArray()
    }
}
```

```java
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class ValidArrangementOfPairs {
    public int[][] validArrangement(int[][] pairs) {
        Map<Integer, Deque<Integer>> graph = new HashMap<>();
        Map<Integer, Integer> degree = new HashMap<>();

        for (int[] pair : pairs) {
            int u = pair[0];
            int v = pair[1];
            graph.computeIfAbsent(u, k -> new ArrayDeque<>()).addLast(v);
            degree.put(u, degree.getOrDefault(u, 0) + 1);
            degree.put(v, degree.getOrDefault(v, 0) - 1);
        }

        int start = pairs[0][0];

        for (Map.Entry<Integer, Integer> entry : degree.entrySet()) {
            if (entry.getValue() == 1) {
                start = entry.getKey();
                break;
            }
        }

        Deque<Integer> stack = new ArrayDeque<>();
        stack.push(start);
        List<Integer> itinerary = new ArrayList<>(pairs.length + 1);

        while (!stack.isEmpty()) {
            int current = stack.peek();
            Deque<Integer> neighbors = graph.get(current);
            if (neighbors != null && !neighbors.isEmpty()) {
                stack.push(neighbors.removeFirst());
            } else {
                itinerary.add(stack.pop());
            }
        }

        int[][] result = new int[pairs.length][2];

        for (int i = itinerary.size() - 2, idx = 0; i >= 0; i--, idx++) {
            result[idx][0] = itinerary.get(i + 1);
            result[idx][1] = itinerary.get(i);
        }

        return result;
    }
}
```

```cpp
#include <unordered_map>
#include <vector>

class ValidArrangementOfPairs {
public:
    std::vector<std::vector<int>> validArrangement(const std::vector<std::vector<int>>& pairs) {
        std::unordered_map<int, std::vector<int>> graph;
        std::unordered_map<int, int> degree;
        graph.reserve(pairs.size());
        degree.reserve(pairs.size());

        for (const auto& pair : pairs) {
            int u = pair[0];
            int v = pair[1];
            graph[u].push_back(v);
            ++degree[u];
            --degree[v];
        }

        int start = pairs[0][0];

        for (const auto& [node, diff] : degree) {
            if (diff == 1) {
                start = node;
                break;
            }
        }

        std::vector<int> stack = {start};
        std::vector<int> itinerary;
        itinerary.reserve(pairs.size() + 1);

        while (!stack.empty()) {
            int current = stack.back();
            auto it = graph.find(current);
            if (it != graph.end() && !it->second.empty()) {
                int next = it->second.back();
                it->second.pop_back();
                stack.push_back(next);
            } else {
                itinerary.push_back(current);
                stack.pop_back();
            }
        }

        std::vector<std::vector<int>> result;
        result.reserve(pairs.size());

        for (int i = static_cast<int>(itinerary.size()) - 2; i >= 0; --i) {
            result.push_back({itinerary[i + 1], itinerary[i]});
        }

        return result;
    }
};
```

```python
from collections import defaultdict

def valid_arrangement(pairs: list[list[int]]) -> list[list[int]]:
    graph: dict[int, list[int]] = defaultdict(list)
    degree: dict[int, int] = defaultdict(int)

    for u, v in pairs:
        graph[u].append(v)
        degree[u] += 1
        degree[v] -= 1

    start = next((node for node, diff in degree.items() if diff == 1), pairs[0][0])

    stack = [start]
    itinerary: list[int] = []

    while stack:
        current = stack[-1]
        if graph[current]:
            stack.append(graph[current].pop())
        else:
            itinerary.append(stack.pop())

    return [[itinerary[i + 1], itinerary[i]] for i in range(len(itinerary) - 2, -1, -1)]
```

```rust
use std::collections::HashMap;

impl Solution {
    pub fn valid_arrangement(pairs: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let mut graph: HashMap<i32, Vec<i32>> = HashMap::with_capacity(pairs.len());
        let mut degree: HashMap<i32, i32> = HashMap::with_capacity(pairs.len());

        for pair in &pairs {
            let (u, v) = (pair[0], pair[1]);
            graph.entry(u).or_default().push(v);
            *degree.entry(u).or_insert(0) += 1;
            *degree.entry(v).or_insert(0) -= 1;
        }

        let start = degree
            .iter()
            .find_map(|(&node, &diff)| (diff == 1).then_some(node))
            .unwrap_or_else(|| pairs.first().map_or(0, |p| p[0]));

        let mut stack = vec![start];
        let mut itinerary = Vec::with_capacity(pairs.len() + 1);

        while let Some(&current) = stack.last() {
            let next = graph.get_mut(&current).and_then(Vec::pop);
            if let Some(target) = next {
                stack.push(target);
            } else if let Some(done) = stack.pop() {
                itinerary.push(done);
            }
        }

        let mut result = Vec::with_capacity(pairs.len());

        for pair in itinerary.windows(2).rev() {
            result.push(vec![pair[1], pair[0]]);
        }

        result
    }
}
```

## Dry Run

**Input:** `pairs = [[5,1],[4,5],[11,9],[9,4]]`.

```
degree: 11:+1, 9:0, 4:0, 5:0, 1:-1 -> start = 11
stack=[11]            -> edge 11->9 -> stack=[11,9]
stack=[11,9]          -> edge 9->4  -> stack=[11,9,4]
stack=[11,9,4]        -> edge 4->5  -> stack=[11,9,4,5]
stack=[11,9,4,5]      -> edge 5->1  -> stack=[11,9,4,5,1]
stack=[11,9,4,5,1]    -> no edges   -> itinerary=[1],          stack=[11,9,4,5]
stack=[11,9,4,5]      -> no edges   -> itinerary=[1,5],        stack=[11,9,4]
stack=[11,9,4]        -> no edges   -> itinerary=[1,5,4],      stack=[11,9]
stack=[11,9]          -> no edges   -> itinerary=[1,5,4,9],    stack=[11]
stack=[11]            -> no edges   -> itinerary=[1,5,4,9,11], stack=[]
reverse pairs: [[11,9],[9,4],[4,5],[5,1]]
```

## Complexity

**Time.** Let $m = \text{pairs.length}$ be the number of directed edges and $V \le m + 1$ be the number of distinct vertices. Building the adjacency map and degree table takes $O(m)$ expected time. Each edge is removed from its adjacency list once and pushed onto `stack` once; each vertex entry in `stack` is popped once into `itinerary`:

$$
T(V, m) = O(V + m) = O(m)
$$

**Space.** The adjacency map, degree map, explicit stack, and itinerary list each store at most $O(V + m)$ elements:

$$
S(V, m) = O(V + m) = O(m)
$$

## Variants and Follow-Ups

- **Reconstruct Itinerary** ([reconstruct-itinerary.md](reconstruct-itinerary.md)): applies Hierholzer's algorithm with a min-heap (or reverse-sorted adjacency list) per airport to produce the lexicographically smallest Eulerian path from `"JFK"`.
- **Cracking the Safe** ([../ch06-graphs/cracking-the-safe.md](../ch06-graphs/cracking-the-safe.md)): constructs a de Bruijn sequence by finding an Eulerian circuit in a directed de Bruijn graph.
- **Undirected Eulerian Path:** For undirected edges, each edge appears in two adjacency lists, so mark edges used by edge ID to skip already-traversed reverse copies in $O(V + E)$ total time.
