# 6.17 Max Area Of Island

> **Source:** [`src/main/kotlin/grid/MaxAreaOfIsland.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/MaxAreaOfIsland.kt)
> **Pattern:** sink-and-count DFS · **Core page**

## The Problem

Given a 0-indexed $m \times n$ binary grid `grid` in which `grid[r][c] == 1` represents land and `grid[r][c] == 0` represents water, an **island** is a maximal 4-directionally connected component of land cells (adjacent horizontally or vertically, never diagonally), and its **area** is the number of land cells in that component. Return an integer equal to the maximum area among all islands in `grid`. If the grid contains no land cells, return `0`.

- Constraints: $1 \le m, n \le 50$; `grid[r][c]` is `0` or `1`.

## Examples

```
Input:  grid = [[0,0,1,0,0,0,0,1,0,0,0,0,0],
                [0,0,0,0,0,0,0,1,1,1,0,0,0],
                [0,1,1,0,1,0,0,0,0,0,0,0,0],
                [0,1,0,0,1,1,0,0,1,0,1,0,0],
                [0,1,0,0,1,1,0,0,1,1,1,0,0],
                [0,0,0,0,0,0,0,0,0,0,1,0,0],
                [0,0,0,0,0,0,0,1,1,1,0,0,0],
                [0,0,0,0,0,0,0,1,1,0,0,0,0]]
Output: 6
Explanation: The six islands have areas 1, 4, 4, 5, 6, and 5. The largest island
             occupies cells (3,8), (3,10), (4,8), (4,9), (4,10), and (5,10) for
             area 6. Cell (5, 10) is only diagonally adjacent to (6, 9), so the
             5-cell island below it is a separate component.

Input:  grid = [[0,0,0,0,0,0,0,0]]
Output: 0
Explanation: Every cell in the 1 x 8 grid is water (0), so no island exists and the
             maximum island area is 0.
```

<figure>
<img src="../figures/ch06_max_area_of_island.svg" alt="Max Area Of Island diagram"/>
</figure>

## Intuition: In-Place Sinking and Recursive Area Accumulation

In the example grid, the largest connected cluster of `1` cells at the top-right has area `6`. To see how the search measures an island in one sweep, picture the smaller four-cell T-shaped island `[[0,0,1,0,0],[0,1,1,0,0],[0,0,1,0,0]]`: entering the first land cell `(0, 2)`, immediately overwriting it from `1` to `0` so it can never be entered again, and asking its four orthogonal neighbors how many remaining land cells they can reach collects `1` for `(0, 2)` plus `3` from the connected cells `(1, 2)`, `(2, 2)`, and `(1, 1)` for a total area of `4`.

**Why uncached component recounting fails.** On an $m \times n$ grid with $m$ rows and $n$ columns, launching a traversal from every land cell without permanently marking explored cells re-traverses an island of area $k$ (containing $k$ land cells) from all $k$ of its cells, inflating total work to $\Theta((m \cdot n)^2)$ when the grid is predominantly land. Worse, omitting a visited marker during the traversal itself allows orthogonally adjacent land cells to recurse back and forth indefinitely.

**Structural invariant.** The binary grid defines an implicit undirected graph whose connected components are pairwise disjoint islands. Because the problem requires only the maximum component cardinality and never queries component membership afterward, overwriting `grid[r][c] = 0` (*sinking* the cell) upon first entry partitions the land cells into disjoint DFS spanning trees. Letting `(r, c)` be the current land cell and $N(r, c)$ be the set of its four orthogonal neighbor coordinates `(nr, nc)`, every land cell is counted once and the area rooted at `(r, c)` satisfies the exact additive decomposition:

$$\text{area}(r, c) = 1 + \sum_{(nr, nc) \in N(r, c)} \text{area}(nr, nc)$$

In the algorithm, setting `grid[r][c] = 0` claims the leading `1` for the current cell, and each recursive call `dfs(nr, nc)` either returns `0` immediately at water or grid boundaries or sinks and accumulates an unexplored branch of the island.

This technique mirrors the sentinel marking in [6.16](surrounded-regions.md), applied here as permanent removal because the grid is not queried again after component areas are measured.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sinking each visited land cell (`grid[r][c] = 0`) embeds the visited set directly inside the input matrix. Each cell is expanded at most once, yielding $O(m \cdot n)$ time with zero auxiliary visited-table allocation.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The mutation `grid[r][c] = 0` must execute *before* the four recursive neighbor calls, rather than after them. Sinking on post-order unwind leaves `grid[r][c] == 1` while neighbors execute, causing immediate re-entry and stack overflow. In addition, in-place sinking destroys the caller's matrix; when input immutability is required, an auxiliary `BooleanArray` visited matrix must replace the mutation.

</div>

**State progression on `grid = [[0,0,1,0,0],[0,1,1,0,0],[0,0,1,0,0]]`.** The table below traces the sink-and-count DFS initiated at the first land cell `(0, 2)`:

| Step | Call | Guard / Action | Returned Value | Remaining Land Cells |
| --- | --- | --- | --- | --- |
| 1 | `dfs(0, 2)` | Sink `(0, 2) -> 0`; recurse on neighbors | Pending | `{(1,1), (1,2), (2,2)}` |
| 2 | `dfs(1, 2)` | Sink `(1, 2) -> 0`; recurse on neighbors | Pending | `{(1,1), (2,2)}` |
| 3 | `dfs(2, 2)` | Sink `(2, 2) -> 0`; all 4 neighbors `0`/OOB | `1` | `{(1,1)}` |
| 4 | `dfs(0, 2)` (from `(1, 2)`) | Already `0` (sunk) | `0` | `{(1,1)}` |
| 5 | `dfs(1, 1)` | Sink `(1, 1) -> 0`; all 4 neighbors `0`/OOB | `1` | `{}` |
| 6 | Unwind `dfs(1, 2)` | `1 + 1 (down) + 0 (up) + 0 (right) + 1 (left)` | `3` | `{}` |
| 7 | Unwind `dfs(0, 2)` | `1 + 3 (down) + 0 (up) + 0 (right) + 0 (left)` | `4` | `{}` |

The scan encounters no further `1` cells and returns `maxArea = 4`. In code, the guard clause and recursive area accumulation take the following form:

```kotlin
fun dfs(r: Int, c: Int): Int {
    if (r < 0 || c < 0 || r >= rows || c >= cols || grid[r][c] == 0) return 0

    grid[r][c] = 0                                // sink: visited
    return 1 + dfs(r+1, c) + dfs(r-1, c) + dfs(r, c+1) + dfs(r, c-1)
}

var maxArea = 0
for (r in 0 until rows)
    for (c in 0 until cols)
        if (grid[r][c] == 1) maxArea = maxOf(maxArea, dfs(r, c))
```

**In-place mutation as a visited set.** Setting `grid[r][c] = 0` implements the graph-traversal visited set from [6.x](../ch06-graphs/pattern-primer.md) directly inside the input matrix. Each land cell is consumed exactly once, eliminating auxiliary boolean matrices while guaranteeing termination and preventing double-counting.

**Recursive area decomposition.** The area of an island rooted at `(r, c)` equals `1` (for the current cell) plus the sum of areas discovered along its four orthogonal directions. The initial guard clause handles both out-of-bounds coordinates and water (or already sunken) cells by returning `0`, unifying boundary validation with the base case.

## Approach 1: Breadth-First Search per Island

Replacing the recursive depth-first traversal with an iterative queue-based breadth-first search applies the same sinking logic while counting dequeued land cells. It achieves identical $O(m \cdot n)$ time and space complexity and avoids call-stack overflow on very large grids.

## Approach 2: Sink-and-Count Depth-First Search (Optimal)

```kotlin
class MaxAreaOfIsland {
    /**
     * @param grid 0/1 grid
     * @return     max island area
     */
    fun maxAreaOfIsland(grid: Array<IntArray>): Int {
        if (grid.isEmpty()) return 0

        val (rows, cols) = grid.size to grid[0].size
        var maxArea = 0

        val directions = arrayOf(-1 to 0, 1 to 0, 0 to -1, 0 to 1)

        fun dfs(r: Int, c: Int): Int {
            if (r < 0 || c < 0 || r >= rows || c >= cols || grid[r][c] == 0) return 0

            grid[r][c] = 0                    // sink: visited
            return 1 + directions.sumOf { (dr, dc) -> dfs(r + dr, c + dc) }
        }

        for (r in 0 until rows) {
            for (c in 0 until cols) {
                if (grid[r][c] == 1) {
                    maxArea = maxOf(maxArea, dfs(r, c))
                }
            }
        }
        return maxArea
    }
}
```

```java
public class MaxAreaOfIsland {
    private int rows, cols;

    private int dfs(int[][] grid, int r, int c) {
        if (r < 0 || c < 0 || r >= rows || c >= cols || grid[r][c] == 0) return 0;

        grid[r][c] = 0;                       // sink: visited
        return 1 + dfs(grid, r + 1, c) + dfs(grid, r - 1, c)
                 + dfs(grid, r, c + 1) + dfs(grid, r, c - 1);
    }

    /**
     * @param grid 0/1 grid
     * @return     max island area
     */
    public int maxAreaOfIsland(int[][] grid) {
        rows = grid.length;
        cols = grid[0].length;
        int best = 0;

        for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++)
                if (grid[r][c] == 1) best = Math.max(best, dfs(grid, r, c));

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MaxAreaOfIsland {
    int rows, cols;

    int dfs(std::vector<std::vector<int>>& grid, int r, int c) {
        if (r < 0 || c < 0 || r >= rows || c >= cols || grid[r][c] == 0) return 0;

        grid[r][c] = 0;                       // sink: visited
        return 1 + dfs(grid, r + 1, c) + dfs(grid, r - 1, c)
                 + dfs(grid, r, c + 1) + dfs(grid, r, c - 1);
    }

public:
    /**
     * @param grid 0/1 grid
     * @return     max island area
     */
    int maxAreaOfIsland(std::vector<std::vector<int>>& grid) {
        rows = grid.size();
        cols = grid[0].size();
        int best = 0;

        for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++)
                if (grid[r][c] == 1) best = std::max(best, dfs(grid, r, c));

        return best;
    }
};
```

```python
def max_area_of_island(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1 grid
    @return:      max island area
    """
    rows, cols = len(grid), len(grid[0])
    best = 0

    def dfs(r: int, c: int) -> int:
        if r < 0 or c < 0 or r >= rows or c >= cols or grid[r][c] == 0:
            return 0

        grid[r][c] = 0                    # sink: visited
        return 1 + dfs(r + 1, c) + dfs(r - 1, c) + dfs(r, c + 1) + dfs(r, c - 1)

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                best = max(best, dfs(r, c))

    return best
```

```rust
impl Solution {
    /// @param grid 0/1 grid
    /// @return     max island area
    pub fn max_area_of_island(mut grid: Vec<Vec<i32>>) -> i32 {
        let (rows, cols) = (grid.len(), grid[0].len());
        let mut best = 0;

        fn dfs(grid: &mut Vec<Vec<i32>>, r: i32, c: i32, rows: i32, cols: i32) -> i32 {
            if r < 0 || c < 0 || r >= rows || c >= cols || grid[r as usize][c as usize] == 0 {
                return 0;
            }
            grid[r as usize][c as usize] = 0;        // sink: visited
            1 + dfs(grid, r + 1, c, rows, cols) + dfs(grid, r - 1, c, rows, cols)
              + dfs(grid, r, c + 1, rows, cols) + dfs(grid, r, c - 1, rows, cols)
        }

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] == 1 {
                    best = best.max(dfs(&mut grid, r as i32, c as i32, rows as i32, cols as i32));
                }
            }
        }

        best
    }
}
```

## Dry Run

**Input:** `grid = [[0,0,1,0,0],[0,1,1,0,0],[0,0,1,0,0]]`.

```
Scan encounters land at (0,2):
  dfs(0,2): sink (0,2) -> 1 + dfs(1,2) + dfs(-1,2) + dfs(0,3) + dfs(0,1)
    dfs(1,2): sink (1,2) -> 1 + dfs(2,2) + dfs(0,2) + dfs(1,3) + dfs(1,1)
      dfs(2,2): sink (2,2) -> 1 + 0 + 0 + 0 + 0 = 1
      dfs(0,2): already 0 -> 0
      dfs(1,3): water -> 0
      dfs(1,1): sink (1,1) -> 1 + 0 + 0 + 0 + 0 = 1
    dfs(1,2) returns 1 + 1 + 0 + 0 + 1 = 3
  dfs(0,2) returns 1 + 3 + 0 + 0 + 0 = 4

Remaining cells are all 0 -> maxArea = 4.
```

Sinking each cell immediately upon entry guarantees that every cell in the four-cell T-shaped island is counted exactly once. Without the `grid[r][c] = 0` mutation prior to recursing, adjacent cells would revisit one another indefinitely or double-count shared subcomponents. Out-of-bounds indices and water cells short-circuit to `0`, bounding the flood fill strictly to the component perimeter.

## Complexity

Let $m$ denote the number of rows and $n$ denote the number of columns in the grid.

**Time.** Every cell in the $m \times n$ grid is scanned once by the outer loops and visited at most once by `dfs`, with four constant-time neighbor checks per land cell:

$$
T(m, n) = O(m \cdot n)
$$

Once a land cell is overwritten from `1` to `0`, no later outer-loop iteration or recursive call expands its neighbors again.

**Space.** No auxiliary visited array is allocated, so memory consumption is governed by the worst-case recursion stack depth when the entire grid forms a single connected island:

$$
S(m, n) = O(m \cdot n)
$$

Every active frame on the recursion stack corresponds to a distinct land cell waiting for its four neighbor calls to return.

## Variants and Follow-Ups

Several grid-traversal problems share this exact connected-component architecture. **Number Of Islands** (`grid/NumberOfIslands.kt`) increments a component counter per top-level flood fill rather than summing cell counts. **Making A Large Island** ([6.20](making-a-large-island.md), `grid/MakingALargeIsland.kt`) extends the problem by permitting a single `0`-to-`1` flip, which requires stamping distinct component IDs rather than sinking cells to `0`. **Surrounded Regions** ([6.16](surrounded-regions.md)) uses the same DFS mechanics seeded exclusively from boundary cells.

In system-design and interview discussions, mutating the input grid represents an explicit tradeoff between space efficiency and input immutability. Overwriting `1` with `0` performs $O(1)$ bookkeeping with zero heap allocation, but it destroys the caller's matrix. When the caller requires the input grid to remain unmodified (for example, under concurrent reads or shared immutable buffers), an auxiliary `BooleanArray` visited matrix or a coordinate hash set preserves immutability at the cost of $O(m \cdot n)$ additional space.
