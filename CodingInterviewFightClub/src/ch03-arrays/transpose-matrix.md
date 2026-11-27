# 3.28 Transpose Matrix

> **Source:** [`src/main/kotlin/array/TransposeMatrix.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/TransposeMatrix.kt)
> **Pattern:** index swap · **Core page**

## The Problem

Given an $m \times n$ integer matrix `matrix`, return its transpose `result` of dimensions $n \times m$, defined by `result[j][i] = matrix[i][j]` for all $0 \le i < m$ and $0 \le j < n$. Transposing flips the matrix across its main diagonal, turning each row of `matrix` into a column of `result` and swapping dimensions whenever $m \neq n$.

- Constraints: $1 \le m, n \le 1000$; $1 \le m \cdot n \le 10^5$.

## Examples

```
Example 1
Input:  matrix = [[1, 2, 3],
                  [4, 5, 6]]
Output: [[1, 4],
         [2, 5],
         [3, 6]]
Explanation: The 2 x 3 input becomes a 3 x 2 output: column 0 [1, 4] becomes row 0,
  column 1 [2, 5] becomes row 1, and column 2 [3, 6] becomes row 2.

Example 2
Input:  matrix = [[1, 2, 3],
                  [4, 5, 6],
                  [7, 8, 9]]
Output: [[1, 4, 7],
         [2, 5, 8],
         [3, 6, 9]]
Explanation: On a 3 x 3 square matrix, diagonal entries 1, 5, and 9 stay fixed while
  symmetric off-diagonal pairs swap: (2, 4), (3, 7), and (6, 8).
```

<figure>
<img src="../figures/ch03_transpose_matrix.svg" alt="Transpose Matrix diagram"/>
</figure>

## Intuition: Index Swapping into an Output Matrix

Consider the $2 \times 3$ example `[[1, 2, 3], [4, 5, 6]]`: flipping it across its main diagonal turns row `0` (`[1, 2, 3]`) into column `0` and row `1` (`[4, 5, 6]`) into column `1`, producing the $3 \times 2$ matrix `[[1, 4], [2, 5], [3, 6]]`. In particular, entry `3` begins at row `0`, column `2` and lands at row `2`, column `0`, a position that does not exist inside a two-row array. For a square $n \times n$ matrix, transposition can be performed in place by swapping `matrix[i][j]` with `matrix[j][i]` across the upper triangle ($i < j$) in $O(1)$ auxiliary space; for a general rectangular matrix with $m$ rows and $n$ columns ($m \neq n$), transposition changes the dimensions from $m \times n$ to $n \times m$, so direct pairwise swapping cannot stay within the original array bounds.

Formally, let $m$ and $n$ denote the input row and column counts, and let $i \in [0, m)$ and $j \in [0, n)$ denote the row and column indices of an input cell. Matrix transposition is the one-to-one coordinate bijection:

$$
(i, j) \mapsto (j, i) \quad \text{from } [0, m) \times [0, n) \text{ onto } [0, n) \times [0, m)
$$

In the algorithm, this bijection translates directly into allocating a destination matrix `transposed` of shape $n \times m$ (`cols x rows`) upfront, then scanning `i` over `0 until rows` and `j` over `0 until cols` in contiguous row-major order to write `transposed[j][i] = matrix[i][j]` once per cell.

<div class="callout keyidea">
<span class="label">Key idea</span>

Transposition maps every cell <code>(i, j)</code> of an m x n matrix to <code>(j, i)</code> in an n x m output matrix. Allocating the swapped dimensions upfront lets a single O(m * n) nested pass relocate every element directly without in-place cycle tracking.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The destination buffer must be allocated as <code>Array(cols) { IntArray(rows) }</code> rather than <code>Array(rows) { IntArray(cols) }</code>. Reversing the dimensions passes on square inputs (m == n) but throws an out-of-bounds error on rectangular inputs, including 1 x n row vectors (which transpose to n x 1 column vectors) and m x 1 column vectors.

</div>

```kotlin
val transposed = Array(cols) { IntArray(rows) }
for (i in matrix.indices) {
    for (j in matrix[i].indices) {
        transposed[j][i] = matrix[i][j]
    }
}
return transposed
```

### State Progression

Tracing the $2 \times 3$ matrix `[[1, 2, 3], [4, 5, 6]]` (`rows = 2`, `cols = 3`) populates the $3 \times 2$ output matrix cell by cell:

| Step | Input `(i, j)` | Value `matrix[i][j]` | Destination `(j, i)` | `transposed` Row Updated |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `(0, 0)` | `1` | `(0, 0)` | Row 0: `[1, _]` |
| 2 | `(0, 1)` | `2` | `(1, 0)` | Row 1: `[2, _]` |
| 3 | `(0, 2)` | `3` | `(2, 0)` | Row 2: `[3, _]` |
| 4 | `(1, 0)` | `4` | `(0, 1)` | Row 0: `[1, 4]` |
| 5 | `(1, 1)` | `5` | `(1, 1)` | Row 1: `[2, 5]` |
| 6 | `(1, 2)` | `6` | `(2, 1)` | Row 2: `[3, 6]` |

After all six assignments complete, `transposed` holds `[[1, 4], [2, 5], [3, 6]]`.

## Approach 1: In-Place Transposition (Square Matrices)

Swapping `matrix[i][j]` with `matrix[j][i]` for all $i < j$ transposes a matrix in $O(1)$ auxiliary space, but this technique requires equal row and column dimensions ($m = n$). Because a general rectangular $m \times n$ matrix changes shape to $n \times m$ under transposition, direct pairwise swapping cannot operate within the original array bounds.

## Approach 2: Output Matrix Allocation (Reference Implementation, Optimal)

```kotlin
class TransposeMatrix {
    /**
     * @param matrix input matrix
     * @return       transposed matrix
     */
    fun transpose(matrix: Array<IntArray>): Array<IntArray> {
        val rows = matrix.size
        val cols = matrix[0].size
        val transposed = Array(cols) { IntArray(rows) }

        for (i in matrix.indices) {
            for (j in matrix[i].indices) {
                transposed[j][i] = matrix[i][j]
            }
        }
        return transposed
    }
}
```

```java
public class TransposeMatrix {
    /**
     * @param matrix input matrix
     * @return       transposed matrix
     */
    public int[][] transpose(int[][] matrix) {
        int m = matrix.length, n = matrix[0].length;
        int[][] result = new int[n][m];

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                result[j][i] = matrix[i][j];
        return result;
    }
}
```

```cpp
#include <vector>

class TransposeMatrix {
public:
    /**
     * @param matrix input matrix
     * @return       transposed matrix
     */
    std::vector<std::vector<int>> transpose(std::vector<std::vector<int>>& matrix) {
        int m = matrix.size(), n = matrix[0].size();
        std::vector<std::vector<int>> result(n, std::vector<int>(m));

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                result[j][i] = matrix[i][j];
        return result;
    }
};
```

```python
def transpose(matrix: list[list[int]]) -> list[list[int]]:
    """
    @param matrix: input matrix
    @return:       transposed matrix
    """
    return [[matrix[i][j] for i in range(len(matrix))] for j in range(len(matrix[0]))]
```

```rust
impl Solution {
    /// @param matrix input matrix
    /// @return       transposed matrix
    pub fn transpose(matrix: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let (m, n) = (matrix.len(), matrix[0].len());
        let mut result = vec![vec![0; m]; n];

        for i in 0..m {
            for j in 0..n {
                result[j][i] = matrix[i][j];
            }
        }

        result
    }
}
```

## Implementation Analysis

```kotlin
val rows = matrix.size
val cols = matrix[0].size
val transposed = Array(cols) { IntArray(rows) }
for (i in matrix.indices) {
    for (j in matrix[i].indices) {
        transposed[j][i] = matrix[i][j]
    }
}
return transposed
```

Transposition exchanges the roles of rows and columns so that every row vector in the input becomes a column vector in the output. Because the dimensions are reversed (a $2 \times 3$ input produces a $3 \times 2$ output), the algorithm allocates a fresh destination matrix before copying entries.

The allocation `Array(cols) { IntArray(rows) }` establishes the swapped geometry: the number of output rows equals the input column count `cols`, and each output row contains `rows` elements. Reversing these two dimensions is a common indexing defect that causes out-of-bounds failures on non-square inputs. The outer loop iterates over each input row index `i` and the inner loop iterates over each input column index `j`, visiting every cell of the input in row-major order.

The assignment `transposed[j][i] = matrix[i][j]` performs the entire transformation. Each element is relocated from position `(i, j)` to its mirrored position `(j, i)` without modifying its numerical value. In-place transposition via pairwise swaps of `matrix[i][j]` and `matrix[j][i]` is restricted to square matrices where both coordinate pairs remain within bounds. For a $2 \times 3$ matrix, entry `matrix[0][2]` has no counterpart `matrix[2][0]` because row $2$ does not exist in the input layout. Allocating the $n \times m$ output buffer eliminates this restriction cleanly.

Tracing `[[1,2,3],[4,5,6]]` maps `(0,0) -> (0,0) = 1`, `(0,1) -> (1,0) = 2`, `(0,2) -> (2,0) = 3`, `(1,0) -> (0,1) = 4`, `(1,1) -> (1,1) = 5`, and `(1,2) -> (2,1) = 6`, yielding `[[1,4],[2,5],[3,6]]`.

## Dry Run

**Input:** `[[1,2,3],[4,5,6]]`.

```
result[0][0]=1, result[1][0]=2, result[2][0]=3, result[0][1]=4, result[1][1]=5, result[2][1]=6.
Output: [[1,4],[2,5],[3,6]] ✓
```

## Complexity

**Time.** The nested loops visit every cell of the $m \times n$ matrix exactly once:

$$
T(m, n) = O(m \cdot n)
$$

**Space.** The algorithm allocates the $n \times m$ output matrix:

$$
S(m, n) = O(m \cdot n)
$$

## Variants and Follow-Ups

- **Rotate Image:** square-matrix rotation by $90^\circ$ decomposes into an in-place transpose followed by row reversal.
- **Interview follow-up:** "Why can rectangular matrices not be transposed in place with simple pairwise swaps?" In a flattened row-major representation, in-place rectangular transposition permutes indices along nontrivial disjoint cycles whose lengths depend on $m$ and $n$. While square matrices decompose exclusively into 2-cycles `(i, j) <-> (j, i)`, general rectangular matrices require either an $O(m \cdot n)$ output buffer or explicit cycle-following algorithms.
