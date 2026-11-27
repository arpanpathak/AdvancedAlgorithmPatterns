# 6.10 Flood Fill

> **Source:** [`src/main/kotlin/grid/FloodFill.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/FloodFill.kt)
> **Pattern:** DFS/BFS on a grid · **Core page**

## The Problem

Given a 0-indexed $m \times n$ integer pixel grid `image` where `image[r][c]` denotes the color value of the cell at row `r` and column `c`, a starting coordinate `(sr, sc)`, and a target integer `color`, perform a flood fill starting at `(sr, sc)`. Let `startColor = image[sr][sc]`; replace `image[sr][sc]` and every cell reachable from `(sr, sc)` via a path of 4-directionally adjacent cells (up, down, left, or right; diagonal adjacency does not count) that all share `startColor` with `color`. Return the modified $m \times n$ grid. If `startColor == color`, no pixels change and the grid is returned unchanged.

- Constraints: $1 \le m, n \le 50$; $0 \le sr < m$; $0 \le sc < n$; color values fit within a 32-bit signed integer (`Int`).

## Examples

```
Input:  image = [[1,1,1],[1,1,0],[1,0,1]], sr = 1, sc = 1, color = 2
Output: [[2,2,2],[2,2,0],[2,0,1]]
Explanation: Starting at (1, 1) with original color 1, 4-directional traversal reaches
             (0, 1), (0, 2), (0, 0), (1, 0), and (2, 0), painting all six cells to 2.
             Cell (2, 2) also holds 1, yet is only diagonally adjacent to (1, 1) and
             blocked orthogonally by 0s at (1, 2) and (2, 1), so it remains 1.

Input:  image = [[0,0,0],[0,0,0]], sr = 0, sc = 0, color = 0
Output: [[0,0,0],[0,0,0]]
Explanation: The starting cell (0, 0) already has color 0, which equals the target color 0.
             Because startColor == color, no cells are modified and the grid is returned unchanged.
```

<figure>
<img src="../figures/ch06_flood_fill.svg" alt="Flood Fill diagram"/>
</figure>

## Intuition: Canonical Grid Traversal

Consider the example $3 \times 3$ pixel grid `image = [[1,1,1],[1,1,0],[1,0,1]]` with starting cell `(sr, sc) = (1, 1)`, original color `startColor = 1`, and target `color = 2`. Painting `(1, 1)` from `1` to `2` spreads orthogonally to `(0, 1)`, `(0, 2)`, `(0, 0)`, `(1, 0)`, and `(2, 0)`, stopping wherever a neighbor holds `0` and never reaching the diagonally isolated `1` at `(2, 2)`. Once a cell is overwritten with `2`, any adjacent cell that later inspects it sees `2 != 1` and returns immediately, so painting the grid in place doubles as marking each cell visited.

**Why repeated grid scans fail.** On a grid with $m$ rows and $n$ columns, expanding a painted region by repeatedly scanning the entire $m \times n$ matrix for cells of `startColor` adjacent to newly painted cells performs $O(m \cdot n)$ work per wave. On a serpentine path of length $m \cdot n$, propagating the color cell by cell requires $O(m \cdot n)$ full scans, degrading total runtime to $O((m \cdot n)^2)$ because every single cell triggers another full-matrix sweep. Conversely, initiating a graph traversal without marking visited cells causes adjacent cells of identical color to revisit one another indefinitely.

**Structural invariant.** The matrix defines an implicit undirected graph whose vertices are cells `(r, c)` with `image[r][c] == startColor` and whose edges connect 4-directionally adjacent pairs. Whenever `color != startColor`, overwriting `image[r][c] = color` upon entering `(r, c)` strictly decreases the count of cells satisfying `image[r][c] == startColor`. Consequently, in-place recoloring enforces a permanent visited invariant: every cell in the connected component of `(sr, sc)` is painted and expanded once.

<div class="callout keyidea">
<span class="label">Key idea</span>

Replacing `image[r][c]` with `color` upon entry acts simultaneously as the output mutation and the visited marker. Because a recolored cell no longer satisfies `image[r][c] == startColor`, DFS or BFS visits every reachable cell once in $O(m \cdot n)$ time without an auxiliary visited matrix.

</div>

<div class="callout warn">
<span class="label">Warning</span>

If `startColor == color`, writing `image[r][c] = color` leaves the entry predicate `image[r][c] == startColor` true. Neighboring cells immediately recurse back into `(r, c)`, causing infinite recursion and stack overflow. Guarding with `if (startColor == color) return image` prior to traversal is mandatory.

</div>

**State progression on `image = [[1,1,1],[1,1,0],[1,0,1]]`, `sr = 1`, `sc = 1`, `color = 2`.** With `startColor = 1`, the table below tracks each cell painted during recursive DFS (visiting neighbors in order down, up, right, left):

| Step | Active Call | Condition Check | Painted Cell | Grid State (`row0 / row1 / row2`) |
| --- | --- | --- | --- | --- |
| 1 | `dfs(1, 1)` | `image[1][1] == 1` | `(1, 1) -> 2` | `[1,1,1] / [1,2,0] / [1,0,1]` |
| 2 | `dfs(2, 1)` | `image[2][1] == 0 != 1` | None (return) | `[1,1,1] / [1,2,0] / [1,0,1]` |
| 3 | `dfs(0, 1)` | `image[0][1] == 1` | `(0, 1) -> 2` | `[1,2,1] / [1,2,0] / [1,0,1]` |
| 4 | `dfs(0, 2)` | `image[0][2] == 1` | `(0, 2) -> 2` | `[1,2,2] / [1,2,0] / [1,0,1]` |
| 5 | `dfs(0, 0)` | `image[0][0] == 1` | `(0, 0) -> 2` | `[2,2,2] / [1,2,0] / [1,0,1]` |
| 6 | `dfs(1, 0)` | `image[1][0] == 1` | `(1, 0) -> 2` | `[2,2,2] / [2,2,0] / [1,0,1]` |
| 7 | `dfs(2, 0)` | `image[2][0] == 1` | `(2, 0) -> 2` | `[2,2,2] / [2,2,0] / [2,0,1]` |
| 8 | Remaining calls | Out of bounds or `!= 1` | None (unwind) | `[2,2,2] / [2,2,0] / [2,0,1]` |

The recursive DFS formulation operates as follows:

```
dfs(r, c):
    if out of bounds or image[r][c] != startColor: return
    image[r][c] = color                      # paint
    dfs(r+1, c); dfs(r-1, c); dfs(r, c+1); dfs(r, c-1)
```

**Preserving the original color.** Mutating a cell alters its stored value, so `startColor` must be recorded prior to traversal to evaluate the connectivity predicate accurately. Checking `startColor == color` before starting traversal prevents infinite recursion when the target color matches the original color.

**Implicit grid representation.** This traversal uses the same graph exploration mechanism as [6.1](word-ladder.md) and [6.2](clone-graph.md), substituting an explicit adjacency list with four constant coordinate offsets: `(+1, 0)`, `(-1, 0)`, `(0, +1)`, and `(0, -1)`. In-place recoloring acts as the visited set, because a recolored cell no longer satisfies `image[r][c] == startColor` and is therefore never visited again.

Both BFS (using a queue to expand in concentric layers) and DFS (using recursion or an explicit stack) achieve optimal time complexity. This four-directional grid traversal also forms the foundation for connected-component problems and region-counting algorithms throughout the chapter, as well as related graph problems such as [17.7](../ch17-advanced-graphs/evaluate-division.md).

## Approach 1: Breadth-First Search (Optimal)

Initialize a queue with `(sr, sc)`, recolor the starting cell, and iteratively dequeue cells while recoloring and enqueuing all 4-directionally adjacent cells whose value equals `startColor`. This approach explores the connected region level by level in $O(m \cdot n)$ time and $O(m \cdot n)$ space.

## Approach 2: Recursive Depth-First Search (Optimal)

```kotlin
class FloodFill {
    /**
     * @param image pixel grid
     * @param sr    start row
     * @param sc    start column
     * @param color new color for the connected region
     * @return      the painted grid
     */
    fun floodFill(image: Array<IntArray>, sr: Int, sc: Int, color: Int): Array<IntArray> {
        val startColor = image[sr][sc]
        if (startColor == color) return image          // nothing to do (and avoids re-paint loops)

        fun dfs(r: Int, c: Int) {
            if (r !in image.indices || c !in image[0].indices || image[r][c] != startColor) return
            image[r][c] = color                        // paint
            dfs(r + 1, c); dfs(r - 1, c)               // down, up
            dfs(r, c + 1); dfs(r, c - 1)               // right, left
        }

        dfs(sr, sc)
        return image
    }
}
```

```java
public class FloodFill {
    /**
     * @param image pixel grid
     * @param sr    start row
     * @param sc    start column
     * @param color new color for the connected region
     * @return      the painted grid
     */
    public int[][] floodFill(int[][] image, int sr, int sc, int color) {
        int startColor = image[sr][sc];
        if (startColor == color) return image;         // nothing to do

        dfs(image, sr, sc, startColor, color);
        return image;
    }

    private void dfs(int[][] image, int r, int c, int startColor, int color) {
        if (r < 0 || r >= image.length || c < 0 || c >= image[0].length
                || image[r][c] != startColor) return;
        image[r][c] = color;                           // paint
        dfs(image, r + 1, c, startColor, color);       // down, up, right, left
        dfs(image, r - 1, c, startColor, color);
        dfs(image, r, c + 1, startColor, color);
        dfs(image, r, c - 1, startColor, color);
    }
}
```

```cpp
#include <vector>

class FloodFill {
    void dfs(std::vector<std::vector<int>>& image, int r, int c, int start, int color) {
        if (r < 0 || r >= (int)image.size() || c < 0 || c >= (int)image[0].size()
            || image[r][c] != start) return;
        image[r][c] = color;                            // paint
        dfs(image, r + 1, c, start, color);             // down, up, right, left
        dfs(image, r - 1, c, start, color);
        dfs(image, r, c + 1, start, color);
        dfs(image, r, c - 1, start, color);
    }

public:
    /**
     * @param image pixel grid
     * @param sr    start row
     * @param sc    start column
     * @param color new color for the connected region
     * @return      the painted grid
     */
    std::vector<std::vector<int>> floodFill(std::vector<std::vector<int>>& image,
                                            int sr, int sc, int color) {
        int start = image[sr][sc];
        if (start != color) dfs(image, sr, sc, start, color);
        return image;
    }
};
```

```python
def flood_fill(image: list[list[int]], sr: int, sc: int, color: int) -> list[list[int]]:
    """
    @param image: pixel grid
    @param sr:    start row
    @param sc:    start column
    @param color: new color for the connected region
    @return:      the painted grid
    """
    start_color = image[sr][sc]
    if start_color == color:
        return image                     # nothing to do

    def dfs(r: int, c: int) -> None:
        if r < 0 or r >= len(image) or c < 0 or c >= len(image[0]) or image[r][c] != start_color:
            return
        image[r][c] = color              # paint
        dfs(r + 1, c); dfs(r - 1, c)     # down, up
        dfs(r, c + 1); dfs(r, c - 1)     # right, left

    dfs(sr, sc)
    return image
```

```rust
impl Solution {
    /// @param image pixel grid
    /// @param sr    start row
    /// @param sc    start column
    /// @param color new color for the connected region
    /// @return      the painted grid
    pub fn flood_fill(image: Vec<Vec<i32>>, sr: i32, sc: i32, color: i32) -> Vec<Vec<i32>> {
        let mut image = image;
        let start = image[sr as usize][sc as usize];
        if start == color { return image; }              // nothing to do

        fn dfs(image: &mut Vec<Vec<i32>>, r: i32, c: i32, start: i32, color: i32) {
            let (m, n) = (image.len() as i32, image[0].len() as i32);
            if r < 0 || r >= m || c < 0 || c >= n || image[r as usize][c as usize] != start {
                return;
            }
            image[r as usize][c as usize] = color;       // paint
            dfs(image, r + 1, c, start, color);          // down, up, right, left
            dfs(image, r - 1, c, start, color);
            dfs(image, r, c + 1, start, color);
            dfs(image, r, c - 1, start, color);
        }

        dfs(&mut image, sr, sc, start, color);
        image
    }
}
```

## Dry Run

**Input:** `image = [[1,1,1],[1,1,0],[1,0,1]]`, `sr = 1, sc = 1, color = 2`, with `startColor = 1`.

```
dfs(1,1): image[1][1] = 1 -> paint 2.
  dfs(2,1): image[2][1] = 0 != 1 -> return.
  dfs(0,1): image[0][1] = 1 -> paint 2.
    dfs(1,1): already 2 != 1 -> return.
    dfs(-1,1): out of bounds -> return.
    dfs(0,2): image[0][2] = 1 -> paint 2 (neighbors (1,2)=0, (0,1)=2, others out of bounds).
    dfs(0,0): image[0][0] = 1 -> paint 2.
      dfs(1,0): image[1][0] = 1 -> paint 2.
        dfs(2,0): image[2][0] = 1 -> paint 2 (neighbors (1,0)=2, (2,1)=0, others out of bounds).
  dfs(1,2): image[1][2] = 0 != 1 -> return.
  dfs(1,0): already 2 != 1 -> return.

Output: [[2,2,2],[2,2,0],[2,0,1]]
```

Recolored cells (value `2`) serve as the visited markers: once a cell is updated, the `image[r][c] != startColor` guard prevents re-entry without allocating a separate `visited` matrix. Cells with value `0`, as well as the disconnected `1` at `(2, 2)`, remain unchanged.

## Complexity

**Time.** For a grid with $m$ rows and $n$ columns, each cell is visited at most once and inspected a constant number of times:

$$
T(m, n) = O(m \cdot n)
$$

In the algorithm, each cell matching `startColor` is overwritten to `color` once and spawns four constant-time directional checks (`down`, `up`, `right`, `left`), while already-painted or different-color cells return immediately.

**Space.** The recursion call stack reaches at most the total number of cells in the $m \times n$ grid in the worst case:

$$
S(m, n) = O(m \cdot n)
$$

This worst-case stack depth occurs when a single connected region snakes through every cell of the matrix, keeping up to $m \cdot n$ active `dfs` frames simultaneously on the call stack (while auxiliary visited storage remains $O(1)$ because recoloring happens in place).

## Variants and Follow-Ups

- **Number of Islands and Island Perimeter (`grid/`):** Apply the same 4-directional DFS to count connected components or boundary edges rather than mutating colors.
- **Max Area of Island and Making a Large Island (`grid/MakingALargeIsland_AnotherApproach.kt`):** Extend flood fill to compute connected-component statistics and assign component identifiers.
- **In-place visitation invariant:** Because the connectivity condition requires `image[r][c] == startColor`, recoloring a cell to `color` (when `color != startColor`) permanently disqualifies it from future visits. This invariant requires the initial `startColor == color` guard; without it, recoloring would leave the predicate satisfied and cause non-terminating recursion.
