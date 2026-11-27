# 2.15 Maximal Square

> **Source:** [`src/main/kotlin/array/dp/MaximalSquare.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/MaximalSquare.kt)
> **Pattern:** 2-D DP, min-of-three · **Core page**

## The Problem

Given an $m \times n$ binary matrix containing `'0'` and `'1'` characters, return the **area of the largest square** consisting exclusively of `'1'` entries.

- Constraints: $1 \le m, n \le 300$; each entry is `'0'` or `'1'`.

## Examples

```
Example 1
Input:  matrix = [["1","0","1","0","0"],
                  ["1","0","1","1","1"],
                  ["1","1","1","1","1"],
                  ["1","0","0","1","0"]]
Output: 4
Explanation:
  Rows 1..2 and columns 2..3 (as well as rows 1..2 and columns 3..4) form a
  2 x 2 square of all '1' entries, giving area 2 * 2 = 4. No 3 x 3 block of
  '1's exists.

Example 2
Input:  matrix = [["0","1"],
                  ["1","0"]]
Output: 1
Explanation:
  The two '1' cells lie diagonally at (0, 1) and (1, 0) rather than forming a
  2 x 2 block, so the largest square has side length 1 and area 1 * 1 = 1.
```

<figure>
<img src="../figures/ch02_maximal_square.svg" alt="Maximal Square diagram"/>
</figure>

## Intuition: Anchoring Squares at Their Bottom-Right Corner

Consider the $4 \times 5$ example matrix ($m = 4$ rows, $n = 5$ columns). Cell `(2, 3)` holds `'1'` and completes a $2 \times 2$ square of `'1'`s because the three cells immediately above `(1, 3)`, directly to the left `(2, 2)`, and diagonally above-left `(1, 2)` are each already `'1'` (each anchoring a $1 \times 1$ square). At the adjacent cell `(2, 4)`, the cell to its left `(2, 3)` anchors a $2 \times 2$ square, yet the cell directly above `(1, 4)` and the diagonal cell `(1, 3)` only anchor $1 \times 1$ squares, so `(2, 4)` cannot extend to a $3 \times 3$ square and is capped at side length $2$. In general, any square ending at a bottom-right corner is bottlenecked by the smallest square ending at those three immediate predecessors.

A brute-force baseline instead treats every `'1'` cell as the top-left corner of a candidate square and expands the side length $s = 1, 2, \dots$ while checking the newly added bottom row and right column for `'0'` entries. On an all-`'1'` matrix of size $m \times n$, each cell expands up to $\min(m, n)$ steps, performing $O(\min(m, n)^2)$ checks per cell and $O(m \cdot n \cdot \min(m, n)^2)$ (worst-case $O(m^2 n^2)$) total work. For $m = n = 300$, that reaches roughly $8.1 \times 10^9$ operations. Repeatedly re-verifying the same interior `'1'` cells is redundant because adjacent squares overlap almost completely.

To eliminate redundant verification, anchor each square at its **bottom-right corner** and define `dp[i][j]` (for row index $0 \le i < m$ and column index $0 \le j < n$) as the **side length** of the largest all-`'1'` square whose bottom-right corner lies at `(i, j)`. When `matrix[i][j] == '0'`, no valid square can end at `(i, j)`, so `dp[i][j] = 0`. When `matrix[i][j] == '1'` and both `i > 0` and `j > 0`, the side length obeys the local recurrence (similar in spirit to the ending-at-index anchoring in [2.7](maximum-product-subarray.md)):

$$
dp[i][j] = 1 + \min\big(dp[i-1][j],\; dp[i][j-1],\; dp[i-1][j-1]\big)
$$

In the algorithm, evaluating cell `(i, j)` in row-major order reads three already-finalized table entries (directly above `dp[i - 1][j]`, directly left `dp[i][j - 1]`, and diagonally above-left `dp[i - 1][j - 1]`), takes their minimum, and adds `1` in constant time.

<figure>
<img src="../figures/ch02_maximal_square_bottleneck.svg" alt="Maximal Square: Three-Neighbor Geometric Bottleneck"/>
</figure>

The minimum of the three adjacent entries follows from a geometric necessity-and-sufficiency argument. An all-`'1'` square of side $s$ anchored at `(i, j)` covers three overlapping $(s - 1) \times (s - 1)$ sub-squares anchored at `(i - 1, j)` (directly above), `(i, j - 1)` (directly left), and `(i - 1, j - 1)` (diagonally above-left). Conversely, if all three neighbors anchor all-`'1'` squares of side at least $s - 1$, their union together with `matrix[i][j] == '1'` completely tiles the $s \times s$ square anchored at `(i, j)`. The smallest of the three neighbor values is therefore the exact bottleneck constraining `dp[i][j]`. If any of the three neighbors equals `0`, `dp[i][j]` evaluates to `1`, representing the unit square formed by `(i, j)` alone.

<div class="callout keyidea">
<span class="label">Key idea</span>

Storing the maximal square side length anchored at each bottom-right corner `(i, j)` captures all geometric information required to extend the square in constant time. The three immediate neighbors `(i - 1, j)`, `(i, j - 1)`, and `(i - 1, j - 1)` jointly tile the upper-left $(s - 1) \times (s - 1)$ region, so their minimum strictly determines the maximum feasible extension.

</div>

Anchoring at the bottom-right corner ensures that all three dependencies `(i - 1, j)`, `(i, j - 1)`, and `(i - 1, j - 1)` are already computed before `(i, j)` is visited in standard row-major order. Boundary cells with `i == 0` or `j == 0` cannot extend beyond side length `1`, so `dp[i][j] = 1` whenever `matrix[i][j] == '1'`. Because the globally largest square may terminate at any cell, the algorithm tracks `maxSize = max(dp[i][j])` across the entire grid (mirroring the local-state, global-maximum structure of [2.1](longest-common-substring.md)) and returns `maxSize * maxSize` to report area rather than side length.

Tracing the $4 \times 5$ example matrix from the problem statement shows how `dp[i][j]` builds row by row:

| Row `i` | `j = 0` | `j = 1` | `j = 2` | `j = 3` | `j = 4` | Running `maxSize` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `i = 0` | `1` | `0` | `1` | `0` | `0` | `1` |
| `i = 1` | `1` | `0` | `1` | `1` | `1` | `1` |
| `i = 2` | `1` | `1` | `1` | `2` | `2` | `2` |
| `i = 3` | `1` | `0` | `0` | `1` | `0` | `2` |

At `(2, 3)`, the three neighbors `(1, 3) = 1`, `(2, 2) = 1`, and `(1, 2) = 1` yield `1 + min(1, 1, 1) = 2`. At `(2, 4)`, the three neighbors `(1, 4) = 1`, `(2, 3) = 2`, and `(1, 3) = 1` are bottlenecked by `1`, also yielding `2`. The final returned area is `maxSize * maxSize = 2 * 2 = 4`.

<div class="callout warn">
<span class="label">Boundary Condition</span>

Watch four common pitfalls: (1) the input stores character literals `'0'` and `'1'`, not integer digits; (2) the recurrence computes side length, so forgetting to square `maxSize` returns the wrong metric; (3) an all-`'0'` matrix must return `0`, which requires initializing `maxSize = 0` rather than `1`; and (4) when compressing space to a 1-D rolling array, overwriting `dp[j]` destroys `dp[i - 1][j]` before it is needed as the diagonal neighbor of `(i, j + 1)`, so a separate scalar variable `prevDiag` must preserve the unedited value before each update.

</div>

## Approach 1: Brute-Force Expansion per Cell ($O(m^2 n^2)$)

Attempting to expand a candidate square outward from each `'1'` cell by verifying each newly added perimeter row and column is correct, but requires $O(m \cdot n)$ work per cell in an all-`'1'` matrix, resulting in $O(m^2 n^2)$ worst-case time.

## Approach 2: Min-of-Three Dynamic Programming (Repository Implementation, Optimal)

```kotlin
class MaximalSquare {
    /**
     * @param matrix binary matrix of '0'/'1'
     * @return       area of the largest all-1 square
     */
    fun maximalSquare(matrix: Array<CharArray>): Int {
        if (matrix.isEmpty() || matrix[0].isEmpty()) return 0
        val m = matrix.size
        val n = matrix[0].size
        val dp = Array(m) { IntArray(n) }
        var maxSize = 0

        for (i in 0 until m) {
            for (j in 0 until n) {
                if (matrix[i][j] == '1') {
                    if (i == 0 || j == 0) {
                        dp[i][j] = 1                     // boundary cell
                    } else {
                        dp[i][j] = minOf(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]) + 1
                    }
                    maxSize = maxOf(maxSize, dp[i][j])
                }
            }
        }
        return maxSize * maxSize                         // area
    }
}
```

```java
public class MaximalSquare {
    /**
     * @param matrix binary matrix of '0'/'1'
     * @return       area of the largest all-1 square
     */
    public int maximalSquare(char[][] matrix) {
        int m = matrix.length, n = matrix[0].length;
        int[][] dp = new int[m][n];
        int maxSize = 0;

        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (matrix[i][j] == '1') {
                    if (i == 0 || j == 0) dp[i][j] = 1;                       // boundary
                    else dp[i][j] = Math.min(Math.min(dp[i-1][j], dp[i][j-1]), dp[i-1][j-1]) + 1;
                    maxSize = Math.max(maxSize, dp[i][j]);
                }
            }
        }

        return maxSize * maxSize;                        // area
    }
}
```

```cpp
#include <vector>

class MaximalSquare {
public:
    /**
     * @param matrix binary matrix of '0'/'1'
     * @return       area of the largest all-1 square
     */
    int maximalSquare(std::vector<std::vector<char>>& matrix) {
        int m = matrix.size(), n = matrix[0].size();
        std::vector<std::vector<int>> dp(m, std::vector<int>(n, 0));
        int maxSize = 0;

        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (matrix[i][j] == '1') {
                    if (i == 0 || j == 0) dp[i][j] = 1;                       // boundary
                    else dp[i][j] = std::min({dp[i-1][j], dp[i][j-1], dp[i-1][j-1]}) + 1;
                    maxSize = std::max(maxSize, dp[i][j]);
                }
            }
        }

        return maxSize * maxSize;                        // area
    }
};
```

```python
def maximal_square(matrix: list[list[str]]) -> int:
    """
    @param matrix: binary matrix of '0'/'1'
    @return:       area of the largest all-1 square
    """
    m, n = len(matrix), len(matrix[0])
    dp = [[0] * n for _ in range(m)]
    max_size = 0

    for i in range(m):
        for j in range(n):
            if matrix[i][j] == "1":
                if i == 0 or j == 0:
                    dp[i][j] = 1                     # boundary cell
                else:
                    dp[i][j] = min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]) + 1
                max_size = max(max_size, dp[i][j])

    return max_size * max_size                       # area
```

```rust
impl Solution {
    /// @param matrix binary matrix of '0'/'1'
    /// @return       area of the largest all-1 square
    pub fn maximal_square(matrix: Vec<Vec<char>>) -> i32 {
        let (m, n) = (matrix.len(), matrix[0].len());
        let mut dp = vec![vec![0i32; n]; m];
        let mut max_size = 0;

        for i in 0..m {
            for j in 0..n {
                if matrix[i][j] == '1' {
                    dp[i][j] = if i == 0 || j == 0 { 1 }                     // boundary
                               else { dp[i-1][j].min(dp[i][j-1]).min(dp[i-1][j-1]) + 1 };
                    max_size = max_size.max(dp[i][j]);
                }
            }
        }
        max_size * max_size                          // area
    }
}
```

### 2. `MaximalRectangle.kt`: Generalizing via Per-Row Histograms

Generalizing from squares to arbitrary rectangles in a binary matrix combines per-row column-height histograms with the monotonic-stack algorithm from [8.5](../ch08-stacks/largest-rectangle-in-histogram.md):

```kotlin
class MaximalRectangle {
    fun largestRectangleArea(heights: IntArray): Int {
        val stack = Stack<Int>()
        var (maxArea, i) = listOf(0, 0)

        while (i <= heights.size) {
            val currentHeight = if (i == heights.size) 0 else heights[i]   // sentinel 0 flushes

            when {
                stack.isEmpty() || heights[stack.last()] <= currentHeight -> stack.add(i++)
                else -> {
                    val height = heights[stack.pop()]
                    val width = if (stack.isEmpty()) i else i - stack.peek() - 1
                    maxArea = maxOf(maxArea, height * width)
                }
            }
        }
        return maxArea
    }
    // ... plus the per-row histogram accumulation: heights[j] = if (matrix[i][j] == '1') heights[j] + 1 else 0
}
```

In this formulation, the sentinel `currentHeight = 0` when `i == heights.size` flushes all remaining bars from the monotonic stack without requiring a separate cleanup loop. The `when` block captures the monotonic-stack push-or-pop decision from [8.5](../ch08-stacks/largest-rectangle-in-histogram.md), and updating `heights[j]` row by row reduces the two-dimensional matrix problem into $m$ independent one-dimensional histogram problems.

## Dry Run

**Input:** `matrix = [["1", "1"], ["1", "1"]]`.

```
i=0, j=0: '1', boundary -> dp[0][0] = 1, maxSize = 1
i=0, j=1: '1', boundary -> dp[0][1] = 1, maxSize = 1
i=1, j=0: '1', boundary -> dp[1][0] = 1, maxSize = 1
i=1, j=1: '1' -> dp[1][1] = min(1, 1, 1) + 1 = 2, maxSize = 2

Output: 2 * 2 = 4
```

At `(1, 1)`, all three preceding neighbors report side-1 squares, enabling the cell to complete a side-2 square. Had any neighbor been 0 (for instance, `dp[0][1] = 0`), the minimum would drop to 0, restricting `(1, 1)` to a fresh side-1 square.

## Complexity

Let $m$ and $n$ denote the number of rows and columns in `matrix`.

**Time.** Each cell in the $m \times n$ matrix is visited once with constant work per cell:

$$
T(m, n) = O(m \cdot n)
$$

Every cell `(i, j)` performs at most one three-way minimum, one addition, and one update to `maxSize`.

**Space.** Storing the full dynamic programming table requires $O(m \cdot n)$ space, which can be reduced to $O(n)$ by maintaining a rolling row alongside a single scalar holding the prior diagonal value `dp[i - 1][j - 1]`:

$$
S(m, n) = O(m \cdot n)
$$

The full table allocates $m \cdot n$ integer side-length entries, while rolling-row compression keeps only the $n$ entries of the active row plus one scalar diagonal variable.

## Variants and Follow-Ups

- **Maximal Rectangle (`grid/histogram/MaximalRectangle.kt`):** Relaxes the equal-side constraint to arbitrary rectangles by maintaining per-row column heights and invoking the monotonic stack from [8.5](../ch08-stacks/largest-rectangle-in-histogram.md).
- **Largest Square Area In Matrix (`google/LargestSquareAreaInMatrix.kt`):** Uses the identical min-of-three dynamic programming recurrence under an alternative problem title.
- **Why the recurrence takes `min` rather than `max`:** A square of side $s$ anchored at `(i, j)` requires side-$(s - 1)$ squares at *all three* neighbors `(i - 1, j)`, `(i, j - 1)`, and `(i - 1, j - 1)`. The smallest neighbor determines the tightest geometric constraint; taking `max` would erroneously count incomplete regions containing `'0'` entries.
