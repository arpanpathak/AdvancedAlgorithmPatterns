# 1.15 Search A 2D Matrix

> **Source:** [`src/main/kotlin/binarysearch/SearchA2dMatrix.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/SearchA2dMatrix.kt)
> **Pattern:** index unrolling · **Core page**

## The Problem

Given an $m \times n$ matrix where **each row is sorted left to right** and **the first element of each row is greater than the last element of the previous row**, determine whether a `target` value is present.

Together, these two invariants imply that the matrix, read in row-major order, forms a single **globally sorted** sequence of length $mn$.

- Constraints: $1 \le m, n \le 100$.

## Examples

```
Example 1
Input:
  matrix = [
    [ 1,  3,  5,  7],
    [10, 11, 16, 20],
    [23, 30, 34, 60]
  ]
  target = 3
Output: true
Explanation: Flattened in row-major order, the 3 x 4 matrix represents [1, 3, 5, 7, 10, 11, 16, 20, 23, 30, 34, 60]. Value 3 sits at flat index 1, which maps to row 1 / 4 = 0 and column 1 % 4 = 1 (matrix[0][1] = 3).

Example 2
Input:
  matrix = [
    [ 1,  3,  5,  7],
    [10, 11, 16, 20],
    [23, 30, 34, 60]
  ]
  target = 13
Output: false
Explanation: In row 1 ([10, 11, 16, 20]), 11 < 13 < 16 and global sorted order guarantees no other row can contain 13, so the algorithm returns false.

Example 3
Input:
  matrix = [
    [ 1,  3,  5,  7],
    [10, 11, 16, 20],
    [23, 30, 34, 60]
  ]
  target = 60
Output: true
Explanation: Value 60 is located at the final flat index 11, corresponding to row 11 / 4 = 2 and column 11 % 4 = 3 (matrix[2][3] = 60).
```

<figure>
<img src="../figures/ch01_search_a_2d_matrix.svg" alt="Search A 2D Matrix diagram"/>
</figure>

## Intuition: Virtual Row-Major Indexing

Read the $3 \times 4$ example matrix (`m = 3` rows, `n = 4` columns) row by row: `[1, 3, 5, 7, 10, 11, 16, 20, 23, 30, 34, 60]`. It forms a single sorted 12-element sequence indexed `0..11`. When searching for `target = 3`, probing the midpoint `mid = 5` translates directly to row `5 / 4 = 1` and column `5 % 4 = 1`, which reads `matrix[1][1] = 11`. Because `11 > 3`, flat indices `5..11` are discarded in one step (`right = 4`), without ever allocating a 1D copy of the matrix.

An exhaustive scan visits every cell in $O(mn)$ time, while running an independent binary search on each of the $m$ rows reduces the cost to $O(m \log n)$. Both baselines underuse the cross-row ordering invariant: because the first element of row $r + 1$ exceeds the last element of row $r$ for every row index $r$, concatenating the rows end to end produces a single strictly ordered sequence of length $mn$.

Materializing that flattened array in memory would cost $O(mn)$ time and $O(mn)$ auxiliary space, forfeiting any asymptotic gain. Instead, the algorithm treats the $m \times n$ matrix as a **virtual one-dimensional array with row width $n$**. Numbering cells from $0$ to $mn - 1$ in row-major order establishes a constant-time bijection between any flat index `idx` and its two-dimensional coordinates `(row, col)`:

$$
\text{row} = \lfloor idx / n \rfloor, \qquad \text{col} = idx \bmod n
$$

In each loop iteration, evaluating `matrix[mid / n][mid % n]` converts the scalar midpoint `mid` into the exact matrix cell in $O(1)$ time, allowing standard binary search updates (`left = mid + 1` or `right = mid - 1`) to operate directly on `[0, mn - 1]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

The row-major mapping <code>idx -&gt; (idx / n, idx % n)</code> is strictly order-preserving on the matrix values. Exact-match binary search (Template B in <a href="pattern-primer.md">1.0</a>) therefore operates directly on the virtual range <code>[0, mn - 1]</code> in <code>O(log(mn))</code> time and <code>O(1)</code> auxiliary space without allocating a flattened copy.

</div>

The division quotient $\lfloor idx / n \rfloor$ selects the row block of size $n$, and the remainder $idx \bmod n$ selects the column offset within that row. This arithmetic mirrors the physical address calculation performed by compilers for contiguous row-major two-dimensional arrays.

| Step | `left` | `right` | `mid` | `(row, col) = (mid / 4, mid % 4)` | `matrix[row][col]` | Comparison vs. `target = 3` | Action |
|---|---|---|---|---|---|---|---|
| 1 | `0` | `11` | `5` | `(1, 1)` | `11` | `11 > 3` | `right = 4` |
| 2 | `0` | `4` | `2` | `(0, 2)` | `5` | `5 > 3` | `right = 1` |
| 3 | `0` | `1` | `0` | `(0, 0)` | `1` | `1 < 3` | `left = 1` |
| 4 | `1` | `1` | `1` | `(0, 1)` | `3` | `3 == 3` | return `true` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Guard against empty matrices (<code>m == 0</code> or <code>n == 0</code>) before computing <code>m * n - 1</code> to prevent negative upper bounds or division by zero in <code>mid / n</code>. In unsigned-index languages such as Rust, check <code>mid == 0</code> before assigning <code>right = mid - 1</code> so that searching for a target smaller than <code>matrix[0][0]</code> does not underflow <code>usize</code>.

</div>

## Approach 1: Binary Search Each Row

Running binary search on each row independently takes $O(m \log n)$ time. While correct, this method ignores the cross-row ordering. Exploiting global monotonicity permits a single binary search over all $mn$ cells in $O(\log(mn))$ time.

## Approach 2: Single Binary Search on the Flattened Index (Optimal)

```kotlin
/**
 * @param matrix the m x n matrix, rows sorted and first-of-row > last-of-previous-row
 * @param target the value to find
 * @return       true iff target is present in the matrix
 */
fun searchMatrix(matrix: Array<IntArray>, target: Int): Boolean {
    if (matrix.isEmpty() || matrix[0].isEmpty()) return false

    val (m, n) = matrix.size to matrix[0].size
    var (left, right) = 0 to m * n - 1

    while (left <= right) {
        val mid = left + (right - left) / 2
        val midValue = matrix[mid / n][mid % n]   // flatten: row = idx / n, col = idx % n

        when {
            midValue == target -> return true
            midValue < target  -> left = mid + 1
            else               -> right = mid - 1
        }
    }
    return false
}
```

```java
public class SearchA2dMatrix {
    /**
     * @param matrix the m x n matrix, rows sorted and first-of-row > last-of-previous-row
     * @param target the value to find
     * @return       true iff target is present in the matrix
     */
    public boolean searchMatrix(int[][] matrix, int target) {
        if (matrix.length == 0 || matrix[0].length == 0) return false;
        int m = matrix.length, n = matrix[0].length;
        int left = 0, right = m * n - 1;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            int value = matrix[mid / n][mid % n];   // row-major unrolling
            if (value == target) return true;
            if (value < target) left = mid + 1;
            else right = mid - 1;
        }

        return false;
    }
}
```

```cpp
#include <vector>

class SearchA2dMatrix {
public:
    /**
     * @param matrix the m x n matrix, rows sorted and first-of-row > last-of-previous-row
     * @param target the value to find
     * @return       true iff target is present in the matrix
     */
    bool searchMatrix(const std::vector<std::vector<int>>& matrix, int target) {
        if (matrix.empty() || matrix[0].empty()) return false;
        int m = (int)matrix.size(), n = (int)matrix[0].size();
        int left = 0, right = m * n - 1;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            int value = matrix[mid / n][mid % n];
            if (value == target) return true;
            if (value < target) left = mid + 1;
            else right = mid - 1;
        }

        return false;
    }
};
```

```python
def search_matrix(matrix: list[list[int]], target: int) -> bool:
    """
    @param matrix: the m x n matrix, rows sorted and first-of-row > last-of-previous-row
    @param target: the value to find
    @return:       True iff target is present in the matrix
    """
    if not matrix or not matrix[0]:
        return False
    m, n = len(matrix), len(matrix[0])
    left, right = 0, m * n - 1

    while left <= right:
        mid = left + (right - left) // 2
        value = matrix[mid // n][mid % n]      # row-major unrolling
        if value == target:
            return True
        if value < target:
            left = mid + 1
        else:
            right = mid - 1

    return False
```

```rust
use std::cmp::Ordering;

impl Solution {
    /// @param matrix the m x n matrix, rows sorted and first-of-row > last-of-previous-row
    /// @param target the value to find
    /// @return       true iff target is present in the matrix
    pub fn search_matrix(matrix: Vec<Vec<i32>>, target: i32) -> bool {
        if matrix.is_empty() || matrix[0].is_empty() {
            return false;
        }
        let (m, n) = (matrix.len(), matrix[0].len());
        let (mut left, mut right) = (0usize, m * n - 1);

        while left <= right {
            let mid = left + (right - left) / 2;
            match matrix[mid / n][mid % n].cmp(&target) {
                Ordering::Equal => return true,
                Ordering::Less => left = mid + 1,
                Ordering::Greater => {
                    if mid == 0 {
                        break;
                    }
                    right = mid - 1;
                }
            }
        }

        false
    }
}
```

## Dry Run

**Input:** `matrix` as above, `target = 3`. Flattened search space $[0, 11]$:

```
left=0  right=11  mid=5   idx 5 -> row 1, col 1 -> 11    11 > 3 -> right=4
left=0  right=4   mid=2   idx 2 -> row 0, col 2 -> 5     5  > 3 -> right=1
left=0  right=1   mid=0   idx 0 -> row 0, col 0 -> 1     1  < 3 -> left=1
left=1  right=1   mid=1   idx 1 -> row 0, col 1 -> 3     3 == 3 -> return true ✓
```

The index mapping across all twelve cells is shown below:

| Flat `idx` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `row = idx / 4` | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 |
| `col = idx % 4` | 0 | 1 | 2 | 3 | 0 | 1 | 2 | 3 | 0 | 1 | 2 | 3 |
| Value | 1 | 3 | 5 | 7 | 10 | 11 | 16 | 20 | 23 | 30 | 34 | 60 |

The `Value` row is strictly increasing, confirming that the virtual array satisfies the binary search precondition.

## Complexity

**Time.** The virtual array contains $mn$ cells:

$$
T(m, n) = O(\log(mn))
$$

**Space.** $O(1)$ auxiliary space.

## Variants and Follow-Ups

- **Search A 2D Matrix II ([1.21](search-a-2d-matrix-ii.md)):** Rows and columns are sorted independently, without the cross-row invariant. Global binary search no longer applies; the $O(m + n)$ staircase search from the bottom-left or top-right corner is the standard solution.
- **Kth Smallest Element in a Sorted Matrix:** Combines matrix order properties with binary search over the value range.
- **Interview follow-up:** "What if rows are sorted individually, but the first-element-of-row property does not hold?" Global monotonicity breaks; the algorithm must fall back to row-by-row binary search in $O(m \log n)$ time, or staircase search in $O(m + n)$ time when columns are also sorted.
