# 3.34 Spiral Matrix II

> **Source:** [`src/main/kotlin/array/SpiralMatrix_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/SpiralMatrix_II.kt)
> **Pattern:** boundary-filling walk · **Core page**

## The Problem

Given a positive integer $n$, generate and return an $n \times n$ integer matrix filled with the integers $1$ through $n^2$ in clockwise spiral order. Traversal begins at the top-left cell `(0, 0)` with `1`, fills rightward along the top boundary, downward along the right boundary, leftward along the bottom boundary, and upward along the left boundary, shrinking the active boundaries inward after each completed edge until `n^2` is placed.

- Constraints: $1 \le n \le 20$.

## Examples

```
Example 1
Input:  n = 3
Output: [[1, 2, 3],
         [8, 9, 4],
         [7, 6, 5]]
Explanation: Filling clockwise from (0, 0): top row right places 1, 2, 3;
  right column down places 4, 5; bottom row left places 6, 7;
  left column up places 8; and the remaining center cell (1, 1) receives 9.

Example 2
Input:  n = 1
Output: [[1]]
Explanation: A 1 x 1 matrix has a single cell (0, 0), which receives 1.
```

<figure>
<img src="../figures/ch03_spiral_matrix_ii.svg" alt="Spiral Matrix II diagram"/>
</figure>

## Intuition: Shrinking Four-Boundary Spiral Construction

Picture filling the $3 \times 3$ grid for $n = 3$ with the integers `1` through `9` by painting one rectangular frame at a time from the outside in. On the outer frame spanning rows `0..2` and columns `0..2`, four straight strokes lay down the perimeter: `1, 2, 3` across the top row, `4, 5` down the right column, `6, 7` backward across the bottom row, and `8` up the left column. Each completed stroke immediately retires its row or column by pulling that wall inward by one cell, shrinking the unwritten interior to the single center cell `(1, 1)`, where the next top stroke writes `9` and finishes `[[1, 2, 3], [8, 9, 4], [7, 6, 5]]`.

A step-by-step simulation baseline instead tracks a current position `(r, c)` and direction vector `(dr, dc)`, turning 90 degrees clockwise whenever the next cell `(nr, nc)` falls outside the grid or has already been written (`matrix[nr][nc] != 0`). While valid, per-step collision detection checks bounds and occupancy on every cell write and couples directional state with grid values.

Spiral Matrix II is the generative counterpart to [Spiral Matrix](spiral-matrix.md) (see also the [Chapter 3 Pattern Primer](../ch03-arrays/pattern-primer.md)). Instead of probing neighboring cells at every step, the algorithm decomposes the $n \times n$ grid into concentric rectangular frames bounded by four inclusive indices: `top` and `bottom` for rows (initialized to `0` and `n - 1`), and `left` and `right` for columns (initialized to `0` and `n - 1`), while a running counter `num` starts at `1`. At the start of every outer iteration, the submatrix `[top..bottom] x [left..right]` represents the exact set of unwritten cells. Each pass fills the perimeter of that submatrix in four straight sweeps:

1. **Top edge ($\rightarrow$):** write `matrix[top][left..right]`, then increment `top` to retire the completed top row.
2. **Right edge ($\downarrow$):** write `matrix[top..bottom][right]`, then decrement `right` to retire the completed rightmost column.
3. **Bottom edge ($\leftarrow$):** write `matrix[bottom][right downTo left]`, then decrement `bottom` to retire the completed bottom row.
4. **Left edge ($\uparrow$):** write `matrix[bottom downTo top][left]`, then increment `left` to retire the completed leftmost column.

Because each boundary contracts immediately after its edge is written, consecutive sweeps never revisit corner cells:

```kotlin
var (top, bottom, left, right, num) = arrayOf(0, n - 1, 0, n - 1, 1)

while (top <= bottom && left <= right) {
    for (i in left..right) matrix[top][i] = num++    // →
    top++
    for (i in top..bottom) matrix[i][right] = num++  // ↓
    right--
    for (i in right downTo left) matrix[bottom][i] = num++  // ←
    bottom--
    for (i in bottom downTo top) matrix[i][left] = num++    // ↑
    left++
}
return matrix
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintaining four inclusive boundary cursors (<code>top</code>, <code>bottom</code>, <code>left</code>, <code>right</code>) shrinks the remaining unwritten submatrix by one layer per iteration without per-cell collision checks, writing each of the $n^2$ cells in a single pass.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When $n$ is odd, the final iteration enters with a single center cell where <code>top == bottom == left == right == (n - 1) / 2</code>. The top sweep writes $n^2$ into that cell and advances <code>top</code> past <code>bottom</code>, causing the downward loop to execute zero times; decrementing <code>right</code> past <code>left</code> then makes both the leftward and upward loops empty, preventing duplicate writes. In Rust, unsigned <code>usize</code> subtraction on <code>right</code> or <code>bottom</code> when $n = 1$ would underflow if unchecked, so wrapping subtraction (or signed indices) is required when <code>right</code> reaches <code>0</code>.

</div>

Tracing the four boundary cursors on $n = 3$ shows how the unwritten submatrix contracts cleanly to the center cell `(1, 1)`:

| Layer | Sweep | Range | Written Cells (`value`) | Boundaries After (`top, bottom, left, right`) |
| :---: | :---: | :--- | :--- | :---: |
| `0` | init | - | none | `(0, 2, 0, 2)` |
| `1` | $\rightarrow$ top | `col 0..2` at `row 0` | `(0,0)=1, (0,1)=2, (0,2)=3` | `(1, 2, 0, 2)` |
| `1` | $\downarrow$ right | `row 1..2` at `col 2` | `(1,2)=4, (2,2)=5` | `(1, 2, 0, 1)` |
| `1` | $\leftarrow$ bottom | `col 1..0` at `row 2` | `(2,1)=6, (2,0)=7` | `(1, 1, 0, 1)` |
| `1` | $\uparrow$ left | `row 1..1` at `col 0` | `(1,0)=8` | `(1, 1, 1, 1)` |
| `2` | $\rightarrow$ top | `col 1..1` at `row 1` | `(1,1)=9` | `(2, 1, 1, 1)` (remaining sweeps empty; exit) |

After layer `2`, `top > bottom` terminates the outer loop with all $9$ integers placed in clockwise spiral order.

## Approach 1: Boundary Walk (Reference Implementation, Optimal)

```kotlin
class SpiralMatrix_II {
    /**
     * @param n matrix size
     * @return  spiral-filled n x n matrix
     */
    fun generateMatrix(n: Int): Array<IntArray> {
        val matrix = Array(n) { IntArray(n) }
        var (top, bottom, left, right, num) = arrayOf(0, n - 1, 0, n - 1, 1)

        while (top <= bottom && left <= right) {
            for (i in left..right) matrix[top][i] = num++
            top++

            for (i in top..bottom) matrix[i][right] = num++
            right--

            for (i in right downTo left) matrix[bottom][i] = num++
            bottom--

            for (i in bottom downTo top) matrix[i][left] = num++
            left++
        }
        return matrix
    }
}
```

```java
public class SpiralMatrixII {
    /**
     * @param n matrix size
     * @return  spiral-filled n x n matrix
     */
    public int[][] generateMatrix(int n) {
        int[][] matrix = new int[n][n];
        int top = 0, bottom = n - 1, left = 0, right = n - 1, num = 1;

        while (top <= bottom && left <= right) {
            for (int i = left; i <= right; i++) matrix[top][i] = num++;
            top++;

            for (int i = top; i <= bottom; i++) matrix[i][right] = num++;
            right--;

            for (int i = right; i >= left; i--) matrix[bottom][i] = num++;
            bottom--;

            for (int i = bottom; i >= top; i--) matrix[i][left] = num++;
            left++;
        }

        return matrix;
    }
}
```

```cpp
#include <vector>

class SpiralMatrixII {
public:
    /**
     * @param n matrix size
     * @return  spiral-filled n x n matrix
     */
    std::vector<std::vector<int>> generateMatrix(int n) {
        std::vector<std::vector<int>> matrix(n, std::vector<int>(n));
        int top = 0, bottom = n - 1, left = 0, right = n - 1, num = 1;

        while (top <= bottom && left <= right) {
            for (int i = left; i <= right; i++) matrix[top][i] = num++;
            top++;

            for (int i = top; i <= bottom; i++) matrix[i][right] = num++;
            right--;

            for (int i = right; i >= left; i--) matrix[bottom][i] = num++;
            bottom--;

            for (int i = bottom; i >= top; i--) matrix[i][left] = num++;
            left++;
        }

        return matrix;
    }
};
```

```python
def generate_matrix(n: int) -> list[list[int]]:
    """
    @param n: matrix size
    @return:  spiral-filled n x n matrix
    """
    matrix = [[0] * n for _ in range(n)]
    top, bottom, left, right = 0, n - 1, 0, n - 1
    num = 1

    while top <= bottom and left <= right:
        for i in range(left, right + 1):
            matrix[top][i] = num
            num += 1
        top += 1

        for i in range(top, bottom + 1):
            matrix[i][right] = num
            num += 1
        right -= 1

        for i in range(right, left - 1, -1):
            matrix[bottom][i] = num
            num += 1
        bottom -= 1

        for i in range(bottom, top - 1, -1):
            matrix[i][left] = num
            num += 1
        left += 1

    return matrix
```

```rust
impl Solution {
    /// @param n matrix size
    /// @return  spiral-filled n x n matrix
    pub fn generate_matrix(n: i32) -> Vec<Vec<i32>> {
        let n = n as usize;
        let mut matrix = vec![vec![0; n]; n];
        let (mut top, mut bottom, mut left, mut right) = (0usize, n - 1, 0usize, n - 1);
        let mut num = 1;

        while top <= bottom && left <= right {
            for i in left..=right { matrix[top][i] = num; num += 1; }
            top += 1;

            for i in top..=bottom { matrix[i][right] = num; num += 1; }
            right = right.wrapping_sub(1);

            for i in (left..=right).rev() { matrix[bottom][i] = num; num += 1; }
            bottom = bottom.wrapping_sub(1);

            for i in (top..=bottom).rev() { matrix[i][left] = num; num += 1; }
            left += 1;
        }

        matrix
    }
}
```

## Dry Run

**Input:** `n = 3`.

```
top=0,bottom=2,left=0,right=2, num=1
→: (0,0)=1,(0,1)=2,(0,2)=3.  top=1.
↓: (1,2)=4,(2,2)=5.  right=1.
←: (2,1)=6,(2,0)=7.  bottom=1.
↑: (1,0)=8.  left=1.
→: (1,1)=9.  top=2.  (top > bottom -> stop)

Output: [[1,2,3],[8,9,4],[7,6,5]] ✓
```

When $n$ is odd, the final iteration begins with `top == bottom == left == right == (n - 1) / 2`. The top-row sweep writes $n^2$ into the center cell and increments `top`, after which the remaining three ranges (`top..bottom`, `right downTo left`, and `bottom downTo top` after `right` decrements) are empty, so no cell is overwritten before the `while` guard terminates.

## Complexity

**Time.** Every one of the $n^2$ cells in the matrix is written once:

$$
T(n) = O(n^2)
$$

**Space.** Allocating the $n \times n$ output matrix requires quadratic space, with $O(1)$ auxiliary space beyond the output buffer:

$$
S(n) = O(n^2)
$$

## Variants and Follow-Ups

- **Spiral Matrix** ([3.7](spiral-matrix.md)): the read-only counterpart that extracts elements from an arbitrary $m \times n$ rectangular matrix in spiral order, where explicit `top <= bottom` and `left <= right` checks are required before the bottom and left sweeps because rectangular dimensions can collapse asynchronously.
- **Interview follow-up:** "Why does the `while (top <= bottom && left <= right)` invariant suffice for a square matrix without inner boundary checks?" Because the grid is $n \times n$, the width and height of the remaining submatrix remain equal at the start of every concentric layer. On the final pass of an odd-sized matrix, the top sweep fills the single center cell and advances `top` past `bottom`, which makes the downward loop empty; decrementing `right` past `left` then makes the leftward and upward loops empty as well, so the loop exits cleanly as soon as the center is filled.
