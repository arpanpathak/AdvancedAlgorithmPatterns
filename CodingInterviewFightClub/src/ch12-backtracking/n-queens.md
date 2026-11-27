# 12.4 N-Queens

> **Source:** [`src/main/kotlin/backtracking/NQueen.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/NQueen.kt)
> **Pattern:** row-by-row placement · **Core page**

## The Problem

Place `n` chess queens on an $n \times n$ chessboard so that no two queens attack each other: no two queens may share the same row, the same column, or either diagonal (main diagonal `row - col` or anti-diagonal `row + col`). Return all distinct valid board configurations in any order. Each configuration is represented as a list of `n` strings of length `n`, where `'Q'` marks a queen and `'.'` marks an empty square.

- Constraints: $1 \le n \le 9$.

## Examples

```
Input:  n = 4
Output: [[".Q..", "...Q", "Q...", "..Q."],
         ["..Q.", "Q...", "...Q", ".Q.."]]
Explanation: Two distinct 4x4 boards place 4 non-attacking queens:
             Board 1 places queens at (0, 1), (1, 3), (2, 0), (3, 2);
             Board 2 is its horizontal mirror at (0, 2), (1, 0), (2, 3), (3, 1).
             In both boards, no two queens share a row, column, or diagonal.
```

```
Input:  n = 1
Output: [["Q"]]
Explanation: On a 1x1 board, placing the single queen at (0, 0) yields 1 valid board.
```

<figure>
<img src="../figures/ch12_n_queens.svg" alt="N-Queens diagram"/>
</figure>

## Intuition: Row-by-Row Placement with Diagonal Checks

Walk through a $4 \times 4$ board ($n = 4$) one row at a time. Placing a queen at `(0, 0)` immediately blocks column `0` and the main diagonal `(1, 1), (2, 2), (3, 3)`, leaving `(1, 2)` as the first legal square in row `1`. After placing `(1, 2)`, every column `0..3` in row `2` lies on the same column or diagonal as either `(0, 0)` or `(1, 2)`, so the search hits a dead end at depth 2 and backtracks without ever inspecting row `3`. Trying `(0, 1)` instead leads cleanly through `(1, 3)`, `(2, 0)`, and `(3, 2)` to a complete solution.

By contrast, placing $n$ queens arbitrarily on an $n \times n$ board yields $\binom{n^2}{n}$ candidate boards (at $n = 8$, $\binom{64}{8} \approx 4.4 \times 10^9$ configurations). Even restricting candidates to the $n!$ column permutations still constructs thousands of diagonal-conflicting boards before filtering them out at depth $n$.

Two structural invariants collapse this search space dramatically, where `(row, col)` denotes the candidate square in the current row and `(prevRow, prevCol)` denotes an already-placed queen in an earlier row (`0 <= prevRow < row`):
1. **Row-uniqueness parameterization:** Because no two queens may share a row, every valid configuration places exactly one queen in each row `0..n - 1`. Assigning one column per row compresses the working board state from $O(n^2)$ to a 1D array `placed[row] = col`.
2. **Algebraic diagonal invariants:** Two squares `(prevRow, prevCol)` and `(row, col)` lie on the same `\` main diagonal if and only if $\text{prevRow} - \text{prevCol} = \text{row} - \text{col}$, and on the same `/` anti-diagonal if and only if $\text{prevRow} + \text{prevCol} = \text{row} + \text{col}$. Equivalently, both diagonals are tested together by:

$$
|\text{prevRow} - \text{row}| = |\text{prevCol} - \text{col}|
$$

In the algorithm, `isSafe(row, col)` checks `prevCol == col` and this absolute-difference equality against each earlier row `prevRow`, pruning attacking placements before descending to `dfs(row + 1)`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Row-by-row recursion enforces row uniqueness structurally, while column (`col`) and diagonal (`row - col`, `row + col`) invariants prune attacking placements before descending to `row + 1`. Formatting the 2D string board is deferred strictly to valid leaves (`row == n`), avoiding allocation overhead on pruned subtrees.

</div>

<figure>
<img src="../figures/ch12_n_queens_trace.svg" alt="N-Queens Diagonal Invariants and Early Row Pruning"/>
</figure>

For `n = 4`, the table below contrasts the pruned branch starting at `(0, 0)` with the valid solution starting at `(0, 1)`:

| Row | `placed` State | Candidate `(row, col)` | `d1 = r - c` | `d2 = r + c` | Safety Verdict |
|-----|----------------|------------------------|--------------|--------------|----------------|
| `0` | `[-1,-1,-1,-1]` | `(0, 0)` | `0` | `0` | Safe -> place `Q(0, 0)` |
| `1` | `[0,-1,-1,-1]` | `(1, 0), (1, 1)` | `1, 0` | `1, 2` | Blocked (col `0`, `d1 = 0`) |
| `1` | `[0,-1,-1,-1]` | `(1, 2)` | `-1` | `3` | Safe -> place `Q(1, 2)` |
| `2` | `[0,2,-1,-1]` | `(2, 0..3)` | all hit | all hit | Dead end -> backtrack to row `1` |
| `0` | `[-1,-1,-1,-1]` | `(0, 1)` | `-1` | `1` | Safe -> place `Q(0, 1)` |
| `1..3` | `[1,3,0,2]` | `(1,3), (2,0), (3,2)` | `-2, 2, 1` | `4, 2, 5` | All distinct -> record solution |

<div class="callout warn">
<span class="label">Undo trap</span>

In the set-based optimization (`NQueenOptimized.kt`), every placement inserts three keys (`c`, `r - c`, `r + c`) into `occupied`. Failing to remove all three keys upon backtracking leaves phantom attack lines active and eliminates valid solutions in later branches.

</div>

## Approach 1: Permutations with Post-Filtering

Every valid configuration is a permutation of column indices. Generating all $n!$ permutations and checking diagonals afterward takes $O(n! \cdot n)$ time and fails to prune conflicts early.

## Approach 2: Row-by-Row Backtracking with Attack Pruning (Optimal)

```kotlin
class NQueen {
    private lateinit var placed: IntArray          // placed[row] = column of the queen in row

    /**
     * @param n board size
     * @return  all n-queens configurations as string boards
     */
    fun solveNQueens(n: Int): List<List<String>> {
        val results = mutableListOf<List<String>>()
        placed = IntArray(n) { -1 }                // -1 = no queen placed in this row yet

        fun dfs(row: Int) {
            if (row == n) {                        // all rows placed: a complete solution
                val board = List(n) { CharArray(n) { '.' } }
                for (r in placed.indices) {
                    board[r][placed[r]] = 'Q'
                }
                results.add(board.map { it.joinToString("") })
                return
            }

            for (col in 0 until n) {
                if (isSafe(row, col)) {
                    placed[row] = col              // choose
                    dfs(row + 1)                   // explore
                    placed[row] = -1               // undo
                }
            }
        }

        dfs(0)
        return results
    }

    private fun isSafe(row: Int, col: Int): Boolean {
        for (prevRow in 0 until row) {
            val prevCol = placed[prevRow]
            if (prevCol == col ||                // same column
                Math.abs(prevRow - row) == Math.abs(prevCol - col)   // same diagonal
            ) {
                return false
            }
        }
        return true
    }
}
```

```java
import java.util.*;

public class NQueens {
    private int[] placed;                            // placed[row] = column

    /**
     * @param n board size
     * @return  all n-queens configurations as string boards
     */
    public List<List<String>> solveNQueens(int n) {
        List<List<String>> results = new ArrayList<>();
        placed = new int[n];
        Arrays.fill(placed, -1);
        dfs(0, n, results);
        return results;
    }

    private void dfs(int row, int n, List<List<String>> results) {
        if (row == n) {                              // all rows placed: a complete solution
            char[][] board = new char[n][n];

            for (char[] r : board) Arrays.fill(r, '.');
            for (int r = 0; r < n; r++) board[r][placed[r]] = 'Q';

            List<String> config = new ArrayList<>();

            for (char[] r : board) config.add(new String(r));
            results.add(config);
            return;
        }

        for (int col = 0; col < n; col++) {
            if (isSafe(row, col)) {
                placed[row] = col;                   // choose
                dfs(row + 1, n, results);            // explore
                placed[row] = -1;                    // undo
            }
        }
    }

    private boolean isSafe(int row, int col) {
        for (int prevRow = 0; prevRow < row; prevRow++) {
            if (placed[prevRow] == col ||
                Math.abs(prevRow - row) == Math.abs(placed[prevRow] - col)) {
                return false;
            }
        }

        return true;
    }
}
```

```cpp
#include <cmath>
#include <string>
#include <vector>

class NQueens {
    std::vector<int> placed;                         // placed[row] = column

    bool isSafe(int row, int col) {
        for (int prev = 0; prev < row; prev++) {
            if (placed[prev] == col ||
                std::abs(prev - row) == std::abs(placed[prev] - col)) {
                return false;
            }
        }

        return true;
    }

    void dfs(int row, int n, std::vector<std::vector<std::string>>& results) {
        if (row == n) {                              // all rows placed: a complete solution
            std::vector<std::string> board(n, std::string(n, '.'));

            for (int r = 0; r < n; r++) board[r][placed[r]] = 'Q';
            results.push_back(board);
            return;
        }

        for (int col = 0; col < n; col++) {
            if (isSafe(row, col)) {
                placed[row] = col;                   // choose
                dfs(row + 1, n, results);            // explore
                placed[row] = -1;                    // undo
            }
        }
    }

public:
    /**
     * @param n board size
     * @return  all n-queens configurations as string boards
     */
    std::vector<std::vector<std::string>> solveNQueens(int n) {
        placed.assign(n, -1);
        std::vector<std::vector<std::string>> results;
        dfs(0, n, results);
        return results;
    }
};
```

```python
def solve_n_queens(n: int) -> list[list[str]]:
    """
    @param n: board size
    @return:  all n-queens configurations as string boards
    """
    placed = [-1] * n                        # placed[row] = column
    results = []

    def is_safe(row: int, col: int) -> bool:
        for prev in range(row):
            if placed[prev] == col or abs(prev - row) == abs(placed[prev] - col):
                return False

        return True

    def dfs(row: int) -> None:
        if row == n:                         # all rows placed: a complete solution
            board = ["." * col + "Q" + "." * (n - col - 1) for col in placed]
            results.append(board)
            return

        for col in range(n):
            if is_safe(row, col):
                placed[row] = col            # choose
                dfs(row + 1)                 # explore
                placed[row] = -1             # undo

    dfs(0)
    return results
```

```rust
impl Solution {
    /// @param n board size
    /// @return  all n-queens configurations as string boards
    pub fn solve_n_queens(n: i32) -> Vec<Vec<String>> {
        let n = n as usize;
        let mut placed = vec![usize::MAX; n];
        let mut results = Vec::new();

        fn is_safe(row: usize, col: usize, placed: &[usize]) -> bool {
            (0..row).all(|prev| placed[prev] != col && prev.abs_diff(row) != placed[prev].abs_diff(col))
        }

        fn dfs(row: usize, n: usize, placed: &mut [usize], results: &mut Vec<Vec<String>>) {
            if row == n {
                let board = placed
                    .iter()
                    .map(|&c| {
                        let mut s = vec!['.'; n];
                        s[c] = 'Q';
                        s.into_iter().collect()
                    })
                    .collect();
                results.push(board);
                return;
            }

            for col in 0..n {
                if is_safe(row, col, placed) {
                    placed[row] = col;
                    dfs(row + 1, n, placed, results);
                    placed[row] = usize::MAX;
                }
            }
        }

        dfs(0, n, &mut placed, &mut results);
        results
    }
}
```

> **Sources:** [`src/main/kotlin/backtracking/NQueen.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/NQueen.kt) · `NQueenOptimized.kt` · `NQueen_II.kt` · `array/backtracking/NQueen.kt`
> **Pattern:** Implementation variants of the N-Queens constraint formulation

### Implementation Variants

| File | Idea | Distinguishing Property |
|---|---|---|
| `NQueen.kt` | Column array with `isSafe` loop | Canonical formulation documented above |
| `NQueenOptimized.kt` | Hash set of occupied columns and diagonals | $O(1)$ safety checks without scanning previous rows |
| `NQueen_II.kt` | Count-only recursion | Omits board construction; tracks only occupied sets |
| `array/backtracking/NQueen.kt` | Row-based board backtracking | Equivalent algorithm in the array backtracking directory |

### Set-Based Optimization (`NQueenOptimized.kt`)

Safety verification reduces to three set lookups using keys `"c$col"`, `"d${row - col}"`, and `"a${row + col}"`, because a queen attacks along constant column `col`, constant main diagonal `row - col`, and constant anti-diagonal `row + col`:

```kotlin
fun solveNQueens(n: Int): List<List<String>> {
    val results = mutableListOf<List<String>>()
    val board = Array(n) { CharArray(n) { '.' } }
    val occupied = mutableSetOf<String>()

    fun isSafe(r: Int, c: Int) =
        listOf("c$c", "d${r - c}", "a${r + c}").none { it in occupied }

    fun toggleQueen(r: Int, c: Int, remove: Boolean = false) {
        val keys = listOf("c$c", "d${r - c}", "a${r + c}")
        when (remove) {
            true -> occupied.removeAll(keys)
            else -> occupied.addAll(keys)
        }
    }

    fun backtrack(r: Int) {
        if (r == n) {
            results.add(board.map { String(it) })
            return
        }

        for (c in 0 until n) {
            if (isSafe(r, c)) {
                board[r][c] = 'Q'
                toggleQueen(r, c, remove = false)

                backtrack(r + 1)

                board[r][c] = '.'
                toggleQueen(r, c, remove = true)     // undo
            }
        }
    }

    backtrack(0)
    return results
}
```

**Design properties:**

- **Constant-time checks:** `isSafe` performs three hash-set lookups ($O(1)$ per candidate cell) instead of scanning up to $n$ prior rows.
- **Algebraic diagonal encoding:** `r - c` is invariant along every `\` diagonal, and `r + c` is invariant along every `/` diagonal.
- **Symmetric state update:** `toggleQueen(r, c, remove)` encapsulates both placement and restoration under a single signature, reflecting the undo contract from [12.0](../ch12-backtracking/pattern-primer.md).
- **Implicit row uniqueness:** Because `backtrack(r)` places exactly one queen at depth `r`, no row-occupancy structure is needed.

### Count-Only Variant (`NQueen_II.kt`)

When only the total number of valid configurations is required, the board array can be omitted altogether in favor of three integer sets:

```kotlin
// sketch of the count-only shape (NQueen_II.kt)
fun totalNQueens(n: Int): Int {
    var count = 0
    val cols = mutableSetOf<Int>()
    val diag1 = mutableSetOf<Int>()   // r - c
    val diag2 = mutableSetOf<Int>()   // r + c

    fun backtrack(r: Int) {
        if (r == n) { count++; return }
        for (c in 0 until n) {
            if (c !in cols && (r - c) !in diag1 && (r + c) !in diag2) {
                cols.add(c); diag1.add(r - c); diag2.add(r + c)
                backtrack(r + 1)
                cols.remove(c); diag1.remove(r - c); diag2.remove(r + c)
            }
        }
    }

    backtrack(0)
    return count
}
```

This formulation preserves $O(1)$ constraint checks while removing board allocation entirely.

### Dry Run (Set-Based Variant)

**Input:** `n = 4`.

```
backtrack(0): c=0: safe? yes.  place Q(0,0).  keys: c0, d0, a0.
  backtrack(1): c=0,1: blocked (c0/d0/a0...).  c=2: d(1-2)=-1, a(1+2)=3 free -> place Q(1,2).
    backtrack(2): all cols blocked by row-0/row-1 queens -> dead end.  undo.
    c=3: d(1-3)=-2, a(1+3)=4 free -> place Q(1,3).
      backtrack(2): c=1: d(2-1)=1, a(2+1)=3 free -> place Q(2,1).
        backtrack(3): c=3: d(3-3)=0 blocked.  c=0? a(3)=3 blocked... c=2? d(1) blocked.  dead end.
        undo Q(2,1).
      c=3 for row 2: d(2-3)=-1, a(5) — place Q(2,3)? then row 3 has no free col.  dead end.
    undo Q(1,3).  undo Q(0,0).
  c=1: place Q(0,1).  -> eventually the symmetric solution [[.Q..],[...Q],[Q...],[..Q.]]
  ...

Output: 2 solutions for n = 4 ✓
```

After placing `Q(0, 0)`, every cell satisfying `c = 0`, `r - c = 0`, or `r + c = 0` is blocked, matching the queen's attack lines. The first legal column in row 1 is column 2 (`d = -1, a = 3`), and search proceeds recursively from that state.

## Dry Run (Column-Array Variant)

**Input:** `n = 4`.

```
placed = [-1,-1,-1,-1]
dfs(0):
  col 0: isSafe(0,0) true -> placed=[0,-1,-1,-1]
    dfs(1):
      col 0: same column as row 0 -> no.  col 1: |0-1|==|0-1| diagonal -> no.
      col 2: safe -> placed=[0,2,-1,-1]
        dfs(2):
          col 0: column/diagonal vs row0 -> no.  col 1: diagonal with row1 -> no.
          col 2: column -> no.  col 3: safe -> placed=[0,2,3,-1]
            dfs(3):
              col 0..2: attacked.  col 3: column -> no.  no safe column -> return
            undo -> placed=[0,2,-1,-1]
          ...
          no safe column at row 2 either (with col 2 at row 1) -> return
      col 3: safe -> placed=[0,3,-1,-1]
        dfs(2):
          col 0: |1-2| vs |3-0|? 1 vs 3 no; column 0 vs 3? no.  diagonal with row1? |1-2|=1, |3-0|=3 no.
                 wait: prev row 1 has col 3; row 2 col 0: |1-2|=1, |3-0|=3 -> not same diagonal.  col 0 != 3.
                 vs row 0 col 0: same column -> ATTACK.  no.
          col 1: vs row0 col0: |0-2|=2, |0-1|=1 no; column 1 vs 0 no.  vs row1 col3: |1-2|=1, |3-1|=2 no; column no.
                 safe -> placed=[0,3,1,-1]
            dfs(3):
              col 0: column vs row0 -> no.  col 1: column vs row2 -> no.
              col 2: vs row1 col3: |1-3|=2, |3-2|=1 no; vs row2 col1: |2-3|=1, |1-2|=1 -> DIAGONAL -> no.
              col 3: column vs row1 -> no.  no safe -> return
          col 2: vs row0 col0: |0-2|=2,|0-2|=2 -> diagonal -> no.
          col 3: column vs row1 -> no.
          ... dead end
  col 1: isSafe(0,1) true -> ... (the mirror configuration)
  col 2, col 3: (the other two solutions' starts)
Total: 2 solutions for n=4 ✓
```

The trace illustrates how conflicts prune infeasible branches early: partial placements such as `[0, 2, ...]` terminate within two rows of the conflict without reaching full depth. Resetting `placed[row] = -1` restores clean state before trying subsequent columns.

## Complexity

Let $n$ denote the board dimension (and number of queens).

**Time.** Worst-case upper bound of $O(n!)$ placements, substantially reduced by early diagonal and column pruning:

$$
T(n) = O(n!) \quad \text{effectively far less}
$$

Physically, row `0` has at most $n$ column choices, row `1` has at most $n - 1$ non-colliding columns, and diagonal pruning eliminates most subtrees long before reaching depth $n$.

**Space.** The `placed` array ($O(n)$) plus output board storage:

$$
S(n) = O(n \cdot n!)
$$

Excluding the returned output list of $n \times n$ string boards, auxiliary memory for `placed` (or the occupied sets) and the recursion stack is $O(n)$.

## Variants and Follow-Ups

- **N-Queens II** ([12.13](n-queens-ii.md)): Counts valid configurations without constructing output boards.
- **N-Queens Optimized** ([`src/main/kotlin/backtracking/NQueenOptimized.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/NQueenOptimized.kt)): Replaces the $O(n)$ `isSafe` scan with column, main-diagonal, and anti-diagonal occupancy sets for $O(1)$ conflict tests.
- **Sudoku Solver** ([12.7](sudoku-solver.md)): Applies the same placement-and-pruning framework to a $9 \times 9$ grid with digit validity constraints.
- **Follow-up question:** Why is placing one queen per row valid without loss of generality? Because no two queens may share a row, every valid $n$-queens configuration must place exactly one queen in each of the $n$ rows. Parameterizing recursion by row reduces the search space to choosing a valid column per row.
