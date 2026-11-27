# 10.22 Find Winner On A TicTacToe Game

> **Source**: [`src/main/kotlin/simulation/FindWinnerOnATicTacToeGame.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/simulation/FindWinnerOnATicTacToeGame.kt)
> **Pattern**: row/col/diagonal check after each move · **Core page**

## The Problem

Two players, `A` and `B`, alternate placing marks on an initially empty $3 \times 3$ tic-tac-toe grid, with player `A` moving first. Given a sequence `moves` of coordinate pairs `[row, col]`, return the outcome of the game: `"A"` or `"B"` if that player completes three marks in a row, column, or diagonal; `"Draw"` if all 9 cells are filled without a winner; or `"Pending"` if fewer than 9 moves have been played and neither player has won.

- Constraints: $1 \le \text{moves.length} \le 9$; all moves are valid and target distinct unoccupied cells within the $3 \times 3$ grid.

## Examples

```
Example 1
Input:  moves = [[0,0], [2,0], [1,1], [2,1], [2,2]]
Output: "A"
Explanation:
  Player A plays at even indices: (0,0), (1,1), (2,2).
  Player B plays at odd indices:  (2,0), (2,1).
  On move 4, player A completes the main diagonal (0,0)-(1,1)-(2,2) and wins.

Example 2
Input:  moves = [[0,0], [1,1], [0,1], [0,2], [1,0], [2,0]]
Output: "B"
Explanation:
  Player A plays at (0,0), (0,1), (1,0).
  Player B plays at (1,1), (0,2), (2,0).
  On move 5, player B completes the anti-diagonal (0,2)-(1,1)-(2,0) and wins.

Example 3
Input:  moves = [[0,0], [1,1], [2,0], [1,0], [1,2], [2,1], [0,1], [0,2], [2,2]]
Output: "Draw"
Explanation:
  All 9 cells of the 3 x 3 board are filled without either player forming
  three marks in any row, column, or diagonal, so the game ends in a draw.
```

<figure>
<img src="../figures/ch10_find_winner_on_a_tic_tac_toe_game.svg" alt="Find Winner On A TicTacToe Game diagram"/>
</figure>

## Intuition: Localized Line Verification After Each Move

Consider `moves = [[0,0], [2,0], [1,1], [2,1], [2,2]]`. On move `4`, player `A` places `'A'` at `(2, 2)`. Because neither player had completed three in a row before move `4`, any newly formed winning line must pass through `(2, 2)`. Checking only row `2`, column `2`, and the main diagonal `(0,0)-(1,1)-(2,2)` immediately detects `A`'s victory without re-scanning rows `0` and `1` or columns `0` and `1`.

On a general $n \times n$ grid (where $n = 3$ here), scanning all $n$ rows, $n$ columns, and $2$ diagonals after every placement performs $\Theta(n^2)$ cell inspections per move and $\Theta(n^4)$ work across a full game of $n^2$ moves. Even on a fixed $3 \times 3$ board, verifying lines that do not contain the latest move repeats checks whose outcomes were already established as false on the preceding turn.

Because the game terminates as soon as a player completes a line of three marks, an induction invariant holds before each move index $i$: no winning line exists anywhere on the board prior to placing `(row, col)`. In the algorithm, after writing the current player's mark into `board[row][col]`, it suffices to test only the lines incident to `(row, col)`: row `row`, column `col`, the main diagonal, and the anti-diagonal:

<div class="callout keyidea">
<span class="label">Key idea</span>

Early termination preserves the invariant that no winning line exists prior to move $i$. Consequently, move $i$ at `(row, col)` can complete a win only along row `row`, column `col`, the main diagonal (`row == col`), or the anti-diagonal (`row + col == 2`). If the loop exhausts all moves without triggering a win, the outcome is `"Draw"` when `moves.size == 9` and `"Pending"` otherwise.

</div>

<div class="callout warn">
<span class="label">Boundary and state traps</span>

Two implementation errors occur frequently. First, checking `moves.size == 9` before validating the ninth placement misclassifies a final-move victory as `"Draw"`. Second, storing `board` as an instance field on a reusable solver object retains marks from previous invocations unless the board is allocated locally per call or explicitly cleared.

</div>

```kotlin
if (checkRow(row, player) || checkColumn(col, player) ||
    checkDiagonal(player) || checkAntiDiagonal(player)) return player
```

Restricting verification to the lines incident to `(row, col)` eliminates redundant scans of unaffected rows and columns. If all moves are replayed without triggering a winning line, the final state is determined solely by move count: 9 moves fill the grid and yield `"Draw"`, whereas fewer than 9 moves leave unoccupied squares and yield `"Pending"`. On a generalized $n \times n$ board, replacing cell scans with per-line counters (see [18.20](../ch18-design-caches/design-tic-tac-toe.md)) reduces each move's win check from $O(n)$ to $O(1)$.

The table below traces the move-by-move state progression on `moves = [[0,0],[2,0],[1,1],[2,1],[2,2]]`:

| Move `i` | Player | Cell `(r, c)` | Row `r` | Col `c` | Main diag | Anti-diag | Result |
|---|---|---|---|---|---|---|---|
| `0` | `'A'` | `(0, 0)` | `A, _, _` | `A, _, _` | `A, _, _` | `_, _, _` | Continue |
| `1` | `'B'` | `(2, 0)` | `B, _, _` | `A, _, B` | `A, _, _` | `_, _, B` | Continue |
| `2` | `'A'` | `(1, 1)` | `_, A, _` | `_, A, _` | `A, A, _` | `_, A, B` | Continue |
| `3` | `'B'` | `(2, 1)` | `B, B, _` | `_, A, B` | `A, A, _` | `_, A, B` | Continue |
| `4` | `'A'` | `(2, 2)` | `B, B, A` | `_, _, A` | `A, A, A` | `_, A, B` | Return `"A"` |

## Approach 1: Full-Board Scan Per Move

A straightforward alternative scans all 3 rows, 3 columns, and 2 diagonals after every placement. Because the board dimensions are fixed at $3 \times 3$, this still executes in $O(1)$ time, although it performs unnecessary checks on lines untouched by the latest move.

## Approach 2: Affected-Line Verification Per Move (Optimal)

```kotlin
class FindWinnerOnATicTacToeGame {
    private val board = Array(3) { CharArray(3) }
    private val players = charArrayOf('A', 'B')

    /**
     * @param moves alternating A/B placements
     * @return      "A", "B", "Draw", or "Pending"
     */
    fun tictactoe(moves: Array<IntArray>): String {
        for ((i, move) in moves.withIndex()) {
            val player = players[i % 2]
            val (row, col) = move
            board[row][col] = player

            if (checkRow(row, player) || checkColumn(col, player) ||
                checkDiagonal(player) || checkAntiDiagonal(player)) {
                return player.toString()
            }
        }

        return if (moves.size == 9) "Draw" else "Pending"
    }

    private fun checkRow(row: Int, player: Char): Boolean =
        (0 until 3).all { board[row][it] == player }

    private fun checkColumn(col: Int, player: Char): Boolean =
        (0 until 3).all { board[it][col] == player }

    private fun checkDiagonal(player: Char): Boolean =
        (0 until 3).all { board[it][it] == player }

    private fun checkAntiDiagonal(player: Char): Boolean =
        (0 until 3).all { board[it][2 - it] == player }
}
```

```java
public class FindWinnerOnATicTacToeGame {
    private char[][] board = new char[3][3];

    private boolean win(int r, int c, char p) {
        boolean row = true, col = true, diag = true, anti = true;

        for (int i = 0; i < 3; i++) {
            row &= board[r][i] == p;
            col &= board[i][c] == p;
            diag &= board[i][i] == p;
            anti &= board[i][2 - i] == p;
        }

        return row || col || diag || anti;
    }

    /**
     * @param moves alternating A/B placements
     * @return      "A", "B", "Draw", or "Pending"
     */
    public String tictactoe(int[][] moves) {
        for (int i = 0; i < moves.length; i++) {
            char p = i % 2 == 0 ? 'A' : 'B';
            board[moves[i][0]][moves[i][1]] = p;

            if (win(moves[i][0], moves[i][1], p)) return String.valueOf(p);
        }

        return moves.length == 9 ? "Draw" : "Pending";
    }
}
```

```cpp
#include <vector>
#include <string>

class FindWinnerOnATicTacToeGame {
    char board[3][3] = {};

    bool win(int r, int c, char p) {
        bool row = true, col = true, diag = true, anti = true;

        for (int i = 0; i < 3; i++) {
            row &= board[r][i] == p;
            col &= board[i][c] == p;
            diag &= board[i][i] == p;
            anti &= board[i][2 - i] == p;
        }

        return row || col || diag || anti;
    }

public:
    /**
     * @param moves alternating A/B placements
     * @return      "A", "B", "Draw", or "Pending"
     */
    std::string tictactoe(std::vector<std::vector<int>>& moves) {
        for (int i = 0; i < (int)moves.size(); i++) {
            char p = i % 2 == 0 ? 'A' : 'B';
            board[moves[i][0]][moves[i][1]] = p;

            if (win(moves[i][0], moves[i][1], p)) return std::string(1, p);
        }

        return moves.size() == 9 ? "Draw" : "Pending";
    }
};
```

```python
def tictactoe(moves: list[list[int]]) -> str:
    """
    @param moves: alternating A/B placements
    @return:      "A", "B", "Draw", or "Pending"
    """
    board = [[""] * 3 for _ in range(3)]

    def win(r, c, p):
        return (all(board[r][i] == p for i in range(3)) or
                all(board[i][c] == p for i in range(3)) or
                (r == c and all(board[i][i] == p for i in range(3))) or
                (r + c == 2 and all(board[i][2 - i] == p for i in range(3))))

    for i, (r, c) in enumerate(moves):
        p = "A" if i % 2 == 0 else "B"
        board[r][c] = p
        if win(r, c, p):
            return p

    return "Draw" if len(moves) == 9 else "Pending"
```

```rust
impl Solution {
    /// @param moves alternating A/B placements
    /// @return      "A", "B", "Draw", or "Pending"
    pub fn tictactoe(moves: Vec<Vec<i32>>) -> String {
        let mut board = [[' '; 3]; 3];

        for (i, m) in moves.iter().enumerate() {
            let p = if i % 2 == 0 { 'A' } else { 'B' };
            let (r, c) = (m[0] as usize, m[1] as usize);
            board[r][c] = p;

            let row = (0..3).all(|i| board[r][i] == p);
            let col = (0..3).all(|i| board[i][c] == p);
            let diag = (0..3).all(|i| board[i][i] == p);
            let anti = (0..3).all(|i| board[i][2 - i] == p);

            if row || col || diag || anti {
                return p.to_string();
            }
        }

        if moves.len() == 9 { "Draw".into() } else { "Pending".into() }
    }
}
```

## Dry Run

**Input:** `moves = [[0,0],[2,0],[1,1],[2,1],[2,2]]`.

```
A(0,0).  B(2,0).  A(1,1).  B(2,1).  A(2,2): row 2 = A,B,A no.  col 2 = A? no...
  diagonal (1,1): (0,0) A, (1,1) A, (2,2) A -> WIN -> "A" ✓
```

At move index 4, player `A` places a mark at `(2, 2)`. Checking row 2 (`B, B, A`) and column 2 (`empty, empty, A`) finds no match, whereas checking the main diagonal verifies `(0, 0) = 'A'`, `(1, 1) = 'A'`, and `(2, 2) = 'A'`, terminating immediately with `"A"`.

## Complexity

**Time.** At most 9 moves are processed, and each move checks at most four lines of length 3, yielding constant time overall:

$$
T = O(1)
$$

**Space.** The $3 \times 3$ board matrix occupies constant memory:

$$
S = O(1)
$$

## Variants and Follow-Ups

**Design Tic-Tac-Toe** ([18.20](../ch18-design-caches/design-tic-tac-toe.md)) generalizes this problem to an $n \times n$ grid using signed row, column, and diagonal counters to achieve $O(1)$ time per move and $O(n)$ space.

**Minimal line checks (interview follow-up).** An interviewer may ask why checking at most four lines suffices after each placement. Because no player had won prior to the current move, any newly completed winning line must contain the newly placed cell `(row, col)`. The only lines passing through `(row, col)` are row `row`, column `col`, and, when applicable, the main diagonal (`row == col`) and anti-diagonal (`row + col == 2`). Skipping all other lines preserves correctness while reducing per-move work from $O(n^2)$ to $O(n)$ on general $n \times n$ boards, or constant time for $n = 3$.
