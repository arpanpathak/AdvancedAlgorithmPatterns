# 6.23 N-Coloring Greedy (Flower Planting)

> **Source:** [`src/main/kotlin/graph/NColoringGreedy.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/NColoringGreedy.kt) (with `WelshPowellClean.kt` for degree-ordered greedy coloring)
> **Pattern:** greedy vertex coloring · **Core page**

## The Problem

Given an integer `n` representing `n` gardens (vertices) labeled `1` through `n` (1-indexed) and an array `paths` where `paths[i] = [x_i, y_i]` denotes an undirected edge between gardens `x_i` and `y_i`, assign each garden a flower type (color) from $\{1, 2, 3, 4\}$ so that no two adjacent gardens share the same color. Return a 0-indexed integer array `answer` of length `n` where `answer[i]` is the color in $\{1, 2, 3, 4\}$ assigned to garden `i + 1`. Because every vertex has degree at most `3`, a valid coloring is guaranteed to exist; if multiple valid colorings exist, any valid assignment is accepted. The graph may be disconnected or contain no edges (`paths = []`, in which case every garden may receive color `1`).

- Constraints: $1 \le n \le 10^4$; $0 \le |\text{paths}| \le 2 \times 10^4$; each vertex has degree at most $3$; no self-loops or duplicate edges.

## Examples

```
Input:  n = 3, paths = [[1,2],[2,3],[3,1]]
Output: [1,2,3]
Explanation: Gardens 1, 2, and 3 form a triangle (every pair is adjacent). Processing
             in order: garden 1 takes color 1; garden 2 borders garden 1 (color 1) so
             it takes color 2; garden 3 borders gardens 1 and 2 (colors 1 and 2) so
             it takes color 3.

Input:  n = 4, paths = [[1,2],[3,4]]
Output: [1,2,1,2]
Explanation: The graph has two disconnected edges (1, 2) and (3, 4). Garden 1 takes
             color 1 and its neighbor garden 2 takes color 2. Garden 3 has no colored
             neighbors, so it reuses color 1, and its neighbor garden 4 takes color 2.
```

<figure>
<img src="../figures/ch06_n_coloring_greedy.svg" alt="N-Coloring Greedy (Flower Planting) diagram"/>
</figure>

## Intuition: Avoiding Neighbor Colors Greedily

Consider planting four flower types (`1, 2, 3, 4`) in the triangle example `n = 3, paths = [[1,2],[2,3],[3,1]]` (shifted to 0-based gardens `0, 1, 2`). Garden `0` has no colored neighbors yet, so it takes flower `1`. Garden `1` borders garden `0` (flower `1`), so it takes the smallest free flower `2`. Garden `2` borders gardens `0` and `1` (flowers `1` and `2`), so it takes flower `3`. Even when a garden has the maximum allowed `3` neighbors and each neighbor already holds a distinct flower type, those neighbors can occupy at most `3` of the `4` available types, leaving at least one valid flower free without ever undoing an earlier choice.

Determining whether a general graph with $n$ vertices admits a $k$-coloring using $k \ge 3$ colors is NP-complete, and an exhaustive search over all $4^n$ assignments requires exponential time, which is intractable for $n \le 10^4$. On an unrestricted graph, greedy coloring can also fail to find a valid $k$-coloring because an early arbitrary color choice can exhaust all $k$ colors in a later vertex's neighborhood, forcing backtracking.

Here, letting $\Delta$ denote the maximum vertex degree in the graph, the degree constraint $\Delta \le 3$ eliminates backtracking altogether. Greedy vertex coloring iterates through the vertices in sequence and assigns each vertex the **smallest available color not currently assigned to any of its neighbors**.

<div class="callout keyidea">
<span class="label">Key idea</span>

**The $\Delta + 1$ pigeonhole invariant:** Because every vertex has degree at most $\Delta = 3$, at most $3$ distinct colors can be occupied by its neighbors at the moment that vertex is processed. With $4 = \Delta + 1$ colors available in $\{1, 2, 3, 4\}$, the pigeonhole principle guarantees that at least one color remains unused at every step, so greedy assignment never requires backtracking in any vertex ordering. In code, scanning `graph[i]` marks at most `3` slots in `used[1..4]`, guaranteeing that the inner `1..4` loop always finds an unmarked color and assigns `colors[i]`.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Input edges in `paths` use 1-based vertex identifiers (`1..n`), so every endpoint must be shifted by `- 1` when constructing the 0-indexed adjacency list. In addition, `colors[neighbor] == 0` represents an uncolored neighbor and must be ignored when populating `used[1..4]` so that uncolored vertices do not interfere with valid color availability.

</div>

Tracing the triangle example `n = 3, paths = [[1,2], [2,3], [3,1]]` (shifted to 0-based vertices `0, 1, 2`) demonstrates the single-pass assignment:

| Step | Vertex (`i`) | Adjacent Vertices | Neighbor Colors Used | Smallest Free Color | `colors` After Step |
| :--- | :---: | :--- | :--- | :---: | :--- |
| 1 | `0` | `[1, 2]` | `{}` | `1` | `[1, 0, 0]` |
| 2 | `1` | `[0, 2]` | `{1}` | `2` | `[1, 2, 0]` |
| 3 | `2` | `[0, 1]` | `{1, 2}` | `3` | `[1, 2, 3]` |

The core loop applies this neighbor-avoidance invariant directly:

```kotlin
val colors = IntArray(n)          // 1..4

for (i in 0 until n) {
    val used = colors of i's neighbors (as a boolean set)
    for (color in 1..4) if (color not in used) { colors[i] = color; break }
}
```

**Correctness under the degree bound:** Because at least one color in $\{1, 2, 3, 4\}$ remains available at every vertex, local greedy choice is globally sufficient, matching the pattern discussed in [Section 11.0](../ch11-greedy/pattern-primer.md).

**Role of degree ordering in Welsh-Powell:** The Welsh-Powell heuristic sorts vertices in descending order of degree before applying greedy coloring. On general graphs, processing high-degree vertices first often reduces the total number of colors used, although under the $\Delta \le 3$ bound an arbitrary vertex ordering already guarantees a valid $4$-coloring.

## Approach 1: Exhaustive Search ($O(4^n)$)

Enumerating all $4^n$ color assignments and verifying adjacency constraints produces a valid coloring, but exponential complexity makes it intractable for $n \le 10^4$.

## Approach 2: Greedy Coloring with Neighbor-Color Avoidance (Optimal)

```kotlin
class NColoringGreedy {
    /**
     * @param n     vertex count
     * @param paths undirected edges (1-based)
     * @return      a valid 4-coloring
     */
    fun gardenNoAdj(n: Int, paths: Array<IntArray>): IntArray {
        val graph = Array(n) { mutableListOf<Int>() }
        for ((u, v) in paths) {
            graph[u - 1].add(v - 1)
            graph[v - 1].add(u - 1)
        }

        val colors = IntArray(n)

        for (i in 0 until n) {
            val used = BooleanArray(5)          // colors 1..4
            for (neighbor in graph[i]) {
                if (colors[neighbor] != 0) used[colors[neighbor]] = true
            }

            for (color in 1..4) {
                if (!used[color]) {
                    colors[i] = color
                    break
                }
            }
        }
        return colors
    }
}
```

```java
import java.util.*;

public class NColoringGreedy {
    /**
     * @param n     vertex count
     * @param paths undirected edges (1-based)
     * @return      a valid 4-coloring
     */
    public int[] gardenNoAdj(int n, int[][] paths) {
        List<Integer>[] graph = new ArrayList[n];

        for (int i = 0; i < n; i++) graph[i] = new ArrayList<>();

        for (int[] p : paths) {
            graph[p[0] - 1].add(p[1] - 1);
            graph[p[1] - 1].add(p[0] - 1);
        }

        int[] colors = new int[n];

        for (int i = 0; i < n; i++) {
            boolean[] used = new boolean[5];

            for (int nb : graph[i]) if (colors[nb] != 0) used[colors[nb]] = true;

            for (int c = 1; c <= 4; c++) {
                if (!used[c]) { colors[i] = c; break; }
            }
        }

        return colors;
    }
}
```

```cpp
#include <vector>

class NColoringGreedy {
public:
    /**
     * @param n     vertex count
     * @param paths undirected edges (1-based)
     * @return      a valid 4-coloring
     */
    std::vector<int> gardenNoAdj(int n, std::vector<std::vector<int>>& paths) {
        std::vector<std::vector<int>> graph(n);

        for (auto& p : paths) {
            graph[p[0] - 1].push_back(p[1] - 1);
            graph[p[1] - 1].push_back(p[0] - 1);
        }

        std::vector<int> colors(n, 0);

        for (int i = 0; i < n; i++) {
            bool used[5] = {false};

            for (int nb : graph[i]) if (colors[nb]) used[colors[nb]] = true;

            for (int c = 1; c <= 4; c++) {
                if (!used[c]) { colors[i] = c; break; }
            }
        }

        return colors;
    }
};
```

```python
def garden_no_adj(n: int, paths: list[list[int]]) -> list[int]:
    """
    @param n:     vertex count
    @param paths: undirected edges (1-based)
    @return:      a valid 4-coloring
    """
    graph = [[] for _ in range(n)]

    for u, v in paths:
        graph[u - 1].append(v - 1)
        graph[v - 1].append(u - 1)

    colors = [0] * n

    for i in range(n):
        used = {colors[nb] for nb in graph[i] if colors[nb]}

        for c in range(1, 5):
            if c not in used:
                colors[i] = c
                break

    return colors
```

```rust
impl Solution {
    /// @param n     vertex count
    /// @param paths undirected edges (1-based)
    /// @return      a valid 4-coloring
    pub fn garden_no_adj(n: i32, paths: Vec<Vec<i32>>) -> Vec<i32> {
        let n = n as usize;
        let mut graph = vec![Vec::new(); n];

        for p in &paths {
            graph[p[0] as usize - 1].push(p[1] as usize - 1);
            graph[p[1] as usize - 1].push(p[0] as usize - 1);
        }

        let mut colors = vec![0; n];

        for i in 0..n {
            let mut used = [false; 5];

            for &nb in &graph[i] {
                if colors[nb] != 0 { used[colors[nb] as usize] = true; }
            }

            for c in 1..=4 {
                if !used[c as usize] { colors[i] = c; break; }
            }
        }

        colors
    }
}
```

## Dry Run

**Input:** `n = 3, paths = [[1,2],[2,3],[3,1]]`.

```
0-indexed adjacency list:
  graph[0] = [1, 2]
  graph[1] = [0, 2]
  graph[2] = [0, 1]

Initial: colors = [0, 0, 0]

Step | i | graph[i] | used[1..4] from neighbors | First free c | colors
-----+---+----------+---------------------------+--------------+----------
  1  | 0 | [1, 2]   | {}                        | 1            | [1, 0, 0]
  2  | 1 | [0, 2]   | {1}                       | 2            | [1, 2, 0]
  3  | 2 | [0, 1]   | {1, 2}                    | 3            | [1, 2, 3]

Output: [1, 2, 3]
```

Because every vertex has at most $3$ neighbors, the loop searching for an unused color in `1..4` always succeeds; correctness follows directly from the degree bound ($\Delta + 1 \le 4$). On a path graph `[[1,2],[2,3]]`, the algorithm produces `[1,2,1]`, reusing color `1` whenever adjacency permits.

## Complexity

Let $V = n$ denote the number of vertices (gardens) and $E = |\text{paths}|$ denote the number of undirected edges.

**Time.** Building the adjacency list and inspecting each vertex's neighbors visits every vertex and edge a constant number of times:

$$
T(V, E) = O(V + E)
$$

Each edge is inserted into two adjacency lists once, and each vertex scans its at most three neighbors plus the constant four-color array `used`.

**Space.** Storing the adjacency list and the color array requires:

$$
S(V, E) = O(V + E)
$$

The adjacency list `graph` stores `2E` neighbor entries across `V` lists, and the output array `colors` stores `V` integers.

## Variants & Follow-Ups

- **Is Graph Bipartite** ([6.4](is-graph-bipartite.md)): The $2$-coloring decision problem, solved via breadth-first or depth-first traversal.
- **Welsh-Powell algorithm** (`graph/NColoringGraph.kt`): Degree-ordered greedy coloring that often uses fewer colors on general graphs.
- **Correctness question:** *Why does the degree bound make greedy coloring exact here?* Because every vertex has at most $3$ neighbors, at most $3$ colors are forbidden at any step, guaranteeing that at least one of the $4$ colors is available without backtracking. In contrast, determining the minimum chromatic number of an arbitrary graph is NP-hard because the $\Delta + 1$ bound can be much larger than the true chromatic number.
