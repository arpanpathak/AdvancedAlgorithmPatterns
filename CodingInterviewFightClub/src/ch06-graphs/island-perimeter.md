# 6.22 Island Perimeter

> **Source:** [`src/main/kotlin/grid/IslandPerimeter.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/IslandPerimeter.kt)
> **Pattern:** count exposed edges · **Core page**

## The Problem

Given a 0-indexed $m \times n$ binary grid `grid` where `grid[r][c] == 1` represents a unit square of land (side length `1`) and `grid[r][c] == 0` represents water, land cells are connected 4-directionally (horizontally and vertically, never diagonally) and the region outside the grid is entirely water. Return an integer equal to the total **perimeter** of the single island: the count of unit-length land-cell sides that border either a water cell or the outer grid boundary. A single isolated land cell has perimeter `4`.

- Constraints: $1 \le m, n \le 100$; `grid[r][c]` is `0` or `1`; the grid contains exactly one 4-directionally connected island with no internal lakes.

## Examples

```
Input:  grid = [[0,1,0,0],[1,1,1,0],[0,1,0,0],[1,1,0,0]]
Output: 16
Explanation: The island contains 7 land cells: (0,1), (1,0), (1,1), (1,2), (2,1), (3,0),
             and (3,1). Counting exposed sides per cell in row-major order yields
             3 + 3 + 0 + 3 + 2 + 3 + 2 = 16 (equivalently, 4 * 7 - 2 * 6 = 16 across
             6 shared internal edges).

Input:  grid = [[1,0]]
Output: 4
Explanation: The single land cell at (0, 0) borders the top, bottom, and left grid
             boundaries and the water cell at (0, 1) on the right, contributing all
             4 of its unit sides to the perimeter.
```

<figure>
<img src="../figures/ch06_island_perimeter.svg" alt="Island Perimeter diagram"/>
</figure>

## Intuition: Counting Exposed Edges

Consider the example $4 \times 4$ grid `[[0,1,0,0],[1,1,1,0],[0,1,0,0],[1,1,0,0]]`, which contains 7 land cells (`1`s). Look at two contrasting land cells: `(0, 1)` sits against the top border with water (`0`) on its left and right and land below, so 3 of its 4 unit sides face outward; by contrast, `(1, 1)` is surrounded by land on all four sides, so it contributes `0` to the perimeter. Summing the exposed sides across all 7 land cells in row-major order (`3 + 3 + 0 + 3 + 2 + 3 + 2`) produces `16` directly without ever tracing connected paths.

**Why full graph traversal is unnecessary.** On a grid with $m$ rows and $n$ columns, locating the first land cell and running DFS or BFS across the island computes the correct perimeter, but it requires $O(m \cdot n)$ auxiliary memory for a visited matrix and recursion stack (or queue). Because the grid contains a single island and perimeter is a purely local edge property, graph connectivity bookkeeping adds space overhead without reducing time complexity.

**Structural invariant.** Every land cell `(r, c)` has four unit-length sides. A side lies on the island's perimeter if and only if the orthogonal neighbor across that side either lies outside the grid boundaries or contains water (`0`). Letting $|\text{land}|$ denote the total number of land cells and $|\text{shared edges}|$ denote the number of internal edges between orthogonally adjacent land cells, every internal edge hides two unit sides (one from each neighboring land cell), yielding the global identity:

$$
\text{perimeter} = 4 \cdot |\text{land}| - 2 \cdot |\text{shared edges}|
$$

In the algorithm, checking the four orthogonal neighbors of each `1` cell and incrementing `perimeter` whenever a direction faces water or the grid border evaluates this exact sum in a single row-major scan without counting shared edges separately.

<div class="callout keyidea">
<span class="label">Key idea</span>

Perimeter decomposes additively across individual land cells: each land cell contributes the number of its four orthogonal directions that face water (`0`) or the grid boundary. A single nested loop computes the exact perimeter in $O(m \cdot n)$ time and $O(1)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Dereferencing `grid[r - 1][c]`, `grid[r + 1][c]`, `grid[r][c - 1]`, or `grid[r][c + 1]` without short-circuit boundary guards raises an out-of-bounds error whenever a land cell touches the matrix border. Each directional predicate must test the boundary condition (`r == 0`, `r == m - 1`, `c == 0`, `c == n - 1`) before indexing the neighbor.

</div>

**State progression on `grid = [[0,1,0,0],[1,1,1,0],[0,1,0,0],[1,1,0,0]]`.** The table below records the four directional checks for every land cell encountered in row-major order:

| Land Cell `(r, c)` | Top | Bottom | Left | Right | Exposed Sides | Running `perimeter` |
| --- | --- | --- | --- | --- | --- | --- |
| `(0, 1)` | Border (`+1`) | Land (`0`) | Water (`+1`) | Water (`+1`) | `3` | `3` |
| `(1, 0)` | Water (`+1`) | Water (`+1`) | Border (`+1`) | Land (`0`) | `3` | `6` |
| `(1, 1)` | Land (`0`) | Land (`0`) | Land (`0`) | Land (`0`) | `0` | `6` |
| `(1, 2)` | Water (`+1`) | Water (`+1`) | Land (`0`) | Water (`+1`) | `3` | `9` |
| `(2, 1)` | Land (`0`) | Land (`0`) | Water (`+1`) | Water (`+1`) | `2` | `11` |
| `(3, 0)` | Water (`+1`) | Border (`+1`) | Border (`+1`) | Land (`0`) | `3` | `14` |
| `(3, 1)` | Land (`0`) | Border (`+1`) | Land (`0`) | Water (`+1`) | `2` | `16` |

Each land cell (`1`) therefore evaluates its four unit sides directly:

```kotlin
if (cell == 1) {
    perimeter += listOf(
        r == 0 || grid[r - 1][c] == 0,               // top
        r == grid.size - 1 || grid[r + 1][c] == 0,   // bottom
        c == 0 || grid[r][c - 1] == 0,               // left
        c == row.size - 1 || grid[r][c + 1] == 0     // right
    ).count { it }
}
```

**Short-circuit boundary guards.** Grid borders have no neighbor outside the matrix and are treated as exposed water edges. Checking `r == 0`, `r == m - 1`, `c == 0`, or `c == n - 1` before indexing into `grid` prevents out-of-bounds access using the boundary-safe idiom from [Chapter 3](../ch03-arrays/pattern-primer.md).

## Approach 1: Shared-Edge Subtraction ($4 \cdot \text{land} - 2 \cdot \text{shared}$)

Alternatively, add $4$ for each land cell and subtract $2$ for every pair of orthogonally adjacent land cells (for example, by checking only the top and left neighbors during a row-major scan). This yields the same $O(m \cdot n)$ time and $O(1)$ auxiliary space complexity.

## Approach 2: Direct Exposed-Edge Count (Optimal)

```kotlin
class IslandPerimeter {
    /**
     * @param grid 0/1 grid
     * @return     island perimeter
     */
    fun islandPerimeter(grid: Array<IntArray>): Int {
        var perimeter = 0

        grid.forEachIndexed { r, row ->
            row.forEachIndexed { c, cell ->
                if (cell == 1) {
                    perimeter += listOf(
                        r == 0 || grid[r - 1][c] == 0,
                        r == grid.size - 1 || grid[r + 1][c] == 0,
                        c == 0 || grid[r][c - 1] == 0,
                        c == row.size - 1 || grid[r][c + 1] == 0
                    ).count { it }
                }
            }
        }
        return perimeter
    }
}
```

```java
public class IslandPerimeter {
    /**
     * @param grid 0/1 grid
     * @return     island perimeter
     */
    public int islandPerimeter(int[][] grid) {
        int perimeter = 0;

        for (int r = 0; r < grid.length; r++) {
            for (int c = 0; c < grid[0].length; c++) {
                if (grid[r][c] == 1) {
                    if (r == 0 || grid[r - 1][c] == 0) perimeter++;
                    if (r == grid.length - 1 || grid[r + 1][c] == 0) perimeter++;
                    if (c == 0 || grid[r][c - 1] == 0) perimeter++;
                    if (c == grid[0].length - 1 || grid[r][c + 1] == 0) perimeter++;
                }
            }
        }

        return perimeter;
    }
}
```

```cpp
#include <vector>

class IslandPerimeter {
public:
    /**
     * @param grid 0/1 grid
     * @return     island perimeter
     */
    int islandPerimeter(std::vector<std::vector<int>>& grid) {
        int perimeter = 0;
        int m = grid.size(), n = grid[0].size();

        for (int r = 0; r < m; r++) {
            for (int c = 0; c < n; c++) {
                if (grid[r][c] == 1) {
                    if (r == 0 || grid[r - 1][c] == 0) perimeter++;
                    if (r == m - 1 || grid[r + 1][c] == 0) perimeter++;
                    if (c == 0 || grid[r][c - 1] == 0) perimeter++;
                    if (c == n - 1 || grid[r][c + 1] == 0) perimeter++;
                }
            }
        }

        return perimeter;
    }
};
```

```python
def island_perimeter(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1 grid
    @return:     island perimeter
    """
    m, n = len(grid), len(grid[0])
    perimeter = 0

    for r in range(m):
        for c in range(n):
            if grid[r][c] == 1:
                perimeter += (
                    (r == 0 or grid[r - 1][c] == 0) +
                    (r == m - 1 or grid[r + 1][c] == 0) +
                    (c == 0 or grid[r][c - 1] == 0) +
                    (c == n - 1 or grid[r][c + 1] == 0)
                )

    return perimeter
```

```rust
impl Solution {
    /// @param grid 0/1 grid
    /// @return     island perimeter
    pub fn island_perimeter(grid: Vec<Vec<i32>>) -> i32 {
        let (m, n) = (grid.len(), grid[0].len());
        let mut perimeter = 0;

        for r in 0..m {
            for c in 0..n {
                if grid[r][c] == 1 {
                    perimeter += (r == 0 || grid[r - 1][c] == 0) as i32;
                    perimeter += (r == m - 1 || grid[r + 1][c] == 0) as i32;
                    perimeter += (c == 0 || grid[r][c - 1] == 0) as i32;
                    perimeter += (c == n - 1 || grid[r][c + 1] == 0) as i32;
                }
            }
        }

        perimeter
    }
}
```

## Dry Run

**Input:** `grid = [[0,1,0,0],[1,1,1,0],[0,1,0,0],[1,1,0,0]]`.

```
(0,1): top (r==0), left (0), right (0) exposed; bottom (1) shared -> +3
(1,0): top (0), left (c==0), bottom (0) exposed; right (1) shared -> +3
(1,1): top (1), left (1), right (1), bottom (1) all shared         -> +0
(1,2): top (0), right (0), bottom (0) exposed; left (1) shared     -> +3
(2,1): left (0), right (0) exposed; top (1), bottom (1) shared     -> +2
(3,0): top (0), bottom (r==3), left (c==0) exposed; right (1)      -> +3
(3,1): bottom (r==3), right (0) exposed; top (1), left (1) shared  -> +2
Total perimeter: 3 + 3 + 0 + 3 + 2 + 3 + 2 = 16
```

## Complexity

**Time.** On a grid with $m$ rows and $n$ columns, the algorithm performs a single pass over all grid cells, executing four constant-time neighbor checks per land cell:

$$
T(m, n) = O(m \cdot n)
$$

In the nested loops, each cell `(r, c)` is inspected once, and every land cell evaluates four short-circuit boundary/water predicates to update `perimeter`.

**Space.** Only a scalar accumulator and loop indices are maintained:

$$
S(m, n) = O(1)
$$

No visited matrix, queue, or recursion stack is allocated; memory usage stays constant regardless of grid dimensions.

## Variants and Follow-Ups

- **Max Area of Island ([6.17](max-area-of-island.md)):** Computes the maximum connected land area rather than boundary perimeter.
- **Equivalence to $4 \cdot \text{land} - 2 \cdot \text{shared}$:** Each land cell initially accounts for four edges, and every internal edge shared between two adjacent land cells removes two exposed sides (one from each cell). Counting exposed sides directly evaluates the same quantity in a single scan without tracking visited cells or running a graph traversal.
