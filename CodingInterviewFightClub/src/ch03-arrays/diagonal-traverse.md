# 3.22 Diagonal Traverse

> **Source:** [`src/main/kotlin/array/DiagonalTraverse.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/DiagonalTraverse.kt)
> **Pattern:** direction-flipping walk · **Core page**

## The Problem

Given an $m \times n$ integer matrix `mat`, return an array containing all elements of the matrix in zigzag diagonal order, alternating between upward-right and downward-left traversals.

- Constraints: $1 \le m, n \le 10^4$ and $1 \le m \cdot n \le 10^4$ cells.

## Examples

```
Example 1
Input:  mat = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
Output: [1, 2, 4, 7, 5, 3, 6, 8, 9]
Explanation: Diagonals grouped by d = r + c alternate direction:
  d = 0 (up-right): [1]; d = 1 (down-left): [2, 4]; d = 2 (up-right): [7, 5, 3];
  d = 3 (down-left): [6, 8]; d = 4 (up-right): [9]. Concatenating gives [1, 2, 4, 7, 5, 3, 6, 8, 9].

Example 2
Input:  mat = [[1, 2], [3, 4]]
Output: [1, 2, 3, 4]
Explanation: Diagonals are d = 0 (up-right): [1], d = 1 (down-left): [2, 3],
  and d = 2 (up-right): [4], yielding [1, 2, 3, 4].
```

<figure>
<img src="../figures/ch03_diagonal_traverse.svg" alt="Diagonal Traverse diagram"/>
</figure>

## Intuition: Direction-Flipping Boundary Traversal

Consider walking the $3 \times 3$ example `mat = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]` one cell at a time. Starting at `1` in `(0, 0)` moving upward-right, the next diagonal step would leave the top edge, so the cursor slides one cell right to `2` at `(0, 1)` and flips downward-left to sweep `2 -> 4`. At `4` in `(1, 0)`, moving downward-left would leave the left edge, so the cursor drops one cell down to `7` at `(2, 0)` and flips upward-right to sweep `7 -> 5 -> 3`. Every wall contact shifts the cursor onto the first cell of the next anti-diagonal and reverses its travel direction.

More generally, in an $m \times n$ matrix with $m$ rows and $n$ columns, every cell at row $r$ and column $c$ lies on an anti-diagonal uniquely identified by its coordinate sum $d = r + c$, where the diagonal index $d$ ranges from $0$ at `(0, 0)` to $m + n - 2$ at `(m - 1, n - 1)`. Moving along the interior of a diagonal applies either the upward-right offset (`dr = -1, dc = +1`, one row up and one column right) or the downward-left offset (`dr = +1, dc = -1`, one row down and one column left), both of which hold $r + c = d$ constant. A straightforward baseline groups all matrix elements into $m + n - 1$ auxiliary lists indexed by $d$, reverses every even-indexed bucket, and concatenates them; although this bucket strategy runs in $O(m \cdot n)$ time, it allocates $O(m \cdot n)$ extra storage beyond the output array.

Simulating the cursor directly on the matrix eliminates the auxiliary buckets and reduces working memory to $O(1)$. Whenever the next diagonal step would exit the matrix perimeter, the cursor instead takes a single orthogonal step along the boundary (incrementing either $r$ or $c$ by $1$), which increases $r + c$ from $d$ to $d + 1$ so the cursor lands on the entry cell of the next anti-diagonal, and flips its direction state between `UP` and `DOWN`.

<div class="callout keyidea">
<span class="label">Key idea</span> Interior moves preserve the anti-diagonal invariant $r + c = d$, whereas perimeter transitions increment $r + c$ by $1$ and invert the direction flag. Checking perimeter predicates before advancing keeps the cursor strictly within bounds on every iteration in $O(1)$ auxiliary space.
</div>

In the post-step overshoot formulation, the walker steps first and then corrects out-of-bounds coordinates:

```
UP direction (dr=-1, dc=1):
  if c == n: r += 2; c = n - 1; flip to DOWN     (exited right boundary)
  else if r < 0: r = 0; flip to DOWN             (exited top boundary)
DOWN direction (dr=1, dc=-1):
  if r == m: c += 2; r = m - 1; flip to UP       (exited bottom boundary)
  else if c < 0: c = 0; flip to UP               (exited left boundary)
```

In this overshoot formulation, the `+2` row or column adjustments compensate for the failed diagonal step having already moved one unit past the grid boundary; the correction pulls the walker back inside the matrix onto the starting cell of the next diagonal. The reference implementation avoids temporary out-of-bounds indices altogether by testing the four boundary predicates *before* advancing, using an explicit direction enum (`UP` and `DOWN`) to make each state transition unambiguous.

<div class="callout warn">
<span class="label">Boundary Condition</span> Branch ordering at the two off-diagonal corners is mandatory. At the top-right corner <code>(0, n - 1)</code> while moving <code>UP</code>, both <code>i == 0</code> and <code>j == n - 1</code> hold simultaneously; checking <code>j == n - 1</code> first moves downward to <code>(1, n - 1)</code>, whereas checking <code>i == 0</code> first would step out of bounds to <code>(0, n)</code>. Symmetrically, at the bottom-left corner <code>(m - 1, 0)</code> while moving <code>DOWN</code>, checking <code>i == m - 1</code> before <code>j == 0</code> moves rightward to <code>(m - 1, 1)</code> instead of stepping to <code>(m, 0)</code>. This ordering also handles degenerate $1 \times n$ and $m \times 1$ matrices without special cases.
</div>

Tracing `mat = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]` ($m = 3, n = 3$) using the reference implementation's row-column cursor `(i, j)` illustrates how each step either preserves `i + j` or increments it at a perimeter boundary:

| Step | Cell `(i, j)` | Value | `i + j` | Direction | Triggered Condition | Next `(i, j)` & Direction |
|---|---|---|---|---|---|---|
| 1 | `(0, 0)` | `1` | `0` | `UP` | `i == 0` (top edge) | `(0, 1)`, `DOWN` |
| 2 | `(0, 1)` | `2` | `1` | `DOWN` | interior | `(1, 0)`, `DOWN` |
| 3 | `(1, 0)` | `4` | `1` | `DOWN` | `j == 0` (left edge) | `(2, 0)`, `UP` |
| 4 | `(2, 0)` | `7` | `2` | `UP` | interior | `(1, 1)`, `UP` |
| 5 | `(1, 1)` | `5` | `2` | `UP` | interior | `(0, 2)`, `UP` |
| 6 | `(0, 2)` | `3` | `2` | `UP` | `j == n - 1` (top-right corner) | `(1, 2)`, `DOWN` |
| 7 | `(1, 2)` | `6` | `3` | `DOWN` | interior | `(2, 1)`, `DOWN` |
| 8 | `(2, 1)` | `8` | `3` | `DOWN` | `i == m - 1` (bottom edge) | `(2, 2)`, `UP` |
| 9 | `(2, 2)` | `9` | `4` | `UP` | `result.size == 9` | terminate |

## Approach 1: Index-Sum Diagonal Buckets ($O(m \cdot n)$ Auxiliary Space)

Cells lying on the same anti-diagonal share an identical coordinate sum $d = r + c \in \{0, 1, \dots, m + n - 2\}$. Grouping all elements into buckets indexed by $d$, reversing every even-indexed bucket, and concatenating the buckets in ascending order of $d$ produces the exact zigzag sequence. Although conceptually direct, this strategy allocates $O(m \cdot n)$ auxiliary bucket storage in addition to the output array.

## Approach 2: Direction Walker (Reference Implementation, Optimal)

```kotlin
class DiagonalTraverse {
    enum class Direction { UP, DOWN }

    /**
     * @param mat input matrix
     * @return    zigzag diagonal order
     */
    fun findDiagonalOrder(mat: Array<IntArray>): IntArray {
        val m = mat.size
        val n = mat[0].size
        val result = mutableListOf<Int>()

        var i = 0
        var j = 0
        var direction = Direction.UP

        while (result.size < m * n) {
            result.add(mat[i][j])

            when (direction) {
                Direction.UP -> {
                    if (j == n - 1) { i++; direction = Direction.DOWN }        // exit right
                    else if (i == 0) { j++; direction = Direction.DOWN }       // exit top
                    else { i--; j++ }
                }
                Direction.DOWN -> {
                    if (i == m - 1) { j++; direction = Direction.UP }          // exit bottom
                    else if (j == 0) { i++; direction = Direction.UP }         // exit left
                    else { i++; j-- }
                }
            }
        }
        return result.toIntArray()
    }
}
```

```java
public class DiagonalTraverse {
    /**
     * @param mat input matrix
     * @return    zigzag diagonal order
     */
    public int[] findDiagonalOrder(int[][] mat) {
        int m = mat.length, n = mat[0].length;
        int[] result = new int[m * n];
        int idx = 0, r = 0, c = 0, dir = 1;              // 1 = up, -1 = down

        while (idx < m * n) {
            result[idx++] = mat[r][c];

            if (dir == 1) {
                if (c == n - 1) { r++; dir = -1; }
                else if (r == 0) { c++; dir = -1; }
                else { r--; c++; }
            } else {
                if (r == m - 1) { c++; dir = 1; }
                else if (c == 0) { r++; dir = 1; }
                else { r++; c--; }
            }
        }

        return result;
    }
}
```

```cpp
#include <vector>

class DiagonalTraverse {
public:
    /**
     * @param mat input matrix
     * @return    zigzag diagonal order
     */
    std::vector<int> findDiagonalOrder(std::vector<std::vector<int>>& mat) {
        int m = mat.size(), n = mat[0].size();
        std::vector<int> result(m * n);
        int idx = 0, r = 0, c = 0, dir = 1;              // 1 = up, -1 = down

        while (idx < m * n) {
            result[idx++] = mat[r][c];

            if (dir == 1) {
                if (c == n - 1) { r++; dir = -1; }
                else if (r == 0) { c++; dir = -1; }
                else { r--; c++; }
            } else {
                if (r == m - 1) { c++; dir = 1; }
                else if (c == 0) { r++; dir = 1; }
                else { r++; c--; }
            }
        }

        return result;
    }
};
```

```python
def find_diagonal_order(mat: list[list[int]]) -> list[int]:
    """
    @param mat: input matrix
    @return:    zigzag diagonal order
    """
    m, n = len(mat), len(mat[0])
    result = []
    r = c = 0
    up = True

    while len(result) < m * n:
        result.append(mat[r][c])

        if up:
            if c == n - 1:
                r += 1
                up = False
            elif r == 0:
                c += 1
                up = False
            else:
                r -= 1
                c += 1
        else:
            if r == m - 1:
                c += 1
                up = True
            elif c == 0:
                r += 1
                up = True
            else:
                r += 1
                c -= 1

    return result
```

```rust
impl Solution {
    /// @param mat input matrix
    /// @return    zigzag diagonal order
    pub fn find_diagonal_order(mat: Vec<Vec<i32>>) -> Vec<i32> {
        let (m, n) = (mat.len() as i32, mat[0].len() as i32);
        let mut result = Vec::with_capacity((m * n) as usize);
        let (mut r, mut c) = (0i32, 0i32);
        let mut up = true;

        while result.len() < (m * n) as usize {
            result.push(mat[r as usize][c as usize]);

            if up {
                if c == n - 1 { r += 1; up = false; }
                else if r == 0 { c += 1; up = false; }
                else { r -= 1; c += 1; }
            } else {
                if r == m - 1 { c += 1; up = true; }
                else if c == 0 { r += 1; up = true; }
                else { r += 1; c -= 1; }
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `mat = [[1,2,3],[4,5,6],[7,8,9]]` ($m = 3, n = 3$).

```
(0,0)=1  UP:   i==0 (top edge)    -> j++, flip DOWN -> (0,1)
(0,1)=2  DOWN: interior           -> i++, j--       -> (1,0)
(1,0)=4  DOWN: j==0 (left edge)   -> i++, flip UP   -> (2,0)
(2,0)=7  UP:   interior           -> i--, j++       -> (1,1)
(1,1)=5  UP:   interior           -> i--, j++       -> (0,2)
(0,2)=3  UP:   j==n-1 (right edge)-> i++, flip DOWN -> (1,2)
(1,2)=6  DOWN: interior           -> i++, j--       -> (2,1)
(2,1)=8  DOWN: i==m-1 (bottom)    -> j++, flip UP   -> (2,2)
(2,2)=9  UP:   result.size == 9   -> terminate

Output: [1,2,4,7,5,3,6,8,9]
```

Each iteration emits exactly one matrix cell, and the direction-reversal branches activate exclusively at the four perimeter edges. Because every boundary transition increments either the row or the column by one, the index sum $r + c$ increases by one across consecutive diagonals, alternating upward-right and downward-left sweeps by construction.

## Complexity

**Time.** Each of the $m \cdot n$ cells is visited and emitted exactly once in constant time:

$$
T(m, n) = O(m \cdot n)
$$

**Space.** Beyond $O(1)$ auxiliary state for the cursor and direction flag, the output array requires space proportional to the matrix size:

$$
S(m, n) = O(m \cdot n)
$$

## Variants and Follow-Ups

- **Diagonal Traverse II** (`array/DiagonalTraverse_II.kt`): generalizes the traversal to ragged two-dimensional lists where rows have unequal lengths, requiring grouping by $r + c$ rather than a rectangular boundary walk.
- **Spiral Matrix** ([3.x](../ch03-arrays/pattern-primer.md)): applies the same direction-state boundary walker pattern along shrinking rectangular perimeters.
- **Interview follow-up:** "Why must the four exit conditions be evaluated in a specific order?" At the top-right corner `(0, n - 1)` when moving upward, both `i == 0` and `j == n - 1` hold simultaneously; at the bottom-left corner `(m - 1, 0)` when moving downward, both `i == m - 1` and `j == 0` hold simultaneously. Checking the right-column exit before the top-row exit (and the bottom-row exit before the left-column exit) ensures the walker steps strictly inside the matrix rather than stepping out of bounds.
