# 10.4 Valid Sudoku

> **Source:** [`src/main/kotlin/array/hashtable/ValidSudoku.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/ValidSudoku.kt)
> **Pattern:** per-row/col/box sets · **Core page**

## The Problem

Determine whether a $9 \times 9$ Sudoku board is **valid**: each row, each column, and each of the nine $3 \times 3$ sub-boxes must contain the digits `1` to `9` with **no duplicates**. Empty cells (`'.'`) are ignored, and the board does not need to be solvable.

- Constraints: fixed $9 \times 9$ board.

## Examples

```
Example 1
Input:  board = [["5","3",".",".","7",".",".",".","."],
                 ["6",".",".","1","9","5",".",".","."],
                 [".","9","8",".",".",".",".","6","."],
                 ["8",".",".",".","6",".",".",".","3"],
                 ["4",".",".","8",".","3",".",".","1"],
                 ["7",".",".",".","2",".",".",".","6"],
                 [".","6",".",".",".",".","2","8","."],
                 [".",".",".","4","1","9",".",".","5"],
                 [".",".",".",".","8",".",".","7","9"]]
Output: true
Explanation:
  Every filled digit in rows 0..8, columns 0..8, and all nine 3 x 3 sub-boxes
  appears at most once; empty '.' cells are ignored, so the board is valid.

Example 2
Input:  board = [["8","3",".",".","7",".",".",".","."],
                 ["6",".",".","1","9","5",".",".","."],
                 [".","9","8",".",".",".",".","6","."],
                 ["8",".",".",".","6",".",".",".","3"],
                 ["4",".",".","8",".","3",".",".","1"],
                 ["7",".",".",".","2",".",".",".","6"],
                 [".","6",".",".",".",".","2","8","."],
                 [".",".",".","4","1","9",".",".","5"],
                 [".",".",".",".","8",".",".","7","9"]]
Output: false
Explanation:
  Cell (0, 0) was changed from "5" to "8". Now column 0 contains two "8"s
  at (0, 0) and (3, 0), and top-left 3 x 3 sub-box (0, 0) also contains two "8"s
  at (0, 0) and (2, 2), violating the uniqueness rules.
```

<figure>
<img src="../figures/ch10_valid_sudoku.svg" alt="Valid Sudoku diagram"/>
</figure>

## Intuition: One Cell Sweep with Three Constraint Sets

Consider the top-left entries of Example 1. Cell `(0, 0)` holds `'5'`, which constrains row `0`, column `0`, and top-left $3 \times 3$ box `(0, 0)`. Cell `(0, 4)` holds `'7'`, which constrains row `0`, column `4`, and top-middle box `(0, 1)`. If cell `(0, 0)` were replaced with `'8'`, visiting `(0, 0)` would insert `'8'` into `cols[0]`, and upon later reaching `(3, 0)` (which also holds `'8'`), `cols[0].add('8')` would return `false` and reject the board immediately in a single sweep.

Running independent validation loops for rows, columns, and $3 \times 3$ sub-boxes traverses the board three separate times and duplicates boundary-indexing logic across three passes. Checking pairs of cells within each constraint domain without auxiliary state would require $O(N^3)$ comparisons on a generalized $N \times N$ Sudoku board.

Formalizing the cell-to-constraint projection unifies all $27$ rules. For any filled cell at row index $i \in \{0, \dots, 8\}$ and column index $j \in \{0, \dots, 8\}$ holding digit `c`, integer division maps $(i, j)$ to its exact three constraint domains: row $i$, column $j$, and sub-box $(\lfloor i / 3 \rfloor, \lfloor j / 3 \rfloor)$ (or flattened box index $3 \lfloor i / 3 \rfloor + \lfloor j / 3 \rfloor \in \{0, \dots, 8\}$). In the algorithm, this projection means a single row-major sweep over the $81$ cells checks and inserts each non-empty digit `c` into `rows[i]`, `cols[j]`, and `subgrids[i / 3][j / 3]`, returning `false` on the first duplicate.

<div class="callout keyidea">
<span class="label">Key idea</span>

Each cell $(i, j)$ projects onto a unique triple of constraint sets: `rows[i]`, `cols[j]`, and `subgrids[i / 3][j / 3]`. Because `Set.add` (or `HashSet::insert`) tests membership and inserts atomically, a single pass over the $81$ cells validates all $27$ Sudoku constraints and terminates immediately on the first duplicate.

</div>

<div class="callout warn">
<span class="label">Empty cells and integer-division box indexing</span>

Empty placeholders (`'.'`) must be skipped before any set insertion; inserting `'.'` would trigger a false duplicate upon encountering a second empty cell in the same row, column, or box. When flattening sub-box indices to `0..8`, parenthesizing `(i / 3) * 3 + j / 3` is mandatory because integer division truncates `i / 3` before multiplying by `3`.

</div>

Tracing the first four non-empty cells of Example 1, followed by the invalid variant where `(0, 0)` holds `'8'`, illustrates both successful accumulation and early termination:

| Cell `(i, j)` | Digit `c` | Box `(i/3, j/3)` | `rows[i]` (after) | `cols[j]` (after) | `subgrid` (after) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `(0, 0)` | `'5'` | `(0, 0)` | `{'5'}` | `{'5'}` | `{'5'}` | valid |
| `(0, 1)` | `'3'` | `(0, 0)` | `{'5', '3'}` | `{'3'}` | `{'5', '3'}` | valid |
| `(0, 4)` | `'7'` | `(0, 1)` | `{'5', '3', '7'}` | `{'7'}` | `{'7'}` | valid |
| `(1, 0)` | `'6'` | `(0, 0)` | `{'6'}` | `{'5', '6'}` | `{'5', '3', '6'}` | valid |
| `(3, 0)` (if `(0,0)='8'`) | `'8'` | `(1, 0)` | `{'8'}` | `'8'` already in `cols[0]` | `-` | return `false` |

**Data layout and sub-box indexing.** The algorithm maintains nine row sets, nine column sets, and nine sub-box sets indexed either as a two-dimensional pair `(i / 3, j / 3)` (with both coordinates in `0..2`) or flattened to `(i / 3) * 3 + j / 3` (in `0..8`). Indexing sub-boxes as a 2-D array of sets makes the coordinate mapping explicit and prevents off-by-one indexing errors.

**Combined check-and-insert via `Set.add`.** `Set.add` (or `HashSet::insert` in Rust) returns `false` when the element is already present, performing membership testing and insertion in one operation. Thus `if (!rows[i].add(num)) return false` expresses each constraint check directly.

**Advantage over separate counting passes.** Counting digits with a fixed array per row, column, and box requires separate loops for each constraint family. Maintaining three collections of sets validates all 27 constraints in a single sweep over the 81 cells.

## Approach 1: Separate Validation Passes for Rows, Columns, and Boxes

Validate all nine rows, then all nine columns, and finally all nine $3 \times 3$ sub-boxes using `int[10]` counters. This approach is correct and runs in $O(81) = O(1)$ time, but duplicates traversal logic across three separate passes.

## Approach 2: Three Sets per Cell in One Sweep (Optimal)

```kotlin
class ValidSudoku {
    /**
     * @param board 9x9 Sudoku board with '.' for empty cells
     * @return      true iff no row, column, or 3x3 box contains duplicates
     */
    fun isValidSudoku(board: Array<CharArray>): Boolean {
        // Initialize sets for rows, columns, and subgrids
        val rows = Array(9) { mutableSetOf<Char>() }
        val cols = Array(9) { mutableSetOf<Char>() }
        val subgrids = Array(3) { Array(3) { mutableSetOf<Char>() } }

        for (i in board.indices) {
            for (j in board[i].indices) {
                val num = board[i][j]
                if (num != '.') {
                    // Check row
                    if (!rows[i].add(num)) return false

                    // Check column
                    if (!cols[j].add(num)) return false

                    // Check subgrid: box = (row/3, col/3)
                    if (!subgrids[i / 3][j / 3].add(num)) return false
                }
            }
        }
        return true
    }
}
```

```java
import java.util.*;

public class ValidSudoku {
    /**
     * @param board 9x9 Sudoku board with '.' for empty cells
     * @return      true iff no row, column, or 3x3 box contains duplicates
     */
    public boolean isValidSudoku(char[][] board) {
        Set<Character>[] rows = new HashSet[9];
        Set<Character>[] cols = new HashSet[9];
        Set<Character>[] boxes = new HashSet[9];

        for (int i = 0; i < 9; i++) {
            rows[i] = new HashSet<>();
            cols[i] = new HashSet<>();
            boxes[i] = new HashSet<>();
        }

        for (int i = 0; i < 9; i++) {
            for (int j = 0; j < 9; j++) {
                char c = board[i][j];
                if (c == '.') continue;

                int box = (i / 3) * 3 + j / 3;        // 0..8 box index
                if (!rows[i].add(c) || !cols[j].add(c) || !boxes[box].add(c)) {
                    return false;
                }
            }
        }

        return true;
    }
}
```

```cpp
#include <set>
#include <vector>

class ValidSudoku {
public:
    /**
     * @param board 9x9 Sudoku board with '.' for empty cells
     * @return      true iff no row, column, or 3x3 box contains duplicates
     */
    bool isValidSudoku(std::vector<std::vector<char>>& board) {
        std::set<char> rows[9], cols[9], boxes[9];

        for (int i = 0; i < 9; i++) {
            for (int j = 0; j < 9; j++) {
                char c = board[i][j];
                if (c == '.') continue;

                int box = (i / 3) * 3 + j / 3;        // 0..8 box index
                if (rows[i].count(c) || cols[j].count(c) || boxes[box].count(c)) {
                    return false;
                }
                rows[i].insert(c);
                cols[j].insert(c);
                boxes[box].insert(c);
            }
        }

        return true;
    }
};
```

```python
def is_valid_sudoku(board: list[list[str]]) -> bool:
    """
    @param board: 9x9 Sudoku board with '.' for empty cells
    @return:       true iff no row, column, or 3x3 box contains duplicates
    """
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]

    for i in range(9):
        for j in range(9):
            c = board[i][j]
            if c == ".":
                continue

            box = (i // 3) * 3 + j // 3             # 0..8 box index
            if c in rows[i] or c in cols[j] or c in boxes[box]:
                return False
            rows[i].add(c)
            cols[j].add(c)
            boxes[box].add(c)

    return True
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param board 9x9 Sudoku board with '.' for empty cells
    /// @return      true iff no row, column, or 3x3 box contains duplicates
    pub fn is_valid_sudoku(board: Vec<Vec<char>>) -> bool {
        let mut rows = vec![HashSet::new(); 9];
        let mut cols = vec![HashSet::new(); 9];
        let mut boxes = vec![HashSet::new(); 9];

        for i in 0..9 {
            for j in 0..9 {
                let c = board[i][j];
                if c == '.' {
                    continue;
                }

                let box_idx = (i / 3) * 3 + j / 3;  // 0..8 box index
                if !rows[i].insert(c) || !cols[j].insert(c) || !boxes[box_idx].insert(c) {
                    return false;
                }
            }
        }

        true
    }
}
```

## Dry Run

**Input:** The valid board from Example 1, tracing the non-empty cells of the first two rows:

```
row 0: '5' -> rows[0]={5}, cols[0]={5}, box0={5}
       '3' -> rows[0]={5,3}, cols[1]={3}, box0={5,3}
row 1: '6' -> rows[1]={6}, cols[0]={5,6}, box0={5,3,6}
       '1' -> rows[1]={6,1}, cols[3]={1}, box1={1}
       '9' -> rows[1]={6,1,9}, cols[4]={9}, box1={1,9}
       '5' -> rows[1]={6,1,9,5}, cols[5]={5}, box1={1,9,5}
... every add succeeds -> true ✓
```

In the invalid variant where cell `(0, 0)` is `'8'`, scanning `(0, 0)` inserts `'8'` into `cols[0]`. When the scan later reaches `(3, 0)`, which also holds `'8'`, `cols[0].add('8')` returns `false` and the validation terminates immediately with `false`.

## Complexity

**Time.** The board has a fixed size of $81$ cells:

$$
T = O(81) = O(1)
$$

**Space.** At most $9$ entries per set across $27$ sets:

$$
S = O(9 \cdot 9) = O(1)
$$

## Variants and Follow-Ups

- **Sudoku Solver** (`src/main/kotlin/`): performs backtracking using the same row, column, and sub-box sets (or bitmasks) to test candidate placements in $O(1)$ time.
- **N-Queens** ([`src/main/kotlin/array/backtracking/NQueen.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/backtracking/NQueen.kt)): applies the same three-constraint-set structure to columns, main diagonals (`row - col`), and anti-diagonals (`row + col`).
- **Equal Row And Column Pairs** ([`src/main/kotlin/array/hashtable/EqualRowAndColumnPairs.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/EqualRowAndColumnPairs.kt)): canonicalizes rows and columns into hash-map keys, as in [9.2](../ch09-strings/group-anagrams.md), to count matching pairs.
- **Interview follow-up:** "Why use sets instead of `int[10]` frequency arrays per row, column, and box?" Both approaches have identical $O(1)$ asymptotic complexity on a fixed $9 \times 9$ board. Using `Set.add` (or fixed boolean/bitmask arrays) checks and records membership in a single operation during one sweep without requiring a separate verification pass.
