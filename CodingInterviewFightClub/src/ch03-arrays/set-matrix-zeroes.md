# 3.12 Set Matrix Zeroes

> **Source:** [`src/main/kotlin/array/SetMatrixZeroes.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/SetMatrixZeroes.kt)
> **Pattern:** first-row/col markers · **Core page**

## The Problem

Given an $m \times n$ integer matrix, if any element is `0`, set its entire row and column to `0` in place using $O(1)$ auxiliary space.

- Constraints: $1 \le m, n \le 200$; element values fit in 32-bit signed integers.

## Examples

```
Example 1
Input:  matrix = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]
Output: [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
Explanation: The single original zero at (1, 1) sets all of row 1 and all of column 1 to 0,
  while the four corner cells remain 1.

Example 2
Input:  matrix = [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]
Output: [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]]
Explanation: Original zeros at (0, 0) and (0, 3) zero out row 0, column 0, and column 3.
  The four interior cells (1, 1) = 4, (1, 2) = 5, (2, 1) = 3, and (2, 2) = 1 are unaffected.
```

<figure>
<img src="../figures/ch03_set_matrix_zeroes.svg" alt="Set Matrix Zeroes diagram"/>
</figure>

## Intuition: Reusing the First Row and Column as In-Place Markers

Consider the $3 \times 3$ grid `matrix = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]`, where a single `0` sits at interior cell `(1, 1)`. Instead of allocating external checklists to remember that row `1` and column `1` must be cleared, the algorithm stamps `0` onto the border of the grid itself: `matrix[1][0]` (the left margin of row `1`) and `matrix[0][1]` (the top margin of column `1`). On a second sweep across the interior, each cell inspects its own left and top border markers to decide whether to become `0`, clearing row `1` and column `1` to yield `[[1, 0, 1], [0, 0, 0], [1, 0, 1]]` without disturbing unrelated entries. Because row `0` and column `0` themselves might originally contain zeroes before interior markers overwrite them, two scalar boolean flags (`firstRowHasZero` and `firstColHasZero`) snapshot their original status beforehand.

This border-marker design avoids the pitfalls of three standard baselines on an $m \times n$ matrix (with $m$ rows and $n$ columns). Zeroing rows and columns eagerly during a single scan fails because newly written zeroes are indistinguishable from original zeroes, triggering a chain reaction that clears unrelated rows and columns. Recording the coordinates of original zeroes in two external boolean arrays or hash sets resolves that hazard in $O(m \cdot n)$ time, but consumes $O(m + n)$ auxiliary memory and violates the $O(1)$ space constraint. Substituting a sentinel value (such as `-1`) is also invalid because `matrix[i][j]` may span the entire 32-bit signed integer range.

By repurposing row `0` (`matrix[0][1..n-1]`) as the column-marker vector for each column index $j$ ($1 \le j < n$) and column `0` (`matrix[1..m-1][0]`) as the row-marker vector for each row index $i$ ($1 \le i < m$), the matrix stores all indicator bits in place while `firstRowHasZero` and `firstColHasZero` resolve the shared corner `matrix[0][0]` and preserve the original boundary state.

<figure>
<img src="../figures/ch03_set_matrix_zeroes_lanes.svg" alt="Set Matrix Zeroes first-row and first-column marker lanes diagram"/>
</figure>

The procedure executes in four distinct phases:

1. **Snapshot the boundary.** Scan the first row and first column to determine whether either originally contains a `0`, storing the results in `firstRowHasZero` and `firstColHasZero`. Because subsequent marking overwrites cells in these lanes, their original zero status must be preserved first.
2. **Mark interior zeroes.** Iterate over all interior cells with $i \ge 1$ and $j \ge 1$. Whenever `matrix[i][j] == 0`, set `matrix[i][0] = 0` to flag row $i$ and `matrix[0][j] = 0` to flag column $j$.
3. **Zero interior cells.** Iterate again over all $i \ge 1$ and $j \ge 1$. If either `matrix[i][0] == 0` or `matrix[0][j] == 0`, set `matrix[i][j] = 0`.
4. **Apply boundary flags.** If `firstRowHasZero` is true, zero the entire first row; if `firstColHasZero` is true, zero the entire first column.

<div class="callout keyidea">
<span class="label">Key idea</span>

Repurposing row <code>0</code> and column <code>0</code> as in-place indicator lanes encodes all $m + n$ row and column zero flags inside the matrix itself, while two scalar booleans (<code>firstRowHasZero</code> and <code>firstColHasZero</code>) resolve the overlap at corner <code>(0, 0)</code> and isolate boundary cleanup until after all interior cells are processed.

</div>

**Space complexity accounting.** Because the input matrix already occupies $O(m \cdot n)$ memory and is permitted to be mutated in place, repurposing its first row and column as indicator vectors introduces no asymptotic memory overhead. This in-place state-encoding discipline parallels the techniques used in [1.16](../ch01-binary-search/search-in-rotated-sorted-array-ii.md) and the output-array reuse in [3.10](product-of-array-except-self.md).

<div class="callout warn">
<span class="label">Boundary Condition</span>

Both the marking pass and the interior-zeroing pass must start at <code>i = 1</code> and <code>j = 1</code>. Clearing row <code>0</code> or column <code>0</code> before Phase 3 destroys the column and row markers before interior cells can read them. On a single-row ($m = 1$) or single-column ($n = 1$) matrix, the interior loops are empty and Phase 4 alone zeroes the entire vector whenever a zero is present.

</div>

Tracing the four phases on `matrix = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]` shows how marker propagation remains isolated from the original boundary state:

| Phase | Action | `firstRowHasZero` | `firstColHasZero` | Matrix State |
| :---: | :--- | :---: | :---: | :--- |
| `1` | snapshot row `0` and col `0` | `false` | `false` | `[[1,1,1], [1,0,1], [1,1,1]]` |
| `2` | mark interior zero at `(1, 1)` | `false` | `false` | `[[1,0,1], [0,0,1], [1,1,1]]` |
| `3` | zero interior cells via markers | `false` | `false` | `[[1,0,1], [0,0,0], [1,0,1]]` |
| `4` | apply boundary flags (both false) | `false` | `false` | `[[1,0,1], [0,0,0], [1,0,1]]` |

Every zero in the final matrix arises from either an interior marker or an original boundary zero, with no cross-contamination between phases.

## Approach 1: Row and Column Sets ($O(m + n)$ Space)

Collecting the indices of rows and columns containing `0` in two auxiliary sets and then zeroing matching cells in a second pass is straightforward and runs in $O(m \cdot n)$ time, but the $O(m + n)$ auxiliary storage violates the constant-space constraint.

## Approach 2: First-Row and First-Column Markers (Reference Implementation, Optimal)

```kotlin
class SetMatrixZeroes {
    /**
     * @param matrix m x n matrix (zeroed in place, O(1) space)
     */
    fun setZeroes(matrix: Array<IntArray>) {
        val firstRowHasZero = matrix[0].any { it == 0 }        // snapshot
        val firstColHasZero = matrix.any { it[0] == 0 }

        // Use first row/col as markers
        for (i in 1 until matrix.size) {
            for (j in 1 until matrix[0].size) {
                if (matrix[i][j] == 0) {
                    matrix[i][0] = 0
                    matrix[0][j] = 0
                }
            }
        }

        // Zero out based on markers
        for (i in 1 until matrix.size) {
            for (j in 1 until matrix[0].size) {
                if (matrix[i][0] == 0 || matrix[0][j] == 0) {
                    matrix[i][j] = 0
                }
            }
        }

        // Restore the first row and column
        if (firstRowHasZero) matrix[0].fill(0)
        if (firstColHasZero) matrix.forEach { it[0] = 0 }
    }
}
```

```java
public class SetMatrixZeroes {
    /**
     * @param matrix m x n matrix (zeroed in place, O(1) space)
     */
    public void setZeroes(int[][] matrix) {
        boolean firstRow = false, firstCol = false;

        for (int j = 0; j < matrix[0].length; j++) if (matrix[0][j] == 0) firstRow = true;
        for (int[] row : matrix) if (row[0] == 0) firstCol = true;

        for (int i = 1; i < matrix.length; i++) {        // mark with the lanes
            for (int j = 1; j < matrix[0].length; j++) {
                if (matrix[i][j] == 0) { matrix[i][0] = 0; matrix[0][j] = 0; }
            }
        }

        for (int i = 1; i < matrix.length; i++) {        // zero out by markers
            for (int j = 1; j < matrix[0].length; j++) {
                if (matrix[i][0] == 0 || matrix[0][j] == 0) matrix[i][j] = 0;
            }
        }

        if (firstRow) Arrays.fill(matrix[0], 0);         // restore
        if (firstCol) for (int[] row : matrix) row[0] = 0;
    }
}
```

```cpp
#include <vector>

class SetMatrixZeroes {
public:
    /**
     * @param matrix m x n matrix (zeroed in place, O(1) space)
     */
    void setZeroes(std::vector<std::vector<int>>& matrix) {
        bool firstRow = false, firstCol = false;

        for (int j = 0; j < (int)matrix[0].size(); j++) if (matrix[0][j] == 0) firstRow = true;
        for (auto& row : matrix) if (row[0] == 0) firstCol = true;

        for (int i = 1; i < (int)matrix.size(); i++) {        // mark with the lanes
            for (int j = 1; j < (int)matrix[0].size(); j++) {
                if (matrix[i][j] == 0) { matrix[i][0] = 0; matrix[0][j] = 0; }
            }
        }

        for (int i = 1; i < (int)matrix.size(); i++) {        // zero out by markers
            for (int j = 1; j < (int)matrix[0].size(); j++) {
                if (matrix[i][0] == 0 || matrix[0][j] == 0) matrix[i][j] = 0;
            }
        }

        if (firstRow) std::fill(matrix[0].begin(), matrix[0].end(), 0);
        if (firstCol) for (auto& row : matrix) row[0] = 0;
    }
};
```

```python
def set_zeroes(matrix: list[list[int]]) -> None:
    """
    @param matrix: m x n matrix (zeroed in place, O(1) space)
    """
    first_row = any(v == 0 for v in matrix[0])         # snapshot
    first_col = any(row[0] == 0 for row in matrix)

    for i in range(1, len(matrix)):                    # mark with the lanes
        for j in range(1, len(matrix[0])):
            if matrix[i][j] == 0:
                matrix[i][0] = 0
                matrix[0][j] = 0

    for i in range(1, len(matrix)):                    # zero out by markers
        for j in range(1, len(matrix[0])):
            if matrix[i][0] == 0 or matrix[0][j] == 0:
                matrix[i][j] = 0

    if first_row:
        for j in range(len(matrix[0])):
            matrix[0][j] = 0
    if first_col:
        for i in range(len(matrix)):
            matrix[i][0] = 0
```

```rust
impl Solution {
    /// @param matrix m x n matrix (zeroed in place, O(1) space)
    pub fn set_zeroes(matrix: &mut Vec<Vec<i32>>) {
        let (m, n) = (matrix.len(), matrix[0].len());
        let first_row = matrix[0].iter().any(|&v| v == 0);       // snapshot
        let first_col = matrix.iter().any(|r| r[0] == 0);

        for i in 1..m {                                          // mark with the lanes
            for j in 1..n {
                if matrix[i][j] == 0 { matrix[i][0] = 0; matrix[0][j] = 0; }
            }
        }

        for i in 1..m {                                          // zero out by markers
            for j in 1..n {
                if matrix[i][0] == 0 || matrix[0][j] == 0 { matrix[i][j] = 0; }
            }
        }

        if first_row { for v in matrix[0].iter_mut() { *v = 0; } }
        if first_col { for r in matrix.iter_mut() { r[0] = 0; } }
    }
}
```

## Dry Run

**Input:** `matrix = [[1,1,1],[1,0,1],[1,1,1]]`.

```
firstRowHasZero = false, firstColHasZero = false

mark: i=1,j=1: matrix[1][1] = 0 -> matrix[1][0]=0, matrix[0][1]=0
      no other zeros -> markers: matrix = [[1,0,1],[0,0,1],[1,1,1]]

zero: i=1: j=1: matrix[1][0]=0 -> 0.  j=2: matrix[1][0]=0 -> 0.
      i=2: j=1: matrix[0][1]=0 -> 0.  j=2: no marker -> stays 1.

restore: both flags false -> nothing.

matrix = [[1,0,1],[0,0,0],[1,0,1]] ✓
```

During the marking phase, the single interior `0` at `(1, 1)` writes markers into `matrix[1][0]` and `matrix[0][1]`. The subsequent zeroing pass propagates those marks across row `1` and column `1`. Without the initial `firstRowHasZero` and `firstColHasZero` snapshot, the marker zeroes written into row `0` and column `0` would be indistinguishable from original data zeroes, causing the entire first row and first column to be cleared erroneously.

## Complexity

**Time.** The boundary snapshot takes $O(m + n)$ time, and the marking and zeroing passes each inspect all $(m - 1)(n - 1)$ interior cells:

$$
T(m, n) = O(m \cdot n)
$$

**Space.** Only two boolean flags and loop indices are allocated:

$$
S(m, n) = O(1)
$$

## Variants and Follow-Ups

- **Rotate Image** ([3.6](rotate-image.md)): another in-place matrix transformation that avoids auxiliary buffers through structural decomposition.
- **Set Matrix Zeroes ($O(m + n)$ Sets):** the baseline two-set formulation provides a clear correctness reference before optimizing auxiliary storage down to $O(1)$ via boundary markers.
- **Interview follow-up:** "Why must the first-row and first-column flags be recorded before the marking pass?" The marking pass mutates `matrix[0][j]` and `matrix[i][0]` whenever an interior zero is encountered. Once overwritten, those cells no longer distinguish between an original zero in the first row or column and a marker propagated from the interior; the two saved booleans preserve that original ground truth for the final cleanup phase.
