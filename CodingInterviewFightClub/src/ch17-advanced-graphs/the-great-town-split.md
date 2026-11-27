# 17.16 The Great Town Split (Tree Edge Cut)

> **Source**: [`src/main/kotlin/google/MInDifferenceBetweenTotalSums.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/google/MInDifferenceBetweenTotalSums.kt)
> **Pattern**: subtree-sum post-order · **Core page**

## The Problem

Given an undirected, connected tree of $N$ regions labeled `0` through `N - 1`, an array `edges` of $N - 1$ undirected edges `[u, v]`, and an array `pops` where `pops[i]` is the non-negative population weight of region `i`, remove **exactly one edge** to partition the tree into two disjoint connected components. Return the **minimum achievable absolute difference** $|\text{sum}(A) - \text{sum}(B)|$ between the total populations of the two resulting components.

- Constraints: $2 \le N \le 10^5$; `edges.size == N - 1`; $0 \le \text{pops}[i] \le 10^9$ (component sums require 64-bit signed integers).

## Examples

```
Input:  n = 4, edges = [[0,1],[0,2],[0,3]], pops = [20,40,25,15]
Output: 20
Explanation: Total population is 20 + 40 + 25 + 15 = 100. Cutting edge (0,1) splits the
             tree into {1} (sum 40) and {0,2,3} (sum 60), giving |60 - 40| = 20; cutting
             (0,2) yields |75 - 25| = 50, and cutting (0,3) yields |85 - 15| = 70. The
             minimum achievable difference is 20.

Input:  n = 4, edges = [[0,1],[1,2],[2,3]], pops = [10,20,15,15]
Output: 0
Explanation: Total population is 60. Along the path 0-1-2-3, cutting the middle edge
             (1,2) separates {0,1} (sum 10 + 20 = 30) from {2,3} (sum 15 + 15 = 30),
             producing an exact balanced partition with difference |30 - 30| = 0.
```

<figure>
<img src="../figures/ch17_the_great_town_split.svg" alt="The Great Town Split (Tree Edge Cut) diagram"/>
</figure>

## Intuition: Evaluating Every Edge Cut via Post-Order Subtree Sums

Consider a star tree with total population `100` where root `0` (`20`) connects to three leaves of populations `40`, `25`, and `15`. Cutting the edge above the `40`-population leaf leaves `100 - 40 = 60` on the other side, giving difference `|60 - 40| = 20`; cutting above `25` gives `|75 - 25| = 50`; cutting above `15` gives `|85 - 15| = 70`. Because the total population `100` is fixed upfront, knowing the sum of *one* side (`sum`) immediately fixes the other side (`100 - sum`), so every single edge cut is scored in constant time as soon as the subtree below it finishes summing.

### Why the Baseline Fails

Deleting each of the $N - 1$ tree edges one by one (in a tree of $N$ regions) and running BFS or DFS to sum the two resulting components costs $\Theta(N^2)$ time. At $N = 10^5$, this quadratic recomputation exceeds linear-time limits.

### The Structural Invariant

Rooting the undirected tree arbitrarily at vertex `0` establishes a bijection between the $N - 1$ edges and the $N - 1$ non-root vertices. Let $\text{total}$ be the sum of populations across all $N$ regions, and let $\text{sum}$ be the population sum of the subtree rooted at a non-root vertex $v$. Cutting the parent edge immediately above $v$ splits the tree into $v$'s subtree (sum $\text{sum}$) and its complement (sum $\text{total} - \text{sum}$), so the absolute population difference across that cut simplifies to:

$$
\bigl|(\text{total} - \text{sum}) - \text{sum}\bigr| = \bigl|\text{total} - 2 \cdot \text{sum}\bigr|
$$

In `dfs(node, parent)`, once all child calls return and accumulate into `sum`, the algorithm evaluates `abs(total - 2 * sum)` in $O(1)$ time to update `minDiff` (for every non-root vertex) and passes `sum` upward to its parent. A single post-order DFS computes every subtree sum bottom-up in $O(N)$ time (following the aggregation pattern in [5.4](../ch05-trees/binary-tree-maximum-path-sum.md) and [5.10](../ch05-trees/diameter-of-binary-tree.md)) and tracks the minimum cut difference:

```kotlin
fun dfs(node: Int): Long {
    var sum = population[node].toLong()

    for (child in children[node]) {
        sum += dfs(child)
    }

    minDiff = minOf(minDiff, abs(total - 2 * sum))   // the cut above this subtree
    return sum
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Precomputing `total = pops.sum()` turns every candidate edge cut into an $O(1)$ formula `abs(total - 2 * subtreeSum)`. One post-order DFS evaluates all $N - 1$ cuts simultaneously without ever mutating the tree.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Use 64-bit signed integers (`Long` in Kotlin/Java, `long long` in C++, `i64` in Rust) for `total`, `sum`, and `2 * sum`. Multiplying a 32-bit population sum by `2` overflows `Int` even when individual vertex weights are moderate. Also skip evaluating the root's own `sum == total` as an edge cut (guard with `parent != -1`), since the root has no parent edge to sever.

</div>

### Intermediate State Progression (Star Tree Rooted at `0`, `pops = [20, 40, 25, 15]`, `total = 100`)

| Post-Order `node` | Subtree `sum` | Complement `100 - sum` | Cut Difference `\|100 - 2 * sum\|` | Global `minDiff` |
|-------------------|---------------|------------------------|------------------------------------|------------------|
| `1` (leaf) | `40` | `60` | `\|100 - 80\| = 20` | `20` |
| `2` (leaf) | `25` | `75` | `\|100 - 50\| = 50` | `20` |
| `3` (leaf) | `15` | `85` | `\|100 - 30\| = 70` | `20` |
| `0` (root) | `100` | - (no parent edge) | skipped (`parent == -1`) | `20` |

## Approach 1: Exhaustive Edge Removal with Traversal ($O(N^2)$)

Temporarily removing each of the $N - 1$ edges and running a BFS or DFS to sum the resulting components is correct but takes quadratic time, which is infeasible for $N = 10^5$.

## Approach 2: Post-Order Subtree Sums (Optimal)

```kotlin
class MInDifferenceBetweenTotalSums {
    private lateinit var children: Array<MutableList<Int>>
    private lateinit var population: LongArray
    private var total = 0L
    private var minDiff = Long.MAX_VALUE

    /**
     * @param n       region count
     * @param edges   tree edges (0-based)
     * @param pops    region populations
     * @return        minimum population difference after one cut
     */
    fun minDifference(n: Int, edges: Array<IntArray>, pops: LongArray): Long {
        children = Array(n) { mutableListOf() }
        population = pops
        total = pops.sum()

        for ((u, v) in edges) {
            children[u].add(v)
            children[v].add(u)
        }

        minDiff = Long.MAX_VALUE
        dfs(0, -1)
        return minDiff
    }

    private fun dfs(node: Int, parent: Int): Long {
        var sum = population[node]

        for (child in children[node]) {
            if (child == parent) continue
            sum += dfs(child, node)
        }

        if (parent != -1) {      // the cut above this node (not the root's fake edge)
            minDiff = minOf(minDiff, kotlin.math.abs(total - 2 * sum))
        }
        return sum
    }
}
```

```java
import java.util.*;

public class TheGreatTownSplit {
    private List<Integer>[] children;
    private long[] population;
    private long total, minDiff = Long.MAX_VALUE;

    private long dfs(int node, int parent) {
        long sum = population[node];

        for (int child : children[node]) {
            if (child != parent) sum += dfs(child, node);
        }

        if (parent != -1) {
            minDiff = Math.min(minDiff, Math.abs(total - 2 * sum));
        }

        return sum;
    }

    /**
     * @param n     region count
     * @param edges tree edges (0-based)
     * @param pops  region populations
     * @return      minimum population difference after one cut
     */
    public long minDifference(int n, int[][] edges, long[] pops) {
        children = new ArrayList[n];

        for (int i = 0; i < n; i++) children[i] = new ArrayList<>();

        for (int[] e : edges) {
            children[e[0]].add(e[1]);
            children[e[1]].add(e[0]);
        }

        population = pops;
        total = 0;

        for (long p : pops) total += p;
        minDiff = Long.MAX_VALUE;

        dfs(0, -1);
        return minDiff;
    }
}
```

```cpp
#include <vector>
#include <cmath>
#include <climits>

class TheGreatTownSplit {
    std::vector<std::vector<int>> children;
    std::vector<long long> population;
    long long total = 0, minDiff = LLONG_MAX;

    long long dfs(int node, int parent) {
        long long sum = population[node];

        for (int child : children[node]) {
            if (child != parent) sum += dfs(child, node);
        }

        if (parent != -1) {
            minDiff = std::min(minDiff, std::llabs(total - 2 * sum));
        }

        return sum;
    }

public:
    /**
     * @param n     region count
     * @param edges tree edges (0-based)
     * @param pops  region populations
     * @return      minimum population difference after one cut
     */
    long long minDifference(int n, std::vector<std::vector<int>>& edges, std::vector<long long>& pops) {
        children.assign(n, {});

        for (auto& e : edges) {
            children[e[0]].push_back(e[1]);
            children[e[1]].push_back(e[0]);
        }

        population = pops;
        total = 0;

        for (long long p : pops) total += p;
        minDiff = LLONG_MAX;

        dfs(0, -1);
        return minDiff;
    }
};
```

```python
def min_difference(n: int, edges: list[list[int]], pops: list[int]) -> int:
    """
    @param n:     region count
    @param edges: tree edges (0-based)
    @param pops:  region populations
    @return:      minimum population difference after one cut
    """
    children = [[] for _ in range(n)]

    for u, v in edges:
        children[u].append(v)
        children[v].append(u)

    total = sum(pops)
    min_diff = float("inf")

    def dfs(node, parent):
        nonlocal min_diff
        total_sum = pops[node]

        for child in children[node]:
            if child != parent:
                total_sum += dfs(child, node)

        if parent != -1:
            min_diff = min(min_diff, abs(total - 2 * total_sum))

        return total_sum

    dfs(0, -1)
    return min_diff
```

```rust
impl Solution {
    /// @param n     region count
    /// @param edges tree edges (0-based)
    /// @param pops  region populations
    /// @return      minimum population difference after one cut
    pub fn min_difference(n: i32, edges: Vec<Vec<i32>>, pops: Vec<i64>) -> i64 {
        let n = n as usize;
        let mut children = vec![Vec::new(); n];

        for e in &edges {
            children[e[0] as usize].push(e[1] as usize);
            children[e[1] as usize].push(e[0] as usize);
        }

        let total: i64 = pops.iter().sum();
        let mut min_diff = i64::MAX;

        fn dfs(node: usize, parent: i64, children: &Vec<Vec<usize>>, pops: &Vec<i64>,
               total: i64, min_diff: &mut i64) -> i64 {
            let mut sum = pops[node];

            for &child in &children[node] {
                if child as i64 != parent {
                    sum += dfs(child, node as i64, children, pops, total, min_diff);
                }
            }

            if parent != -1 {
                *min_diff = (*min_diff).min((total - 2 * sum).abs());
            }

            sum
        }

        dfs(0, -1, &children, &pops, total, &mut min_diff);
        min_diff
    }
}
```

## Dry run

**Input:** star: node 0 (pop 20), children 1 (40), 2 (40).

```
total = 100.
dfs(1): leaf.  sum 40.  cut above 1: |100 - 80| = 20.  minDiff 20.
dfs(2): leaf.  sum 40.  cut above 2: |100 - 80| = 20.  minDiff 20.
dfs(0): sum = 20 + 40 + 40 = 100.  no cut above root.

Output: 20 ✓
```

Each non-root vertex evaluates the edge connecting it to its parent upon returning from recursion, ensuring every tree edge is tested exactly once. The `parent != -1` guard excludes the root vertex because there is no edge above the root. Computing $|\text{total} - 2 \cdot \text{sum}|$ per vertex reduces the entire problem to a single $O(N)$ post-order traversal.

## Complexity

**Time.** A single depth-first traversal visits each vertex and edge once:

$$
T(N) = O(N)
$$

**Space.** Storing the adjacency lists and the recursion stack requires linear space:

$$
S(N) = O(N)
$$

## Variants & follow-ups

- **Maximum Product of Splitted Binary Tree** (`tree/`): applies the identical post-order subtree-sum cut evaluation, maximizing $\text{sum} \cdot (\text{total} - \text{sum})$ rather than minimizing $|\text{total} - 2 \cdot \text{sum}|$.
- **Binary Tree Maximum Path Sum** ([5.4](../ch05-trees/binary-tree-maximum-path-sum.md)): uses the same post-order bottom-up return with a global optimum tracker.
- **Interview follow-up:** When asked why the cut is evaluated upon returning from recursion, note that a vertex's subtree sum is complete only after all descendant calls return. At that exact moment, the cut above the vertex can be scored in $O(1)$ time, and the `parent != -1` check prevents treating the root as having an incident parent edge.
