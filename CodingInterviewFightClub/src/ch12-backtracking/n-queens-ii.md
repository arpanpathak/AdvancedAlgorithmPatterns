# 12.13 N-Queens II

> **Source**: [`src/main/kotlin/backtracking/NQueen_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/NQueen_II.kt)
> **Pattern**: count-only backtracking · **Core page**

## The Problem

The $n$-queens puzzle places `n` chess queens on an $n \times n$ chessboard so that no two queens attack each other. A queen attacks every square sharing its row, its column, or either of its two diagonals (main diagonal `row - col` and anti-diagonal `row + col`). Given a positive integer `n`, return the total number of distinct valid placements of `n` queens. Two placements are distinct if at least one square contains a queen in one placement and is empty in the other; rotations and reflections are counted separately.

- Constraints: $1 \le n \le 9$.

## Examples

```
Input:  n = 4
Output: 2
Explanation: On a 4x4 board, exactly 2 valid placements exist: queens at columns
             [1, 3, 0, 2] (squares (0,1), (1,3), (2,0), (3,2)) and its mirror
             [2, 0, 3, 1] (squares (0,2), (1,0), (2,3), (3,1)).
```

```
Input:  n = 1
Output: 1
Explanation: On a 1x1 board, placing the single queen at (0, 0) causes no conflicts,
             yielding 1 solution. (By contrast, n = 2 and n = 3 return 0 because every
             placement forces at least two queens onto a shared row, column, or diagonal.)
```

<figure>
<img src="../figures/ch12_n_queens_ii.svg" alt="N-Queens II diagram"/>
</figure>

## Intuition: Count Solutions Without Materializing Boards

Trace `n = 4` using only a 4-element integer array `placed = [-1, -1, -1, -1]`, where `placed[row]` stores the column chosen in `row`. Placing queens at `(0, 1)`, `(1, 3)`, `(2, 0)`, and `(3, 2)` fills `placed = [1, 3, 0, 2]`, hits `row == 4`, and increments `solutionCount` from `0` to `1` without allocating a single string or 2D character grid. Backtracking and discovering `[2, 0, 3, 1]` increments `solutionCount` to `2`, while all extensions of `(0, 0)` and `(0, 3)` prune at row 2.

By contrast, reusing the full board-enumerating solver from [12.4](n-queens.md) and returning `solutions.size` allocates $O(n^2)$ character buffers and string lists at every valid leaf, even though the caller requests only a single integer count. For $n = 9$, that baseline constructs 352 full $9 \times 9$ string boards that are immediately discarded.

The structural invariant that keeps auxiliary memory strictly $O(n)$ is **implicit board compression**: because every valid $n$-queens configuration places exactly one queen per row, the entire board state is encoded by `placed[row] = col`. At depth `row`, testing a candidate column `col` against every earlier row `r` ($0 \le r < \text{row}$) verifies both column uniqueness (`placed[r] != col`) and diagonal safety:

$$
|\text{placed}[r] - \text{col}| \ne \text{row} - r
$$

In the algorithm, `isSafe(row, col)` scans `r in 0 until row` using this check to prune conflicting columns before recursing to `backtrack(row + 1)`, and reaching `row == n` increments `solutionCount` in $O(1)$ time with zero heap allocations.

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

Let $n$ denote the board dimension (and number of queens).

**Time.** Worst-case factorial upper bound, substantially reduced by early pruning:

$$
T(n) = O(n!)
$$

Each row `0..n - 1` restricts candidate columns to those unoccupied by earlier rows, and diagonal pruning discards most partial placements before reaching depth $n$.

**Space.** The column placement array and recursion stack:

$$
S(n) = O(n)
$$

Because no 2D board is ever materialized, total memory consists solely of the length-$n$ `placed` array and up to $n$ active call frames.

## Variants and Follow-Ups

- **N-Queens** ([12.4](n-queens.md)): Returns all valid board configurations rather than only their count.
- **Follow-up question:** Why is no 2D board maintained in the search state? The row index is implicit in the recursion depth, `placed[r]` stores each queen's column, and diagonal conflicts are tested arithmetically. The board is an output format rather than search state.
