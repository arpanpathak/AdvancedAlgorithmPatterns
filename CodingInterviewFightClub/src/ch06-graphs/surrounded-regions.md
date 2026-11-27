# 6.16 Surrounded Regions

> **Source:** [`src/main/kotlin/grid/SurroundedRegion.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/SurroundedRegion.kt) (+ `SurroundedRegionDfs.kt`)
> **Pattern:** border BFS marking · **Core page**

## The Problem

Given an $m \times n$ 0-indexed character matrix `board` containing `'X'` and `'O'`, capture every `'O'` region that is completely surrounded by `'X'` by flipping all `'O'` cells in those captured regions to `'X'` **in place** (no return value). Two `'O'` cells belong to the same region if they are connected 4-directionally (up, down, left, or right; diagonal adjacency does not connect cells). Any `'O'` cell lying on the four borders (row `0`, row `m - 1`, column `0`, or column `n - 1`), or connected orthogonally to a border `'O'`, cannot be captured and remains `'O'`.

- Constraints: $1 \le m, n \le 200$; `board[r][c]` is either `'X'` or `'O'`.

## Examples

```
Input:  board = [["X","X","X","X"],
                 ["X","O","O","X"],
                 ["X","X","O","X"],
                 ["X","O","X","X"]]
Output: [["X","X","X","X"],
         ["X","X","X","X"],
         ["X","X","X","X"],
         ["X","O","X","X"]]
Explanation: The interior 'O' region {(1, 1), (1, 2), (2, 2)} is completely enclosed by
             'X' cells with no orthogonal path to the border, so all three cells flip to
             'X'. Cell (3, 1) lies on the bottom border and survives unchanged.

Input:  board = [["X","O","X"],
                 ["X","O","X"],
                 ["X","X","X"]]
Output: [["X","O","X"],
         ["X","O","X"],
         ["X","X","X"]]
Explanation: Cell (0, 1) sits on the top border and connects orthogonally to interior
             cell (1, 1). Because the entire region {(0, 1), (1, 1)} reaches the border,
             neither cell is captured and the board remains unchanged.
```

<figure>
<img src="../figures/ch06_surrounded_regions.svg" alt="Surrounded Regions diagram"/>
</figure>

## Intuition: Border-Seeded Reachability and In-Place State Encoding

In the $4 \times 4$ example board, three interior `'O'` cells at `(1, 1)`, `(1, 2)`, and `(2, 2)` sit completely enclosed by `'X'` walls, while a single border `'O'` at `(3, 1)` touches the bottom edge. Rather than starting from each interior `'O'` cluster and searching outward to see whether it can escape to the perimeter, invert the direction: flood inward from every `'O'` cell lying on the four borders. A flood starting at `(3, 1)` marks `(3, 1)` safe with `'#'` and halts immediately against the surrounding `'X'` cells at `(2, 1)`, `(3, 0)`, and `(3, 2)`. Every `'O'` cell left untouched by this border flood, namely `(1, 1)`, `(1, 2)`, and `(2, 2)`, is guaranteed to be surrounded and is flipped to `'X'`.

Testing the capture predicate directly on each interior `'O'` component of an $m \times n$ grid (with $m$ rows and $n$ columns) requires launching a search from every unvisited interior `'O'`, buffering all coordinates belonging to that component, and checking whether any cell touches the grid perimeter before committing to a flip. Without a global visited matrix, overlapping searches re-explore the same components repeatedly and degrade to $O((m \cdot n)^2)$ worst-case time; even with global marking, buffering coordinates per component adds unnecessary bookkeeping and auxiliary storage.

Let $m$ and $n$ be the row and column counts of `board`, and let $B = \{(r, c) \mid r \in \{0, m - 1\} \text{ or } c \in \{0, n - 1\}\}$ denote the set of perimeter cell coordinates $(r, c)$. An `'O'` cell survives if and only if there exists a path of orthogonally adjacent `'O'` cells connecting it to at least one cell in $B$. Inverting the direction of reachability yields an exact equivalence: the set of surviving `'O'` cells is precisely the set of cells reachable via a single multi-source breadth-first search seeded from all `'O'` cells in $B$. In the algorithm, the four border loops enqueue every `'O'` cell in $B$, the BFS loop overwrites each reachable `'O'` in place with `'#'`, and the final grid sweep restores `'#'` to `'O'` while flipping every unreached `'O'` to `'X'`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Inverting the query from interior-to-border to border-to-interior reduces capture detection to a single multi-source BFS from perimeter `'O'` cells. Overwriting reachable survivors with the temporary sentinel `'#'` encodes three disjoint cell states (`'X'`, `'O'`, `'#'`) directly inside `board`, eliminating a separate visited matrix.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Marking a cell with `'#'` only when it is dequeued permits multiple adjacent cells to enqueue the same interior `'O'` coordinate before it is popped, inflating the queue on dense `'O'` regions. Marking `board[nx][ny] = '#'` immediately upon enqueueing enforces the invariant that every cell enters the queue at most once. On grids with $m \le 2$ or $n \le 2$, every cell lies on the perimeter and no cell can be captured.

</div>

Tracing the $4 \times 4$ example grid demonstrates the three-phase progression:

| Phase | Action | Queue Contents | Cells Marked `'#'` | Remaining Interior `'O'` |
|---|---|---|---|---|
| 1. Border scan | Inspect perimeter rows `0, 3` and columns `0, 3`; only `(3, 1)` is `'O'` | `[(3, 1)]` | `{}` | `(1,1), (1,2), (2,2)` |
| 2. BFS pop `(3, 1)` | Mark `board[3][1] = '#'`; check neighbors `(2,1)='X'`, `(3,0)='X'`, `(3,2)='X'` | `[]` | `{(3, 1)}` | `(1,1), (1,2), (2,2)` |
| 3. Final sweep | Restore `'#' -> 'O'` at `(3, 1)`; flip unmarked `'O' -> 'X'` at `(1,1), (1,2), (2,2)` | `[]` | `{}` | `{}` |

```
1. BFS from every border 'O', marking reachable cells '#' (or a visited set)
2. Second pass: '#' -> 'O' (survive), 'O' -> 'X' (captured), 'X' stays
```

Because the multi-source BFS visits each border-connected cell once and ignores enclosed components entirely, total traversal and restoration work stays linear in the number of grid cells, $O(m \cdot n)$.

## Approach 1: Per-Region Interior DFS (Check-Then-Flip)

An intuitive baseline iterates over every interior `'O'` cell, runs a depth-first search to collect its connected component while checking whether any cell in the component touches the border, and flips the collected cells to `'X'` if none does. Although correct when combined with a global visited matrix, buffering component coordinates requires extra bookkeeping and can degrade to $O(\text{regions} \cdot m \cdot n)$ time if cells are re-explored without global marking.

## Approach 2: Border-Seeded Multi-Source BFS (Optimal)

```kotlin
class SurroundedRegionBfs {
    /**
     * @param board grid of 'X' and 'O' (modified in place)
     */
    fun solve(board: Array<CharArray>) {
        if (board.isEmpty() || board[0].isEmpty()) return

        val m = board.size
        val n = board[0].size
        val queue = ArrayDeque<Pair<Int, Int>>()

        // Add border 'O's to the queue
        for (i in 0 until m) {
            if (board[i][0] == 'O') queue.add(i to 0)
            if (board[i][n - 1] == 'O') queue.add(i to n - 1)
        }
        for (j in 0 until n) {
            if (board[0][j] == 'O') queue.add(0 to j)
            if (board[m - 1][j] == 'O') queue.add(m - 1 to j)
        }

        // BFS marking border-connected regions
        val dirs = arrayOf(1 to 0, -1 to 0, 0 to 1, 0 to -1)
        while (queue.isNotEmpty()) {
            val (x, y) = queue.removeFirst()
            board[x][y] = '#'              // survivor mark

            for ((dx, dy) in dirs) {
                val nx = x + dx
                val ny = y + dy
                if (nx in 0 until m && ny in 0 until n && board[nx][ny] == 'O') {
                    queue.add(nx to ny)
                }
            }
        }

        // Flip: '#' survives, remaining 'O' is captured
        for (i in 0 until m) {
            for (j in 0 until n) {
                when (board[i][j]) {
                    '#' -> board[i][j] = 'O'
                    'O' -> board[i][j] = 'X'
                }
            }
        }
    }
}
```

```java
import java.util.*;

public class SurroundedRegions {
    /**
     * @param board grid of 'X' and 'O' (modified in place)
     */
    public void solve(char[][] board) {
        int m = board.length, n = board[0].length;
        Queue<int[]> queue = new LinkedList<>();

        for (int i = 0; i < m; i++) {
            if (board[i][0] == 'O') queue.offer(new int[]{i, 0});
            if (board[i][n - 1] == 'O') queue.offer(new int[]{i, n - 1});
        }

        for (int j = 0; j < n; j++) {
            if (board[0][j] == 'O') queue.offer(new int[]{0, j});
            if (board[m - 1][j] == 'O') queue.offer(new int[]{m - 1, j});
        }

        int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

        while (!queue.isEmpty()) {
            int[] top = queue.poll();
            board[top[0]][top[1]] = '#';

            for (int[] d : dirs) {
                int nx = top[0] + d[0], ny = top[1] + d[1];
                if (nx >= 0 && nx < m && ny >= 0 && ny < n && board[nx][ny] == 'O') {
                    queue.offer(new int[]{nx, ny});
                }
            }
        }

        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (board[i][j] == '#') board[i][j] = 'O';
                else if (board[i][j] == 'O') board[i][j] = 'X';
            }
        }
    }
}
```

```cpp
#include <queue>
#include <vector>

class SurroundedRegions {
public:
    /**
     * @param board grid of 'X' and 'O' (modified in place)
     */
    void solve(std::vector<std::vector<char>>& board) {
        int m = board.size(), n = board[0].size();
        std::queue<std::pair<int, int>> queue;

        for (int i = 0; i < m; i++) {
            if (board[i][0] == 'O') queue.push({i, 0});
            if (board[i][n - 1] == 'O') queue.push({i, n - 1});
        }

        for (int j = 0; j < n; j++) {
            if (board[0][j] == 'O') queue.push({0, j});
            if (board[m - 1][j] == 'O') queue.push({m - 1, j});
        }

        int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

        while (!queue.empty()) {
            auto [x, y] = queue.front(); queue.pop();
            board[x][y] = '#';

            for (auto& d : dirs) {
                int nx = x + d[0], ny = y + d[1];
                if (nx >= 0 && nx < m && ny >= 0 && ny < n && board[nx][ny] == 'O') {
                    queue.push({nx, ny});
                }
            }
        }

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++) {
                if (board[i][j] == '#') board[i][j] = 'O';
                else if (board[i][j] == 'O') board[i][j] = 'X';
            }
    }
};
```

```python
from collections import deque

def solve(board: list[list[str]]) -> None:
    """
    @param board: grid of 'X' and 'O' (modified in place)
    """
    m, n = len(board), len(board[0])
    queue = deque()

    for i in range(m):
        if board[i][0] == "O":
            queue.append((i, 0))
        if board[i][n - 1] == "O":
            queue.append((i, n - 1))
    for j in range(n):
        if board[0][j] == "O":
            queue.append((0, j))
        if board[m - 1][j] == "O":
            queue.append((m - 1, j))

    while queue:
        x, y = queue.popleft()
        board[x][y] = "#"                    # survivor mark

        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < m and 0 <= ny < n and board[nx][ny] == "O":
                queue.append((nx, ny))

    for i in range(m):
        for j in range(n):
            if board[i][j] == "#":
                board[i][j] = "O"
            elif board[i][j] == "O":
                board[i][j] = "X"
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param board grid of 'X' and 'O' (modified in place)
    pub fn solve(board: &mut Vec<Vec<char>>) {
        let (m, n) = (board.len(), board[0].len());
        let mut queue = VecDeque::new();

        for i in 0..m {
            if board[i][0] == 'O' { queue.push_back((i, 0)); }
            if board[i][n - 1] == 'O' { queue.push_back((i, n - 1)); }
        }

        for j in 0..n {
            if board[0][j] == 'O' { queue.push_back((0, j)); }
            if board[m - 1][j] == 'O' { queue.push_back((m - 1, j)); }
        }

        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];

        while let Some((x, y)) = queue.pop_front() {
            board[x][y] = '#';               // survivor mark

            for (dx, dy) in dirs {
                let (nx, ny) = (x as i32 + dx, y as i32 + dy);
                if nx >= 0 && nx < m as i32 && ny >= 0 && ny < n as i32 && board[nx as usize][ny as usize] == 'O' {
                    queue.push_back((nx as usize, ny as usize));
                }
            }
        }

        for i in 0..m {
            for j in 0..n {
                if board[i][j] == '#' { board[i][j] = 'O'; }
                else if board[i][j] == 'O' { board[i][j] = 'X'; }
            }
        }
    }
}
```

## Dry Run

**Input:** the $4 \times 4$ board from the example above.

```
Border seeds: (3,1) is the only border 'O'.

BFS from (3,1): mark '#'.  neighbors: (2,1)='X', (3,0)='X', (3,2)='X', (3,2)... only (3,1) reached.
  (the interior O's at (1,1),(1,2),(2,2) are NOT connected to the border -> unmarked)

Flip pass: '#' (3,1) -> 'O' survives.  'O' at (1,1),(1,2),(2,2) -> 'X' captured.

Output: the expected grid ✓
```

The final sweep resolves all three cell states in a single pass: border-reachable survivors marked `'#'` are restored to `'O'`, unmarked interior `'O'` cells are flipped to `'X'`, and pre-existing `'X'` cells remain unchanged. Because the BFS never enters isolated interior components, unreachability from the perimeter serves directly as the capture predicate.

## Complexity

Let $m$ denote the number of rows and $n$ denote the number of columns in `board`.

**Time Complexity.** Scanning the four borders takes $O(m + n)$ time, the multi-source BFS visits each cell and its four neighbors at most once in $O(m \cdot n)$ time, and the final restoration sweep runs in $O(m \cdot n)$ time:

$$
T(m, n) = O(m \cdot n)
$$

Every grid cell is inspected a constant number of times across the perimeter scan, the four-directional BFS expansion, and the final in-place flip pass.

**Space Complexity.** In the worst case (a grid filled entirely with `'O'` cells), the BFS queue holds up to $O(m \cdot n)$ cell coordinates while the grid itself is modified in place:

$$
S(m, n) = O(m \cdot n)
$$

Overwriting survivors directly with `'#'` inside `board` avoids a separate visited matrix, leaving the BFS queue as the sole source of auxiliary memory.

## Variants and Follow-Ups

- **Rotting Oranges ([6.14](rotting-oranges.md)):** Uses the same multi-source BFS pattern, seeding the queue with all initially rotten oranges simultaneously to compute minimum propagation time.
- **Number of Islands (`grid/NumberOfIslands.kt`):** Applies the same four-directional grid BFS/DFS machinery with in-place marking to count connected components rather than partition border-connected versus interior regions.
- **Purpose of the `'#'` Intermediate Sentinel:** During traversal, the algorithm must distinguish among three mutually exclusive states: surviving `'O'` cells, captured `'O'` cells, and original `'X'` walls. Encoding survivors as `'#'` in place removes the need for an auxiliary $m \times n$ visited array and enables the final linear pass to perform both restoration and capture simultaneously. Note that marking `'#'` upon enqueueing rather than upon dequeueing prevents duplicate coordinates from entering the queue on dense `'O'` grids.
