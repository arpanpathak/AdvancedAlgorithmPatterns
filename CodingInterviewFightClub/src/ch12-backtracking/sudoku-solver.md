# 12.7 Sudoku Solver

> **Source:** [`src/main/kotlin/backtracking/SudokuSolver.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/SudokuSolver.kt)
> **Pattern:** cell-by-cell with validity · **Core page**

## The Problem

Fill the empty cells (`'.'`) of a $9 \times 9$ Sudoku board of characters so that every row, every column, and every $3 \times 3$ sub-box (partitioning the $9 \times 9$ grid into nine disjoint $3 \times 3$ blocks) contains each digit `'1'` through `'9'` exactly once. Pre-filled digit cells must remain unchanged. The input is guaranteed to have a unique valid solution and must be solved **in place**.

- Constraints: fixed $9 \times 9$ board; each cell is `'1'..'9'` or `'.'`; exactly one valid solution.

## Examples

```
Input:  board = [["5","3",".",".","7",".",".",".","."],
                 ["6",".",".","1","9","5",".",".","."],
                 [".","9","8",".",".",".",".","6","."],
                 ["8",".",".",".","6",".",".",".","3"],
                 ["4",".",".","8",".","3",".",".","1"],
                 ["7",".",".",".","2",".",".",".","6"],
                 [".","6",".",".",".",".","2","8","."],
                 [".",".",".","4","1","9",".",".","5"],
                 [".",".",".",".","8",".",".","7","9"]]
Output: board = [["5","3","4","6","7","8","9","1","2"],
                 ["6","7","2","1","9","5","3","4","8"],
                 ["1","9","8","3","4","2","5","6","7"],
                 ["8","5","9","7","6","1","4","2","3"],
                 ["4","2","6","8","5","3","7","9","1"],
                 ["7","1","3","9","2","4","8","5","6"],
                 ["9","6","1","5","3","7","2","8","4"],
                 ["2","8","7","4","1","9","6","3","5"],
                 ["3","4","5","2","8","6","1","7","9"]]
Explanation: Every empty '.' is replaced by a digit in '1'..'9' such that all 9 rows,
             all 9 columns, and all nine 3x3 sub-boxes contain each digit 1..9 once.
             For instance, cell (0, 2) must be '4' because the top-left box already has
             {3, 5, 6, 8, 9}, row 0 has {7}, and subsequent deductions force (1, 1)='7',
             (1, 2)='2', and (2, 0)='1'.
```

```
Input:  Same solved board as above, except board[0][0] = "." and board[8][8] = "."
Output: board[0][0] = "5" and board[8][8] = "9" (all other cells unchanged)
Explanation: Row 0, column 0, and the top-left 3x3 box are each missing only '5', so
             board[0][0] is forced to '5'. Similarly, row 8, column 8, and the
             bottom-right 3x3 box are each missing only '9', forcing board[8][8] = '9'
             with zero backtracking.
```

<figure>
<img src="../figures/ch12_sudoku_solver.svg" alt="Sudoku Solver diagram"/>
</figure>

## Intuition: Row-Major Cell Assignment with Constraint Pruning

Trace the top-left $3 \times 3$ box (`5 3 . / 6 . . / . 9 8`) in row-major order. The first empty cell is `(0, 2)`: trying `'1'` finds no conflict in row `0`, column `2`, or the top-left box, so the solver writes `'1'` into `board[0][2]` and recurses to fill the remaining cells. When a deeper empty cell later exhausts `'1'..'9'` without a legal placement, `solve` returns `false`, unwinding to `(0, 2)` where `board[0][2]` is reset to `'.'` before trying `'2'` and `'4'`. Once the unique solution fills the final empty cell, `solve` returns `true` and unwinds without undoing any placement.

By contrast, assigning digits `'1'` through `'9'` to all $k$ empty cells before validating the completed grid examines $9^k$ boards (up to $9^{81}$), which is computationally intractable. Even checking only row and column uniqueness leaves $3 \times 3$ sub-box collisions undetected until deep in the search tree.

The structural invariant that makes Sudoku tractable is **online peer-constraint pruning coupled with an asymmetric single-solution undo contract**. Every cell `(row, col)` belongs to three 9-cell peer groups: row `row`, column `col`, and the $3 \times 3$ sub-box anchored at `(3 * (row / 3), 3 * (col / 3))`. A single loop index `i` from `0` to `8` inspects all 27 peer positions simultaneously via:

```
boxRow = 3 * (row / 3) + i / 3
boxCol = 3 * (col / 3) + i % 3
```

In `isValid`, integer division `3 * (row / 3)` and `3 * (col / 3)` snap to the top-left corner of the $3 \times 3$ sub-box, while `i / 3` (row offset `0..2`) and `i % 3` (column offset `0..2`) sweep all nine cells of that box in the same loop that checks row `row` and column `col`, pruning conflicting digits before recursing.

<div class="callout keyidea">
<span class="label">Key idea</span>

Unlike "enumerate all" backtracking ([12.1](subsets.md)), Sudoku requires finding a *single* guaranteed solution in place. Consequently, the undo contract is asymmetric: returning `true` unwinds the call stack immediately *without* clearing cells so the solved board persists, whereas returning `false` restores `board[row][col] = '.'` before trying the next candidate digit.

</div>

<figure>
<img src="../figures/ch12_sudoku_solver_trace.svg" alt="Sudoku Solver 3x3 Box Indexing and Dead-End State Restoration"/>
</figure>

```
solve():
    find the next empty cell (row, col)          # scan row-major
    if none: return true                         # board complete
    for ch in '1'..'9':
        if isValid(board, row, col, ch):         # not in row/col/box
            board[row][col] = ch                 # choose
            if solve(): return true              # explore: keep solved board
            board[row][col] = '.'                # undo (the backtrack)
    return false                                 # no digit works here: dead end
```

Tracing the top-left $3 \times 3$ box (`5 3 . / 6 . . / . 9 8`) illustrates why local validity does not guarantee global solvability and why rollback is mandatory:

| Step | Target Cell | Candidate `ch` | Peer Check (`isValid`) | Action Taken | Board Effect |
|------|-------------|----------------|------------------------|--------------|--------------|
| 1 | `(0, 2)` | `'1'` | Row/Col/Box clear | Place `'1'`, recurse | `board[0][2] = '1'` |
| 2 | `(2, 0)` | `'1'` | Box `(0,0)` has `'1'` | Rejected immediately | unchanged |
| 3 | Deeper cell | `'1'..'9'` | All 9 digits conflict | Return `false` | unwinds to `(0, 2)` |
| 4 | `(0, 2)` | (rollback) | Subtree failed | Undo assignment | `board[0][2] = '.'` |
| 5 | `(0, 2)` | `'4'` | Row/Col/Box clear | Place `'4'`, recurse | leads to unique solution |

<div class="callout warn">
<span class="label">Control-flow trap</span>

If no digit `'1'..'9'` succeeds for the current empty cell `(row, col)`, `solve()` must immediately `return false` rather than continuing the outer `(row, col)` scan loop. Advancing to later empty cells while leaving `(row, col)` equal to `'.'` would produce a partially unfilled board and falsely report `true`.

</div>

## Approach 1: Unpruned Brute Force ($9^{81}$)

Exhaustively filling all empty cells before checking board validity examines up to $9^{81}$ configurations, which is computationally intractable. Immediate constraint pruning at every placement reduces the search space to practical sizes.

## Approach 2: Backtracking with Row, Column, and Box Validity (Optimal)

```kotlin
class SudokuSolver {
    /**
     * @param board 9x9 Sudoku board, '.' for empty cells; solved in place
     */
    fun solveSudoku(board: Array<CharArray>) {
        solve(board)
    }

    private fun solve(board: Array<CharArray>): Boolean {
        for (row in 0..8) {
            for (col in 0..8) {
                if (board[row][col] == '.') {                // an empty cell
                    for (ch in '1'..'9') {
                        if (isValid(board, row, col, ch)) {
                            board[row][col] = ch             // choose
                            if (solve(board)) return true    // this digit led to a solution
                            board[row][col] = '.'            // undo (the backtrack)
                        }
                    }
                    return false                             // no digit works here: dead end
                }
            }
        }
        return true                                          // no empty cells: solved
    }

    private fun isValid(board: Array<CharArray>, row: Int, col: Int, ch: Char): Boolean {
        for (i in 0..8) {
            if (board[row][i] == ch || board[i][col] == ch) return false     // row & column
            val boxRow = 3 * (row / 3) + i / 3               // walk the 3x3 box
            val boxCol = 3 * (col / 3) + i % 3
            if (board[boxRow][boxCol] == ch) return false
        }
        return true
    }
}
```

```java
public class SudokuSolver {
    /**
     * @param board 9x9 Sudoku board, '.' for empty cells; solved in place
     */
    public void solveSudoku(char[][] board) {
        solve(board);
    }

    private boolean solve(char[][] board) {
        for (int row = 0; row < 9; row++) {
            for (int col = 0; col < 9; col++) {
                if (board[row][col] == '.') {                // an empty cell
                    for (char ch = '1'; ch <= '9'; ch++) {
                        if (isValid(board, row, col, ch)) {
                            board[row][col] = ch;            // choose
                            if (solve(board)) return true;   // this digit led to a solution
                            board[row][col] = '.';           // undo (the backtrack)
                        }
                    }

                    return false;                            // no digit works here: dead end
                }
            }
        }

        return true;                                         // no empty cells: solved
    }

    private boolean isValid(char[][] board, int row, int col, char ch) {
        for (int i = 0; i < 9; i++) {
            if (board[row][i] == ch || board[i][col] == ch) return false;   // row & column
            int boxRow = 3 * (row / 3) + i / 3;              // walk the 3x3 box
            int boxCol = 3 * (col / 3) + i % 3;
            if (board[boxRow][boxCol] == ch) return false;
        }

        return true;
    }
}
```

```cpp
#include <vector>

class SudokuSolver {
    bool isValid(std::vector<std::vector<char>>& board, int row, int col, char ch) {
        for (int i = 0; i < 9; i++) {
            if (board[row][i] == ch || board[i][col] == ch) return false;   // row & column
            int boxRow = 3 * (row / 3) + i / 3;              // walk the 3x3 box
            int boxCol = 3 * (col / 3) + i % 3;
            if (board[boxRow][boxCol] == ch) return false;
        }

        return true;
    }

    bool solve(std::vector<std::vector<char>>& board) {
        for (int row = 0; row < 9; row++) {
            for (int col = 0; col < 9; col++) {
                if (board[row][col] == '.') {                // an empty cell
                    for (char ch = '1'; ch <= '9'; ch++) {
                        if (isValid(board, row, col, ch)) {
                            board[row][col] = ch;            // choose
                            if (solve(board)) return true;   // this digit led to a solution
                            board[row][col] = '.';           // undo (the backtrack)
                        }
                    }

                    return false;                            // no digit works here: dead end
                }
            }
        }

        return true;                                         // no empty cells: solved
    }

public:
    /**
     * @param board 9x9 Sudoku board, '.' for empty cells; solved in place
     */
    void solveSudoku(std::vector<std::vector<char>>& board) {
        solve(board);
    }
};
```

```python
def solve_sudoku(board: list[list[str]]) -> None:
    """
    @param board: 9x9 Sudoku board, '.' for empty cells; solved in place
    """
    def is_valid(row: int, col: int, ch: str) -> bool:
        for i in range(9):
            if board[row][i] == ch or board[i][col] == ch:
                return False                       # row & column
            br, bc = 3 * (row // 3) + i // 3, 3 * (col // 3) + i % 3
            if board[br][bc] == ch:
                return False                       # the 3x3 box

        return True

    def solve() -> bool:
        for row in range(9):
            for col in range(9):
                if board[row][col] == ".":         # an empty cell
                    for ch in "123456789":
                        if is_valid(row, col, ch):
                            board[row][col] = ch   # choose
                            if solve():
                                return True        # this digit led to a solution
                            board[row][col] = "."  # undo (the backtrack)

                    return False                   # no digit works here: dead end

        return True                                # no empty cells: solved

    solve()
```

```rust
impl Solution {
    /// @param board 9x9 Sudoku board, '.' for empty cells; solved in place
    pub fn solve_sudoku(board: &mut Vec<Vec<char>>) {
        fn is_valid(board: &Vec<Vec<char>>, row: usize, col: usize, ch: char) -> bool {
            for i in 0..9 {
                if board[row][i] == ch || board[i][col] == ch { return false; }  // row & column
                let (br, bc) = (3 * (row / 3) + i / 3, 3 * (col / 3) + i % 3);
                if board[br][bc] == ch { return false; }          // the 3x3 box
            }

            true
        }

        fn solve(board: &mut Vec<Vec<char>>) -> bool {
            for row in 0..9 {
                for col in 0..9 {
                    if board[row][col] == '.' {                   // an empty cell
                        for ch in '1'..='9' {
                            if is_valid(board, row, col, ch) {
                                board[row][col] = ch;             // choose
                                if solve(board) { return true; }  // this digit led to a solution
                                board[row][col] = '.';            // undo (the backtrack)
                            }
                        }

                        return false;                             // no digit works here: dead end
                    }
                }
            }
            true                                                  // no empty cells: solved
        }

        solve(board);
    }
}
```

## Dry run

**Input:** the classic puzzle's first three cells: `5 3 . / 6 . . / . 9 8`.

```
solve():
  (0,0)='5' filled. (0,1)='3' filled. (0,2)='.':
    try '1': row has 5,3 no; col: board[0..8][2] = . . . no 1; box (0..2,0..2) = 5,3,. no 1.
             valid -> place '1'.  recurse:
      (0,3)='7' ... fills a few more, then:
      (2,0)='.': try '1': column 0 has 5,6 -> no 1... but wait, box (0..2,0..2) now has '1' at (0,2)!
                 -> is '1' valid at (2,0)? column 0: 5,6 -> no conflict; box contains '1' at (0,2) -> INVALID.
             try '2': ... eventually one digit works.
      ...
      eventually a later cell finds NO valid digit -> return false up the stack:
      (0,2) receives false -> undo: place '.', try '2':
             valid -> place '2'.  recurse... (the real solution path)
  ...
  (8,8) filled -> no empty cells -> return true (propagates up)
```

The decisive backtracking step occurs when `'1'` at `(0, 2)` satisfies local constraints, leads the search into a dead end deeper in the puzzle, is undone back to `'.'`, and is replaced by `'2'`. Without this restoration step, the invalid placement would persist and cause the solver to fail.

## Complexity

Let $k$ denote the number of initially empty cells on the $9 \times 9$ board ($k \le 81$).

**Time.** With $k$ empty cells ($k \le 81$), the worst-case upper bound is $O(9^k)$, though row, column, and box pruning renders standard puzzles very fast in practice:

$$
T(k) = O(9^k) \text{ worst case, far less in practice}
$$

Each of the $k$ empty cells branches on up to 9 candidate digits, while `isValid` prunes every conflicting digit in constant time (one 9-iteration loop) before descending.

**Space.** The recursion stack depth is bounded by the number of empty cells (at most 81) on a fixed-size board:

$$
S = O(81) = O(1)
$$

Because `board` is mutated in place and restored on dead ends, no auxiliary heap memory is allocated beyond the constant-depth call stack.

## Variants and Follow-Ups

Several related problems share this constraint-satisfaction architecture. **Sudoku Solver (Set-Based)** ([`src/main/kotlin/backtracking/SudokuSolverSet.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/SudokuSolverSet.kt)) precomputes row, column, and box membership sets (or bitmasks) mirroring [10.4](../ch10-hash-tables/valid-sudoku.md), reducing `isValid` to $O(1)$ lookup at the cost of updating the sets during both choose and undo steps. **Valid Sudoku** ([10.4](../ch10-hash-tables/valid-sudoku.md)) represents the verification counterpart of the exact same constraint rules. **N-Queens** ([12.4](n-queens.md)) applies the same placement-and-pruning backtracking skeleton on an $n \times n$ board using diagonal and column safety predicates in place of `isValid`.

The asymmetry between the success path and the failure path is a defining characteristic of single-solution backtracking. Because the puzzle has a unique valid completion, propagating `return true` upward skips the undo step so that the in-place `board` retains the solved state, whereas returning `false` triggers `board[row][col] = '.'` to clean up dead-end assignments.
