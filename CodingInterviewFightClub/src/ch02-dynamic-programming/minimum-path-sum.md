# 2.37 Minimum Path Sum

> **Source**: [`src/main/kotlin/array/dp/MinimumPathSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/MinimumPathSum.kt)
> **Pattern**: grid min DP · **Core page**

## The Problem

Given an $m \times n$ grid filled with non-negative integers, find a path from the top-left cell $(0, 0)$ to the bottom-right cell $(m - 1, n - 1)$ that minimizes the sum of all numbers along the path. Movement at any step is restricted exclusively to one cell down or one cell to the right.

- Constraints: $1 \le m, n \le 200$ and $0 \le \text{grid}[i][j] \le 200$.

## Examples

```
Example 1
Input:  grid = [[1, 3, 1], [1, 5, 1], [4, 2, 1]]
Output: 7
Explanation:
  Following (0,0) -> (0,1) -> (0,2) -> (1,2) -> (2,2) visits values
  1 + 3 + 1 + 1 + 1 = 7. Every other down/right path sums to at least 9.

Example 2
Input:  grid = [[1, 2, 3], [4, 5, 6]]
Output: 12
Explanation:
  The three valid down/right paths have sums:
  1 + 2 + 3 + 6 = 12, 1 + 2 + 5 + 6 = 14, and 1 + 4 + 5 + 6 = 16.
  The minimum path sum is 12.
```

<figure>
<img src="../figures/ch02_minimum_path_sum.svg" alt="Minimum Path Sum diagram"/>
</figure>

## Intuition: Optimal Substructure on a Grid DAG

Stand at the bottom-right cell `(2, 2)` of the example grid `[[1, 3, 1], [1, 5, 1], [4, 2, 1]]`, which carries a weight of `1`. Because every move goes either one cell down or one cell right, the final step into `(2, 2)` must arrive either from above at `(1, 2)` (whose cheapest path sum from `(0, 0)` is `6` along `1 -> 3 -> 1 -> 1`) or from the left at `(2, 1)` (whose cheapest path sum is `8` along `1 -> 1 -> 4 -> 2`). Selecting the cheaper arrival (`min(6, 8) = 6`) and adding the local toll `1` yields `7`, and no detail of the earlier route into `(1, 2)` matters once its minimum sum is known.

In a grid with $m$ rows and $n$ columns, an exhaustive search over all rightward and downward paths evaluates $\binom{m + n - 2}{m - 1}$ distinct routes, which grows exponentially with $m + n$ and becomes intractable well before the $200 \times 200$ constraint limit. A local greedy strategy, stepping to whichever of the right or bottom neighbor holds the smaller weight, also fails to guarantee global optimality. Consider the $3 \times 3$ counterexample:

```
[[1,   2, 100],
 [3, 100,   1],
 [1,   1,   1]]
```

Starting at `(0, 0)`, a greedy step selects `2` (right) over `3` (down). From `(0, 1)`, every remaining exit passes through a cell of weight `100`, forcing a total cost of at least `105`. By contrast, taking the locally more expensive downward step to `3` unlocks the bottom corridor `1 -> 3 -> 1 -> 1 -> 1`, achieving a global minimum of `7`.

Because movement is restricted to rightward and downward transitions, the grid forms a directed acyclic graph (DAG) in which every interior cell `(i, j)` has in-degree at most $2$, with incoming edges exclusively from `(i - 1, j)` and `(i, j - 1)`. Any optimal path from `(0, 0)` to `(i, j)` must arrive via an optimal prefix path to one of those two predecessors; otherwise, replacing the suboptimal prefix would strictly reduce the total sum to `(i, j)`. Letting $i$ denote the row index ($0 \le i < m$), $j$ denote the column index ($0 \le j < n$), $\text{grid}[i][j]$ denote the non-negative weight of cell `(i, j)`, and $\text{dp}[i][j]$ denote the minimum cumulative path sum from `(0, 0)` to `(i, j)`, this optimal substructure yields the recurrence:

$$
\text{dp}[i][j] = \text{grid}[i][j] + \begin{cases}
0 & \text{if } i = 0 \text{ and } j = 0, \\\\
\text{dp}[0][j - 1] & \text{if } i = 0 \text{ and } j > 0, \\\\
\text{dp}[i - 1][0] & \text{if } i > 0 \text{ and } j = 0, \\\\
\min(\text{dp}[i - 1][j],\, \text{dp}[i][j - 1]) & \text{if } i > 0 \text{ and } j > 0.
\end{cases}
$$

As the nested loops sweep left to right across each row from top to bottom, every table cell `(i, j)` reads at most two already-finalized neighbors (directly above and directly to the left), adds the local grid weight, and records the cell's optimal cost once.

<div class="callout keyidea">
<span class="label">Key idea</span>

The optimal path sum to `(i, j)` depends strictly on the optimal sums at `(i - 1, j)` and `(i, j - 1)`, independent of the exact route taken to reach either predecessor. Collapsing all prefix paths to a single minimum scalar per cell eliminates exponential branching while preserving global optimality.

</div>

Processing cells in row-major order respects the topological ordering of the grid DAG. For the example `grid = [[1, 3, 1], [1, 5, 1], [4, 2, 1]]`, the DP table and rolling row evolve as follows:

| Row `i` | Grid Row | `dp[i][0]` | `dp[i][1]` | `dp[i][2]` | Predecessor Selection |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `i = 0` | `[1, 3, 1]` | `1` | `1 + 3 = 4` | `4 + 1 = 5` | Top edge: left predecessor only |
| `i = 1` | `[1, 5, 1]` | `1 + 1 = 2` | `min(4, 2) + 5 = 7` | `min(5, 7) + 1 = 6` | `(1, 1)` from left; `(1, 2)` from above |
| `i = 2` | `[4, 2, 1]` | `2 + 4 = 6` | `min(7, 6) + 2 = 8` | `min(6, 8) + 1 = 7` | `(2, 1)` from left; `(2, 2)` from above |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Cells on row `0` have no top predecessor and cells on column `0` have no left predecessor; taking `min(dp[i - 1][j], dp[i][j - 1])` with zero-initialized out-of-bounds defaults would erroneously select `0` instead of the sole valid boundary predecessor. Either handle `i == 0` and `j == 0` explicitly (as shown below) or pad the table with $+\infty$ sentinels. In the 1-D rolling-row optimization, inner-loop iteration must proceed left to right (`j = 0..n - 1`) so that `dp[j]` still holds the previous row's value while `dp[j - 1]` holds the current row's updated value.

</div>

Traversing the grid in row-major order guarantees that both predecessor states are evaluated before `(i, j)` is computed:

```kotlin
val dp = Array(grid.size) { IntArray(grid[0].size) }

for (i in grid.indices) {
    for (j in 0 until grid[i].size) {
        dp[i][j] = grid[i][j]
        dp[i][j] += when {
            i == 0 && j == 0 -> 0
            i == 0 -> dp[i][j - 1]
            j == 0 -> dp[i - 1][j]
            else -> minOf(dp[i - 1][j], dp[i][j - 1])
        }
    }
}
return dp[grid.size - 1][grid[0].size - 1]
```

## Approach 1: Bottom-Up Grid Dynamic Programming (Optimal)

The full two-dimensional table directly mirrors the recurrence in $O(m \cdot n)$ space, as shown in the Kotlin implementation below. Because computing row $i$ references only row $i - 1$ (specifically the value directly above at column $j$) and the already-updated prefix of row $i$ (specifically the value directly to the left at column $j - 1$), the table can be compressed into a single rolling array of length $n$, reducing auxiliary space to $O(n)$ as demonstrated in the Java, C++, Python, and Rust implementations.

```kotlin
class MinimumPathSum {
    /**
     * @param grid weighted grid
     * @return     min path sum
     */
    fun minPathSum(grid: Array<IntArray>): Int {
        if (grid.isNullOrEmpty()) return 0

        val dp = Array(grid.size) { IntArray(grid[0].size) }

        for (i in grid.indices) {
            for (j in 0 until grid[i].size) {
                dp[i][j] = grid[i][j]
                dp[i][j] += when {
                    i == 0 && j == 0 -> 0
                    i == 0 -> dp[i][j - 1]
                    j == 0 -> dp[i - 1][j]
                    else -> minOf(dp[i - 1][j], dp[i][j - 1])
                }
            }
        }
        return dp[grid.size - 1][grid[0].size - 1]
    }
}
```

```java
public class MinimumPathSum {
    /**
     * @param grid weighted grid
     * @return     min path sum
     */
    public int minPathSum(int[][] grid) {
        int m = grid.length, n = grid[0].length;
        int[] dp = new int[n];

        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (i == 0 && j == 0) dp[j] = grid[0][0];
                else if (i == 0) dp[j] = dp[j - 1] + grid[i][j];
                else if (j == 0) dp[j] = dp[j] + grid[i][j];
                else dp[j] = Math.min(dp[j], dp[j - 1]) + grid[i][j];
            }
        }

        return dp[n - 1];
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MinimumPathSum {
public:
    /**
     * @param grid weighted grid
     * @return     min path sum
     */
    int minPathSum(std::vector<std::vector<int>>& grid) {
        int m = grid.size(), n = grid[0].size();
        std::vector<int> dp(n, 0);

        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (i == 0 && j == 0) dp[j] = grid[0][0];
                else if (i == 0) dp[j] = dp[j - 1] + grid[i][j];
                else if (j == 0) dp[j] = dp[j] + grid[i][j];
                else dp[j] = std::min(dp[j], dp[j - 1]) + grid[i][j];
            }
        }

        return dp[n - 1];
    }
};
```

```python
def min_path_sum(grid: list[list[int]]) -> int:
    """
    @param grid: weighted grid
    @return:     min path sum
    """
    m, n = len(grid), len(grid[0])
    dp = [0] * n

    for i in range(m):
        for j in range(n):
            if i == 0 and j == 0:
                dp[j] = grid[0][0]
            elif i == 0:
                dp[j] = dp[j - 1] + grid[i][j]
            elif j == 0:
                dp[j] = dp[j] + grid[i][j]
            else:
                dp[j] = min(dp[j], dp[j - 1]) + grid[i][j]

    return dp[-1]
```

```rust
impl Solution {
    /// @param grid weighted grid
    /// @return     min path sum
    pub fn min_path_sum(grid: Vec<Vec<i32>>) -> i32 {
        let (m, n) = (grid.len(), grid[0].len());
        let mut dp = vec![0; n];

        for i in 0..m {
            for j in 0..n {
                dp[j] = if i == 0 && j == 0 { grid[0][0] }
                    else if i == 0 { dp[j - 1] + grid[i][j] }
                    else if j == 0 { dp[j] + grid[i][j] }
                    else { dp[j].min(dp[j - 1]) + grid[i][j] };
            }
        }
        dp[n - 1]
    }
}
```

## Dry Run

**Input:** `grid = [[1, 3, 1], [1, 5, 1], [4, 2, 1]]`.

```
Row 0:
  (0, 0): 1
  (0, 1): 1 + 3 = 4
  (0, 2): 4 + 1 = 5
  dp = [1, 4, 5]

Row 1:
  (1, 0): dp[0] + 1 = 1 + 1 = 2
  (1, 1): min(dp[1]=4, dp[0]=2) + 5 = 7
  (1, 2): min(dp[2]=5, dp[1]=7) + 1 = 6
  dp = [2, 7, 6]

Row 2:
  (2, 0): dp[0] + 4 = 2 + 4 = 6
  (2, 1): min(dp[1]=7, dp[0]=6) + 2 = 8
  (2, 2): min(dp[2]=6, dp[1]=8) + 1 = 7
  dp = [6, 8, 7]

Output: dp[2] = 7
```

At cell $(2, 2)$, the minimum path sum $7$ corresponds to the unique optimal route $(0, 0) \to (0, 1) \to (0, 2) \to (1, 2) \to (2, 2)$ with weights $1 + 3 + 1 + 1 + 1 = 7$.

## Complexity

**Time.** Let $m$ and $n$ be the grid's row and column counts, and let $T(m, n)$ be the total runtime. Each of the $m \cdot n$ grid cells is evaluated once in $O(1)$ time:

$$
T(m, n) = O(m \cdot n)
$$

Every cell performs at most one comparison and one addition during the single row-major scan.

**Space.** Letting $S(m, n)$ denote auxiliary memory, the two-dimensional table uses $O(m \cdot n)$ space, while the single-row rolling array reduces auxiliary memory to one row (or $O(\min(m, n))$ if iterating along the shorter dimension):

$$
S(m, n) = O(n)
$$

Because updating `dp[j]` in row $i$ reads only the previous row's entry `dp[j]` and the current row's already-updated entry `dp[j - 1]`, a single array of length $n$ suffices.

## Variants and Follow-Ups

- **Unique Paths ([2.31](unique-paths.md)):** Evaluates the counting counterpart over the same DAG by replacing the $\min$ operator with addition.
- **Safety of Single-Row Space Compression:** During the inner loop from $j = 0$ to $n - 1$, `dp[j]` still holds $\text{dp}[i - 1][j]$ (the cell immediately above) prior to assignment, while `dp[j - 1]` has already been overwritten with $\text{dp}[i][j - 1]$ (the cell immediately to the left). Because no earlier column or row is referenced, in-place row compression is exact.
- **Path Reconstruction:** To output the actual sequence of coordinates achieving the minimum sum, retain the full $O(m \cdot n)$ table (or a boolean parent matrix) and trace backward from $(m - 1, n - 1)$ by stepping toward the smaller of $\text{dp}[i - 1][j]$ and $\text{dp}[i][j - 1]$.
