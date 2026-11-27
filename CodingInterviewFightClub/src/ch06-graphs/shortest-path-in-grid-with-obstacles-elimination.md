# 6.31 Shortest Path In Grid With Obstacles Elimination

> **Source**: [`src/main/kotlin/grid/a_star/ShortestPathInGridWithObstaclesElimination.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/a_star/ShortestPathInGridWithObstaclesElimination.kt)
> **Pattern**: BFS over (row, col, k) states · **Core page**

## The Problem

Given an $m \times n$ 0-indexed binary matrix `grid` where `0` represents an empty cell and `1` represents an obstacle, movement is 4-directional (up, down, left, or right) between adjacent cells within the grid bounds. Return the minimum number of steps (edges) in a path from the top-left cell `(0, 0)` to the bottom-right cell `(m - 1, n - 1)` that eliminates at most `k` obstacles, or `-1` if no such path exists. If $m = 1$ and $n = 1$, the start and target coincide and the shortest path length is `0`.

- Constraints: $1 \le m, n \le 40$; $0 \le k \le m \cdot n$; `grid[r][c]` is `0` or `1`; `grid[0][0] == grid[m - 1][n - 1] == 0`.

## Examples

```
Input:  grid = [[0,0,0],[1,1,0],[0,0,0],[0,1,1],[0,0,0]], k = 1
Output: 6
Explanation: Eliminating the single obstacle at (1, 0) opens the shortest path
             (0, 0) -> (1, 0) -> (2, 0) -> (3, 0) -> (4, 0) -> (4, 1) -> (4, 2),
             which takes 6 steps. Avoiding all obstacles requires 10 steps.

Input:  grid = [[0,1,1],[1,1,1],[1,0,0]], k = 1
Output: -1
Explanation: Every 4-directional path from (0, 0) to (2, 2) must pass through at least
             2 obstacles (for example, (0, 1) and (1, 1)). With k = 1, no valid path
             exists, so the result is -1.
```

<figure>
<img src="../figures/ch06_shortest_path_in_grid_with_obstacles_elimination.svg" alt="Shortest Path In Grid With Obstacles Elimination diagram"/>
</figure>

## Intuition: Augment the BFS State with Remaining Eliminations

Consider `grid = [[0,0,0],[1,1,0],[0,0,0],[0,1,1],[0,0,0]]` with elimination budget `k = 1`, moving from `(0, 0)` to `(4, 2)`. Staying on open `0` cells winds back and forth across all five rows in `10` steps. Spending the single elimination immediately on the obstacle at `(1, 0)` lowers `remaining` from `1` to `0` and opens a direct 6-step corridor straight down column `0` and across row `4` to `(4, 2)`.

### Why Baseline Approaches Fail

Standard 2D grid BFS on an $m \times n$ grid maintains a boolean `visited[r][c]` matrix indexed by row `r` and column `c` and discards any subsequent arrival at `(r, c)`. With an obstacle-elimination budget of `k`, this assumption breaks: the shortest prefix to `(r, c)` might spend elimination budget that is required to clear a later barrier, whereas a longer prefix arriving at `(r, c)` with more eliminations remaining can still reach `(m - 1, n - 1)`. Conversely, exhaustive depth-first backtracking over all paths with at most `k` eliminations explores exponentially many routes on a $40 \times 40$ grid.

### Structural Invariant

Augment each BFS node to a state `(r, c, steps, remaining)`, where `(r, c)` is the cell coordinate, `steps` is the path length so far, and `remaining` is the number of obstacle eliminations left after entering `(r, c)`. Let `visited[r][c]` store the largest remaining budget seen at `(r, c)` so far, and for an adjacent cell `(nr, nc)`, let `newK = remaining - grid[nr][nc]` be the budget left after stepping into it. Because unweighted BFS dequeues states in monotonically non-decreasing order of `steps`, any subsequent arrival at `(nr, nc)` with `newK <= visited[nr][nc]` has both at least as many steps and no more remaining eliminations. Such a state is Pareto-dominated and can never yield a strictly shorter valid path to the target. Therefore, retaining only transitions that satisfy `newK >= 0` and `newK > visited[nr][nc]` preserves exact optimality while bounding the number of visits per cell to at most $k + 1$. In the algorithm, any transition failing this guard is dropped immediately, while every passing transition raises `visited[nr][nc]` to `newK` and enqueues `(nr, nc, steps + 1, newK)`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Recording the maximum remaining elimination budget `visited[r][c]` per cell collapses a 3D boolean table `visited[r][c][k]` into a 2D integer array. Monotonic BFS step order guarantees that any later visit with `newK <= visited[r][c]` is strictly dominated and can be pruned safely.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Every entry of `visited` must be initialized to `-1`, not `0`. A path that spends its final elimination arrives with `newK == 0`, which is a valid state; initializing `visited` to `0` would cause `newK > visited[nr][nc]` to evaluate to `0 > 0` (false) and erroneously discard all zero-budget transitions.

</div>

### Intermediate State Progression

Tracing `grid = [[0,0,0],[1,1,0],[0,0,0],[0,1,1],[0,0,0]]` with `k = 1` along the shortest-path frontier from `(0, 0)` to `(4, 2)`:

| Step | Popped `(r, c, steps, k)` | Key Transitions Evaluated | Updated `visited` Entries |
|---|---|---|---|
| 0 | `(0, 0, 0, 1)` | `(1, 0, 1, 0)` (obstacle, accepted), `(0, 1, 1, 1)` (open, accepted) | `visited[1][0] = 0`, `visited[0][1] = 1` |
| 1 | `(1, 0, 1, 0)` | `(2, 0, 2, 0)` (open, accepted); `(1, 1)` rejected (`newK = -1`) | `visited[2][0] = 0` |
| 2 | `(2, 0, 2, 0)` | `(3, 0, 3, 0)` (open, accepted), `(2, 1, 3, 0)` (open, accepted) | `visited[3][0] = 0`, `visited[2][1] = 0` |
| 3 | `(3, 0, 3, 0)` | `(4, 0, 4, 0)` (open, accepted); `(3, 1)` rejected (`newK = -1`) | `visited[4][0] = 0` |
| 4 | `(4, 0, 4, 0)` | `(4, 1, 5, 0)` (open, accepted) | `visited[4][1] = 0` |
| 5 | `(4, 1, 5, 0)` | `(4, 2, 6, 0)` (open, accepted) | `visited[4][2] = 0` |
| 6 | `(4, 2, 6, 0)` | Target `(4, 2)` reached | Return `6` |

The augmented state representation and dominance check map directly to BFS:

```kotlin
data class State(val r: Int, val c: Int, val steps: Int, val k: Int)

// BFS: pop a state; for each neighbor:
//   if grid[nr][nc] == 1 and state.k > 0 -> push with k-1
//   if grid[nr][nc] == 0 -> push with same k
// visited[r][c] = max remaining k seen (prune weaker states)
```

**Why store the maximum remaining `k` per cell?** Two paths reaching `(r, c)` with different remaining budgets are incomparable in general: a later arrival with strictly more eliminations remaining may still succeed where an earlier arrival failed. Conversely, because BFS visits states in non-decreasing order of step count, any subsequent arrival at `(r, c)` with `newK <= visited[r][c]` is strictly dominated in both steps and remaining budget and can be pruned safely.

## Approach 1: State-Space BFS over `(r, c, k)` (Reference Implementation, Optimal)

```kotlin
import java.util.*

class ShortestPathInGridWithObstaclesElimination {
    data class State(val r: Int, val c: Int, val steps: Int, val k: Int)

    /**
     * @param grid 0/1 grid
     * @param k    max obstacle eliminations
     * @return     shortest path length or -1
     */
    fun shortestPath(grid: Array<IntArray>, k: Int): Int {
        val rows = grid.size
        val cols = grid[0].size
        val dirs = listOf(1 to 0, -1 to 0, 0 to 1, 0 to -1)

        val visited = Array(rows) { IntArray(cols) { -1 } }   // max k seen per cell
        val queue = ArrayDeque<State>()
        queue.add(State(0, 0, 0, k))
        visited[0][0] = k

        while (queue.isNotEmpty()) {
            val (r, c, steps, remaining) = queue.removeFirst()

            if (r == rows - 1 && c == cols - 1) return steps

            for ((dr, dc) in dirs) {
                val nr = r + dr
                val nc = c + dc

                if (nr !in 0 until rows || nc !in 0 until cols) continue

                val newK = remaining - grid[nr][nc]
                if (newK >= 0 && newK > visited[nr][nc]) {
                    visited[nr][nc] = newK
                    queue.add(State(nr, nc, steps + 1, newK))
                }
            }
        }
        return -1
    }
}
```

```java
import java.util.*;

public class ShortestPathInGridWithObstaclesElimination {
    private static class State {
        int r, c, steps, k;
        State(int r, int c, int steps, int k) { this.r = r; this.c = c; this.steps = steps; this.k = k; }
    }

    /**
     * @param grid 0/1 grid
     * @param k    max obstacle eliminations
     * @return     shortest path length or -1
     */
    public int shortestPath(int[][] grid, int k) {
        int rows = grid.length, cols = grid[0].length;
        int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        int[][] visited = new int[rows][cols];

        for (int[] row : visited) Arrays.fill(row, -1);

        Queue<State> queue = new LinkedList<>();
        queue.offer(new State(0, 0, 0, k));
        visited[0][0] = k;

        while (!queue.isEmpty()) {
            State s = queue.poll();

            if (s.r == rows - 1 && s.c == cols - 1) return s.steps;

            for (int[] d : dirs) {
                int nr = s.r + d[0], nc = s.c + d[1];
                if (nr < 0 || nc < 0 || nr >= rows || nc >= cols) continue;

                int nk = s.k - grid[nr][nc];
                if (nk >= 0 && nk > visited[nr][nc]) {
                    visited[nr][nc] = nk;
                    queue.offer(new State(nr, nc, s.steps + 1, nk));
                }
            }
        }

        return -1;
    }
}
```

```cpp
#include <vector>
#include <queue>
#include <cstring>

class ShortestPathInGridWithObstaclesElimination {
    struct State { int r, c, steps, k; };

public:
    /**
     * @param grid 0/1 grid
     * @param k    max obstacle eliminations
     * @return     shortest path length or -1
     */
    int shortestPath(std::vector<std::vector<int>>& grid, int k) {
        int rows = grid.size(), cols = grid[0].size();
        int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        std::vector<std::vector<int>> visited(rows, std::vector<int>(cols, -1));

        std::queue<State> q;
        q.push({0, 0, 0, k});
        visited[0][0] = k;

        while (!q.empty()) {
            auto s = q.front(); q.pop();

            if (s.r == rows - 1 && s.c == cols - 1) return s.steps;

            for (auto& d : dirs) {
                int nr = s.r + d[0], nc = s.c + d[1];
                if (nr < 0 || nc < 0 || nr >= rows || nc >= cols) continue;

                int nk = s.k - grid[nr][nc];
                if (nk >= 0 && nk > visited[nr][nc]) {
                    visited[nr][nc] = nk;
                    q.push({nr, nc, s.steps + 1, nk});
                }
            }
        }

        return -1;
    }
};
```

```python
from collections import deque

def shortest_path(grid: list[list[int]], k: int) -> int:
    """
    @param grid: 0/1 grid
    @param k:    max obstacle eliminations
    @return:     shortest path length or -1
    """
    rows, cols = len(grid), len(grid[0])
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))

    visited = [[-1] * cols for _ in range(rows)]
    queue = deque([(0, 0, 0, k)])
    visited[0][0] = k

    while queue:
        r, c, steps, remaining = queue.popleft()

        if (r, c) == (rows - 1, cols - 1):
            return steps

        for dr, dc in dirs:
            nr, nc = r + dr, c + dc

            if 0 <= nr < rows and 0 <= nc < cols:
                nk = remaining - grid[nr][nc]
                if nk >= 0 and nk > visited[nr][nc]:
                    visited[nr][nc] = nk
                    queue.append((nr, nc, steps + 1, nk))

    return -1
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param grid 0/1 grid
    /// @param k    max obstacle eliminations
    /// @return     shortest path length or -1
    pub fn shortest_path(grid: Vec<Vec<i32>>, k: i32) -> i32 {
        let (rows, cols) = (grid.len(), grid[0].len());
        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];

        let mut visited = vec![vec![-1; cols]; rows];
        let mut queue: VecDeque<(usize, usize, i32, i32)> = VecDeque::new();
        queue.push_back((0, 0, 0, k));
        visited[0][0] = k;

        while let Some((r, c, steps, remaining)) = queue.pop_front() {
            if r == rows - 1 && c == cols - 1 { return steps; }

            for (dr, dc) in dirs {
                let nr = r as i32 + dr;
                let nc = c as i32 + dc;

                if nr >= 0 && nc >= 0 && (nr as usize) < rows && (nc as usize) < cols {
                    let nk = remaining - grid[nr as usize][nc as usize];
                    if nk >= 0 && nk > visited[nr as usize][nc as usize] {
                        visited[nr as usize][nc as usize] = nk;
                        queue.push_back((nr as usize, nc as usize, steps + 1, nk));
                    }
                }
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `grid = [[0,0,0],[1,1,0],[0,0,0],[0,1,1],[0,0,0]]` with `k = 1`.

```
Start: (0,0, steps=0, k=1), visited[0][0] = 1
Step 1: (0,0) -> (1,0) [obstacle, k=0], visited[1][0] = 0
Step 2: (1,0) -> (2,0) [open,     k=0], visited[2][0] = 0
Step 3: (2,0) -> (3,0) [open,     k=0], visited[3][0] = 0
Step 4: (3,0) -> (4,0) [open,     k=0], visited[4][0] = 0
Step 5: (4,0) -> (4,1) [open,     k=0], visited[4][1] = 0
Step 6: (4,1) -> (4,2) [target,   k=0] -> return 6
```

## Complexity

**Time.** Let $R = m$ be the number of rows, $C = n$ be the number of columns, and $k$ be the maximum obstacle-elimination budget. Each cell is enqueued at most $k + 1$ times (once per strictly larger remaining budget):

$$
T = O(R \cdot C \cdot k)
$$

Because `visited[nr][nc]` starts at `-1` and increases strictly on every accepted push (at most from `0` up to `k`), the BFS dequeues at most $R \cdot C \cdot (k + 1)$ states and checks four neighbors per state.

**Space.** The 2D `visited` matrix requires $O(R \cdot C)$ space, and the queue holds at most $O(R \cdot C \cdot k)$ states (bounded by $O(R \cdot C)$ for the `visited` table):

$$
S = O(R \cdot C)
$$

Replacing a 3D boolean table with a 2D integer matrix stores one maximum remaining budget per grid cell, while active frontier tuples remain in the FIFO queue until dequeued.

## Variants and Follow-Ups

- **Interview follow-up:** "Why is storing `visited[r][c] = max k` sufficient instead of a full 3D boolean table?" Because BFS explores states in non-decreasing order of step count, any earlier visit to `(r, c)` has fewer or equal steps. If that earlier visit also had at least as many remaining eliminations, no later visit with a smaller or equal remaining budget can lead to a shorter valid path, so pruning strictly dominated states preserves exactness while bounding memory.
