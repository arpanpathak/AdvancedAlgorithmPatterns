# 18.20 Design TicTacToe

> **Source**: [`src/main/kotlin/math/DesignTicTacToe.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/DesignTicTacToe.kt)
> **Pattern**: row/col/diagonal counters · **Core page**

## The Problem

Design a Tic-Tac-Toe game engine on an $n \times n$ 0-indexed board (`0 <= row, col < n`) initialized by `TicTacToe(n)`. The method `move(row, col, player)` places a mark for `player` (`1` or `2`) on the unoccupied cell `(row, col)` and returns:

- `1` if player `1` wins immediately with this move,
- `2` if player `2` wins immediately with this move, or
- `0` if neither player has yet completed a winning line.

A player wins by occupying all `n` cells of any horizontal row, any vertical column, the main diagonal (`row == col`), or the anti-diagonal (`row + col == n - 1`). Each move must execute in $O(1)$ time.

- Constraints: $2 \le n \le 100$; `player` is `1` or `2`; every move targets an unoccupied cell; no moves occur after a player has won (at most $n^2$ moves).

## Examples

### Example 1 (Row Win)

- **Input:**
  ```
  ["TicTacToe", "move", "move", "move", "move", "move", "move", "move"]
  [[3], [0, 0, 1], [0, 2, 2], [2, 2, 1], [1, 1, 2], [2, 0, 1], [1, 0, 2], [2, 1, 1]]
  ```
- **Output:** `[null, 0, 0, 0, 0, 0, 0, 1]`
- **Explanation:**
  1. Moves 1 through 6 place player `1` at `(0, 0)`, `(2, 2)`, `(2, 0)` and player `2` at `(0, 2)`, `(1, 1)`, `(1, 0)`. No row, column, or diagonal holds `3` matching marks, so each returns `0`.
  2. Move 7 places player `1` at `(2, 1)`, completing row `2` with `(2, 0)`, `(2, 1)`, and `(2, 2)`. The method returns `1`.

### Example 2 (Anti-Diagonal Win)

- **Input:**
  ```
  ["TicTacToe", "move", "move", "move", "move", "move", "move"]
  [[3], [0, 0, 1], [0, 2, 2], [0, 1, 1], [1, 1, 2], [2, 2, 1], [2, 0, 2]]
  ```
- **Output:** `[null, 0, 0, 0, 0, 0, 2]`
- **Explanation:** Player `1` occupies `(0, 0)`, `(0, 1)`, and `(2, 2)`, leaving row `0` and the main diagonal incomplete (only `2` marks each). Meanwhile, player `2` occupies `(0, 2)`, `(1, 1)`, and `(2, 0)`; all three coordinates satisfy `row + col == 2` (`n - 1`), completing the anti-diagonal on move 6 and returning `2`.

<figure>
<img src="../figures/ch18_design_tic_tac_toe.svg" alt="Design TicTacToe diagram"/>
</figure>

## Intuition: Signed Line Counters with $+1$ and $-1$ Marks

Trace a $3 \times 3$ board ($n = 3$) where player `1` adds $+1$ and player `2` adds $-1$ to the running sum of each affected row, column, and diagonal. When player `1` marks `(2, 2)`, `(2, 0)`, and `(2, 1)`, the counter `rows[2]` climbs from `0` to `1`, then `2`, and finally `3 == n`, declaring player `1` the winner immediately without inspecting any cells on row `2`. Any line touched by both players has cancellations and can never reach $+3$ or $-3$.

Storing the full $n \times n$ grid and scanning the affected row, column, and diagonals after every move requires $O(n^2)$ space and $O(n)$ time per turn. Because a winning condition depends solely on whether all $n$ cells of a line belong to the same player, the individual cell coordinates do not need to be retained.

<div class="callout keyidea">
<span class="label">Key idea</span>

Encode player `1` as $+1$ and player `2` as $-1$, and maintain $2n + 2$ signed scalar counters: `rows[0..n-1]`, `cols[0..n-1]`, `diagonal` (where `row == col`), and `antiDiagonal` (where `row + col == n - 1`). Because each cell is played at most once, a counter reaches $+n$ if and only if player `1` owns all $n$ cells on that line, and $-n$ if and only if player `2` owns all $n$ cells, reducing every move to $O(1)$ time and $O(n)$ space.

</div>

The state progression below traces `TicTacToe(3)` through the winning move:

| Move `(r, c, p)` | Mark | `rows` | `cols` | `diag` | `antiDiag` | Winner |
|---|---|---|---|---|---|---|
| `(0, 0, 1)` | `+1` | `[1, 0, 0]` | `[1, 0, 0]` | `1` | `0` | `0` |
| `(0, 2, 2)` | `-1` | `[0, 0, 0]` | `[1, 0, -1]` | `1` | `-1` | `0` |
| `(2, 2, 1)` | `+1` | `[0, 0, 1]` | `[1, 0, 0]` | `2` | `-1` | `0` |
| `(1, 1, 2)` | `-1` | `[0, -1, 1]` | `[1, -1, 0]` | `1` | `-2` | `0` |
| `(2, 0, 1)` | `+1` | `[0, -1, 2]` | `[2, -1, 0]` | `1` | `-1` | `0` |
| `(1, 0, 2)` | `-1` | `[0, -2, 2]` | `[1, -1, 0]` | `1` | `-1` | `0` |
| `(2, 1, 1)` | `+1` | `[0, -2, 3]` | `[1, 0, 0]` | `1` | `-1` | `1` (`rows[2] == 3`) |

<div class="callout warn">
<span class="label">Boundary trap</span>

When $n$ is odd, the center cell $((n - 1)/2, (n - 1)/2)$ belongs to **both** the main diagonal and the anti-diagonal. Both `if (row == col)` and `if (row + col == n - 1)` must therefore be independent `if` statements rather than an `if / else if` chain.

</div>

```kotlin
class TicTacToe(n: Int) {
    private val rows = IntArray(n)
    private val cols = IntArray(n)
    private var diagonal = 0
    private var antiDiagonal = 0

    fun move(row: Int, col: Int, player: Int): Int {
        val mark = if (player == 1) 1 else -1

        rows[row] += mark
        cols[col] += mark
        if (row == col) diagonal += mark
        if (row + col == n - 1) antiDiagonal += mark

        return if (rows[row] == n || cols[col] == n || diagonal == n || antiDiagonal == n ||
                   rows[row] == -n || cols[col] == -n || diagonal == -n || antiDiagonal == -n) {
            player
        } else 0
    }
}
```

**Eliminating per-move scans.** Maintaining incremental line sums reduces space from $O(n^2)$ to $O(n)$ and lowers each move to at most four integer additions followed by four threshold comparisons, turning the static line check of Section [10.22](../ch10-hash-tables/find-winner-on-a-tic-tac-toe-game.md) into an online $O(1)$ algorithm.

## Approach 1: Explicit Board with Line Scan ($O(n)$ per Move)

Recording each move in an $n \times n$ matrix and scanning the affected row, column, and applicable diagonals works for small fixed boards such as $3 \times 3$, but scales linearly in $O(n)$ time per move and $O(n^2)$ space.

## Approach 2: Signed Line Counters (Optimal)

```kotlin
class TicTacToe(n: Int) {
    private val rows = IntArray(n)
    private val cols = IntArray(n)
    private var diagonal = 0
    private var antiDiagonal = 0
    private val size = n

    /**
     * @param row    move row
     * @param col    move col
     * @param player 1 or 2
     * @return       winner (1/2) or 0
     */
    fun move(row: Int, col: Int, player: Int): Int {
        val mark = if (player == 1) 1 else -1

        rows[row] += mark
        cols[col] += mark
        if (row == col) diagonal += mark
        if (row + col == size - 1) antiDiagonal += mark

        return if (rows[row] == size || cols[col] == size || diagonal == size || antiDiagonal == size ||
                   rows[row] == -size || cols[col] == -size || diagonal == -size || antiDiagonal == -size) {
            player
        } else 0
    }
}
```

```java
public class TicTacToe {
    private final int[] rows, cols;
    private int diagonal = 0, antiDiagonal = 0;
    private final int n;

    public TicTacToe(int n) {
        this.n = n;
        rows = new int[n];
        cols = new int[n];
    }

    /**
     * @param row    move row
     * @param col    move col
     * @param player 1 or 2
     * @return       winner (1/2) or 0
     */
    public int move(int row, int col, int player) {
        int mark = player == 1 ? 1 : -1;

        rows[row] += mark;
        cols[col] += mark;
        if (row == col) diagonal += mark;
        if (row + col == n - 1) antiDiagonal += mark;

        if (rows[row] == n || cols[col] == n || diagonal == n || antiDiagonal == n ||
            rows[row] == -n || cols[col] == -n || diagonal == -n || antiDiagonal == -n) {
            return player;
        }

        return 0;
    }
}
```

```cpp
#include <vector>

class TicTacToe {
    std::vector<int> rows, cols;
    int diagonal = 0, antiDiagonal = 0;
    int n;

public:
    TicTacToe(int n) : n(n), rows(n, 0), cols(n, 0) {}

    /**
     * @param row    move row
     * @param col    move col
     * @param player 1 or 2
     * @return       winner (1/2) or 0
     */
    int move(int row, int col, int player) {
        int mark = player == 1 ? 1 : -1;

        rows[row] += mark;
        cols[col] += mark;
        if (row == col) diagonal += mark;
        if (row + col == n - 1) antiDiagonal += mark;

        if (rows[row] == n || cols[col] == n || diagonal == n || antiDiagonal == n ||
            rows[row] == -n || cols[col] == -n || diagonal == -n || antiDiagonal == -n) {
            return player;
        }

        return 0;
    }
};
```

```python
class TicTacToe:
    def __init__(self, n: int):
        self.n = n
        self.rows = [0] * n
        self.cols = [0] * n
        self.diag = 0
        self.anti = 0

    def move(self, row: int, col: int, player: int) -> int:
        mark = 1 if player == 1 else -1

        self.rows[row] += mark
        self.cols[col] += mark
        if row == col:
            self.diag += mark
        if row + col == self.n - 1:
            self.anti += mark

        if (self.rows[row] == self.n or self.cols[col] == self.n or
                self.diag == self.n or self.anti == self.n or
                self.rows[row] == -self.n or self.cols[col] == -self.n or
                self.diag == -self.n or self.anti == -self.n):
            return player

        return 0
```

```rust
struct TicTacToe {
    rows: Vec<i32>,
    cols: Vec<i32>,
    diag: i32,
    anti: i32,
    n: i32,
}

impl TicTacToe {
    fn new(n: i32) -> Self {
        Self { rows: vec![0; n as usize], cols: vec![0; n as usize], diag: 0, anti: 0, n }
    }

    /// @param row    move row
    /// @param col    move col
    /// @param player 1 or 2
    /// @return       winner (1/2) or 0
    fn r#move(&mut self, row: i32, col: i32, player: i32) -> i32 {
        let mark = if player == 1 { 1 } else { -1 };

        self.rows[row as usize] += mark;
        self.cols[col as usize] += mark;
        if row == col { self.diag += mark; }
        if row + col == self.n - 1 { self.anti += mark; }

        let won = [self.rows[row as usize], self.cols[col as usize], self.diag, self.anti]
            .iter().any(|&v| v == self.n || v == -self.n);
        if won { player } else { 0 }
    }
}
```

## Dry run

**Input:** `n = 3`; the 7-move sequence ending in player 1's win.

```
move(0,0,1): rows[0]=1, cols[0]=1, diag=1.  no win.
move(0,2,2): rows[0]=0, cols[2]=-1.  no.
move(2,2,1): rows[2]=1, cols[2]=0, diag=2.  no.
move(1,1,2): rows[1]=-1, cols[1]=-1, diag=1, anti=-1.  no.
move(2,0,1): rows[2]=2, cols[0]=2, anti=0.  no.
move(1,0,2): rows[1]=-2, cols[0]=1.  no.
move(2,1,1): rows[2]=3 == n -> return 1 ✓
```

Player `1` occupies all three cells of row `2` via moves at `(2, 2)`, `(2, 0)`, and `(2, 1)`, driving `rows[2]` to $3 = n$ and triggering the win condition. By symmetry, had player `2` completed any line, the corresponding counter would have reached $-3 = -n$.

## Complexity

**Time.** Each move updates at most four integer counters and performs constant-time threshold checks:

$$
T = O(1)
$$

**Space.** The two length-$n$ arrays (`rows` and `cols`) plus two scalar diagonal counters require linear space in the board dimension:

$$
S = O(n)
$$

## Variants & follow-ups

- **Find Winner On A TicTacToe Game** ([10.22](../ch10-hash-tables/find-winner-on-a-tic-tac-toe-game.md)): the offline board-evaluation problem on a fixed $3 \times 3$ grid.
- **Interview follow-up (why one scalar counter suffices per line):** Because valid moves never overwrite an occupied cell, a line of length $n$ can sum to $+n$ only when every cell holds $+1$, and to $-n$ only when every cell holds $-1$. Any partially filled or contested line has absolute sum strictly below $n$, making the $\pm n$ check mathematically exact rather than heuristic.
