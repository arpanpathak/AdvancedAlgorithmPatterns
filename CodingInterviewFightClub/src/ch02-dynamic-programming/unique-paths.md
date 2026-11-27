# 2.31 Unique Paths

> **Source**: [`src/main/kotlin/grid/dynamic_programming/UniquePaths_I.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/dynamic_programming/UniquePaths_I.kt)
> **Pattern**: grid DP / combinatorics · **Core page**

## The Problem

A robot starts at the top-left corner `(0, 0)` of an $m \times n$ grid and may move only right or down. Count the total number of distinct paths to the bottom-right corner `(m - 1, n - 1)`.

- Constraints: $m, n \le 100$.

## Examples

```
Example 1
Input:  m = 3, n = 7
Output: 28
Explanation:
  Reaching (2, 6) from (0, 0) requires exactly m - 1 = 2 down moves and
  n - 1 = 6 right moves (8 moves total) in any order. The number of distinct
  sequences is C(8, 2) = (8 * 7) / 2 = 28.

Example 2
Input:  m = 3, n = 2
Output: 3
Explanation:
  Reaching (2, 1) from (0, 0) requires 2 down moves (D) and 1 right move (R),
  giving C(3, 1) = 3 distinct paths: DDR, DRD, and RDD.
```

<figure>
<img src="../figures/ch02_unique_paths.svg" alt="Unique Paths diagram"/>
</figure>

## Intuition: every cell sums the path counts of its two predecessors

Consider the example $3 \times 7$ grid ($m = 3$ rows, $n = 7$ columns). Because the robot moves only right or down, every cell along the top row (`r = 0`) and left column (`c = 0`) is reachable by exactly `1` straight path. Any interior cell `(r, c)` can be entered only from the cell directly above `(r - 1, c)` or from the cell directly to the left `(r, c - 1)`: thus cell `(1, 1)` has `1 + 1 = 2` paths, cell `(1, 2)` has `1 + 2 = 3` paths, and accumulating row by row across all seven columns reaches `28` distinct paths at the bottom-right corner `(2, 6)`.

An exhaustive depth-first search that explores every rightward and downward branch from `(0, 0)` to `(m - 1, n - 1)` enumerates each valid path individually. Because every valid path across an $m \times n$ grid consists of $m - 1$ downward moves and $n - 1$ rightward moves, the number of distinct paths equals $\binom{m + n - 2}{m - 1}$, which grows exponentially as $\Theta\!\left(2^{m+n} / \sqrt{m+n}\right)$ for square grids. For $m = n = 100$, this count exceeds what can be enumerated in polynomial time, because the recursion repeatedly re-traverses the same subgrids from different prefixes.

Restricting movement strictly to right and down turns the $m \times n$ grid into a directed acyclic graph (DAG). For any interior row index $r \in \{1, \dots, m - 1\}$ and column index $c \in \{1, \dots, n - 1\}$, any path reaching `(r, c)` must enter either from `(r - 1, c)` via a downward step or from `(r, c - 1)` via a rightward step. Those two sets of paths are disjoint, because their final edges differ, and their union exhausts all valid paths ending at `(r, c)`. Consequently, the minimal sufficient state is the single integer `dp[r][c]` storing the count of distinct paths from `(0, 0)` to `(r, c)`, governed by the additive recurrence:

$$
dp[r][c] = dp[r - 1][c] + dp[r][c - 1]
$$

In the algorithm, filling the table in row-major order computes each interior cell `(r, c)` in $O(1)$ time by adding the already-finalized path count directly above it in row `r - 1` to the already-finalized path count directly to its left in column `c - 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because every path to an interior cell arrives from either the cell directly above or the cell directly to the left, the path-counting problem exhibits disjoint optimal substructure over a grid DAG. Storing one path count per coordinate collapses exponential path enumeration into $O(m \cdot n)$ additions.

</div>

Tabulation populates the table in row-major order (top to bottom, left to right). When cell `(r, c)` is evaluated, both `dp[r - 1][c]` (from the preceding row) and `dp[r][c - 1]` (from the preceding column of the current row) are already finalized. For the first four columns of the $3 \times 7$ example (a $3 \times 4$ subgrid), the state matrix evolves row by row as follows:

| Row `r` | `c = 0` | `c = 1` | `c = 2` | `c = 3` | Transition Rule |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `r = 0` | `1` | `1` | `1` | `1` | Base case: single straight rightward path |
| `r = 1` | `1` | `1 + 1 = 2` | `1 + 2 = 3` | `1 + 3 = 4` | `dp[1][c] = dp[0][c] + dp[1][c - 1]` |
| `r = 2` | `1` | `2 + 1 = 3` | `3 + 3 = 6` | `4 + 6 = 10` | `dp[2][c] = dp[1][c] + dp[2][c - 1]` |

Continuing the same rule across columns `4, 5, 6` extends row `1` to `[1, 2, 3, 4, 5, 6, 7]` and row `2` to `[1, 3, 6, 10, 15, 21, 28]`, matching the example output `28`.

In the rolling-row compression (`dp[c] += dp[c - 1]`), a single array of length $n$ starts as `[1, 1, 1, 1]`. Scanning `c` from left to right updates `dp[c]` using its unedited previous-row value (representing the top neighbor) plus the already-updated `dp[c - 1]` (representing the left neighbor), transforming the array from `[1, 1, 1, 1]` to `[1, 2, 3, 4]` and then to `[1, 3, 6, 10]`.

<div class="callout warn">
<span class="label">Boundary Condition</span>

Every cell on row `0` and column `0` has a path count of `1`, including degenerate $1 \times n$ and $m \times 1$ grids where the loop over interior cells executes zero times. Additionally, for large $m$ and $n$, intermediate binomial coefficients can exceed 32-bit signed integer limits when computed via factorials; the problem guarantees the final answer fits in a 32-bit signed integer, and bottom-up addition avoids intermediate overflow whenever the final count fits in 32 bits.

</div>

Each interior cell satisfies `dp[r][c] = dp[r - 1][c] + dp[r][c - 1]`, with the first row and first column initialized to $1$ because only one straight path reaches each boundary cell:

```kotlin
val dp = Array(m) { IntArray(n) { 1 } }

for (row in 1 until m) {
    for (col in 1 until n) {
        dp[row][col] = dp[row - 1][col] + dp[row][col - 1]
    }
}
return dp[m - 1][n - 1]
```

**Why initialize the table with ones?** Every cell along the top row (all right moves) and left column (all down moves) has exactly one valid path. This recurrence is the two-dimensional generalization of the two-step DP in Min Cost Climbing Stairs ([2.29](min-cost-climbing-stairs.md)).

## Approach 1: Grid DP (reference implementation)

## Approach 2: Combinatorics ($O(1)$ space)

Every valid path consists of $m - 1$ downward moves and $n - 1$ rightward moves in some order, yielding the closed-form binomial coefficient $\binom{m+n-2}{m-1}$.

```kotlin
class UniquePaths_I {
    /**
     * @param m rows
     * @param n cols
     * @return  number of right/down paths
     */
    fun uniquePaths(m: Int, n: Int): Int {
        val dp = Array(m) { IntArray(n) { 1 } }

        for (row in 1 until m) {
            for (col in 1 until n) {
                dp[row][col] = dp[row - 1][col] + dp[row][col - 1]
            }
        }
        return dp[m - 1][n - 1]
    }
}
```

```java
public class UniquePaths {
    /**
     * @param m rows
     * @param n cols
     * @return  number of right/down paths
     */
    public int uniquePaths(int m, int n) {
        int[] dp = new int[n];
        java.util.Arrays.fill(dp, 1);

        for (int r = 1; r < m; r++) {
            for (int c = 1; c < n; c++) {
                dp[c] += dp[c - 1];
            }
        }

        return dp[n - 1];
    }
}
```

```cpp
#include <vector>

class UniquePaths {
public:
    /**
     * @param m rows
     * @param n cols
     * @return  number of right/down paths
     */
    int uniquePaths(int m, int n) {
        std::vector<int> dp(n, 1);

        for (int r = 1; r < m; r++) {
            for (int c = 1; c < n; c++) {
                dp[c] += dp[c - 1];
            }
        }

        return dp[n - 1];
    }
};
```

```python
def unique_paths(m: int, n: int) -> int:
    """
    @param m: rows
    @param n: cols
    @return:  number of right/down paths
    """
    dp = [1] * n

    for _ in range(1, m):
        for c in range(1, n):
            dp[c] += dp[c - 1]

    return dp[-1]
```

```rust
impl Solution {
    /// @param m rows
    /// @param n cols
    /// @return  number of right/down paths
    pub fn unique_paths(m: i32, n: i32) -> i32 {
        let n = n as usize;
        let mut dp = vec![1i64; n];

        for _ in 1..m {
            for c in 1..n {
                dp[c] += dp[c - 1];
            }
        }
        dp[n - 1] as i32
    }
}
```

## Reading the code: mechanics of the table update

```kotlin
val dp = Array(m) { IntArray(n) { 1 } }
for (row in 1 until m) {
    for (col in 1 until n) {
        dp[row][col] = dp[row - 1][col] + dp[row][col - 1]
    }
}
return dp[m - 1][n - 1]
```

Because movement is restricted to right and down, **every interior cell is reachable from exactly two predecessors**: the cell directly above it and the cell directly to its left. The total number of paths to a cell is therefore the sum of the path counts of those two predecessors.

- **`Array(m) { IntArray(n) { 1 } }` seeds the top row and left column with 1.** There is exactly one path to any cell on the top edge (moving exclusively right) and one path to any cell on the left edge (moving exclusively down). Pre-filling every cell with $1$ establishes these boundary values without a separate loop, and all interior cells are overwritten during iteration.
- **The nested loops skip row 0 and column 0** because those boundary entries are already finalized; only interior cells require computation.
- **`dp[row][col] = dp[row - 1][col] + dp[row][col - 1]` defines the recurrence.** Traversing row by row from left to right guarantees that both predecessors (above from the previous row, left from the preceding column) are already computed. This topological fill order defines bottom-up dynamic programming.
- **The 1-D rolling-row variant reduces space complexity.** Because each transition reads only the *current row* (left neighbor) and the *previous row* (top neighbor), a single array suffices: `dp[c] += dp[c - 1]` computes the new cell value as the previous row's `dp[c]` plus the current row's `dp[c - 1]`, reducing space from $O(mn)$ to $O(n)$.

Tracing `m = 3, n = 3`: row 0 is `[1, 1, 1]`, row 1 becomes `[1, 2, 3]`, and row 2 becomes `[1, 3, 6]`, giving the answer $6$.

## Dry run

**Input:** `m = 3, n = 3`.

```
dp rows: [1,1,1] -> r=1: [1,2,3] -> r=2: [1,3,6].
Output: 6 ✓  (3x3 grid has 6 paths)
```

## Complexity

Let $m$ and $n$ denote the number of rows and columns in the grid.

**Time.** Every cell in the grid is evaluated once:

$$
T(m, n) = O(m \cdot n)
$$

The nested loops perform one constant-time addition for each of the $(m - 1)(n - 1)$ interior cells after initializing the boundary entries.

**Space.** One rolling row (or $O(mn)$ for the full 2-D table):

$$
S(m, n) = O(n)
$$

The space-optimized implementations maintain a single length-$n$ array updated in place from left to right, whereas the 2-D Kotlin reference allocates an $m \times n$ matrix.

## Variants and follow-ups

- **Unique Paths II** ([2.32](unique-paths-ii.md)): extends the grid recurrence by zeroing obstacle cells.
- **Follow-up question:** "Why does the 1-D rolling-row update remain valid in place?" In `dp[c] += dp[c - 1]`, the old value of `dp[c]` represents the cell above from the previous row, while `dp[c - 1]` already holds the updated cell to the left in the current row. Because the recurrence depends on at most one prior row, updating left to right preserves all needed state.
