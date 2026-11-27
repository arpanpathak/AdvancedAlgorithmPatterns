# 3.6 Rotate Image

> **Source:** [`src/main/kotlin/array/RotateImage.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/RotateImage.kt)
> **Pattern:** matrix decomposition (transpose + reverse) · **Core page**

## The Problem

Given an $n \times n$ two-dimensional integer matrix `matrix`, rotate the matrix by 90 degrees clockwise in place using $O(1)$ auxiliary space (without allocating a second $n \times n$ matrix). Under a 90-degree clockwise rotation, the value originally at `(row, col)` moves to `(col, n - 1 - row)`.

- Constraints: $1 \le n \le 20$; $-1000 \le \text{matrix}[r][c] \le 1000$.

## Examples

```
Example 1
Input:  [[1, 2, 3],
         [4, 5, 6],
         [7, 8, 9]]
Output: [[7, 4, 1],
         [8, 5, 2],
         [9, 6, 3]]
Explanation: Mapping each cell (r, c) to (c, 2 - r) turns row 0 [1, 2, 3] into column 2,
  row 1 [4, 5, 6] into column 1, and row 2 [7, 8, 9] into column 0.

Example 2
Input:  [[5, 1, 9, 11],
         [2, 4, 8, 10],
         [13, 3, 6, 7],
         [15, 14, 12, 16]]
Output: [[15, 13, 2, 5],
         [14, 3, 4, 1],
         [12, 6, 8, 9],
         [16, 7, 10, 11]]
Explanation: Mapping (r, c) to (c, 3 - r) cycles each concentric ring 90 degrees clockwise;
  for example, outer corners move 5 -> 11 -> 16 -> 15 -> 5, and row 0 becomes column 3.
```

<figure>
<img src="../figures/ch03_rotate_image.svg" alt="Rotate Image diagram"/>
</figure>

## Intuition: Decomposing a 90-Degree Rotation into Two Reflections

Consider turning the $3 \times 3$ grid `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]` clockwise by 90 degrees: the top row `[1, 2, 3]` must stand upright as the rightmost column, sending `3` from the top-right corner `(0, 2)` to the bottom-right corner `(2, 2)`. Performing that turn in two simple folds makes every coordinate move predictable. First, folding the grid across its main diagonal (transposing) swaps rows into columns, turning `[1, 2, 3]` into the leftmost column `[1, 4, 7]` and moving `3` to `(2, 0)`. Second, flipping each row left to right swings that leftmost column to the right edge, placing `3` at `(2, 2)` and producing `[[7, 4, 1], [8, 5, 2], [9, 6, 3]]`.

By contrast, rotating an $n \times n$ matrix directly by allocating a second $n \times n$ grid and copying `rotated[j][n - 1 - i] = matrix[i][j]` executes in $O(n^2)$ time, but consumes $O(n^2)$ auxiliary memory and violates the in-place requirement. Performing the rotation in place via direct four-way cyclic ring swaps avoids extra memory, yet couples four coordinate expressions (`(r, c)`, `(c, n - 1 - r)`, `(n - 1 - r, n - 1 - c)`, `(n - 1 - c, r)`) inside nested ring-boundary loops that are sensitive to off-by-one errors.

The two-fold decomposition rests on elementary Euclidean geometry: every rigid rotation in the plane equals the composition of two reflections. For an $n \times n$ matrix whose cells are indexed by row $i$ and column $j$ ($0 \le i, j < n$), those two reflections are:

1. **Transpose** (reflection across the main diagonal): exchange `matrix[i][j]` with `matrix[j][i]`.
2. **Horizontal row reversal** (reflection across the vertical center axis): reverse the elements within every row independently.

Tracking the coordinates of any cell at row $i$ and column $j$ confirms the exact equivalence of this two-stage transformation:

$$
(i, j) \xrightarrow{\text{transpose}} (j, i) \xrightarrow{\text{reverse row}} (j, n-1-i)
$$

In the algorithm, the first nested loop swaps each upper-triangle cell `(i, j)` across the diagonal into `(j, i)`, and the second pass applies converging left and right pointers within row `j` to move the entry from column `i` to column `n - 1 - i`.

<figure>
<img src="../figures/ch03_rotate_image_steps.svg" alt="Rotate Image transpose and row-reversal stages diagram"/>
</figure>

Under a 90-degree clockwise rotation, row $i$ becomes column $n - 1 - i$ while column $j$ becomes row $j$, so the destination of cell $(i, j)$ is precisely $(j, n - 1 - i)$. As a concrete boundary verification, the top-right corner $(0, n - 1)$ must map to the bottom-right corner $(n - 1, n - 1)$, and the composition indeed yields $(n - 1, n - 1 - 0) = (n - 1, n - 1)$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Composing matrix transposition $T(i, j) = (j, i)$ with horizontal row reversal $R(r, c) = (r, n - 1 - c)$ produces $(R \circ T)(i, j) = (j, n - 1 - i)$, achieving an exact 90-degree clockwise rotation in $O(n^2)$ time and $O(1)$ space using two independent in-place passes.

</div>

Both reflections execute in place with transparent index bounds. The transpose iterates over the upper triangle ($j \ge i$) so that each off-diagonal pair is exchanged once rather than twice, and the row reversal applies the converging two-pointer swap from [3.1](two-sum-ii.md) to each row independently.

<div class="callout warn">
<span class="label">Boundary Condition</span>

During transposition, the inner loop must start at <code>j = i</code> (or <code>j = i + 1</code>), never at <code>j = 0</code>. Starting <code>j</code> at <code>0</code> swaps every off-diagonal pair twice (once at <code>(i, j)</code> and again at <code>(j, i)</code>), restoring the original matrix before row reversal begins. For $n = 1$, both stages perform zero off-diagonal or cross-row swaps and leave the single element unchanged.

</div>

Tracing the coordinate evolution of the $3 \times 3$ matrix `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]` across both stages illustrates how every element reaches its rotated coordinate:

| Stage | Operation | Active Swaps / Pairs | Matrix Rows After Stage | Tracked Cell `3` |
| :---: | :--- | :--- | :--- | :---: |
| `0` | initial matrix | none | `[1,2,3]`, `[4,5,6]`, `[7,8,9]` | `(0, 2)` |
| `1` | transpose (`j >= i`) | `(0,1)<->(1,0)`, `(0,2)<->(2,0)`, `(1,2)<->(2,1)` | `[1,4,7]`, `[2,5,8]`, `[3,6,9]` | `(2, 0)` |
| `2` | reverse each row | `(0,0)<->(0,2)`, `(1,0)<->(1,2)`, `(2,0)<->(2,2)` | `[7,4,1]`, `[8,5,2]`, `[9,6,3]` | `(2, 2)` |

Because every cell moves through two involutions (operations that are their own inverse), neither stage requires auxiliary matrix storage.

## Approach 1: Auxiliary Matrix ($O(n^2)$ Space)

Allocating a second $n \times n$ matrix and writing `rotated[j][n - 1 - i] = matrix[i][j]` for every cell completes in $O(n^2)$ time. Because it requires $O(n^2)$ extra memory, it fails the in-place requirement.

## Approach 2: Transpose and Reverse (Reference Implementation, Optimal)

```kotlin
/**
 * @param matrix the n x n matrix to rotate 90° clockwise in place
 * @return       Unit; matrix is mutated
 */
fun rotate(matrix: Array<IntArray>) {
    val n = matrix.size

    // Step 1: transpose — mirror across the main diagonal.
    for (i in 0 until n) {
        for (j in i until n) {
            swap(matrix, i, j, j, i)
        }
    }

    // Step 2: reverse every row — mirror across the vertical axis.
    for (i in 0 until n) {
        var left = 0
        var right = n - 1
        while (left < right) {
            swap(matrix, i, left, i, right)
            left++
            right--
        }
    }
}

/**
 * @param matrix the matrix being modified
 * @param i, j   the first cell (row, col)
 * @param m, n   the second cell (row, col)
 * @return       Unit; the two cells are swapped
 */
fun swap(matrix: Array<IntArray>, i: Int, j: Int, m: Int, n: Int) {
    matrix[i][j] = matrix[m][n].also { matrix[m][n] = matrix[i][j] }
}
```

```java
public class RotateImage {
    /**
     * @param matrix the n x n matrix to rotate 90° clockwise in place
     */
    public void rotate(int[][] matrix) {
        int n = matrix.length;

        for (int i = 0; i < n; i++) {                 // transpose
            for (int j = i; j < n; j++) {
                int tmp = matrix[i][j];
                matrix[i][j] = matrix[j][i];
                matrix[j][i] = tmp;
            }
        }

        for (int i = 0; i < n; i++) {                 // reverse each row
            int left = 0, right = n - 1;

            while (left < right) {
                int tmp = matrix[i][left];
                matrix[i][left] = matrix[i][right];
                matrix[i][right] = tmp;
                left++;
                right--;
            }
        }
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class RotateImage {
public:
    /**
     * @param matrix the n x n matrix to rotate 90° clockwise in place
     */
    void rotate(std::vector<std::vector<int>>& matrix) {
        int n = (int)matrix.size();

        for (int i = 0; i < n; i++) {                 // transpose
            for (int j = i; j < n; j++) {
                std::swap(matrix[i][j], matrix[j][i]);
            }
        }

        for (int i = 0; i < n; i++) {                 // reverse each row
            std::reverse(matrix[i].begin(), matrix[i].end());
        }
    }
};
```

```python
def rotate(matrix: list[list[int]]) -> None:
    """
    @param matrix: the n x n matrix to rotate 90° clockwise in place
    """
    n = len(matrix)

    for i in range(n):                        # transpose
        for j in range(i, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
    for row in matrix:                        # reverse each row
        row.reverse()
```

```rust
impl Solution {
    /// @param matrix the n x n matrix to rotate 90° clockwise in place
    pub fn rotate(matrix: &mut Vec<Vec<i32>>) {
        let n = matrix.len();

        for i in 0..n {                       // transpose
            for j in i..n {
                let tmp = matrix[i][j];
                matrix[i][j] = matrix[j][i];
                matrix[j][i] = tmp;
            }
        }

        for row in matrix.iter_mut() {        // reverse each row
            row.reverse();
        }
    }
}
```

## Dry Run

**Input:** `matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]`

```
Step 1 — transpose (swap across the main diagonal):
      [1, 2, 3]        [1, 4, 7]
      [4, 5, 6]  --->  [2, 5, 8]
      [7, 8, 9]        [3, 6, 9]
      swaps: (0,1)<->(1,0): 2<->4; (0,2)<->(2,0): 3<->7; (1,2)<->(2,1): 6<->8

Step 2 — reverse each row:
      [1, 4, 7]        [7, 4, 1]
      [2, 5, 8]  --->  [8, 5, 2]
      [3, 6, 9]        [9, 6, 3]   ✓
```

Tracing an individual element confirms the coordinate map: the value `3` starts at `(0, 2)`, moves to `(2, 0)` during the transpose, and moves to `(2, 2)` when row 2 is reversed. Under a 90-degree clockwise rotation on a $3 \times 3$ grid, `(0, 2)` maps to `(2, 3 - 1 - 0) = (2, 2)`, matching the final output.

## Complexity

**Time.** The transpose visits $\frac{n(n-1)}{2}$ upper-triangle pairs, and row reversal visits $\frac{n^2}{2}$ pairs across all rows:

$$
T(n) = O(n^2)
$$

**Space.** All modifications are performed via in-place swaps using constant auxiliary state:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Spiral Matrix** ([3.7](spiral-matrix.md)): traverses a two-dimensional grid by peeling concentric boundaries rather than composing reflections.
- **Rotate Image (Counter-Clockwise):** composing a transpose with column reversal (reflection across the horizontal axis) rotates the matrix by 90 degrees counter-clockwise using the same two-step structure.
- **Rotate Array** ([3.13](rotate-array.md)): the one-dimensional analogue, where three reversals decompose a cyclic shift into elementary reflections.
- **Interview follow-up:** "Prove the composition formally." Transposition defines the bijection $T(r, c) = (c, r)$, and row reversal defines $R(r, c) = (r, n - 1 - c)$. Their composition $(R \circ T)(r, c) = (c, n - 1 - r)$ matches the exact coordinate transformation of a 90-degree clockwise rotation for every cell $(r, c)$.
- **Interview follow-up:** "How can a matrix be rotated by 180 degrees in place?" Reversing every row and then reversing the vertical order of the rows achieves a 180-degree rotation, which is equivalent to swapping $(i, j)$ with $(n - 1 - i, n - 1 - j)$ across the first half of the matrix.
