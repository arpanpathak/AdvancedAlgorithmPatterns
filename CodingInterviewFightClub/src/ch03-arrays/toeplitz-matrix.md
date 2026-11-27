# 3.27 Toeplitz Matrix

> **Source:** [`src/main/kotlin/array/ToeplitzMatrix.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/ToeplitzMatrix.kt)
> **Pattern:** diagonal consistency check · **Core page**

## The Problem

Given an $m \times n$ integer matrix `matrix`, return `true` if `matrix` is a **Toeplitz matrix** and `false` otherwise. A matrix is Toeplitz if every diagonal running from top-left to bottom-right has constant elements, which is equivalent to requiring `matrix[r][c] == matrix[r - 1][c - 1]` for all $1 \le r < m$ and $1 \le c < n$.

- Constraints: $1 \le m, n \le 20$; $0 \le \text{matrix}[r][c] \le 99$.

## Examples

```
Example 1
Input:  matrix = [[1, 2, 3, 4],
                  [5, 1, 2, 3],
                  [9, 5, 1, 2]]
Output: true
Explanation: The top-left to bottom-right diagonals are [9], [5, 5], [1, 1, 1],
  [2, 2, 2], [3, 3], and [4]. Every diagonal contains identical values.

Example 2
Input:  matrix = [[1, 2],
                  [2, 2]]
Output: false
Explanation: The main diagonal [1, 2] has matrix[0][0] = 1 != matrix[1][1] = 2,
  violating the Toeplitz condition.
```

<figure>
<img src="../figures/ch03_toeplitz_matrix.svg" alt="Toeplitz Matrix diagram"/>
</figure>

## Intuition: Each Interior Cell Must Match Its Top-Left Neighbor

Consider the $3 \times 4$ example `[[1, 2, 3, 4], [5, 1, 2, 3], [9, 5, 1, 2]]`. Along its main diagonal `(0, 0) -> (1, 1) -> (2, 2)`, the values are `1, 1, 1`. Rather than walking that entire diagonal at once, checking that `(1, 1)` matches its top-left neighbor `(0, 0)` and that `(2, 2)` matches its top-left neighbor `(1, 1)` forces all three cells to equal `1`. On the second example `[[1, 2], [2, 2]]`, the single interior cell `(1, 1) = 2` disagrees with its top-left neighbor `(0, 0) = 1`, which immediately proves the matrix is not Toeplitz.

A direct implementation on an $m \times n$ matrix (with $m$ rows and $n$ columns) enumerates all $m + n - 1$ diagonals explicitly by starting from every cell along the top row `(0, c)` and every cell along the left column `(r, 0)`, then stepping down-right via `(r + 1, c + 1)` while comparing each entry against the diagonal's first value. Although that traversal also runs in $O(mn)$ time, it requires two separate driver loops, explicit bounds checks on every step, and strided memory accesses that jump across rows on every comparison.

A sharper algebraic characterization eliminates diagonal bookkeeping altogether. Every top-left to bottom-right diagonal consists of cells `(r, c)` sharing a constant coordinate difference $r - c = d$ for some integer diagonal index $d$. Starting from the diagonal's first cell $(r_0, c_0)$ on the top row or left column, the cells along diagonal $d$ form a linear chain $(r_0, c_0), (r_0 + 1, c_0 + 1), \dots, (r_0 + k, c_0 + k)$, where $k \ge 0$ is the number of down-right steps before reaching the bottom or right border. Because equality is a transitive relation, all entries on diagonal $d$ are identical if and only if every adjacent link in the chain satisfies:

$$
\text{matrix}[r][c] = \text{matrix}[r - 1][c - 1]
$$

Scanning every interior cell `(r, c)` with `r >= 1` and `c >= 1` in standard row-major order and comparing it against its top-left predecessor `(r - 1, c - 1)` therefore verifies every diagonal link in $O(1)$ time per cell, preserves sequential cache locality, and generalizes naturally to streaming inputs where only two consecutive rows fit in main memory at once.

<div class="callout keyidea">
<span class="label">Key idea</span>

Transitivity of equality along diagonals reduces global diagonal uniformity to a single local invariant: every interior cell <code>(r, c)</code> with <code>r &gt;= 1</code> and <code>c &gt;= 1</code> must equal its immediate top-left neighbor <code>(r - 1, c - 1)</code>.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Both loops must start at index <code>1</code> rather than <code>0</code> because cells in row <code>0</code> and column <code>0</code> have no top-left predecessor; indexing <code>r - 1</code> or <code>c - 1</code> at <code>0</code> causes an out-of-bounds access. When <code>m == 1</code> or <code>n == 1</code>, the nested loops execute zero iterations and return <code>true</code>, which is exact because every diagonal has length one and is vacuously uniform.

</div>

```kotlin
for (r in 1 until m) {
    for (c in 1 until n) {
        if (matrix[r][c] != matrix[r - 1][c - 1]) return false
    }
}
return true
```

**Why neighbor comparison suffices:** Equality is transitive along each diagonal. If every cell matches its immediate top-left predecessor, then by induction all cells on the diagonal share the same value.

### State Progression

Tracing the $3 \times 4$ matrix `[[1, 2, 3, 4], [5, 1, 2, 3], [9, 5, 1, 2]]` verifies all six interior cells in row-major order:

| Step | Cell `(r, c)` | Diagonal `r - c` | `matrix[r][c]` | Predecessor `(r - 1, c - 1)` | `matrix[r - 1][c - 1]` | Match? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `(1, 1)` | `0` | `1` | `(0, 0)` | `1` | Yes |
| 2 | `(1, 2)` | `-1` | `2` | `(0, 1)` | `2` | Yes |
| 3 | `(1, 3)` | `-2` | `3` | `(0, 2)` | `3` | Yes |
| 4 | `(2, 1)` | `1` | `5` | `(1, 0)` | `5` | Yes |
| 5 | `(2, 2)` | `0` | `1` | `(1, 1)` | `1` | Yes |
| 6 | `(2, 3)` | `-1` | `2` | `(1, 2)` | `2` | Yes |

Every adjacent diagonal link matches, so the loop completes and returns `true`.

## Approach 1: Explicit Diagonal Traversal (Repository Style)

Start from each cell along the top row and left column and walk down-right across each of the $m + n - 1$ diagonals. This achieves the same $O(mn)$ time complexity with additional index bookkeeping.

## Approach 2: Neighbor Comparison (Optimal)

```kotlin
class ToeplitzMatrix {
    /**
     * @param matrix input matrix
     * @return       true iff every diagonal is uniform
     */
    fun isToeplitzMatrix(matrix: Array<IntArray>): Boolean {
        val m = matrix.size
        val n = matrix[0].size

        for (r in 1 until m) {
            for (c in 1 until n) {
                if (matrix[r][c] != matrix[r - 1][c - 1]) return false
            }
        }
        return true
    }
}
```

```java
public class ToeplitzMatrix {
    /**
     * @param matrix input matrix
     * @return       true iff every diagonal is uniform
     */
    public boolean isToeplitzMatrix(int[][] matrix) {
        for (int r = 1; r < matrix.length; r++)
            for (int c = 1; c < matrix[0].length; c++)
                if (matrix[r][c] != matrix[r - 1][c - 1]) return false;
        return true;
    }
}
```

```cpp
#include <vector>

class ToeplitzMatrix {
public:
    /**
     * @param matrix input matrix
     * @return       true iff every diagonal is uniform
     */
    bool isToeplitzMatrix(std::vector<std::vector<int>>& matrix) {
        for (int r = 1; r < (int)matrix.size(); r++)
            for (int c = 1; c < (int)matrix[0].size(); c++)
                if (matrix[r][c] != matrix[r - 1][c - 1]) return false;
        return true;
    }
};
```

```python
def is_toeplitz_matrix(matrix: list[list[int]]) -> bool:
    """
    @param matrix: input matrix
    @return:       true iff every diagonal is uniform
    """
    return all(
        matrix[r][c] == matrix[r - 1][c - 1]

        for r in range(1, len(matrix))
        for c in range(1, len(matrix[0]))
    )
```

```rust
impl Solution {
    /// @param matrix input matrix
    /// @return       true iff every diagonal is uniform
    pub fn is_toeplitz_matrix(matrix: Vec<Vec<i32>>) -> bool {
        (1..matrix.len()).all(|r| {
            (1..matrix[0].len()).all(|c| matrix[r][c] == matrix[r - 1][c - 1])
        })
    }
}
```

## Step-by-Step Analysis

```kotlin
for (r in 1 until m) {
    for (c in 1 until n) {
        if (matrix[r][c] != matrix[r - 1][c - 1]) return false
    }
}
return true
```

A Toeplitz matrix has a constant value along every top-left to bottom-right diagonal. Rather than walking each of the $m + n - 1$ diagonals separately, the loop verifies the local chain invariant across all interior cells:

- **Loops start at row 1 and column 1, not 0.** Cells in the first row and first column have no top-left neighbor; every remaining cell `(r, c)` has a valid predecessor `(r - 1, c - 1)`.
- **The comparison `matrix[r][c] != matrix[r - 1][c - 1]` verifies one link of the diagonal chain.** If any single link mismatches, the diagonal is non-uniform and the function returns `false` immediately.
- **Transitivity guarantees completeness.** If cell $A$ equals its predecessor $B$ and $B$ equals its predecessor $C$, then $A$ equals $C$. By induction, verifying every adjacent pair across all interior cells verifies the uniformity of every diagonal.

Tracing the example matrix confirms all six interior links: `(1,1)=1 == (0,0)=1`, `(1,2)=2 == (0,1)=2`, `(1,3)=3 == (0,2)=3`, `(2,1)=5 == (1,0)=5`, `(2,2)=1 == (1,1)=1`, and `(2,3)=2 == (1,2)=2`, returning `true`.

## Dry Run

**Input:** `[[1,2,3,4],[5,1,2,3],[9,5,1,2]]`.

```
(1,1): 1 == matrix[0][0]=1 ✓.  (1,2): 2 == 2 ✓.  (1,3): 3 == 3 ✓.
(2,1): 5 == 5 ✓.  (2,2): 1 == 1 ✓.  (2,3): 2 == 2 ✓.
Output: true ✓
```

## Complexity

**Time.** One pass over all $(m - 1)(n - 1)$ interior cells of the $m \times n$ matrix:

$$
T(m, n) = O(m \cdot n)
$$

Each interior cell `(r, c)` performs one constant-time comparison against `(r - 1, c - 1)` and returns `false` on the first mismatch.

**Space.** Constant auxiliary state:

$$
S(m, n) = O(1)
$$

## Variants and Follow-Ups

- **Transpose Matrix** ([3.28](transpose-matrix.md)): related index-based matrix transformation.
- **Interview follow-up:** "Why is checking one neighbor per cell sufficient?" Equality along a diagonal is transitive: for any three consecutive entries $a$, $b$, and $c$ along a diagonal, $a = b$ and $b = c$ imply $a = c$. Verifying every adjacent diagonal pair therefore guarantees uniformity along the entire diagonal.
