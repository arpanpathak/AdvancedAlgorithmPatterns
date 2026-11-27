# 6.21 Number Of Islands II

> **Source:** [`src/main/kotlin/disjointset/NumerOfIsland_II_Optimized.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/disjointset/NumerOfIsland_II_Optimized.kt)
> **Pattern:** online Union-Find · **Core page**

## The Problem

Starting from an empty $m \times n$ grid of water (`0`), land cells (`1`) are added one by one according to the sequence `positions`, where each entry `[r, c]` specifies a 0-indexed grid coordinate ($0 \le r < m$, $0 \le c < n$). Two land cells belong to the same island if they are four-directionally adjacent (horizontally or vertically, not diagonally). If `positions` repeats a coordinate that is already land, the grid and island count remain unchanged. Return a list of length `positions.size` recording the **number of distinct islands after each placement**.

- Constraints: $1 \le m, n \le 10^3$; $0 \le |\text{positions}| \le 10^4$; $0 \le r < m$, $0 \le c < n$.

## Examples

```
Input:  m = 3, n = 3, positions = [[0,0],[0,1],[1,2],[2,1]]
Output: [1,1,2,3]
Explanation: Placing land at (0,0) forms 1 island. Placing land at (0,1) merges
             with (0,0), keeping the count at 1. Placing land at (1,2) adds a
             second disjoint island (count = 2). Placing land at (2,1) is only
             diagonally adjacent to (1,2), forming a third island (count = 3).

Input:  m = 3, n = 3, positions = [[0,0],[0,1],[1,2],[1,1],[1,1]]
Output: [1,1,2,1,1]
Explanation: After (0,0), (0,1), and (1,2), there are 2 islands: {(0,0),(0,1)}
             and {(1,2)}. Placing land at (1,1) touches both (0,1) and (1,2),
             merging the two islands into 1. Repeating (1,1) is a duplicate
             placement and leaves the island count unchanged at 1.
```

<figure>
<img src="../figures/ch06_number_of_islands_ii.svg" alt="Number Of Islands II diagram"/>
</figure>

## Intuition: Dynamic Connectivity via Union-Find

Consider the $3 \times 3$ water grid from the example with placements `[[0,0], [0,1], [1,2], [2,1]]`. Placing land at `(0, 0)` creates the first island (`count = 1`). Placing land at `(0, 1)` lands right next to `(0, 0)`, so the new cell merges with the existing island and the total stays `1`. Next, `(1, 2)` has no orthogonal land neighbors and becomes a second island (`count = 2`). Finally, `(2, 1)` sits diagonally from `(1, 2)` rather than four-directionally adjacent, so it forms a third island (`count = 3`), producing `[1, 1, 2, 3]`.

Let $m$ and $n$ denote the grid row and column counts, and let $k = |\text{positions}|$ denote the number of land placements. Re-running a full grid breadth-first or depth-first search after each of the $k$ placements requires $O(m \cdot n)$ work per placement, totaling $O(k \cdot m \cdot n)$ time. Under the constraints $k \le 10^4$ and $m, n \le 10^3$, repeated traversal reaches $10^{10}$ operations and exceeds time limits. Static connected-component labeling also breaks down under online updates because a single newly placed land cell can simultaneously merge up to four previously disjoint islands.

Instead, a Disjoint Set Union (Union-Find) structure maps each grid coordinate $(r, c)$ to a unique flattened index `id = r * n + c` in $[0, m \cdot n - 1]$ and maintains connected components incrementally. Each newly placed land cell starts as a singleton island (incrementing `count` by $1$), and merging it with each four-directionally adjacent land cell belonging to a different component decrements `count` by $1$.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Incremental component-count invariant:** Encode water cells with the sentinel `parent[id] = -1` and land cells with `parent[id] >= 0`. When a water cell becomes land, `count` increases by $1$ for the new singleton tree. Each subsequent union between two distinct component roots (`rootA != rootB`) merges two islands into one and decrements `count` by $1$. Because land is never removed, `count` equals the exact number of islands after every placement in amortized $O(\alpha(m \cdot n))$ time per step, where $\alpha(m \cdot n)$ is the inverse Ackermann function over the $m \cdot n$ cells (at most $4$ for all practical grid sizes).

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two boundary conditions can corrupt `count` if left unguarded: (1) **duplicate placements** in `positions` (adding land to a cell where `parent[id] != -1`) must record the unchanged `count` and `continue` immediately instead of incrementing `count`; (2) **same-component neighbors** (for example, a new cell touching two arms of the same U-shaped island) must be filtered by `rootA != rootB` so `count` is decremented only when two distinct components merge.

</div>

Tracing `m = 3, n = 3, positions = [[0,0], [0,1], [1,2], [2,1]]` shows how local unions update the component counter:

| Step | Placement `(r, c)` | Flattened `id` | Land Neighbors Found | Unions Performed | `count` After | Output Prefix |
| :--- | :---: | :---: | :--- | :--- | :---: | :--- |
| 1 | `(0, 0)` | `0` | None | None (`+1`) | 1 | `[1]` |
| 2 | `(0, 1)` | `1` | `(0, 0)` (`id = 0`) | `union(1, 0)` (`+1 - 1`) | 1 | `[1, 1]` |
| 3 | `(1, 2)` | `5` | None | None (`+1`) | 2 | `[1, 1, 2]` |
| 4 | `(2, 1)` | `7` | None (`(1, 2)` is diagonal) | None (`+1`) | 3 | `[1, 1, 2, 3]` |

The core online Union-Find loop implements this invariant directly:

```kotlin
val parent = IntArray(m * n) { -1 }     // -1 = water
var count = 0

fun find(i: Int): Int {                 // path compression
    if (parent[i] != i) parent[i] = find(parent[i])
    return parent[i]
}

for ((r, c) in positions) {
    val id = r * n + c
    if (parent[id] != -1) { result.add(count); continue }   // duplicate placement

    parent[id] = id
    count++

    for ((dr, dc) in dirs) {
        val nr = r + dr; val nc = c + dc
        if (inBounds && parent[nr * n + nc] != -1) {
            if (union(id, nr * n + nc)) count--    // merged two islands
        }
    }
    result.add(count)
}
```

**Sentinel encoding for water (`-1`):** Initializing `parent` to `-1` allows the array to serve simultaneously as the disjoint-set parent table and as the land-occupancy indicator (`parent[id] != -1`), eliminating the need for a separate boolean grid.

**Component-count invariant:** Decrementing `count` upon each union of two distinct roots keeps the connected-component count exact after every operation. This extends the Union-Find structure from [Section 6.15](accounts-merge.md) with an incrementally maintained component counter.

## Approach 1: Repeated Breadth-First Search ($O(k \cdot mn)$)

Running a full grid traversal to recount connected components after each of the $k$ placements is correct, but $O(k \cdot mn)$ time is too slow for $k \le 10^4$ and $m, n \le 10^3$.

## Approach 2: Online Union-Find (Optimal)

```kotlin
class NumberOfIsland_II_Optimized {
    /**
     * @param m         rows
     * @param n         cols
     * @param positions placements in order
     * @return          island count after each placement
     */
    fun numIslands2(m: Int, n: Int, positions: Array<IntArray>): List<Int> {
        val parent = IntArray(m * n) { -1 }
        val result = mutableListOf<Int>()
        val dirs = arrayOf(0 to 1, 1 to 0, 0 to -1, -1 to 0)
        var count = 0

        fun find(i: Int): Int {
            if (parent[i] != i) parent[i] = find(parent[i])
            return parent[i]
        }

        for ((r, c) in positions) {
            val id = r * n + c
            if (parent[id] != -1) { result.add(count); continue }

            parent[id] = id
            count++

            for ((dr, dc) in dirs) {
                val nr = r + dr
                val nc = c + dc
                if (nr in 0 until m && nc in 0 until n && parent[nr * n + nc] != -1) {
                    val rootA = find(id)
                    val rootB = find(nr * n + nc)
                    if (rootA != rootB) {
                        parent[rootA] = rootB     // union
                        count--
                    }
                }
            }
            result.add(count)
        }
        return result
    }
}
```

```java
import java.util.*;

public class NumberOfIslandsII {
    private int find(int[] parent, int i) {
        if (parent[i] != i) parent[i] = find(parent, parent[i]);
        return parent[i];
    }

    /**
     * @param m         rows
     * @param n         cols
     * @param positions placements in order
     * @return          island count after each placement
     */
    public List<Integer> numIslands2(int m, int n, int[][] positions) {
        int[] parent = new int[m * n];
        Arrays.fill(parent, -1);
        List<Integer> result = new ArrayList<>();
        int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
        int count = 0;

        for (int[] p : positions) {
            int r = p[0], c = p[1];
            int id = r * n + c;
            if (parent[id] != -1) { result.add(count); continue; }

            parent[id] = id;
            count++;

            for (int[] d : dirs) {
                int nr = r + d[0], nc = c + d[1];
                if (nr >= 0 && nr < m && nc >= 0 && nc < n && parent[nr * n + nc] != -1) {
                    int a = find(parent, id), b = find(parent, nr * n + nc);
                    if (a != b) { parent[a] = b; count--; }
                }
            }
            result.add(count);
        }

        return result;
    }
}
```

```cpp
#include <vector>

class NumberOfIslandsII {
    int find(std::vector<int>& parent, int i) {
        if (parent[i] != i) parent[i] = find(parent, parent[i]);
        return parent[i];
    }

public:
    /**
     * @param m         rows
     * @param n         cols
     * @param positions placements in order
     * @return          island count after each placement
     */
    std::vector<int> numIslands2(int m, int n, std::vector<std::vector<int>>& positions) {
        std::vector<int> parent(m * n, -1);
        std::vector<int> result;
        int dirs[4][2] = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
        int count = 0;

        for (auto& p : positions) {
            int r = p[0], c = p[1];
            int id = r * n + c;
            if (parent[id] != -1) { result.push_back(count); continue; }

            parent[id] = id;
            count++;

            for (auto& d : dirs) {
                int nr = r + d[0], nc = c + d[1];
                if (nr >= 0 && nr < m && nc >= 0 && nc < n && parent[nr * n + nc] != -1) {
                    int a = find(parent, id), b = find(parent, nr * n + nc);
                    if (a != b) { parent[a] = b; count--; }
                }
            }
            result.push_back(count);
        }

        return result;
    }
};
```

```python
def num_islands2(m: int, n: int, positions: list[list[int]]) -> list[int]:
    """
    @param m:         rows
    @param n:         cols
    @param positions: placements in order
    @return:          island count after each placement
    """
    parent = [-1] * (m * n)
    result = []
    dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))
    count = 0

    def find(i):
        if parent[i] != i:
            parent[i] = find(parent[i])

        return parent[i]

    for r, c in positions:
        idx = r * n + c
        if parent[idx] != -1:
            result.append(count)
            continue

        parent[idx] = idx
        count += 1

        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and parent[nr * n + nc] != -1:
                a, b = find(idx), find(nr * n + nc)
                if a != b:
                    parent[a] = b
                    count -= 1

        result.append(count)

    return result
```

```rust
impl Solution {
    /// @param m         rows
    /// @param n         cols
    /// @param positions placements in order
    /// @return          island count after each placement
    pub fn num_islands2(m: i32, n: i32, positions: Vec<Vec<i32>>) -> Vec<i32> {
        let (m, n) = (m as usize, n as usize);
        let mut parent = vec![-1i32; m * n];
        let mut result = Vec::new();
        let dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)];
        let mut count = 0i32;

        fn find(parent: &mut Vec<i32>, mut i: usize) -> usize {
            while parent[i] as usize != i {
                parent[i] = parent[parent[i] as usize];
                i = parent[i] as usize;
            }

            i
        }

        for p in positions {
            let (r, c) = (p[0] as usize, p[1] as usize);
            let id = r * n + c;
            if parent[id] != -1 { result.push(count); continue; }

            parent[id] = id as i32;
            count += 1;

            for (dr, dc) in dirs {
                let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                if nr >= 0 && nc >= 0 && (nr as usize) < m && (nc as usize) < n {
                    let nid = nr as usize * n + nc as usize;
                    if parent[nid] != -1 {
                        let (a, b) = (find(&mut parent, id), find(&mut parent, nid));
                        if a != b { parent[a] = b as i32; count -= 1; }
                    }
                }
            }
            result.push(count);
        }

        result
    }
}
```

## Dry Run

**Input:** `m = 3`, `n = 3`, `positions = [[0,0],[0,1],[1,2],[2,1]]`.

```
init:   parent = [-1, -1, -1, -1, -1, -1, -1, -1, -1]   count = 0   result = []

step 1: place (0, 0) -> id = 0   parent[0] = 0, count = 1
        orthogonal land neighbors: none
        result = [1]

step 2: place (0, 1) -> id = 1   parent[1] = 1, count = 2
        orthogonal land neighbor: (0, 0) (id = 0)
        find(1) = 1 != find(0) = 0 -> parent[1] = 0, count = 1
        result = [1, 1]

step 3: place (1, 2) -> id = 5   parent[5] = 5, count = 2
        orthogonal land neighbors: none
        result = [1, 1, 2]

step 4: place (2, 1) -> id = 7   parent[7] = 7, count = 3
        orthogonal land neighbors: none ((1, 2) is diagonal)
        result = [1, 1, 2, 3]

return [1, 1, 2, 3]
```

Each placement updates the component count locally: `+1` for the newly created land cell and `-1` for each merge of two distinct components. The `-1` sentinel in `parent` distinguishes water from land, while path compression keeps each `find` operation near constant amortized time.

## Complexity

**Time.** Let $k = |\text{positions}|$ be the number of land placements and $\alpha = \alpha(m \cdot n)$ be the inverse Ackermann function over the $m \cdot n$ grid cells. Each placement performs at most $4$ union operations:

$$
T(k) = O(k \cdot \alpha)
$$

In the algorithm, each placement checks four orthogonal neighbors and runs at most four path-compressed `find` and `union` updates on `parent`, after a one-time $O(m \cdot n)$ initialization of the `parent` array to `-1`.

**Space.** Storing the `parent` array over the $m \times n$ grid requires:

$$
S = O(m \cdot n)
$$

A single flat `parent` array of length $m \cdot n$ tracks both land occupancy (via the `-1` water sentinel) and disjoint-set parent pointers without allocating a separate boolean grid.

## Variants & Follow-Ups

- **Accounts Merge** ([6.15](accounts-merge.md)): Applies Union-Find to group equivalent accounts by shared email addresses.
- **Redundant Connection** ([6.11](redundant-connection.md)): Uses Union-Find to identify the first edge that creates a cycle in an undirected graph.
- **Correctness question:** *Why is `count` decremented only on a merge of distinct roots?* Only a union between two different components (`a != b`) reduces the number of islands by one. Guarding against duplicate placements (`parent[id] != -1`) and same-component neighbors (`a == b`) prevents erroneous decrements.
