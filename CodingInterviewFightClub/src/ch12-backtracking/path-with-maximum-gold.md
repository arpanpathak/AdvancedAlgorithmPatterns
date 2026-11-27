# Path with Maximum Gold

> **Source:** [`src/main/kotlin/backtracking/PathWithMaximumGold.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/PathWithMaximumGold.kt)
> **Pattern:** in-place grid backtracking DFS · **Core page**

## The Problem

In a gold mine represented as an $m \times n$ integer matrix `grid`, each entry `grid[r][c]` holds the amount of gold in cell `(r, c)`, or `0` if the cell is empty. Return the **maximum** amount of gold collectible under the following rules:

1. Every time the collector enters a cell, all gold in that cell is collected.
2. From any cell, the collector may step one cell up, down, left, or right.
3. No cell may be visited more than once on the same path.
4. No cell with `0` gold may be visited.
5. The collector may start and stop at any cell containing positive gold.

- Constraints: $1 \le m, n \le 15$; $0 \le \text{grid}[r][c] \le 100$; at most $25$ cells contain non-zero gold.

## Examples

```
Input:  grid = [[0, 6, 0],
                [5, 8, 7],
                [0, 9, 0]]
Output: 24
Explanation: Path 9 -> 8 -> 7 collects 9 + 8 + 7 = 24.
```

```
Input:  grid = [[1, 0, 7],
                [2, 0, 6],
                [3, 4, 5],
                [0, 3, 0],
                [9, 0, 20]]
Output: 28
Explanation: Path 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7 collects 28.
```

<figure>
<img src="../figures/ch12_path_with_maximum_gold.svg" alt="Path with Maximum Gold diagram"/>
</figure>

## Intuition: Exploring Simple Paths via In-Place Backtracking

Trace the $3 \times 3$ grid `[[0, 6, 0], [5, 8, 7], [0, 9, 0]]`. Starting at `(2, 1)` (`9`), mark `(2, 1)` as `0` so the walk cannot bounce back to it, then step north to `(1, 1)` (`8`). Mark `(1, 1)` as `0` and branch into its three non-zero neighbors: `(0, 1)` (`6`), `(1, 0)` (`5`), and `(1, 2)` (`7`). Each leaf has no unvisited positive neighbors and returns its own value (`6`, `5`, `7`), so `(1, 1)` picks the best branch `7` and returns `8 + 7 = 15`. Back at `(2, 1)`, the total is `9 + 15 = 24`. Before returning from each frame, the original gold value is restored to `grid[r][c]`, leaving the grid completely intact for the next starting cell.

### Why the Baseline Fails

Let $G$ be the number of cells containing positive gold ($G \le 25$). Unlike shortest-path problems on DAGs, finding a maximum-weight simple path in an undirected grid graph is NP-hard in general (reducing from Hamiltonian Path). Standard memoization on `(r, c)` alone is invalid because the best continuation from `(r, c)` depends on the entire set of previously visited cells along the current path, not solely on the current coordinates.

### The Structural Invariant

Let $V_+ = \{(r, c) \mid \text{grid}[r][c] > 0\}$ denote the set of gold-bearing cells. Define $\text{dfs}(r, c)$ as the maximum gold collectible by a simple path starting at $(r, c)$ and using only currently unmarked cells in `grid`.

1. **In-place visited marker:** Setting `grid[r][c] = 0` upon entering $(r, c)$ simultaneously marks the cell as visited and reuses the existing base-case check `grid[r][c] == 0`, eliminating a separate boolean `visited` matrix.
2. **State restoration invariant:** Every call to `dfs(r, c)` that modifies `grid[r][c]` restores its exact original value `gold` before returning. Consequently, sibling recursive branches and outer starting-cell iterations always observe an uncorrupted grid.
3. **Branching bound:** From any starting cell, the first step has at most $4$ choices, and every subsequent step has at most $3$ unvisited orthogonal neighbors (because the cell just entered is marked `0`).

<div class="callout keyidea">
<span class="label">Key idea</span>

Zeroing `grid[r][c]` on entry and restoring `grid[r][c] = gold` on exit turns the input matrix itself into the visited set, unifying the empty-cell guard and the cycle-prevention guard into one check (`grid[r][c] == 0`).

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Because the optimal path can start at any positive cell, the outer driver must launch `dfs(r, c)` from every `(r, c)` in the grid (skipping zeros via the base case). Starting only from degree-1 cells fails on grids where the maximum-weight path lies inside a cycle or a dense component with no degree-1 endpoints.

</div>

### Intermediate State Progression (`grid = [[0,6,0],[5,8,7],[0,9,0]]`, starting at `(2, 1)`)

| Step | Active Cell | `gold` | Marked `grid` | Neighbor Returns `(R, L, D, U)` | Return Value |
|------|-------------|--------|---------------|---------------------------------|--------------|
| 1 | `(2, 1)` | `9` | `(2,1)=0` | explores `(1, 1)` | pending |
| 2 | `(1, 1)` | `8` | `(1,1)=0` | explores `(1,2), (1,0), (0,1)` | pending |
| 3 | `(1, 2)` | `7` | `(1,2)=0` | `(0, 0, 0, 0)` | `7` (restores `7`) |
| 4 | `(1, 0)` | `5` | `(1,0)=0` | `(0, 0, 0, 0)` | `5` (restores `5`) |
| 5 | `(0, 1)` | `6` | `(0,1)=0` | `(0, 0, 0, 0)` | `6` (restores `6`) |
| 6 | `(1, 1)` | `8` | restores `8` | `max(7, 5, 0, 6) = 7` | `8 + 7 = 15` |
| 7 | `(2, 1)` | `9` | restores `9` | `max(0, 0, 0, 15) = 15` | `9 + 15 = 24` |

## Approach 1: Bitmask Dynamic Programming ($O(G^2 \cdot 2^G)$)

Index the $G \le 25$ non-zero cells from `0` to `G - 1` and define `dp[mask][u]` as the maximum gold of a path visiting the subset `mask` and ending at cell `u`. With $G = 25$, the state table requires $25 \times 2^{25} \approx 8.4 \times 10^8$ entries, which exceeds memory limits in practice when the grid is sparse or moderately connected.

## Approach 2: In-Place Grid Backtracking DFS (Optimal)

```kotlin
class PathWithMaximumGold {
    private val directions = listOf(0 to 1, 0 to -1, 1 to 0, -1 to 0)

    fun getMaximumGold(grid: Array<IntArray>): Int {
        fun dfs(r: Int, c: Int): Int {
            if (r !in grid.indices || c !in grid[0].indices || grid[r][c] == 0) return 0

            val gold = grid[r][c]
            grid[r][c] = 0 // Mark visited

            val maxSubPath = directions.maxOf { (dr, dc) ->
                dfs(r + dr, c + dc)
            }

            grid[r][c] = gold // Backtrack
            return gold + maxSubPath
        }

        return grid.indices.maxOf { r ->
            grid[0].indices.maxOf { c -> dfs(r, c) }
        }
    }
}
```

```java
public class PathWithMaximumGold {
    private static final int[][] DIRS = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}};

    public int getMaximumGold(int[][] grid) {
        int maxGold = 0;

        for (int r = 0; r < grid.length; r++) {
            for (int c = 0; c < grid[0].length; c++) {
                if (grid[r][c] > 0) {
                    maxGold = Math.max(maxGold, dfs(grid, r, c));
                }
            }
        }

        return maxGold;
    }

    private int dfs(int[][] grid, int r, int c) {
        if (r < 0 || r >= grid.length || c < 0 || c >= grid[0].length || grid[r][c] == 0) {
            return 0;
        }

        int gold = grid[r][c];
        grid[r][c] = 0;

        int maxSubPath = 0;

        for (int[] d : DIRS) {
            maxSubPath = Math.max(maxSubPath, dfs(grid, r + d[0], c + d[1]));
        }

        grid[r][c] = gold;
        return gold + maxSubPath;
    }
}
```

```cpp
#include <algorithm>
#include <array>
#include <vector>

class PathWithMaximumGold {
public:
    int getMaximumGold(std::vector<std::vector<int>>& grid) {
        int maxGold = 0;
        int rows = static_cast<int>(grid.size());
        int cols = static_cast<int>(grid[0].size());

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] > 0) {
                    maxGold = std::max(maxGold, dfs(grid, r, c));
                }
            }
        }

        return maxGold;
    }

private:
    static constexpr std::array<std::pair<int, int>, 4> kDirs = {
        {{0, 1}, {0, -1}, {1, 0}, {-1, 0}}
    };

    int dfs(std::vector<std::vector<int>>& grid, int r, int c) {
        int rows = static_cast<int>(grid.size());
        int cols = static_cast<int>(grid[0].size());
        if (r < 0 || r >= rows || c < 0 || c >= cols || grid[r][c] == 0) {
            return 0;
        }

        int gold = grid[r][c];
        grid[r][c] = 0;

        int maxSubPath = 0;

        for (const auto& [dr, dc] : kDirs) {
            maxSubPath = std::max(maxSubPath, dfs(grid, r + dr, c + dc));
        }

        grid[r][c] = gold;
        return gold + maxSubPath;
    }
};
```

```python
class PathWithMaximumGold:
    DIRS = ((0, 1), (0, -1), (1, 0), (-1, 0))

    def get_maximum_gold(self, grid: list[list[int]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def dfs(r: int, c: int) -> int:
            if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] == 0:
                return 0

            gold = grid[r][c]
            grid[r][c] = 0

            max_sub_path = 0

            for dr, dc in self.DIRS:
                max_sub_path = max(max_sub_path, dfs(r + dr, c + dc))

            grid[r][c] = gold
            return gold + max_sub_path

        best = 0

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] > 0:
                    best = max(best, dfs(r, c))

        return best
```

```rust
impl Solution {
    pub fn get_maximum_gold(mut grid: Vec<Vec<i32>>) -> i32 {
        let rows = grid.len();
        let cols = grid.first().map_or(0, Vec::len);
        let mut best = 0;

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] > 0 {
                    best = best.max(Self::dfs(&mut grid, r, c));
                }
            }
        }

        best
    }

    fn dfs(grid: &mut Vec<Vec<i32>>, r: usize, c: usize) -> i32 {
        let rows = grid.len();
        let cols = grid[0].len();
        let gold = grid[r][c];
        if gold == 0 {
            return 0;
        }

        grid[r][c] = 0;
        let mut max_sub_path = 0;

        if c + 1 < cols {
            max_sub_path = max_sub_path.max(Self::dfs(grid, r, c + 1));
        }
        if c > 0 {
            max_sub_path = max_sub_path.max(Self::dfs(grid, r, c - 1));
        }
        if r + 1 < rows {
            max_sub_path = max_sub_path.max(Self::dfs(grid, r + 1, c));
        }
        if r > 0 {
            max_sub_path = max_sub_path.max(Self::dfs(grid, r - 1, c));
        }

        grid[r][c] = gold;
        gold + max_sub_path
    }
}
```

## Dry Run

**Input:** `grid = [[0, 6, 0], [5, 8, 7], [0, 9, 0]]`.

```
Start (0,1)=6 -> (1,1)=8 -> max((1,0)=5, (1,2)=7, (2,1)=9) = 9  => 6+8+9 = 23
Start (1,0)=5 -> (1,1)=8 -> max((0,1)=6, (1,2)=7, (2,1)=9) = 9  => 5+8+9 = 22
Start (1,1)=8 -> max(6, 5, 7, 9) = 9                             => 8+9   = 17
Start (1,2)=7 -> (1,1)=8 -> max((0,1)=6, (1,0)=5, (2,1)=9) = 9  => 7+8+9 = 24
Start (2,1)=9 -> (1,1)=8 -> max((0,1)=6, (1,0)=5, (1,2)=7) = 7  => 9+8+7 = 24

Output: 24
```

Both `(1, 2) -> (1, 1) -> (2, 1)` and its reverse `(2, 1) -> (1, 1) -> (1, 2)` achieve the optimal total `24`.

## Complexity

Let $m \times n$ be the grid dimensions and $G \le 25$ be the number of cells with positive gold.

**Time.** From each of the $G$ starting cells, the first step has at most $4$ branches and every subsequent step has at most $3$ unvisited neighbors, up to depth $G$:

$$
T(m, n, G) = O\left(m \cdot n + G \cdot 4 \cdot 3^{G - 2}\right) = O\left(G \cdot 3^G\right)
$$

In practice, grid boundaries and previously visited cells prune the branching factor well below $3$.

**Space.** Marking cells in place uses zero auxiliary grid storage; only the recursion call stack of depth at most $G$ is consumed:

$$
S(G) = O(G)
$$

## Variants and Follow-Ups

- **Upper-bound pruning:** Precompute the total gold sum `totalGold` across the grid; if `best == totalGold`, halt the search immediately because no path can collect more gold than exists in the mine.
- **Word Search** (backtracking on a 2D grid): applies the identical in-place mark-and-restore pattern with an extra character-matching constraint at each step.
- **Unique Paths III:** Counts Hamiltonian paths visiting every non-obstacle cell in a grid, using the same in-place backtracking template plus a remaining-cell counter.
