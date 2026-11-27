# 6.14 Rotting Oranges

> **Source:** [`src/main/kotlin/grid/RottingOranges.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/RottingOranges.kt)
> **Pattern:** multi-source BFS with minute-fencing · **Core page**

## The Problem

Given an $m \times n$ grid where `0` denotes an empty cell, `1` denotes a fresh orange, and `2` denotes a rotten orange, every minute any fresh orange that is four-directionally adjacent (up, down, left, or right) to a rotten orange becomes rotten simultaneously. Return the **minimum number of minutes** that must elapse until no cell holds a fresh orange. If no fresh orange is present initially, return `0`; if at least one fresh orange can never become rotten, return `-1`.

- Constraints: $1 \le m, n \le 10$; every cell value is `0`, `1`, or `2`.

## Examples

```
Input:  grid = [[2,1,1],[1,1,0],[0,1,1]]
Output: 4
Explanation: Minute 1 rots (0,1) and (1,0); minute 2 rots (0,2) and (1,1);
             minute 3 rots (2,1); minute 4 rots (2,2). All 6 fresh oranges
             are rotten after 4 minutes.

Input:  grid = [[2,1,1],[0,1,1],[1,0,1]]
Output: -1
Explanation: The fresh orange at bottom-left cell (2,0) is isolated from all
             other oranges by empty cells at (1,0) and (2,1), so it can never
             rot via four-directional propagation.
```

<figure>
<img src="../figures/ch06_rotting_oranges.svg" alt="Rotting Oranges diagram"/>
</figure>

## Intuition: Seed Every Rotten Orange and Expand One Minute per BFS Level

Consider `grid = [[2,1,1],[1,1,0],[0,1,1]]`, which starts with one rotten orange at `(0, 0)` and `6` fresh oranges. At minute `0`, `(0, 0)` is the sole cell in the queue; at minute `1`, it rots its two orthogonal neighbors `(0, 1)` and `(1, 0)`; at minute `2`, both of those spread simultaneously to `(0, 2)` and `(1, 1)`. The wavefront continues one ring per minute until the far corner `(2, 2)` rots at minute `4` and the count of fresh oranges hits `0`.

### Why Baseline Approaches Fail

Simulating decay minute by minute via full-grid scans on an $m \times n$ grid of $m$ rows and $n$ columns (copying the grid each round so newly rotted cells do not propagate within the same minute) requires $O(T \cdot m \cdot n)$ time, where the elapsed time $T$ can reach $\Theta(m \cdot n)$ along a winding corridor, degrading to $O(m^2 n^2)$. Running an independent breadth-first search from each of the $R$ initially rotten cells and taking the per-cell minimum distance similarly degrades to $O(R \cdot m \cdot n)$. Depth-first search cannot determine shortest simultaneous arrival times without repeatedly relaxing already-visited cells.

### Structural Invariant

Seeding a single FIFO queue with every initially rotten orange at distance $0$ is equivalent to running a standard single-source BFS from a virtual supersource connected by zero-weight edges to every initial `2`. By the level-order invariant of BFS, every cell dequeued during level $t$ (corresponding to elapsed minute $t$) lies at shortest-path distance exactly $t$ from its nearest initially rotten source. In the algorithm, each `repeat(queue.size)` pass drains every rotten cell at minute `t`, flips each adjacent fresh cell from `1` to `2`, decrements `remainingFreshCount`, and enqueues it for minute `t + 1`. Consequently, the minimum time until all reachable fresh oranges rot equals the maximum BFS level reached, and all fresh oranges rot if and only if `remainingFreshCount` drops to $0$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Single-source BFS from [6.10](flood-fill.md) generalizes to concurrent propagation by enqueuing all initial sources at $t = 0$ and fencing each minute with `repeat(queue.size)`, as in [5.2](../ch05-trees/binary-tree-level-order-traversal.md). Marking `grid[nr][nc] = 2` at enqueue time guarantees each cell enters the queue at most once.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two boundary conditions require explicit handling. First, if `remainingFreshCount == 0` before BFS begins, return `0` immediately; otherwise, an input with no rotten oranges and no fresh oranges would skip the loop and return `minutes - 1 = -1`. Second, when the final wave of rotten oranges is dequeued, it produces no new neighbors yet still executes `minutes++`, so the elapsed time is `minutes - 1`.

</div>

### Intermediate State Progression

Tracing `grid = [[2,1,1],[1,1,0],[0,1,1]]` (6 initial fresh oranges):

| Level | Queue Snapshot (Start of Level) | Newly Rotted Cells | `remainingFreshCount` (End) | `minutes` (After Increment) |
|---|---|---|---|---|
| Seed | `[(0,0)]` | None | `6` | `0` |
| 0 | `[(0,0)]` | `(0,1), (1,0)` | `4` | `1` |
| 1 | `[(0,1), (1,0)]` | `(0,2), (1,1)` | `2` | `2` |
| 2 | `[(0,2), (1,1)]` | `(2,1)` | `1` | `3` |
| 3 | `[(2,1)]` | `(2,2)` | `0` | `4` |
| 4 | `[(2,2)]` | None (queue drains) | `0` | `5` (returns `5 - 1 = 4`) |

The level-fenced multi-source BFS structure is concise:

```
queue = all cells == 2; freshCount = count of 1s
minutes = 0
while queue not empty and freshCount > 0:
    repeat(queue.size):            # this level = one minute
        (r, c) = poll; for each neighbor:
            if grid[neighbor] == 1: rot it; freshCount--; enqueue
    minutes++
return freshCount == 0 ? minutes : -1
```

**Why enqueue all sources initially?** Decay propagates from every rotten orange simultaneously. Seeding one shared queue with all initial sources keeps every wavefront synchronized on the same clock, so the level depth equals the true elapsed time rather than a single-source distance.

**Why track the count of fresh oranges?** Detecting the `-1` outcome requires knowing whether any fresh orange remains unreachable after the queue empties. Maintaining `remainingFreshCount` incrementally avoids a post-traversal grid scan and supports an immediate `0` return when the input contains no fresh oranges.

**Why snapshot `queue.size` before polling?** At the start of each iteration, the queue contains the current minute's frontier; polling and enqueueing neighbors appends cells belonging to the next minute. Recording the current queue length separates the two frontiers, matching the level-fencing pattern in [5.2](../ch05-trees/binary-tree-level-order-traversal.md) and [6.1](word-ladder.md).

## Approach 1: Iterative Grid Simulation ($O(\text{minutes} \cdot mn)$)

Repeatedly scan the entire grid and mark fresh neighbors of rotten cells for the next time step until no further changes occur. This simulation is correct but requires $O(\text{minutes} \cdot mn)$ time.

## Approach 2: Multi-Source BFS (Reference Implementation, Optimal)

```kotlin
class RottingOranges {
    /**
     * @param grid 0=empty, 1=fresh, 2=rotten
     * @return     minutes until no fresh orange, or -1
     */
    fun orangesRotting(grid: Array<IntArray>): Int {
        val (rows, cols) = grid.size to grid[0].size
        val directions = arrayOf(Pair(0, 1), Pair(1, 0), Pair(0, -1), Pair(-1, 0))
        val queue: Queue<Pair<Int, Int>> = LinkedList()
        var remainingFreshCount = 0

        // Seed all rotten oranges and count the fresh ones
        grid.forEachIndexed { r, row ->
            row.forEachIndexed { c, value ->
                when (value) {
                    2 -> queue.add(Pair(r, c))
                    1 -> remainingFreshCount++
                }
            }
        }

        if (remainingFreshCount == 0) return 0     // nothing to rot

        var minutes = 0

        while (queue.isNotEmpty()) {
            repeat(queue.size) {                    // one minute = one full level
                val (r, c) = queue.poll()
                directions.forEach { (dr, dc) ->
                    val (nr, nc) = r + dr to c + dc
                    if (nr in 0 until rows && nc in 0 until cols && grid[nr][nc] == 1) {
                        grid[nr][nc] = 2            // rot it
                        remainingFreshCount--
                        queue.add(Pair(nr, nc))
                    }
                }
            }
            minutes++
        }

        return if (remainingFreshCount == 0) minutes - 1 else -1
    }
}
```

```java
import java.util.*;

public class RottingOranges {
    /**
     * @param grid 0=empty, 1=fresh, 2=rotten
     * @return     minutes until no fresh orange, or -1
     */
    public int orangesRotting(int[][] grid) {
        int rows = grid.length, cols = grid[0].length;
        int[][] dirs = {{0,1},{1,0},{0,-1},{-1,0}};
        Queue<int[]> queue = new LinkedList<>();
        int fresh = 0;

        for (int r = 0; r < rows; r++)               // seed sources, count fresh
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == 2) queue.offer(new int[]{r, c});
                else if (grid[r][c] == 1) fresh++;
            }

        if (fresh == 0) return 0;

        int minutes = 0;

        while (!queue.isEmpty()) {
            int size = queue.size();                 // one minute = one full level

            for (int k = 0; k < size; k++) {
                int[] cell = queue.poll();

                for (int[] d : dirs) {
                    int nr = cell[0] + d[0], nc = cell[1] + d[1];
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] == 1) {
                        grid[nr][nc] = 2;            // rot it
                        fresh--;
                        queue.offer(new int[]{nr, nc});
                    }
                }
            }
            minutes++;
        }

        return fresh == 0 ? minutes - 1 : -1;
    }
}
```

```cpp
#include <queue>
#include <vector>

class RottingOranges {
public:
    /**
     * @param grid 0=empty, 1=fresh, 2=rotten
     * @return     minutes until no fresh orange, or -1
     */
    int orangesRotting(std::vector<std::vector<int>>& grid) {
        int rows = grid.size(), cols = grid[0].size();
        std::vector<std::pair<int,int>> dirs = {{0,1},{1,0},{0,-1},{-1,0}};
        std::queue<std::pair<int,int>> queue;
        int fresh = 0;

        for (int r = 0; r < rows; r++)               // seed sources, count fresh
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == 2) queue.push({r, c});
                else if (grid[r][c] == 1) fresh++;
            }

        if (fresh == 0) return 0;

        int minutes = 0;

        while (!queue.empty()) {
            int size = queue.size();                 // one minute = one full level

            for (int k = 0; k < size; k++) {
                auto [r, c] = queue.front(); queue.pop();

                for (auto& [dr, dc] : dirs) {
                    int nr = r + dr, nc = c + dc;
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] == 1) {
                        grid[nr][nc] = 2;            // rot it
                        fresh--;
                        queue.push({nr, nc});
                    }
                }
            }
            minutes++;
        }

        return fresh == 0 ? minutes - 1 : -1;
    }
};
```

```python
from collections import deque

def oranges_rotting(grid: list[list[int]]) -> int:
    """
    @param grid: 0=empty, 1=fresh, 2=rotten
    @return:      minutes until no fresh orange, or -1
    """
    rows, cols = len(grid), len(grid[0])
    queue = deque()
    fresh = 0

    for r in range(rows):                       # seed sources, count fresh
        for c in range(cols):
            if grid[r][c] == 2:
                queue.append((r, c))
            elif grid[r][c] == 1:
                fresh += 1

    if fresh == 0:
        return 0

    minutes = 0

    while queue:
        for _ in range(len(queue)):             # one minute = one full level
            r, c = queue.popleft()

            for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                    grid[nr][nc] = 2            # rot it
                    fresh -= 1
                    queue.append((nr, nc))
        minutes += 1

    return minutes - 1 if fresh == 0 else -1
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param grid 0=empty, 1=fresh, 2=rotten
    /// @return     minutes until no fresh orange, or -1
    pub fn oranges_rotting(mut grid: Vec<Vec<i32>>) -> i32 {
        let (rows, cols) = (grid.len(), grid[0].len());
        let mut queue: VecDeque<(usize, usize)> = VecDeque::new();
        let mut fresh = 0;

        for r in 0..rows {                          // seed sources, count fresh
            for c in 0..cols {
                match grid[r][c] {
                    2 => queue.push_back((r, c)),
                    1 => fresh += 1,
                    _ => {}
                }
            }
        }

        if fresh == 0 { return 0; }

        let dirs = [(0i32, 1i32), (1, 0), (0, -1), (-1, 0)];
        let mut minutes = 0;

        while !queue.is_empty() {
            let size = queue.len();                 // one minute = one full level

            for _ in 0..size {
                let (r, c) = queue.pop_front().unwrap();

                for (dr, dc) in dirs {
                    let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                    if nr >= 0 && nr < rows as i32 && nc >= 0 && nc < cols as i32
                       && grid[nr as usize][nc as usize] == 1 {
                        grid[nr as usize][nc as usize] = 2;   // rot it
                        fresh -= 1;
                        queue.push_back((nr as usize, nc as usize));
                    }
                }
            }
            minutes += 1;
        }
        if fresh == 0 { minutes - 1 } else { -1 }
    }
}
```

## Dry Run

**Input:** `grid = [[2,1,1],[1,1,0],[0,1,1]]` (6 fresh oranges).

```
seed: queue = [(0,0)], fresh = 6.

minute 1: process (0,0)      -> rots (0,1), (1,0).   fresh 4.  queue = [(0,1),(1,0)]
minute 2: process both       -> (0,1) rots (0,2); (1,0) rots (1,1).  fresh 2.  queue = [(0,2),(1,1)]
minute 3: process both       -> (0,2) none; (1,1) rots (2,1).        fresh 1.  queue = [(2,1)]
minute 4: process (2,1)      -> rots (2,2).          fresh 0.  queue = [(2,2)]
minute 5: process (2,2)      -> no fresh neighbors.  queue drains.
minutes = 5 -> return 5 - 1 = 4 ✓
```

The final `minutes - 1` adjustment accounts for the trailing iteration: the last pass dequeues the final frontier whose cells have no remaining fresh neighbors (minute 5), so the actual elapsed time is one less than the total number of loop iterations. Checking `fresh == 0` distinguishes complete propagation (`4`) from an unreachable fresh orange separated by empty cells (`-1`).

## Complexity

**Time.** On a grid with $m$ rows and $n$ columns, each cell is enqueued and processed at most once:

$$
T(m, n) = O(m \cdot n)
$$

The initial scan inspects all $m \cdot n$ cells once to seed the queue, and each fresh cell flips from `1` to `2` at enqueue time so its four orthogonal neighbors are checked at most once.

**Space.** The BFS queue holds at most all $m \cdot n$ cells of the grid:

$$
S(m, n) = O(m \cdot n)
$$

Visited state is recorded in place by overwriting `grid[nr][nc]` from `1` to `2`, so the queue of pending coordinates is the only auxiliary structure.

## Variants and Follow-Ups

- **Flood Fill** ([6.10](flood-fill.md)): the single-source counterpart without level fencing.
- **Walls And Gates** ([17.11](../ch17-advanced-graphs/walls-and-gates.md)): applies the same multi-source BFS to record shortest distances into each empty room.
- **Shortest Path In Grid With Obstacles Elimination** ([6.31](shortest-path-in-grid-with-obstacles-elimination.md)): extends grid BFS to state tuples `(row, col, remaining_eliminations)`.
- **Interview follow-up:** "Why enqueue every rotten orange at once?" Decay spreads concurrently from all initial sources; running separate single-source traversals would overcount elapsed time whenever a cell reachable by source A at minute 2 is actually reached by source B at minute 1. A single level-fenced queue keeps all wavefronts synchronized.
