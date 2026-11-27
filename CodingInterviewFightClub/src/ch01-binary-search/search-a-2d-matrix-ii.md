# 1.21 Search A 2D Matrix II

> **Source:** [`src/main/kotlin/array/SearchA2dMatrix_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/SearchA2dMatrix_II.kt)
> **Pattern:** staircase search · **Core page**

## The Problem

Given an $m \times n$ integer matrix where every row is sorted in ascending order from left to right and every column is sorted in ascending order from top to bottom (without requiring global row-major order), determine whether a `target` value is present.

- Constraints: $1 \le m, n \le 300$.

## Examples

```
Example 1
Input:
  matrix = [
    [ 1,  4,  7, 11, 15],
    [ 2,  5,  8, 12, 19],
    [ 3,  6,  9, 16, 22],
    [10, 13, 14, 17, 24],
    [18, 21, 23, 26, 30]
  ]
  target = 5
Output: true
Explanation: Starting at the top-right corner (0, 4) = 15, each value greater than 5 eliminates its column (15 -> 11 -> 7 -> 4) and each value smaller than 5 eliminates its row (4 -> 5), reaching matrix[1][1] = 5.

Example 2
Input:
  matrix = [
    [ 1,  4,  7, 11, 15],
    [ 2,  5,  8, 12, 19],
    [ 3,  6,  9, 16, 22],
    [10, 13, 14, 17, 24],
    [18, 21, 23, 26, 30]
  ]
  target = 20
Output: false
Explanation: From (0, 4) = 15 (< 20, move down) to (1, 4) = 19 (< 20, move down) to (2, 4) = 22 (> 20, move left) to (2, 3) = 16 (< 20, move down) to (3, 3) = 17 (< 20, move down) to (4, 3) = 26 (> 20, move left) to (4, 2) = 23 (> 20, move left) to (4, 1) = 21 (> 20, move left) to (4, 0) = 18 (< 20, move down out of bounds). Every row and column is ruled out without matching 20, so the result is false.
```

<figure>
<img src="../figures/ch01_search_a_2d_matrix_ii.svg" alt="Search A 2D Matrix II diagram"/>
</figure>

## Intuition: Corner Elimination via Staircase Search

Start at the bottom-left corner `(4, 0)` of the $5 \times 5$ example matrix while searching for `target = 5`. That cell holds `18`. Because row `4` increases to the right (`18, 21, 23, 26, 30`), every value in row `4` exceeds `5`, so stepping up (`row--`) eliminates all five entries of row `4` at once. The same check eliminates row `3` (`10 > 5`). At `(2, 0)`, the entry is `3 < 5`; because column `0` increases downward (`1, 2, 3`), every remaining value above `3` is even smaller than `5`, so stepping right (`col++`) eliminates the rest of column `0` at once. From `(2, 1) = 6 > 5`, one final step up hits `(1, 1) = 5`.

In contrast to [1.15](search-a-2d-matrix.md), the first element of row $r + 1$ can be smaller than the last element of row $r$ (for example, `2 < 15`). Flattening the matrix in row-major order therefore destroys monotonicity, so a single one-dimensional binary search over `[0, mn - 1]` is invalid. Running binary search independently on each of the $m$ rows costs $O(m \log n)$ time and ignores the vertical ordering across the $n$ columns.

The key geometric observation is that two corners of any remaining rectangular submatrix act as **saddle points** (the bottom-left corner and the top-right corner). At the bottom-left cell `(row, col)`, the entry is simultaneously the *minimum* of its remaining row (everything to its right is larger) and the *maximum* of its remaining column (everything above it is smaller):

- If `matrix[row][col] > target`, every remaining element to the right in `row` is also strictly greater than `target`. The entire row can be eliminated without missing `target` (`row--`).
- If `matrix[row][col] < target`, every remaining element above in `col` is also strictly smaller than `target`. The entire column can be eliminated without missing `target` (`col++`).

<div class="callout keyidea">
<span class="label">Key idea</span>

Starting at a saddle-point corner turns each scalar comparison into a full-row or full-column elimination. Because <code>row</code> only decreases from <code>m - 1</code> to <code>0</code> and <code>col</code> only increases from <code>0</code> to <code>n - 1</code>, the search space shrinks by one row or one column per step and finishes in at most <code>m + n</code> comparisons.

</div>

```kotlin
var (row, col) = matrix.size - 1 to 0     // bottom-left works too

while (row >= 0 && col < matrix[0].size) {
    when {
        matrix[row][col] > target -> row--
        matrix[row][col] < target -> col++
        else -> return true
    }
}
return false
```

The table below traces the staircase path on the $5 \times 5$ example matrix for `target = 5`:

| Step | `(row, col)` | `matrix[row][col]` | Comparison vs. `5` | Eliminated region | Next `(row, col)` |
|---|---|---|---|---|---|
| 1 | `(4, 0)` | `18` | `18 > 5` | Row `4` (`[18..30]`) | `(3, 0)` |
| 2 | `(3, 0)` | `10` | `10 > 5` | Row `3` (`[10..24]`) | `(2, 0)` |
| 3 | `(2, 0)` | `3` | `3 < 5` | Column `0` (`[1, 2, 3]`) | `(2, 1)` |
| 4 | `(2, 1)` | `6` | `6 > 5` | Row `2` suffix (`[6..22]`) | `(1, 1)` |
| 5 | `(1, 1)` | `5` | `5 == 5` | Exact match | return `true` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Starting at the top-left corner <code>(0, 0)</code> or bottom-right corner <code>(m - 1, n - 1)</code> fails because both outgoing directions move monotonically in the same sense (both increasing from top-left, both decreasing from bottom-right), leaving an ambiguous two-way branch. Always start at <code>(m - 1, 0)</code> or <code>(0, n - 1)</code>, and guard against empty matrices before indexing <code>matrix[0]</code>.

</div>

## Approach 1: Binary Search Each Row

Running binary search independently on each of the $m$ rows yields $O(m \log n)$ time. This approach is valid, though it leaves the column ordering unused.

## Approach 2: Staircase Walk (Optimal)

```kotlin
class SearchA2dMatrix_II {
    /**
     * @param matrix row-and-column sorted matrix
     * @param target search value
     * @return       true iff found
     */
    fun searchMatrix(matrix: Array<IntArray>, target: Int): Boolean {
        var (row, col) = matrix.size - 1 to 0

        while (row >= 0 && col < matrix[0].size) {
            when {
                matrix[row][col] > target -> row--
                matrix[row][col] < target -> col++
                else -> return true
            }
        }
        return false
    }
}
```

```java
public class SearchA2DMatrixII {
    /**
     * @param matrix row-and-column sorted matrix
     * @param target search value
     * @return       true iff found
     */
    public boolean searchMatrix(int[][] matrix, int target) {
        int row = matrix.length - 1, col = 0;

        while (row >= 0 && col < matrix[0].length) {
            if (matrix[row][col] == target) return true;
            else if (matrix[row][col] > target) row--;
            else col++;
        }

        return false;
    }
}
```

```cpp
#include <vector>

class SearchA2DMatrixII {
public:
    /**
     * @param matrix row-and-column sorted matrix
     * @param target search value
     * @return       true iff found
     */
    bool searchMatrix(std::vector<std::vector<int>>& matrix, int target) {
        int row = matrix.size() - 1, col = 0;

        while (row >= 0 && col < matrix[0].size()) {
            if (matrix[row][col] == target) return true;
            else if (matrix[row][col] > target) row--;
            else col++;
        }

        return false;
    }
};
```

```python
def search_matrix(matrix: list[list[int]], target: int) -> bool:
    """
    @param matrix: row-and-column sorted matrix
    @param target: search value
    @return:       true iff found
    """
    row, col = len(matrix) - 1, 0

    while row >= 0 and col < len(matrix[0]):
        if matrix[row][col] == target:
            return True
        elif matrix[row][col] > target:
            row -= 1
        else:
            col += 1

    return False
```

```rust
use std::cmp::Ordering;

impl Solution {
    /// @param matrix row-and-column sorted matrix
    /// @param target search value
    /// @return       true iff found
    pub fn search_matrix(matrix: Vec<Vec<i32>>, target: i32) -> bool {
        if matrix.is_empty() || matrix[0].is_empty() {
            return false;
        }
        let (mut row, mut col) = (matrix.len() as i32 - 1, 0usize);

        while row >= 0 && col < matrix[0].len() {
            match matrix[row as usize][col].cmp(&target) {
                Ordering::Equal => return true,
                Ordering::Greater => row -= 1,
                Ordering::Less => col += 1,
            }
        }

        false
    }
}
```

## Dry Run

**Input:** The example matrix above, with `target = 5`.

```
start (4,0)=18 > 5 -> row 3.  (3,0)=10 > 5 -> row 2.  (2,0)=3 < 5 -> col 1.
(2,1)=6 > 5 -> row 1.  (1,1)=5 == 5 -> true ✓
```

Each step removes an entire row or column, and `row` decreases monotonically while `col` increases monotonically, so the walk cannot revisit any cell.

## Complexity

**Time.** The pointer moves at most $m$ times upward and $n$ times rightward:

$$
T(m, n) = O(m + n)
$$

**Space.** Constant auxiliary storage:

$$
S(m, n) = O(1)
$$

## Variants and Follow-Ups

- **Search A 2D Matrix ([1.15](search-a-2d-matrix.md)):** The globally sorted variant that supports a single $O(\log(mn))$ binary search over a virtual flattened index.
- **Interview follow-up:** "Why start at the bottom-left or top-right corner rather than the center?" Those two corners satisfy the opposite-monotone property (minimum along one axis and maximum along the other), making every comparison eliminate a full row or column. Starting at the top-left, bottom-right, or center does not provide a single-direction elimination rule.
