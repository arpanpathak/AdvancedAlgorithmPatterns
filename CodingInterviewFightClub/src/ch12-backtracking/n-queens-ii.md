# 12.13 N-Queens II

> **Source**: [`src/main/kotlin/backtracking/NQueen_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/NQueen_II.kt)
> **Pattern**: count-only backtracking · **Core page**

## The Problem

Given an integer `n`, return the number of distinct solutions to the $n$-queens puzzle.

- Constraints: $1 \le n \le 9$.

## Examples

```
Input:  n = 4   -> Output: 2
```

<figure>
<img src="../figures/ch12_n_queens_ii.svg" alt="N-Queens II diagram"/>
</figure>

## Intuition: Count Solutions Without Materializing Boards

Reusing the full board-enumerating solver from [12.4](n-queens.md) and returning `solutions.size` allocates $O(n^2)$ character buffers and string lists at every valid leaf, even though the caller requests only a single integer count. For $n = 9$, that baseline constructs 352 full $9 \times 9$ string boards that are immediately discarded.

The structural invariant that keeps auxiliary memory strictly $O(n)$ is **implicit board compression**: because every valid $n$-queens configuration places exactly one queen per row, the entire board state is encoded by a single 1D array `placed[row] = col`. At depth `row`, testing column `col` against all earlier rows `r in 0 until row` verifies both column uniqueness (`placed[r] != col`) and diagonal safety (`abs(placed[r] - col) != row - r`). Reaching `row == n` increments `solutionCount` in $O(1)$ time with zero heap allocations.

<div class="callout keyidea">
<span class="label">Key idea</span>

The 2D chessboard is purely an output formatting concern, not part of the search state. Encoding each row's queen as `placed[row] = col` and incrementing a scalar counter at `row == n` reduces auxiliary space from $O(n \cdot n!)$ to $O(n)$ while preserving the exact pruning tree of [12.4](n-queens.md).

</div>

```kotlin
val placed = IntArray(n) { -1 }    // placed[row] = column
var solutionCount = 0

fun backtrack(row: Int) {
    if (row == n) { solutionCount++; return }

    for (col in 0 until n) {
        if (isSafe(row, col)) {
            placed[row] = col
            backtrack(row + 1)
            placed[row] = -1
        }
    }
}
```

For `n = 4`, the state progression table below shows how the 1D `placed` vector transitions across the two valid leaves and pruned dead ends:

| Row `row` | `placed` Prefix | Candidate `col` | `isSafe(row, col)` | Action / `solutionCount` |
|-----------|-----------------|-----------------|--------------------|--------------------------|
| `0` | `[-1,-1,-1,-1]` | `0` | `true` | Place `0` -> all row-2 extensions fail -> backtrack |
| `0` | `[-1,-1,-1,-1]` | `1` | `true` | `placed = [1, -1, -1, -1]` |
| `1..3` | `[1, 3, 0, 2]` | `3, 0, 2` | `true, true, true` | `row == 4` -> `solutionCount = 1` |
| `0` | `[-1,-1,-1,-1]` | `2` | `true` | `placed = [2, -1, -1, -1]` |
| `1..3` | `[2, 0, 3, 1]` | `0, 3, 1` | `true, true, true` | `row == 4` -> `solutionCount = 2` |
| `0` | `[-1,-1,-1,-1]` | `3` | `true` | Mirror of `col = 0` -> dead end -> final `2` |

<div class="callout warn">
<span class="label">Row-difference sign invariant</span>

In `isSafe(row, col)`, `r` always iterates over `0 until row`, so `row - r` is guaranteed strictly positive and requires no `abs(...)`, whereas `placed[r] - col` can be negative and *must* be wrapped in `abs(...)`. Using `placed[r] - col == row - r` without `abs` checks only one diagonal direction and overcounts invalid boards.

</div>

## Approach 1: Collect All Boards and Return the Count

Running N-Queens I and returning `solutions.size` is correct, but it allocates $O(n^2)$ board strings for every valid configuration unnecessarily.

## Approach 2: Count at the Base Case (Optimal)

```kotlin
class NQueen_II {
    /**
     * @param n board size
     * @return  number of solutions
     */
    fun totalNQueens(n: Int): Int {
        val placed = IntArray(n) { -1 }
        var solutionCount = 0

        fun isSafe(row: Int, col: Int): Boolean {
            for (r in 0 until row) {
                if (placed[r] == col ||
                    abs(placed[r] - col) == row - r) return false
            }
            return true
        }

        fun backtrack(row: Int) {
            if (row == n) {
                solutionCount++
                return
            }

            for (col in 0 until n) {
                if (isSafe(row, col)) {
                    placed[row] = col
                    backtrack(row + 1)
                    placed[row] = -1
                }
            }
        }

        backtrack(0)
        return solutionCount
    }
}
```

```java
public class NQueensII {
    private int count = 0;

    private boolean safe(int[] placed, int row, int col) {
        for (int r = 0; r < row; r++) {
            if (placed[r] == col || Math.abs(placed[r] - col) == row - r) return false;
        }
        return true;
    }

    private void backtrack(int[] placed, int n, int row) {
        if (row == n) { count++; return; }

        for (int col = 0; col < n; col++) {
            if (safe(placed, row, col)) {
                placed[row] = col;
                backtrack(placed, n, row + 1);
            }
        }
    }

    /**
     * @param n board size
     * @return  number of solutions
     */
    public int totalNQueens(int n) {
        count = 0;
        backtrack(new int[n], n, 0);
        return count;
    }
}
```

```cpp
#include <vector>
#include <cmath>

class NQueensII {
    int count = 0;

    bool safe(std::vector<int>& placed, int row, int col) {
        for (int r = 0; r < row; r++) {
            if (placed[r] == col || std::abs(placed[r] - col) == row - r) return false;
        }
        return true;
    }

    void backtrack(std::vector<int>& placed, int n, int row) {
        if (row == n) { count++; return; }

        for (int col = 0; col < n; col++) {
            if (safe(placed, row, col)) {
                placed[row] = col;
                backtrack(placed, n, row + 1);
            }
        }
    }

public:
    /**
     * @param n board size
     * @return  number of solutions
     */
    int totalNQueens(int n) {
        count = 0;
        std::vector<int> placed(n, -1);
        backtrack(placed, n, 0);
        return count;
    }
};
```

```python
def total_n_queens(n: int) -> int:
    """
    @param n: board size
    @return:  number of solutions
    """
    placed = [-1] * n
    count = 0

    def safe(row: int, col: int) -> bool:
        for r in range(row):
            if placed[r] == col or abs(placed[r] - col) == row - r:
                return False
        return True

    def backtrack(row: int) -> None:
        nonlocal count
        if row == n:
            count += 1
            return

        for col in range(n):
            if safe(row, col):
                placed[row] = col
                backtrack(row + 1)
                placed[row] = -1

    backtrack(0)
    return count
```

```rust
impl Solution {
    /// @param n board size
    /// @return  number of solutions
    pub fn total_n_queens(n: i32) -> i32 {
        let n = n as usize;
        let mut placed = vec![-1i32; n];
        let mut count = 0;

        fn safe(placed: &[i32], row: usize, col: i32) -> bool {
            (0..row).all(|r| placed[r] != col && (placed[r] - col).abs() != (row - r) as i32)
        }

        fn backtrack(placed: &mut [i32], n: usize, row: usize, count: &mut i32) {
            if row == n {
                *count += 1;
                return;
            }

            for col in 0..n as i32 {
                if safe(placed, row, col) {
                    placed[row] = col;
                    backtrack(placed, n, row + 1, count);
                }
            }
        }

        backtrack(&mut placed, n, 0, &mut count);
        count
    }
}
```

## Dry Run

**Input:** `n = 4`.

```
row 0: cols 0..3.  try 1 (safe).  row 1: col 3 safe (1,3) -> row 2: col 0? attacks (1,3) diag?
  (0,1) col 0 attacks? placed[0]=1, col 0: |1-0|=1 == row 2-0? no.  placed[1]=3 col 0: no.
  diag (1,3): |3-0|=3 == 1? no.  so col 0 safe at row 2? (0,1) diag: |1-0| = 1, row diff 2 -> no.
  ok (2,0).  row 3: no col safe -> backtrack...
  (known: n=4 has exactly 2 solutions) -> count reaches 2 ✓
```

## Complexity

**Time.** Worst-case factorial upper bound, substantially reduced by early pruning:

$$
T(n) = O(n!)
$$

**Space.** The column placement array and recursion stack:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **N-Queens** ([12.4](n-queens.md)): Returns all valid board configurations rather than only their count.
- **Follow-up question:** Why is no 2D board maintained in the search state? The row index is implicit in the recursion depth, `placed[r]` stores each queen's column, and diagonal conflicts are tested arithmetically. The board is an output format rather than search state.
