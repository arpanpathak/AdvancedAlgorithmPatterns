# 2.32 Unique Paths II

> **Source**: [`src/main/kotlin/grid/dynamic_programming/UniquePaths_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/dynamic_programming/UniquePaths_II.kt)
> **Pattern**: obstacle-zeroed grid DP · **Core page**

## The Problem

Given an $m \times n$ grid where `0` represents an open cell and `1` represents an obstacle, count the number of distinct paths from `(0, 0)` to `(m - 1, n - 1)` moving only right or down while avoiding all obstacles.

- Constraints: $m, n \le 100$.

## Examples

```
Example 1
Input:  obstacleGrid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
Output: 2
Explanation:
  The obstacle at (1, 1) blocks every path through the center cell, leaving
  exactly 2 valid right/down paths from (0, 0) to (2, 2):
  1. (0,0) -> (0,1) -> (0,2) -> (1,2) -> (2,2)
  2. (0,0) -> (1,0) -> (2,0) -> (2,1) -> (2,2)

Example 2
Input:  obstacleGrid = [[0, 1], [0, 0]]
Output: 1
Explanation:
  Cell (0, 1) is blocked, so only the single path (0,0) -> (1,0) -> (1,1)
  reaches the destination.
```

<figure>
<img src="../figures/ch02_unique_paths_ii.svg" alt="Unique Paths II diagram"/>
</figure>

## Intuition: Unique Paths ([2.31](unique-paths.md)) with obstacle cells zeroed

Consider the $3 \times 3$ example grid `[[0, 0, 0], [0, 1, 0], [0, 0, 0]]`, where a single obstacle blocks the center cell `(1, 1)`. Starting from `(0, 0)` with `1` path, every cell along the top row and left column is reachable in `1` way by moving strictly right or strictly down. When the row-by-row sweep reaches `(1, 1)`, the obstacle forces its path count to `0`. As a result, cell `(1, 2)` inherits `1` path from above and `0` from the blocked left neighbor, and cell `(2, 1)` inherits `0` from the blocked upper neighbor and `1` from the left. At the destination `(2, 2)`, summing those two surviving routes (the upper perimeter and the lower perimeter) yields `1 + 1 = 2` distinct paths.

As in the obstacle-free grid of height `m` and width `n`, exhaustive backtracking branches up to two ways at each open cell and explores $\Theta\!\left(2^{m+n} / \sqrt{m+n}\right)$ paths in the worst case (for example, when the grid contains no obstacles). Furthermore, the closed-form binomial coefficient $\binom{m+n-2}{m-1}$ from [2.31](unique-paths.md) no longer applies directly, because arbitrary obstacle placements destroy grid symmetry and would require an exponential inclusion-exclusion sum over all subsets of blocked cells.

Dynamic programming over the grid DAG handles arbitrary obstacles without structural changes. For any row index `r` ($0 \le r < m$) and column index `c` ($0 \le c < n$), let `obstacleGrid[r][c]` be `1` when cell `(r, c)` is blocked and `0` when it is open, and let `dp[r][c]` denote the number of valid obstacle-free paths from `(0, 0)` to `(r, c)`. Every obstacle cell acts as an absorbing zero state: no valid path may enter or exit a blocked cell, so `dp[r][c] = 0` whenever `obstacleGrid[r][c] == 1`. For every open cell `(r, c)`, the disjoint predecessor invariant from [2.31](unique-paths.md) still holds:

$$
dp[r][c] = \begin{cases}
0 & \text{if } \text{obstacleGrid}[r][c] = 1, \\\\
1 & \text{if } (r, c) = (0, 0) \text{ and } \text{obstacleGrid}[0][0] = 0, \\\\
dp[r - 1][c] + dp[r][c - 1] & \text{otherwise (omitting out-of-bounds indices)}.
\end{cases}
$$

In table mechanics, encountering a blocked cell writes `0` to sever all routes through `(r, c)`, an open origin seeds the count at `1`, and every other open cell sums the already-computed counts from its upper neighbor `(r - 1, c)` and left neighbor `(r, c - 1)`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Representing each obstacle cell as `dp[r][c] = 0` automatically severs all paths passing through that coordinate. Both its right neighbor `(r, c + 1)` and bottom neighbor `(r + 1, c)` add `0` from the blocked direction without requiring separate conditional checks on neighboring cells.

</div>

During row-major tabulation across `R = m` rows and `C = n` columns, the rolling-row array `dp[0..C-1]` (where `dp[c]` initially holds the count from the cell directly above in row `r - 1`) evolves by overwriting blocked columns with `0` and adding `dp[c - 1]` to open columns with `c > 0`. Tracing the example grid `[[0, 0, 0], [0, 1, 0], [0, 0, 0]]` demonstrates how the obstacle at `(1, 1)` zeroes the center entry while paths continue around it:

| Row `r` | Grid Row | `dp[0]` | `dp[1]` | `dp[2]` | Evolution Notes |
| :---: | :---: | :---: | :---: | :---: | :--- |
| Init | `-` | `1` | `0` | `0` | Seed `dp[0] = 1` after confirming `(0, 0)` is open |
| `r = 0` | `[0, 0, 0]` | `1` | `1` | `1` | `dp[1] += dp[0]`; `dp[2] += dp[1]` |
| `r = 1` | `[0, 1, 0]` | `1` | `0` | `1` | `(1, 1)` blocked sets `dp[1] = 0`; `dp[2] = 1 + 0 = 1` |
| `r = 2` | `[0, 0, 0]` | `1` | `1` | `2` | `dp[1] = 0 + 1 = 1`; `dp[2] = 1 + 1 = 2` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Three boundary traps arise with obstacles: (1) if the starting cell `(0, 0)` is blocked, the answer is immediately `0`; (2) if the destination `(m - 1, n - 1)` is blocked, setting `dp[m - 1][n - 1] = 0` ensures the correct return value of `0`; (3) an obstacle on row `0` or column `0` casts a shadow of zeros over every cell further along that same boundary edge. Pre-filling the first row and first column with `1` (as in [2.31](unique-paths.md)) is incorrect here; initializing only `dp[0][0] = 1` and letting the recurrence propagate across row `0` and column `0` handles boundary shadows automatically.

</div>

An obstacle cell has zero incoming or outgoing paths. If the starting cell `(0, 0)` is blocked, no valid path exists and the result is immediately $0$:

```kotlin
val dp = Array(R) { IntArray(C) }.apply { this[0][0] = 1 }
if (obstacleGrid[0][0] == 1) return 0

for (r in 0 until R) {
    for (c in 0 until C) {
        if (obstacleGrid[r][c] == 1) { dp[r][c] = 0; continue }

        if (r > 0) dp[r][c] += dp[r - 1][c]
        if (c > 0) dp[r][c] += dp[r][c - 1]
    }
}
return dp[R - 1][C - 1]
```

**Why zero and skip obstacle cells?** Because no path may enter an obstacle cell, setting `dp[r][c] = 0` ensures it contributes zero to both its right and bottom neighbors.

## Approach 1: Obstacle-zeroed DP (reference implementation, optimal)

```kotlin
class UniquePaths_II {
    /**
     * @param obstacleGrid 0/1 grid
     * @return             number of paths avoiding obstacles
     */
    fun uniquePathsWithObstacles(obstacleGrid: Array<IntArray>): Int {
        val (R, C) = obstacleGrid.size to obstacleGrid[0].size
        val dp = Array(R) { IntArray(C) }.apply { this[0][0] = 1 }

        if (obstacleGrid[0][0] == 1) return 0

        for (r in 0 until R) {
            for (c in 0 until C) {
                if (obstacleGrid[r][c] == 1) {
                    dp[r][c] = 0
                    continue
                }

                if (r > 0) dp[r][c] += dp[r - 1][c]
                if (c > 0) dp[r][c] += dp[r][c - 1]
            }
        }
        return dp[R - 1][C - 1]
    }
}
```

```java
public class UniquePathsII {
    /**
     * @param obstacleGrid 0/1 grid
     * @return             number of paths avoiding obstacles
     */
    public int uniquePathsWithObstacles(int[][] obstacleGrid) {
        int R = obstacleGrid.length, C = obstacleGrid[0].length;
        if (obstacleGrid[0][0] == 1) return 0;

        int[] dp = new int[C];
        dp[0] = 1;

        for (int r = 0; r < R; r++) {
            for (int c = 0; c < C; c++) {
                if (obstacleGrid[r][c] == 1) dp[c] = 0;
                else if (c > 0) dp[c] += dp[c - 1];
            }
        }

        return dp[C - 1];
    }
}
```

```cpp
#include <vector>

class UniquePathsII {
public:
    /**
     * @param obstacleGrid 0/1 grid
     * @return             number of paths avoiding obstacles
     */
    int uniquePathsWithObstacles(std::vector<std::vector<int>>& obstacleGrid) {
        int R = obstacleGrid.size(), C = obstacleGrid[0].size();
        if (obstacleGrid[0][0] == 1) return 0;

        std::vector<long> dp(C, 0);
        dp[0] = 1;

        for (int r = 0; r < R; r++) {
            for (int c = 0; c < C; c++) {
                if (obstacleGrid[r][c] == 1) dp[c] = 0;
                else if (c > 0) dp[c] += dp[c - 1];
            }
        }

        return (int)dp[C - 1];
    }
};
```

```python
def unique_paths_with_obstacles(obstacle_grid: list[list[int]]) -> int:
    """
    @param obstacle_grid: 0/1 grid
    @return:              number of paths avoiding obstacles
    """
    if obstacle_grid[0][0] == 1:
        return 0

    R, C = len(obstacle_grid), len(obstacle_grid[0])
    dp = [0] * C
    dp[0] = 1

    for r in range(R):
        for c in range(C):
            if obstacle_grid[r][c] == 1:
                dp[c] = 0
            elif c > 0:
                dp[c] += dp[c - 1]

    return dp[-1]
```

```rust
impl Solution {
    /// @param obstacle_grid 0/1 grid
    /// @return              number of paths avoiding obstacles
    pub fn unique_paths_with_obstacles(obstacle_grid: Vec<Vec<i32>>) -> i32 {
        if obstacle_grid[0][0] == 1 {
            return 0;
        }

        let cols = obstacle_grid[0].len();
        let mut dp = vec![0i64; cols];
        dp[0] = 1;

        for row in &obstacle_grid {
            for col in 0..cols {
                if row[col] == 1 {
                    dp[col] = 0;
                } else if col > 0 {
                    dp[col] += dp[col - 1];
                }
            }
        }
        dp[cols - 1] as i32
    }
}
```

## Dry run

**Input:** `[[0,0,0],[0,1,0],[0,0,0]]`.

```
row 0: dp = [1, 1, 1]
row 1: c=1 obstacle -> dp[1] = 0; c=2: dp[2] += dp[1] -> 1.  dp = [1, 0, 1]
row 2: c=1: dp[1] = 0 + dp[0] = 1; c=2: dp[2] = 1 + dp[1] = 2.  dp = [1, 1, 2]
Output: 2 ✓
```

## Complexity

**Time.** Every cell in the $m \times n$ grid (with `m` rows and `n` columns) is visited once:

$$
T(m, n) = O(m \cdot n)
$$

Each cell performs one $O(1)$ obstacle check and at most one addition from its immediate left and upper predecessors.

**Space.** A single rolling row of `n` column counts suffices:

$$
S(m, n) = O(n)
$$

Updating `dp[c]` left to right overwrites each previous-row count in place immediately after it is combined with `dp[c - 1]`, avoiding allocation of an $m \times n$ matrix.

## Variants and follow-ups

- **Unique Paths** ([2.31](unique-paths.md)): the obstacle-free base problem.
- **Follow-up question:** "Why does the 1-D rolling-row version zero `dp[c]` in place?" Overwriting `dp[c]` with `0` removes the path count inherited from the cell above; on subsequent open cells in the same row, `dp[c] += dp[c - 1]` adds only the valid path count from the left neighbor, preserving exactness.
