# 18.18 Range Sum Query 2D - Immutable

> **Source**: [`src/main/kotlin/array/prefixsum/2DPrefixSumImmutable.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/2DPrefixSumImmutable.kt)
> **Pattern**: 2-D prefix sums · **Core page**

## The Problem

Given an immutable 2D integer matrix `matrix`, design a class `NumMatrix` supporting $O(1)$ rectangular submatrix sum queries after preprocessing:

- `NumMatrix(matrix)`: initializes the object with the $m \times n$ integer grid `matrix`.
- `sumRegion(row1, col1, row2, col2)`: returns the sum of all elements `matrix[r][c]` inside the inclusive rectangle defined by upper-left corner `(row1, col1)` and lower-right corner `(row2, col2)` ($row1 \le r \le row2$ and $col1 \le c \le col2$) in $O(1)$ time.

- Constraints: $1 \le m, n \le 200$; $-10^4 \le \text{matrix}[i][j] \le 10^4$; $0 \le row1 \le row2 < m$; $0 \le col1 \le col2 < n$; at most $10^4$ calls to `sumRegion`.

## Examples

### Example 1 (Multiple Submatrix Queries on a 5x5 Grid)

- **Input:**
  ```
  ["NumMatrix", "sumRegion", "sumRegion", "sumRegion"]
  [[[[3,0,1,4,2],[5,6,3,2,1],[1,2,0,1,5],[4,1,0,1,7],[1,0,3,0,5]]], [2,1,4,3], [1,1,2,2], [1,2,2,4]]
  ```
- **Output:** `[null, 8, 11, 12]`
- **Explanation:** Construction builds the padded $6 \times 6$ table `prefix` where `prefix[i][j]` holds the sum of rows `0..i-1` and columns `0..j-1`. For `sumRegion(2, 1, 4, 3)`, inclusion-exclusion computes `prefix[5][4] - prefix[2][4] - prefix[5][1] + prefix[2][1] = 38 - 24 - 14 + 8 = 8` (matching `[2,0,1] + [1,0,1] + [0,3,0] = 8`). For `sumRegion(1, 1, 2, 2)`, it evaluates `prefix[3][3] - prefix[1][3] - prefix[3][1] + prefix[1][1] = 21 - 4 - 9 + 3 = 11` (`6 + 3 + 2 + 0`). For `sumRegion(1, 2, 2, 4)`, it evaluates `prefix[3][5] - prefix[1][5] - prefix[3][2] + prefix[1][2] = 36 - 10 - 17 + 3 = 12` (`3 + 2 + 1 + 0 + 1 + 5`).

### Example 2 (Single-Cell Query and Top-Left Origin Boundary with Negatives)

- **Input:**
  ```
  ["NumMatrix", "sumRegion", "sumRegion", "sumRegion"]
  [[[[-1, 4], [2, -3]]], [0, 0, 0, 0], [1, 1, 1, 1], [0, 0, 1, 1]]
  ```
- **Output:** `[null, -1, -3, 2]`
- **Explanation:** The padded $3 \times 3$ prefix table has `prefix[1] = [0, -1, 3]` and `prefix[2] = [0, 1, 2]`. `sumRegion(0, 0, 0, 0)` reads `prefix[1][1] - prefix[0][1] - prefix[1][0] + prefix[0][0] = -1 - 0 - 0 + 0 = -1`, showing how the zero-padded border handles origin queries without conditionals. `sumRegion(1, 1, 1, 1)` evaluates `prefix[2][2] - prefix[1][2] - prefix[2][1] + prefix[1][1] = 2 - 3 - 1 + (-1) = -3`. Finally, `sumRegion(0, 0, 1, 1)` evaluates `prefix[2][2] - 0 - 0 + 0 = 2`.

<figure>
<img src="../figures/ch18_range_sum_query_2d_immutable.svg" alt="Range Sum Query 2D - Immutable diagram"/>
</figure>

## Intuition: Padded 2D Prefix Sums and Inclusion-Exclusion

Consider the $2 \times 2$ matrix `[[3, 0], [5, 6]]`. Precomputing the sum of every rectangle anchored at the top-left corner `(0, 0)` yields a $3 \times 3$ zero-padded table where `prefix[1][1] = 3`, `prefix[1][2] = 3` (top row), `prefix[2][1] = 8` (left column), and `prefix[2][2] = 14` (full $2 \times 2$ box). To isolate the bottom-right cell `(1, 1)` without re-scanning, start from the full box `14`, subtract the top strip `3` and the left strip `8`, and add back the top-left corner `3` that was subtracted twice: `14 - 3 - 8 + 3 = 6`.

On an $m \times n$ matrix ($m$ rows and $n$ columns) serving $q$ queries, summing all cells in `[r1..r2] × [c1..c2]` directly on every `sumRegion` call costs $O(mn)$ time per query, which degrades to $O(qmn)$ overall. Even storing 1D row-wise prefix sums still requires $O(m)$ time per query to sum across `r2 - r1 + 1` rows.

<div class="callout keyidea">
<span class="label">Key idea</span>

Precompute a 1-based padded 2D integral table `prefix[i][j]` storing the sum of the rectangle $[0, i) \times [0, j)$ (rows `0..i-1` and columns `0..j-1`). By the principle of inclusion-exclusion, every entry builds in $O(1)$ from three neighbors (`top + left - corner + cell`), and every rectangular query `sumRegion(r1, c1, r2, c2)` evaluates in $O(1)$ via four table lookups: total rectangle `prefix[r2 + 1][c2 + 1]` minus top strip `prefix[r1][c2 + 1]` minus left strip `prefix[r2 + 1][c1]` plus double-subtracted top-left corner `prefix[r1][c1]`.

</div>

The concrete $2 \times 2$ sub-example below illustrates how the padded `(rows + 1) × (cols + 1)` table eliminates boundary conditionals on `matrix = [[3, 0], [5, 6]]`:

| Table Coordinate | Formula | Value | Represented Region |
|---|---|---|---|
| `prefix[1][1]` | `0 + 0 - 0 + 3` | `3` | `[0..0] × [0..0]` |
| `prefix[1][2]` | `0 + 3 - 0 + 0` | `3` | `[0..0] × [0..1]` |
| `prefix[2][1]` | `3 + 0 - 0 + 5` | `8` | `[0..1] × [0..0]` |
| `prefix[2][2]` | `3 + 8 - 3 + 6` | `14` | `[0..1] × [0..1]` |
| `sumRegion(1, 1, 1, 1)` | `prefix[2][2] - prefix[1][2] - prefix[2][1] + prefix[1][1]` | `14 - 3 - 8 + 3 = 6` | single cell `(1, 1)` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Because `prefix` is 1-indexed while `sumRegion(r1, c1, r2, c2)` takes 0-indexed inclusive bounds, the bottom-right corner maps to `(r2 + 1, c2 + 1)` whereas the excluded top and left boundaries map to `r1` and `c1` (not `r1 - 1` or `c1 - 1`). Mixing 0-based and 1-based offsets is the most common off-by-one error in 2D prefix sums.

</div>

```kotlin
init {
    prefix = Array(rows + 1) { IntArray(cols + 1) }

    for (i in 1..rows) {
        for (j in 1..cols) {
            prefix[i][j] = prefix[i - 1][j] + prefix[i][j - 1] - prefix[i - 1][j - 1] + matrix[i - 1][j - 1]
        }
    }
}

fun sumRegion(row1: Int, col1: Int, row2: Int, col2: Int): Int =
    prefix[row2 + 1][col2 + 1] - prefix[row1][col2 + 1] - prefix[row2 + 1][col1] + prefix[row1][col1]
```

**Why pad the prefix table with an extra row and column?** Allocating dimensions `(rows + 1) × (cols + 1)` initialized to zero eliminates all boundary conditionals. When `i == 1` or `j == 1`, expressions such as `prefix[i - 1][j]` and `prefix[i][j - 1]` safely read zeros from row `0` or column `0`, generalizing the 1D prefix-sum padding convention from [3.x](../ch03-arrays/pattern-primer.md) into two dimensions.

## Approach 1: Direct Submatrix Summation

Iterating over every cell in `[r1..r2] × [c1..c2]` on each `sumRegion` call requires $O(1)$ extra space and no preprocessing, but consumes $O(mn)$ time per query, which degrades under heavy query workloads.

## Approach 2: 2D Prefix Sum Table (Optimal)

```kotlin
class NumMatrix(matrix: Array<IntArray>) {
    private val prefix: Array<IntArray>

    init {
        val rows = matrix.size
        val cols = matrix[0].size
        prefix = Array(rows + 1) { IntArray(cols + 1) }

        for (i in 1..rows) {
            for (j in 1..cols) {
                prefix[i][j] = prefix[i - 1][j] + prefix[i][j - 1] -
                    prefix[i - 1][j - 1] + matrix[i - 1][j - 1]
            }
        }
    }

    /**
     * @param row1 top row
     * @param col1 left col
     * @param row2 bottom row
     * @param col2 right col
     * @return     rectangle sum
     */
    fun sumRegion(row1: Int, col1: Int, row2: Int, col2: Int): Int =
        prefix[row2 + 1][col2 + 1] - prefix[row1][col2 + 1] -
        prefix[row2 + 1][col1] + prefix[row1][col1]
}
```

```java
public class NumMatrix {
    private final int[][] prefix;

    public NumMatrix(int[][] matrix) {
        int m = matrix.length, n = matrix[0].length;
        prefix = new int[m + 1][n + 1];

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                prefix[i][j] = prefix[i - 1][j] + prefix[i][j - 1]
                             - prefix[i - 1][j - 1] + matrix[i - 1][j - 1];
            }
        }
    }

    /**
     * @param row1 top row
     * @param col1 left col
     * @param row2 bottom row
     * @param col2 right col
     * @return     rectangle sum
     */
    public int sumRegion(int row1, int col1, int row2, int col2) {
        return prefix[row2 + 1][col2 + 1] - prefix[row1][col2 + 1]
             - prefix[row2 + 1][col1] + prefix[row1][col1];
    }
}
```

```cpp
#include <vector>

class NumMatrix {
    std::vector<std::vector<int>> prefix;

public:
    NumMatrix(std::vector<std::vector<int>>& matrix) {
        int m = matrix.size(), n = matrix[0].size();
        prefix.assign(m + 1, std::vector<int>(n + 1, 0));

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                prefix[i][j] = prefix[i - 1][j] + prefix[i][j - 1]
                             - prefix[i - 1][j - 1] + matrix[i - 1][j - 1];
            }
        }
    }

    /**
     * @param row1 top row
     * @param col1 left col
     * @param row2 bottom row
     * @param col2 right col
     * @return     rectangle sum
     */
    int sumRegion(int row1, int col1, int row2, int col2) {
        return prefix[row2 + 1][col2 + 1] - prefix[row1][col2 + 1]
             - prefix[row2 + 1][col1] + prefix[row1][col1];
    }
};
```

```python
class NumMatrix:
    def __init__(self, matrix: list[list[int]]):
        m, n = len(matrix), len(matrix[0])
        self.prefix = [[0] * (n + 1) for _ in range(m + 1)]

        for i in range(1, m + 1):
            for j in range(1, n + 1):
                self.prefix[i][j] = (self.prefix[i - 1][j] + self.prefix[i][j - 1]
                                     - self.prefix[i - 1][j - 1] + matrix[i - 1][j - 1])

    def sum_region(self, row1: int, col1: int, row2: int, col2: int) -> int:
        return (self.prefix[row2 + 1][col2 + 1] - self.prefix[row1][col2 + 1]
                - self.prefix[row2 + 1][col1] + self.prefix[row1][col1])
```

```rust
struct NumMatrix {
    prefix: Vec<Vec<i32>>,
}

impl NumMatrix {
    fn new(matrix: Vec<Vec<i32>>) -> Self {
        let (m, n) = (matrix.len(), matrix[0].len());
        let mut prefix = vec![vec![0; n + 1]; m + 1];

        for i in 1..=m {
            for j in 1..=n {
                prefix[i][j] = prefix[i - 1][j] + prefix[i][j - 1]
                             - prefix[i - 1][j - 1] + matrix[i - 1][j - 1];
            }
        }
        Self { prefix }
    }

    /// @param row1 top row
    /// @param col1 left col
    /// @param row2 bottom row
    /// @param col2 right col
    /// @return     rectangle sum
    fn sum_region(&self, row1: i32, col1: i32, row2: i32, col2: i32) -> i32 {
        let (r1, c1, r2, c2) = (row1 as usize, col1 as usize, row2 as usize, col2 as usize);
        self.prefix[r2 + 1][c2 + 1] - self.prefix[r1][c2 + 1]
            - self.prefix[r2 + 1][c1] + self.prefix[r1][c1]
    }
}
```

## Dry run

**Input:** the 5×5 example; `sumRegion(2,1,4,3)`.

```
prefix build (1-based): each cell = top + left - corner + matrix value.
sumRegion(2,1,4,3) =
  prefix[5][4] - prefix[2][4] - prefix[5][1] + prefix[2][1]
  = (sum of rows 0..4, cols 0..3) - (rows 0..1) - (cols 0 only) + (the double-subtracted corner)
  = 8 ✓   (rows 2..4 cols 1..3: [2,0,1]+[1,0,1]+[0,3,0] = 8)
```

## Complexity

**Time.** Construction populates every cell of the prefix table in $O(mn)$ time, and each `sumRegion` query performs four array lookups and three arithmetic operations in $O(1)$ time:

$$
T = O(mn) \text{ build}, \quad O(1) \text{ query}
$$

**Space.** The padded prefix table stores $(m + 1)(n + 1)$ entries:

$$
S = O(mn)
$$

## Variants & follow-ups

- **Range Sum Query - Mutable ([14.8](../ch14-sorting/segment-tree-and-fenwick.md)):** Extends this problem to support point updates by replacing the static prefix table with a 2D Fenwick tree (Binary Indexed Tree) or 2D segment tree, achieving $O(\log m \log n)$ update and query times.
- **Interview follow-up:** When asked why `+1` padding is preferred over an unpadded $m \times n$ prefix array, 1-based indexing guarantees that every `prefix[i - 1]` and `prefix[j - 1]` reference remains in bounds at the top and left edges. Both the construction recurrence and the query formula become branch-free, reducing edge-case errors and improving instruction-level predictability.
