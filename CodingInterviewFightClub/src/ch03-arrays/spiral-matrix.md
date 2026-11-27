# 3.7 Spiral Matrix

> **Source:** [`src/main/kotlin/array/SpiralMatrix.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/SpiralMatrix.kt) · [`SpiralMatrix_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/SpiralMatrix_II.kt) (the generation variant)
> **Pattern:** boundary peeling · **Core page**

## The Problem

Given an $m \times n$ integer matrix `matrix`, return a list containing all $m \cdot n$ elements in clockwise **spiral order** starting from the top-left corner `(0, 0)`. Each concentric layer sweeps right along the top boundary, down along the right boundary, left along the bottom boundary, and up along the left boundary, shrinking the boundaries inward and stopping cleanly on non-square matrices so no cell is visited twice.

- Constraints: $1 \le m, n \le 10$; $-100 \le \text{matrix}[r][c] \le 100$.

## Examples

```
Example 1
Input:  [[1, 2, 3],
         [4, 5, 6],
         [7, 8, 9]]
Output: [1, 2, 3, 6, 9, 8, 7, 4, 5]
Explanation: Outer layer visits right [1, 2, 3], down [6, 9], left [8, 7], and up [4].
  The inner layer consists of the single center cell [5].

Example 2
Input:  [[1, 2, 3, 4],
         [5, 6, 7, 8],
         [9, 10, 11, 12]]
Output: [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
Explanation: Outer layer visits right [1, 2, 3, 4], down [8, 12], left [11, 10, 9], and up [5].
  The remaining inner row sweeps right to visit [6, 7], after which all 12 cells are visited.
```

<figure>
<img src="../figures/ch03_spiral_matrix.svg" alt="Spiral Matrix diagram"/>
</figure>

## Intuition: Concentric Boundary Peeling

Consider the $3 \times 3$ example `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]`. Walking clockwise around its outer perimeter visits the top row `[1, 2, 3]`, the right column `[6, 9]`, the bottom row `[8, 7]`, and the left column `[4]`, leaving an untouched $1 \times 1$ center `[5]`. On the $3 \times 4$ example `[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]`, peeling the outer perimeter emits `[1, 2, 3, 4, 8, 12, 11, 10, 9, 5]` and shrinks the remaining unvisited region to the single interior row `[6, 7]`.

A straightforward simulation tracks the current coordinate `(r, c)`, a direction index, and an $m \times n$ boolean `visited` matrix (where $m$ is the row count and $n$ is the column count) to detect when to turn clockwise. Although that simulation runs in $O(mn)$ time, it allocates $O(mn)$ auxiliary memory solely to record which cells have been consumed. That bookkeeping is redundant because a clockwise spiral never leaves irregular holes: after each edge traversal completes, the remaining unvisited cells always form a single axis-aligned rectangle.

A spiral traversal therefore decomposes the $m \times n$ matrix into **concentric rectangular rings**, visited clockwise from the outermost perimeter toward the interior. Four inclusive scalar boundary indices (`top = 0`, `bottom = m - 1`, `left = 0`, `right = n - 1`) completely specify the unprocessed submatrix `[top..bottom] x [left..right]`. Each iteration of the outer loop peels one full ring in four linear passes:

1. Traverse the **top row** from `left` to `right`, then increment `top` so the top row is excluded from all future passes.
2. Traverse the **right column** from `top` to `bottom`, then decrement `right` to exclude the rightmost column.
3. Traverse the **bottom row** from `right` to `left` (guarded by `top <= bottom`), then decrement `bottom` to exclude the bottom row.
4. Traverse the **left column** from `bottom` to `top` (guarded by `left <= right`), then increment `left` to exclude the leftmost column.

Because every pass strictly contracts one boundary inward by one unit, the active rectangle shrinks monotonically until `top > bottom` or `left > right`, at which point the unprocessed submatrix is empty and the outer loop halts. Throughout execution, every cell outside `[top..bottom] x [left..right]` has been appended to `result` once, and every cell inside remains unvisited.

<div class="callout keyidea">
<span class="label">Key idea</span>

Four shrinking boundary indices (<code>top</code>, <code>bottom</code>, <code>left</code>, <code>right</code>) partition the matrix into disjoint concentric rings. Contracting the corresponding boundary immediately after each edge pass preserves an exact rectangular invariant and reduces auxiliary space from O(mn) to O(1).

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

For rectangular matrices (m != n) or matrices with an odd smaller dimension, the innermost ring degenerates into a single row or a single column. After the top-row and right-column passes execute, either <code>top &gt; bottom</code> or <code>left &gt; right</code> may already hold. Omitting the <code>top &lt;= bottom</code> guard before the bottom-row pass or the <code>left &lt;= right</code> guard before the left-column pass causes duplicate reads on 1 x n and m x 1 submatrices. In unsigned-index languages such as Rust, decrementing <code>right</code> or <code>bottom</code> from 0 also requires an explicit zero check to prevent unsigned underflow.

</div>

The repository implementation counts visited elements and guards each inner traversal with `if (count < totalElements)`. That formulation is equivalent; the boundary-guard formulation below makes the geometric invariant explicit.

### State Progression

Tracing the $3 \times 4$ rectangular matrix `[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]` illustrates how the four boundaries contract and why the `top <= bottom` guard prevents duplicate reads on the final degenerate row:

| Ring | Pass | Guard Check | Cells Emitted | Updated Boundaries (`top, bottom, left, right`) |
| :--- | :--- | :--- | :--- | :--- |
| 0 | Top row (`j = 0..3`) | `0 <= 2 && 0 <= 3` | `1, 2, 3, 4` | `(1, 2, 0, 3)` |
| 0 | Right col (`i = 1..2`) | Unconditional | `8, 12` | `(1, 2, 0, 2)` |
| 0 | Bottom row (`j = 2..0`) | `top(1) <= bottom(2)` true | `11, 10, 9` | `(1, 1, 0, 2)` |
| 0 | Left col (`i = 1..1`) | `left(0) <= right(2)` true | `5` | `(1, 1, 1, 2)` |
| 1 | Top row (`j = 1..2`) | `1 <= 1 && 1 <= 2` | `6, 7` | `(2, 1, 1, 2)` |
| 1 | Right col (`i = 2..1`) | Empty range | none | `(2, 1, 1, 1)` |
| 1 | Bottom row | `top(2) <= bottom(1)` false | skipped | `(2, 1, 1, 1)` |
| 1 | Left col (`i = 1..2`) | `left(1) <= right(1)` true, empty range | none | `(2, 1, 2, 1)` |

After Ring 1 completes, `top = 2 > bottom = 1` terminates the outer loop with output `[1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]`.

## Approach 1: Simulation with a Visited Matrix

Track the current direction (right, down, left, up) and turn clockwise whenever the next cell is out of bounds or already visited. This runs in $O(mn)$ time and $O(mn)$ auxiliary space. It is correct, though the auxiliary visited matrix is unnecessary.

## Approach 2: Boundary Peeling (Optimal)

```kotlin
/**
 * @param matrix the m x n matrix to read in spiral order
 * @return       all elements of matrix in spiral order
 */
fun spiralOrder(matrix: Array<IntArray>): List<Int> {
    if (matrix.isEmpty() || matrix[0].isEmpty()) return emptyList()

    val result = mutableListOf<Int>()
    var top = 0
    var bottom = matrix.size - 1
    var left = 0
    var right = matrix[0].size - 1

    while (top <= bottom && left <= right) {
        // Walk the top row left -> right, then drop it.
        for (j in left..right) result.add(matrix[top][j])
        top++

        // Walk the right column top -> bottom, then drop it.
        for (i in top..bottom) result.add(matrix[i][right])
        right--

        // Remaining rows? Walk the bottom row right -> left.
        if (top <= bottom) {
            for (j in right downTo left) result.add(matrix[bottom][j])
            bottom--
        }

        // Remaining columns? Walk the left column bottom -> top.
        if (left <= right) {
            for (i in bottom downTo top) result.add(matrix[i][left])
            left++
        }
    }
    return result
}
```

```java
import java.util.*;

public class SpiralMatrix {
    /**
     * @param matrix the m x n matrix to read in spiral order
     * @return       all elements of matrix in spiral order
     */
    public List<Integer> spiralOrder(int[][] matrix) {
        List<Integer> result = new ArrayList<>();
        int top = 0, bottom = matrix.length - 1;
        int left = 0, right = matrix[0].length - 1;

        while (top <= bottom && left <= right) {
            for (int j = left; j <= right; j++) result.add(matrix[top][j]);
            top++;

            for (int i = top; i <= bottom; i++) result.add(matrix[i][right]);
            right--;
            if (top <= bottom) {
                for (int j = right; j >= left; j--) result.add(matrix[bottom][j]);
                bottom--;
            }
            if (left <= right) {
                for (int i = bottom; i >= top; i--) result.add(matrix[i][left]);
                left++;
            }
        }

        return result;
    }
}
```

```cpp
#include <vector>

class SpiralMatrix {
public:
    /**
     * @param matrix the m x n matrix to read in spiral order
     * @return       all elements of matrix in spiral order
     */
    std::vector<int> spiralOrder(const std::vector<std::vector<int>>& matrix) {
        std::vector<int> result;
        int top = 0, bottom = (int)matrix.size() - 1;
        int left = 0, right = (int)matrix[0].size() - 1;

        while (top <= bottom && left <= right) {
            for (int j = left; j <= right; j++) result.push_back(matrix[top][j]);
            top++;

            for (int i = top; i <= bottom; i++) result.push_back(matrix[i][right]);
            right--;
            if (top <= bottom) {
                for (int j = right; j >= left; j--) result.push_back(matrix[bottom][j]);
                bottom--;
            }
            if (left <= right) {
                for (int i = bottom; i >= top; i--) result.push_back(matrix[i][left]);
                left++;
            }
        }

        return result;
    }
};
```

```python
def spiral_order(matrix: list[list[int]]) -> list[int]:
    """
    @param matrix: the m x n matrix to read in spiral order
    @return:       all elements of matrix in spiral order
    """
    result: list[int] = []
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1

    while top <= bottom and left <= right:
        for j in range(left, right + 1):
            result.append(matrix[top][j])     # top row
        top += 1

        for i in range(top, bottom + 1):
            result.append(matrix[i][right])   # right column
        right -= 1
        if top <= bottom:                     # guard for odd dimensions
            for j in range(right, left - 1, -1):
                result.append(matrix[bottom][j])  # bottom row
            bottom -= 1
        if left <= right:                     # guard for odd dimensions
            for i in range(bottom, top - 1, -1):
                result.append(matrix[i][left])    # left column
            left += 1

    return result
```

```rust
impl Solution {
    /// @param matrix the m x n matrix to read in spiral order
    /// @return       all elements of matrix in spiral order
    pub fn spiral_order(matrix: Vec<Vec<i32>>) -> Vec<i32> {
        if matrix.is_empty() || matrix[0].is_empty() {
            return Vec::new();
        }
        let mut result = Vec::with_capacity(matrix.len() * matrix[0].len());
        let (mut top, mut bottom) = (0usize, matrix.len() - 1);
        let (mut left, mut right) = (0usize, matrix[0].len() - 1);

        while top <= bottom && left <= right {
            for j in left..=right { result.push(matrix[top][j]); }
            top += 1;

            for i in top..=bottom { result.push(matrix[i][right]); }
            if right == 0 { break; }
            right -= 1;
            if top <= bottom {
                for j in (left..=right).rev() { result.push(matrix[bottom][j]); }
                if bottom == 0 { break; }
                bottom -= 1;
            }
            if left <= right {
                for i in (top..=bottom).rev() { result.push(matrix[i][left]); }
                left += 1;
            }
        }

        result
    }
}
```

> **Rust note:** Because `usize` is unsigned and cannot represent `-1`, the `right == 0` and `bottom == 0` checks prevent underflow and terminate the loop once no layers remain.

## Dry Run

**Input:** `matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]`

```
top=0 bottom=2 left=0 right=2
  top row:       1, 2, 3        -> top=1
  right column:  6, 9           -> right=1
  bottom row:    8, 7           -> bottom=1
  left column:   4              -> left=1
top=1 bottom=1 left=1 right=1
  top row:       5              -> top=2
  right column:  (top=2 > bottom=1, empty) -> right=0
  guard top<=bottom? 2<=1 NO -> skip
  guard left<=right? 1<=0 NO -> skip
  loop ends (top=2 > bottom=1)
Result: [1, 2, 3, 6, 9, 8, 7, 4, 5] ✓
```

The boundary guards are essential on the innermost layer. After the top-row pass reads the center element `5`, both remaining traversals are empty because that single cell has already been consumed. Without `if (top <= bottom)` and `if (left <= right)`, the bottom-row pass would duplicate the center element or read out of bounds on a $1 \times n$ matrix.

**Rectangular check:** `matrix = [[1, 2, 3, 4]]` ($1 \times 4$):

```
top=0 bottom=0 left=0 right=3
  top row: 1, 2, 3, 4 -> top=1
  right column: (top=1 > bottom=0, empty) -> right=2
  guard top<=bottom? 1<=0 NO -> skip bottom row ✓
  guard left<=right? 0<=2 YES -> left column: (bottom=0, top=1 -> empty) -> left=1
  loop ends
Result: [1, 2, 3, 4] ✓   (no double-read, no crash)
```

## Complexity

**Time.** Every cell in the $m \times n$ matrix is visited once:

$$
T(m, n) = O(mn)
$$

Each entry is appended to `result` by one of the four inner edge loops, and each boundary index moves monotonically across at most one dimension.

**Space.** $O(1)$ auxiliary space for the four boundary indices, excluding the $O(mn)$ output list.

## Variants and Follow-Ups

- **Spiral Matrix II** ([`src/main/kotlin/array/SpiralMatrix_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/SpiralMatrix_II.kt)): the generation variant that fills an $n \times n$ matrix with $1 \dots n^2$ in spiral order using the same boundary peeling with writes in place of reads.
- **Diagonal Traverse** ([`src/main/kotlin/array/DiagonalTraverse.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/DiagonalTraverse.kt)): another fixed-pattern matrix traversal governed by boundary transitions.
- **Interview follow-up:** "Why can the guards not be omitted when $m \neq n$?" For square matrices with even dimensions, each pass consumes a complete layer, whereas rectangular and odd-dimension matrices can terminate mid-layer; the guards guarantee termination without re-reading elements.
- **Interview follow-up:** "Prove that every element is read once." The four boundaries partition the matrix into disjoint concentric rings. Each ring is traversed by four non-overlapping segments under the boundary guards, and the outer loop executes once per ring.
