# 5.33 Minimum Time to Collect All Apples in a Tree

> **Source:** [`src/main/kotlin/tree/MinimumTimeToCollectAllApplesInATree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/MinimumTimeToCollectAllApplesInATree.kt)
> **Pattern:** tree DFS with traversal cost · **Core page**

## The Problem

Given an undirected tree of `n` vertices numbered `0` through `n - 1`, an edge list `edges`, and a boolean array `hasApple` indicating which vertices hold an apple, return the minimum time in seconds required to start at vertex `0`, collect every apple in the tree, and return to vertex `0`. Traversing a single edge in one direction takes 1 second, so entering and leaving a child subtree adds 2 seconds.

- Constraints: $1 \le n \le 10^5$.

## Examples

```
Example 1:
Input:  n = 7, edges = [[0,1],[0,2],[1,3],[1,4],[2,5],[2,6]],
        hasApple = [false,false,true,false,true,false,false]
Output: 6
Explanation:
- Apples are located at vertices 2 and 4.
- Collecting them from vertex 0 requires crossing edges (0, 1), (1, 4), and (0, 2) once downward and once back up: 3 * 2 = 6 seconds.
- Branches to vertices 3, 5, and 6 contain no apples and are never entered.

Example 2:
Input:  n = 4, edges = [[0,1],[1,2],[0,3]],
        hasApple = [true,false,false,false]
Output: 0
Explanation:
- The only apple sits at the starting vertex 0, so zero edges are traversed and the total time is 0 seconds.
```

<figure>
<img src="../figures/ch05_minimum_time_to_collect_all_apples.svg" alt="Minimum Time to Collect All Apples in a Tree diagram"/>
</figure>

## Intuition: Post-Order Edge Accounting

In the 7-node example (`edges = [[0,1],[0,2],[1,3],[1,4],[2,5],[2,6]]`) with apples at vertices `2` and `4`, a walk starting and ending at `0` needs to cross three edges: `(0, 1)` and `(1, 4)` to collect the apple at `4`, plus `(0, 2)` to collect the apple at `2`. The branches leading to `3`, `5`, and `6` contain no apples and are skipped. Because a tree has no cycles, each of those three required edges must be traversed once downward and once on the return trip, giving $3 \times 2 = 6$ seconds.

Computing the shortest path from vertex `0` to each apple-bearing vertex independently and summing their round-trip lengths overcounts shared prefix edges whenever two apples lie in the same subtree. Moreover, the input `edges` array describes an undirected tree without parent-child orientation, so an algorithm cannot climb directly from apple vertices to `0` without first rooting the tree via a traversal.

Because the graph is a tree, there is a unique simple path between vertex `0` and any apple-bearing vertex. Let $S$ denote the minimal connected subgraph (the Steiner subtree) containing vertex `0` and every vertex $v$ with `hasApple[v] == true`, and let $E(S)$ be its edge set. Any closed walk starting and ending at `0` that visits all apples must traverse every edge of $S$ at least once downward and once upward, and an Euler tour of $S$ achieves the exact lower bound $2 \cdot |E(S)|$. An edge `(node, child)` belongs to $E(S)$ if and only if the subtree rooted at `child` contains at least one apple (either at `child` itself or deeper in its subtree).

<div class="callout keyidea">
<span class="label">Key idea</span>

Root the undirected tree at vertex `0` using `dfs(node, parent)`. Let $\text{cost}(u)$ be the minimum round-trip time to collect all apples inside the subtree rooted at node $u$, and let $\mathbf{1}[\cdot]$ be `1` when its bracketed condition holds and `0` otherwise. Summing over every child $c$ of $u$ gives:

$$
\text{cost}(u) = \sum_{c \in \text{children}(u)} \mathbf{1}\big[\text{cost}(c) > 0 \lor \text{hasApple}[c]\big] \cdot \big(\text{cost}(c) + 2\big)
$$

In the DFS, each child `c` whose subtree contains at least one apple adds `childTime + 2` to the parent's `totalTime` (one second down and one second back across edge `(u, c)`), while apple-free child subtrees contribute `0` and are pruned from $E(S)$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

An apple at vertex `0` (`hasApple[0] == true`) requires `0` travel time because the walk starts and ends at `0`. Checking `hasApple[child]` at the parent frame rather than `hasApple[node]` at the current frame handles `node = 0` automatically without adding a spurious `+2` for the root. Because `edges` is undirected and an edge `[v, u]` may list a child before its parent, both directions must be inserted into the adjacency list and guarded with `if (child == parent) continue`.

</div>

```kotlin
val graph = Array(n) { mutableListOf<Int>() }
edges.forEach { (u, v) -> graph[u].add(v); graph[v].add(u) }

fun dfs(node: Int, parent: Int): Int {
    var totalTime = 0

    for (child in graph[node]) {
        if (child == parent) continue

        val childTime = dfs(child, node)

        if (childTime > 0 || hasApple[child]) {
            totalTime += childTime + 2
        }
    }
    return totalTime
}
return dfs(0, -1)
```

**Why the condition is `childTime > 0 || hasApple[child]`:** The edge connecting `node` to `child` is required if and only if `child` holds an apple directly (`hasApple[child]`) or an ancestor-to-descendant trip was already paid inside `child`'s subtree (`childTime > 0`). Adding `2` accounts for the round trip across that edge, applying the post-order cost accumulation pattern from [5.0](../ch05-trees/pattern-primer.md).

For `n = 7`, `edges = [[0,1],[0,2],[1,3],[1,4],[2,5],[2,6]]`, and apples at vertices `2` and `4`, post-order edge accounting progresses as follows:

| Step | Call `dfs(node, parent)` | `hasApple[node]` | Included Child Costs | Edge Cost Added to Parent | Return Value |
| --- | --- | --- | --- | --- | --- |
| 1 | `dfs(3, 1)` | `false` | none | `0` (prune `(1,3)`) | `0` |
| 2 | `dfs(4, 1)` | `true` | none | `0 + 2 = 2` (keep `(1,4)`) | `0` |
| 3 | `dfs(1, 0)` | `false` | child `4` (`+2`) | `2 + 2 = 4` (keep `(0,1)`) | `2` |
| 4 | `dfs(5, 2)` | `false` | none | `0` (prune `(2,5)`) | `0` |
| 5 | `dfs(6, 2)` | `false` | none | `0` (prune `(2,6)`) | `0` |
| 6 | `dfs(2, 0)` | `true` | none | `0 + 2 = 2` (keep `(0,2)`) | `0` |
| 7 | `dfs(0, -1)` | `false` | child `1` (`+4`), child `2` (`+2`) | root (no parent edge) | `6` |

## Approach 1: Post-Order Cost DFS (Optimal)

```kotlin
class MinimumTimeToCollectAllApplesInATree {
    /**
     * @param n        node count
     * @param edges    tree edges
     * @param hasApple apple flags
     * @return         min traversal time
     */
    fun minTime(n: Int, edges: Array<IntArray>, hasApple: List<Boolean>): Int {
        val graph = Array(n) { mutableListOf<Int>() }
        edges.forEach { (u, v) ->
            graph[u].add(v)
            graph[v].add(u)
        }

        fun dfs(node: Int, parent: Int): Int {
            var totalTime = 0

            for (child in graph[node]) {
                if (child == parent) continue

                val childTime = dfs(child, node)

                if (childTime > 0 || hasApple[child]) {
                    totalTime += childTime + 2
                }
            }
            return totalTime
        }

        return dfs(0, -1)
    }
}
```

```java
import java.util.*;

public class MinimumTimeToCollectAllApples {
    private List<List<Integer>> graph;

    private int dfs(int node, int parent, List<Boolean> hasApple) {
        int total = 0;

        for (int child : graph.get(node)) {
            if (child == parent) continue;

            int childTime = dfs(child, node, hasApple);

            if (childTime > 0 || hasApple.get(child)) {
                total += childTime + 2;
            }
        }

        return total;
    }

    /**
     * @param n        node count
     * @param edges    tree edges
     * @param hasApple apple flags
     * @return         minimum traversal time
     */
    public int minTime(int n, int[][] edges, List<Boolean> hasApple) {
        graph = new ArrayList<>();

        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());

        for (int[] e : edges) {
            graph.get(e[0]).add(e[1]);
            graph.get(e[1]).add(e[0]);
        }

        return dfs(0, -1, hasApple);
    }
}
```

```cpp
#include <vector>

class MinimumTimeToCollectAllApples {
    std::vector<std::vector<int>> graph;

    int dfs(int node, int parent, std::vector<bool>& hasApple) {
        int total = 0;

        for (int child : graph[node]) {
            if (child == parent) continue;

            int childTime = dfs(child, node, hasApple);

            if (childTime > 0 || hasApple[child]) total += childTime + 2;
        }

        return total;
    }

public:
    /**
     * @param n        node count
     * @param edges    tree edges
     * @param hasApple apple flags
     * @return         minimum traversal time
     */
    int minTime(int n, std::vector<std::vector<int>>& edges, std::vector<bool>& hasApple) {
        graph.assign(n, {});

        for (auto& e : edges) {
            graph[e[0]].push_back(e[1]);
            graph[e[1]].push_back(e[0]);
        }

        return dfs(0, -1, hasApple);
    }
};
```

```python
def min_time(n: int, edges: list[list[int]], has_apple: list[bool]) -> int:
    """
    @param n:         node count
    @param edges:     tree edges
    @param has_apple: apple flags
    @return:          minimum traversal time
    """
    graph = [[] for _ in range(n)]

    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)

    def dfs(node: int, parent: int) -> int:
        total = 0

        for child in graph[node]:
            if child == parent:
                continue

            child_time = dfs(child, node)

            if child_time > 0 or has_apple[child]:
                total += child_time + 2

        return total

    return dfs(0, -1)
```

```rust
impl Solution {
    /// @param n         node count
    /// @param edges     tree edges
    /// @param has_apple apple flags
    /// @return          minimum traversal time
    pub fn min_time(n: i32, edges: Vec<Vec<i32>>, has_apple: Vec<bool>) -> i32 {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];

        for edge in &edges {
            let (u, v) = (edge[0] as usize, edge[1] as usize);
            graph[u].push(v);
            graph[v].push(u);
        }

        fn dfs(node: usize, parent: Option<usize>, graph: &[Vec<usize>], has_apple: &[bool]) -> i32 {
            let mut total = 0;

            for &child in &graph[node] {
                if Some(child) == parent {
                    continue;
                }

                let child_time = dfs(child, Some(node), graph, has_apple);
                if child_time > 0 || has_apple[child] {
                    total += child_time + 2;
                }
            }

            total
        }

        dfs(0, None, &graph, &has_apple)
    }
}
```

## Dry Run

**Input:** `n = 7`, `edges = [[0,1],[0,2],[1,3],[1,4],[2,5],[2,6]]`, `hasApple = [false,false,true,false,true,false,false]` (apples at vertices `2` and `4`).

```
dfs(3, 1): leaf, returns 0.  hasApple[3] == false -> adds 0 at node 1.
dfs(4, 1): leaf, returns 0.  hasApple[4] == true  -> adds 0 + 2 = 2 at node 1.
dfs(1, 0): returns 2.        childTime > 0        -> adds 2 + 2 = 4 at node 0.
dfs(5, 2): leaf, returns 0.  hasApple[5] == false -> adds 0 at node 2.
dfs(6, 2): leaf, returns 0.  hasApple[6] == false -> adds 0 at node 2.
dfs(2, 0): returns 0.        hasApple[2] == true  -> adds 0 + 2 = 2 at node 0.
dfs(0, -1): total = 4 + 2 = 6.

Output: 6
```

Each required edge (`(0, 1)`, `(1, 4)`, and `(0, 2)`) is traversed twice, once downward and once on the return trip, yielding $3 \times 2 = 6$ seconds.

## Complexity

**Time.** Building the adjacency list and executing one DFS over $n$ vertices and $n - 1$ edges:

$$
T(n) = O(n)
$$

Each undirected edge is inserted into the adjacency list twice and inspected once from each endpoint during the DFS.

**Space.** Adjacency list and recursion stack for $n$ vertices:

$$
S(n) = O(n)
$$

The adjacency list holds $2(n - 1)$ entries and the DFS call stack reaches depth at most $n$ on a skewed tree.

## Variants and Follow-Ups

- **Follow-up question:** "Why does each required edge contribute exactly `+2`?" Because the traversal must start and end at vertex `0` in an acyclic graph, every edge leading to an apple-bearing subtree must be crossed once on the way down and once on the way back. The post-order traversal determines exactly which edges belong to the minimal Steiner subtree containing vertex `0` and all apples.
