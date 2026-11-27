# 17.7 Evaluate Division

> **Source:** [`src/main/kotlin/graph/EvalualteDivisions.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/EvalualteDivisions.kt)
> **Pattern:** edge-labeled graph BFS · **Core page**

## The Problem

Given a list of `equations` of the form `["a", "b"]` with corresponding positive `values` (meaning $a / b = \text{values}[i]$, and implicitly $b / a = 1 / \text{values}[i]$), evaluate each query `["x", "y"]` by returning $x / y$, or `-1.0` if the ratio cannot be determined. A query `["x", "x"]` evaluates to `1.0` only when `"x"` appears in at least one equation; otherwise it evaluates to `-1.0`.

- Constraints: $1 \le \text{equations.length} \le 20$; all values are strictly positive (`0.0 < values[i] <= 20.0`); no contradictions exist; results fit within IEEE 754 `Double`.

## Examples

```
Input:  equations = [["a","b"],["b","c"]], values = [2.0, 3.0],
        queries = [["a","c"],["b","a"],["a","e"],["a","a"],["x","x"]]
Output: [6.0, 0.5, -1.0, 1.0, -1.0]
Explanation: a / c = (a / b) * (b / c) = 2.0 * 3.0 = 6.0.
             b / a = 1 / (a / b) = 1 / 2.0 = 0.5.
             "e" does not appear in equations, so a / e = -1.0.
             "a" appears in equations, so a / a = 1.0; "x" does not, so x / x = -1.0.

Input:  equations = [["a","b"],["c","d"]], values = [2.0, 4.0],
        queries = [["a","d"],["b","a"],["c","d"]]
Output: [-1.0, 0.5, 4.0]
Explanation: Variables {a, b} and {c, d} lie in disconnected components, so no path
             connects "a" to "d" and a / d = -1.0. Reversing a / b = 2.0 yields
             b / a = 0.5, and c / d = 4.0 directly from the second equation.
```

<figure>
<img src="../figures/ch17_evaluate_division.svg" alt="Evaluate Division diagram"/>
</figure>

## Intuition: Ratios as Multiplicative Edge Weights

Take the example equations `a / b = 2.0` and `b / c = 3.0`. Knowing `a / b = 2.0` also gives the reverse conversion `b / a = 1 / 2.0 = 0.5`. To answer `a / c`, chain the two conversions `a -> b -> c` and multiply their factors: `(a / b) * (b / c) = 2.0 * 3.0 = 6.0`, because `b` cancels out in the middle. Finding any ratio `x / y` is therefore the same as walking from variable `x` to variable `y` in a conversion graph and multiplying the edge weights collected along the way.

### Why the Baseline Fails

Attempting to solve the system over $V$ variables via symbolic substitution or matrix inversion fails when the equations form disconnected components (where some queries have no algebraic derivation) and incurs $O(V^3)$ preprocessing via Floyd-Warshall even when only a handful of queries are requested.

### The Structural Invariant

Each equation $a / b = v$ defines a directed edge $a \to b$ with weight $v$ and its reciprocal edge $b \to a$ with weight $1 / v$. Let $x = u_0 \to u_1 \to \dots \to u_k = y$ denote any $k$-edge path of variables from start variable $x$ to target variable $y$. Evaluating the query $x / y$ reduces to multiplying the edge weights along that path, because every intermediate variable $u_1, \dots, u_{k-1}$ cancels telescopically:

$$
\frac{u_0}{u_1} \cdot \frac{u_1}{u_2} \cdots \frac{u_{k-1}}{u_k} = \frac{u_0}{u_k} = \frac{x}{y}
$$

In the BFS loop, each popped queue state `(curr, ratio)` holds the partial product $x / \text{curr}$, multiplies `ratio` by each unvisited outgoing edge weight `weight`, and enqueues `(next, ratio * weight)` until `curr == target` returns the accumulated quotient. Breadth-first search stores `(node, product)` in the queue (matching the augmented-state traversal in [Section 17.6](reorder-routes-to-make-all-paths-lead-to-city-zero.md) and [Section 17.0](pattern-primer.md)). Because the input system is consistent, every valid path between two variables yields the same ratio.

<div class="callout keyidea">
<span class="label">Key idea</span>

Modeling ratios as bidirectional weighted edges ($v$ forward, $1/v$ backward) turns algebraic division queries into multiplicative path reachability. Each query runs in $O(V + E)$ time without modifying the graph.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Check `start !in graph || target !in graph` *before* checking `start == target`. If an unknown variable `"x"` is queried as `["x", "x"]`, it is undefined and must return `-1.0` rather than `1.0`.

</div>

### Intermediate State Progression (`a/b = 2.0`, `b/c = 3.0`, Query `a/c`)

| Step | Popped `(curr, ratio)` | Outgoing Edges | Enqueued States | `visited` |
|------|------------------------|----------------|-----------------|-----------|
| Init | - | - | `(a, 1.0)` | `{a}` |
| 1 | `(a, 1.0)` | `a -> b (2.0)` | `(b, 2.0)` | `{a, b}` |
| 2 | `(b, 2.0)` | `b -> a (0.5)` (visited), `b -> c (3.0)` | `(c, 6.0)` | `{a, b, c}` |
| 3 | `(c, 6.0)` | `curr == target` -> return `6.0` | - | `{a, b, c}` |

## Approach 1: All-Pairs Floyd-Warshall over Ratios ($O(V^3)$)

Precomputing all-pairs ratios via Floyd-Warshall is viable for very small graphs but unnecessary when per-query BFS suffices.

## Approach 2: Product-Accumulating BFS (Optimal)

```kotlin
class EvaluateDivisions {
    private data class NodeState(val id: String, val product: Double)

    /**
     * @param equations pairs defining ratios
     * @param values    a / b = values[i]
     * @param queries   x / y to evaluate
     * @return          answers, -1.0 if undeterminable
     */
    fun calcEquation(equations: List<List<String>>, values: DoubleArray,
                     queries: List<List<String>>): DoubleArray {
        // Build graph: a -> {b: value}, b -> {a: 1/value}
        val graph = mutableMapOf<String, MutableMap<String, Double>>()
        equations.forEachIndexed { i, (u, v) ->
            graph.getOrPut(u) { mutableMapOf() }[v] = values[i]
            graph.getOrPut(v) { mutableMapOf() }[u] = 1.0 / values[i]
        }

        fun bfs(start: String, target: String): Double {
            if (start !in graph || target !in graph) return -1.0
            if (start == target) return 1.0

            val queue = ArrayDeque<NodeState>().apply { add(NodeState(start, 1.0)) }
            val visited = mutableSetOf(start)

            while (queue.isNotEmpty()) {
                val (curr, ratio) = queue.removeFirst()
                if (curr == target) return ratio

                graph[curr]?.forEach { (next, weight) ->
                    if (visited.add(next)) {
                        queue.add(NodeState(next, ratio * weight))
                    }
                }
            }
            return -1.0
        }

        return DoubleArray(queries.size) { i -> bfs(queries[i][0], queries[i][1]) }
    }
}
```

```java
import java.util.*;

public class EvaluateDivision {
    /**
     * @param equations pairs defining ratios
     * @param values    a / b = values[i]
     * @param queries   x / y to evaluate
     * @return          answers, -1.0 if undeterminable
     */
    public double[] calcEquation(List<List<String>> equations, double[] values,
                                 List<List<String>> queries) {
        Map<String, Map<String, Double>> graph = new HashMap<>();

        for (int i = 0; i < equations.size(); i++) {
            String u = equations.get(i).get(0), v = equations.get(i).get(1);
            graph.computeIfAbsent(u, k -> new HashMap<>()).put(v, values[i]);
            graph.computeIfAbsent(v, k -> new HashMap<>()).put(u, 1.0 / values[i]);
        }

        double[] result = new double[queries.size()];

        for (int i = 0; i < queries.size(); i++) {
            result[i] = bfs(graph, queries.get(i).get(0), queries.get(i).get(1));
        }

        return result;
    }

    private double bfs(Map<String, Map<String, Double>> graph, String start, String target) {
        if (!graph.containsKey(start) || !graph.containsKey(target)) return -1.0;
        if (start.equals(target)) return 1.0;

        Deque<Object[]> queue = new ArrayDeque<>();      // {node, product}
        queue.add(new Object[]{start, 1.0});
        Set<String> visited = new HashSet<>();
        visited.add(start);

        while (!queue.isEmpty()) {
            Object[] state = queue.poll();
            String node = (String) state[0];
            double product = (double) state[1];
            if (node.equals(target)) return product;

            for (Map.Entry<String, Double> e : graph.get(node).entrySet()) {
                if (visited.add(e.getKey())) {
                    queue.add(new Object[]{e.getKey(), product * e.getValue()});
                }
            }
        }

        return -1.0;
    }
}
```

```cpp
#include <queue>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class EvaluateDivision {
public:
    /**
     * @param equations pairs defining ratios
     * @param values    a / b = values[i]
     * @param queries   x / y to evaluate
     * @return          answers, -1.0 if undeterminable
     */
    std::vector<double> calcEquation(std::vector<std::vector<std::string>>& equations,
                                     std::vector<double>& values,
                                     std::vector<std::vector<std::string>>& queries) {
        std::unordered_map<std::string, std::unordered_map<std::string, double>> graph;

        for (int i = 0; i < (int)equations.size(); i++) {
            auto& u = equations[i][0], & v = equations[i][1];
            graph[u][v] = values[i];
            graph[v][u] = 1.0 / values[i];
        }

        std::vector<double> result;

        for (auto& q : queries) result.push_back(bfs(graph, q[0], q[1]));
        return result;
    }

private:
    double bfs(std::unordered_map<std::string, std::unordered_map<std::string, double>>& graph,
               const std::string& start, const std::string& target) {
        if (!graph.count(start) || !graph.count(target)) return -1.0;
        if (start == target) return 1.0;

        std::queue<std::pair<std::string, double>> q;      // {node, product}
        q.push({start, 1.0});
        std::unordered_set<std::string> visited{start};

        while (!q.empty()) {
            auto [node, product] = q.front(); q.pop();
            if (node == target) return product;

            for (auto& [next, weight] : graph[node]) {
                if (visited.insert(next).second) {
                    q.push({next, product * weight});
                }
            }
        }

        return -1.0;
    }
};
```

```python
from collections import deque

def calc_equation(equations: list[list[str]], values: list[float],
                  queries: list[list[str]]) -> list[float]:
    """
    @param equations: pairs defining ratios
    @param values:    a / b = values[i]
    @param queries:   x / y to evaluate
    @return:          answers, -1.0 if undeterminable
    """
    graph = {}

    for (u, v), val in zip(equations, values):
        graph.setdefault(u, {})[v] = val
        graph.setdefault(v, {})[u] = 1.0 / val

    def bfs(start: str, target: str) -> float:
        if start not in graph or target not in graph:
            return -1.0
        if start == target:
            return 1.0

        q = deque([(start, 1.0)])
        visited = {start}

        while q:
            node, product = q.popleft()
            if node == target:
                return product
            for nxt, weight in graph[node].items():
                if nxt not in visited:
                    visited.add(nxt)
                    q.append((nxt, product * weight))

        return -1.0

    return [bfs(u, v) for u, v in queries]
```

```rust
use std::collections::{HashMap, HashSet, VecDeque};

impl Solution {
    /// @param equations pairs defining ratios
    /// @param values    a / b = values[i]
    /// @param queries   x / y to evaluate
    /// @return          answers, -1.0 if undeterminable
    pub fn calc_equation(equations: Vec<Vec<String>>, values: Vec<f64>,
                         queries: Vec<Vec<String>>) -> Vec<f64> {
        let mut graph: HashMap<&str, HashMap<&str, f64>> = HashMap::new();

        for (i, e) in equations.iter().enumerate() {
            graph.entry(&e[0]).or_default().insert(&e[1], values[i]);
            graph.entry(&e[1]).or_default().insert(&e[0], 1.0 / values[i]);
        }

        fn bfs(graph: &HashMap<&str, HashMap<&str, f64>>, start: &str, target: &str) -> f64 {
            if !graph.contains_key(start) || !graph.contains_key(target) { return -1.0; }
            if start == target { return 1.0; }

            let mut q: VecDeque<(&str, f64)> = VecDeque::new();
            q.push_back((start, 1.0));
            let mut visited: HashSet<&str> = HashSet::new();
            visited.insert(start);

            while let Some((node, product)) = q.pop_front() {
                if node == target { return product; }
                if let Some(neighbors) = graph.get(node) {
                    for (nxt, weight) in neighbors {
                        if visited.insert(nxt) {
                            q.push_back((nxt, product * weight));
                        }
                    }
                }
            }
            -1.0
        }

        queries.iter().map(|q| bfs(&graph, &q[0], &q[1])).collect()
    }
}
```

## Dry Run

**Input:** `equations = [["a","b"],["b","c"]]`, `values = [2.0, 3.0]`.

```
graph: a -> {b: 2.0}        b -> {a: 0.5, c: 3.0}        c -> {b: 1/3}

query a/c:  bfs(a, c):
  q=[(a,1.0)].  pop a -> b: push (b, 1.0*2.0=2.0).
  pop b -> target? no.  neighbors: a (visited), c: push (c, 2.0*3.0=6.0).
  pop c == target -> return 6.0 ✓
query b/a:  bfs(b, a):
  pop b -> a: push (a, 1.0*0.5=0.5).  pop a == target -> 0.5 ✓
query a/e:  e not in graph -> -1.0 ✓
query a/a:  start == target -> 1.0 ✓
```

The telescoping cancellation appears directly in `a/c`: `a/b · b/c = 2.0 · 3.0 = 6.0`, canceling the intermediate variable `b`. The reciprocal edge (`b -> a: 0.5`) resolves reversed queries, and the three boundary checks handle unknown variables, self-ratios, and disconnected components.

## Complexity

Let $Q$ be the number of queries, $V$ the number of distinct variables, and $E$ the number of equations.

**Time.** One BFS over the ratio graph per query:

$$
T(Q, V, E) = O(Q \cdot (V + E))
$$

**Space.** The weighted adjacency map and BFS state:

$$
S = O(V + E)
$$

## Variants and Follow-Ups

- **Weighted Union-Find:** Stores each vertex's parent and ratio to its parent, resolving queries in amortized $O(\alpha(V))$ time after construction.
- **Network Delay and Longest Path:** Applies the same edge-labeled traversal with additive rather than multiplicative accumulation.
- **Follow-up question:** *Why does every path between two vertices produce the same ratio?* The input equations are guaranteed to form a consistent system, so telescoping products evaluate to $a/y$ independently of the chosen path. This consistency permits BFS to return upon first reaching `target`.
