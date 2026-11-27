# Shortest Path in Binary Matrix

> **Source:** [`src/main/kotlin/array/ShortestPathInBinaryMatrix.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/ShortestPathInBinaryMatrix.kt)
> **Pattern:** 8-directional grid BFS · **Core page**

## The Problem

Given an $n \times n$ binary matrix `grid` where `0` represents an open cell and `1` represents a blocked cell, return the length of the shortest clear path from the top-left cell $(0, 0)$ to the bottom-right cell $(n - 1, n - 1)$. A clear path satisfies three conditions:

1. Every visited cell has value `0`.
2. Consecutive cells in the path are 8-directionally adjacent (sharing an edge or a corner).
3. The length of a path equals the number of visited cells, counting both endpoints.

Return `-1` if no clear path exists.

- Constraints: $1 \le n \le 100$; `grid[r][c]` is `0` or `1`.

## Examples

```
Input:  grid = [[0,1],[1,0]]
Output: 2
Explanation: The diagonal step (0,0) -> (1,1) visits 2 open cells.

Input:  grid = [[0,0,0],[1,1,0],[1,1,0]]
Output: 4
Explanation: (0,0) -> (0,1) -> (1,2) -> (2,2) visits 4 open cells.

Input:  grid = [[1,0,0],[1,1,0],[1,1,0]]
Output: -1
Explanation: The starting cell (0,0) is blocked.
```

<figure>
<img src="../figures/ch06_shortest_path_in_binary_matrix.svg" alt="Shortest Path in Binary Matrix diagram"/>
</figure>

## Intuition: Expanding Concentric 8-Directional Wavefronts

Consider the $3 \times 3$ grid `[[0,0,0],[1,1,0],[1,1,0]]`. Starting at `(0, 0)` with path length `1`, the only open 8-directional neighbor is `(0, 1)` at distance `2`. From `(0, 1)`, two unvisited open neighbors become reachable at distance `3`: `(0, 2)` horizontally and `(1, 2)` diagonally. Moving diagonally from `(0, 1)` directly to `(1, 2)` bypasses `(0, 2)` and reaches the target `(2, 2)` at distance `4`, whereas a 4-directional walk would require `5` cells.

### Why Baseline Approaches Fail

Backtracking with depth-first search (DFS) explores all simple clear paths from `(0, 0)` to `(n - 1, n - 1)` and records the minimum length. Because every cell has up to eight neighbors, the number of simple paths grows exponentially in the grid area $n^2$, producing $O(8^{n^2})$ worst-case time. Even with per-cell best-distance pruning, DFS can relax the same cell repeatedly whenever a shorter path is discovered later in the recursion tree.

### Structural Invariant

Model the matrix as an unweighted undirected graph $G = (V, E)$ where $V = \{(r, c) \mid 0 \le r, c < n,\ \text{grid}[r][c] = 0\}$ and two vertices share an edge when $\max(|r_1 - r_2|, |c_1 - c_2|) = 1$. Let $d(r, c)$ denote the minimum number of cells on a clear path from $(0, 0)$ to $(r, c)$, with $d(0, 0) = 1$.

Breadth-first search (BFS) maintains a FIFO queue whose entries have non-decreasing distances: every cell currently in the queue has distance either $k$ or $k + 1$ for some integer $k \ge 1$. When a cell $(r, c)$ with distance $k$ is dequeued, all cells at distance strictly less than $k$ have already been expanded. Consequently, the first time any unvisited neighbor $(r', c')$ is discovered, its shortest path length is guaranteed to be $k + 1$. Marking $(r', c')$ as visited before enqueuing guarantees that each open cell enters the queue at most once, and the first time $(n - 1, n - 1)$ is dequeued yields the globally optimal path length.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every step in an unweighted grid has identical cost $1$, so FIFO breadth-first search discovers cells in strictly non-decreasing order of distance. The first arrival at $(n - 1, n - 1)$ is provably shortest without needing a priority queue.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Check both `grid[0][0] == 1` and `grid[n - 1][n - 1] == 1` before starting BFS, and handle the $1 \times 1$ case `[[0]]`, which immediately returns `1`. Marking `grid[0][0]` as visited when seeding the queue prevents `(0, 0)` from being re-enqueued by its neighbors; in the reference Kotlin code below, marking happens on neighbor expansion, so `(0, 0)` could be checked once from an adjacent cell before being marked.

</div>

### Intermediate State Progression

Tracing `grid = [[0,0,0],[1,1,0],[1,1,0]]`:

| Step | Dequeued `(r, c, dist)` | Valid Unvisited Neighbors Enqueued | Queue After Step |
|---|---|---|---|
| Init | None | `(0, 0, 1)` | `[(0,0,1)]` |
| 1 | `(0, 0, 1)` | `(0, 1, 2)` | `[(0,1,2)]` |
| 2 | `(0, 1, 2)` | `(0, 2, 3), (1, 2, 3)` | `[(0,2,3), (1,2,3)]` |
| 3 | `(0, 2, 3)` | None (all neighbors blocked or visited) | `[(1,2,3)]` |
| 4 | `(1, 2, 3)` | `(2, 2, 4)` | `[(2,2,4)]` |
| 5 | `(2, 2, 4)` | Target reached | Return `4` |

## Approach 1: Exhaustive DFS Backtracking ($O(8^{n^2})$)

A recursive DFS marks the current cell visited, recurses into all 8 unvisited open neighbors, tracks the shortest path length upon reaching $(n - 1, n - 1)$, and unmarks the cell upon backtracking. Because a cell can lie on exponentially many distinct paths, this approach times out for grids larger than $n \approx 6$.

## Approach 2: 8-Directional Breadth-First Search (Reference Implementation, Optimal)

```kotlin
import java.util.*

class ShortestPathInBinaryMatrix {
    data class State(val row: Int, val col: Int, val dist: Int)

    fun shortestPathBinaryMatrix(grid: Array<IntArray>): Int {
        val n = grid.size
        val m = grid[0].size

        // Early return if start or end is blocked
        if (grid[0][0] == 1 || grid[n - 1][m - 1] == 1) return -1

        // Directions for 8 neighbors (horizontal, vertical, and diagonal)
        val directions = arrayOf(
            -1 to 0, 1 to 0, 0 to -1, 0 to 1,  // Left, right, up, down
            -1 to -1, -1 to 1, 1 to -1, 1 to 1 // Diagonal directions
        )

        val queue = LinkedList<State>()
        queue.add(State(0, 0, 1))  // Start at (0,0) with distance 1

        while (queue.isNotEmpty()) {
            val (row, col, dist) = queue.poll()

            // If we reached the bottom-right corner
            if (row == n - 1 && col == m - 1) return dist

            // Explore all 8 possible directions
            for ((dr, dc) in directions) {
                val (newRow, newCol) = row + dr to col + dc

                // Skip invalid positions or visited cells
                if (newRow !in 0 until n || newCol !in 0 until m || grid[newRow][newCol] != 0)
                    continue

                // Mark the cell as visited and add it to the queue
                grid[newRow][newCol] = 2
                queue.add(State(newRow, newCol, dist + 1))
            }
        }

        return -1  // No path found
    }
}
```

```java
import java.util.ArrayDeque;
import java.util.Queue;

public class ShortestPathInBinaryMatrix {
    private static final int[][] DIRECTIONS = {
        {-1, 0}, {1, 0}, {0, -1}, {0, 1},
        {-1, -1}, {-1, 1}, {1, -1}, {1, 1}
    };

    public int shortestPathBinaryMatrix(int[][] grid) {
        int n = grid.length;
        int m = grid[0].length;

        if (grid[0][0] == 1 || grid[n - 1][m - 1] == 1) {
            return -1;
        }

        Queue<int[]> queue = new ArrayDeque<>();
        grid[0][0] = 2;
        queue.offer(new int[]{0, 0, 1});

        while (!queue.isEmpty()) {
            int[] curr = queue.poll();
            int row = curr[0];
            int col = curr[1];
            int dist = curr[2];

            if (row == n - 1 && col == m - 1) {
                return dist;
            }

            for (int[] dir : DIRECTIONS) {
                int nr = row + dir[0];
                int nc = col + dir[1];
                if (nr < 0 || nr >= n || nc < 0 || nc >= m || grid[nr][nc] != 0) {
                    continue;
                }

                grid[nr][nc] = 2;
                queue.offer(new int[]{nr, nc, dist + 1});
            }
        }

        return -1;
    }
}
```

```cpp
#include <array>
#include <queue>
#include <tuple>
#include <vector>

class ShortestPathInBinaryMatrix {
public:
    int shortestPathBinaryMatrix(std::vector<std::vector<int>>& grid) {
        int n = static_cast<int>(grid.size());
        int m = static_cast<int>(grid[0].size());

        if (grid[0][0] == 1 || grid[n - 1][m - 1] == 1) {
            return -1;
        }

        constexpr std::array<std::pair<int, int>, 8> directions = {{
            {-1, 0}, {1, 0}, {0, -1}, {0, 1},
            {-1, -1}, {-1, 1}, {1, -1}, {1, 1}
        }};

        std::queue<std::tuple<int, int, int>> q;
        grid[0][0] = 2;
        q.emplace(0, 0, 1);

        while (!q.empty()) {
            auto [row, col, dist] = q.front();
            q.pop();

            if (row == n - 1 && col == m - 1) {
                return dist;
            }

            for (auto [dr, dc] : directions) {
                int nr = row + dr;
                int nc = col + dc;
                if (nr < 0 || nr >= n || nc < 0 || nc >= m || grid[nr][nc] != 0) {
                    continue;
                }

                grid[nr][nc] = 2;
                q.emplace(nr, nc, dist + 1);
            }
        }

        return -1;
    }
};
```

```python
from collections import deque

def shortest_path_binary_matrix(grid: list[list[int]]) -> int:
    n, m = len(grid), len(grid[0])
    if grid[0][0] == 1 or grid[n - 1][m - 1] == 1:
        return -1

    directions = (
        (-1, 0), (1, 0), (0, -1), (0, 1),
        (-1, -1), (-1, 1), (1, -1), (1, 1),
    )

    grid[0][0] = 2
    queue: deque[tuple[int, int, int]] = deque([(0, 0, 1)])

    while queue:
        row, col, dist = queue.popleft()
        if row == n - 1 and col == m - 1:
            return dist

        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if 0 <= nr < n and 0 <= nc < m and grid[nr][nc] == 0:
                grid[nr][nc] = 2
                queue.append((nr, nc, dist + 1))

    return -1
```

```rust
use std::collections::VecDeque;

impl Solution {
    pub fn shortest_path_binary_matrix(mut grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let m = grid.first().map_or(0, Vec::len);
        if n == 0 || m == 0 || grid[0][0] == 1 || grid[n - 1][m - 1] == 1 {
            return -1;
        }

        const DIRECTIONS: [(isize, isize); 8] = [
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (-1, 1), (1, -1), (1, 1),
        ];

        let mut queue = VecDeque::new();
        grid[0][0] = 2;
        queue.push_back((0usize, 0usize, 1i32));

        while let Some((row, col, dist)) = queue.pop_front() {
            if row == n - 1 && col == m - 1 {
                return dist;
            }

            for (dr, dc) in DIRECTIONS {
                let Some(nr) = row.checked_add_signed(dr) else {
                    continue;
                };
                let Some(nc) = col.checked_add_signed(dc) else {
                    continue;
                };

                if nr >= n || nc >= m || grid[nr][nc] != 0 {
                    continue;
                }

                grid[nr][nc] = 2;
                queue.push_back((nr, nc, dist + 1));
            }
        }

        -1
    }
}
```

## Dry Run

**Input:** `grid = [[0,0,0],[1,1,0],[1,1,0]]` ($n = 3, m = 3$).

```
init:   grid[0][0]=2, queue=[(0,0,1)]
pop (0,0,1) -> open neighbor (0,1): mark grid[0][1]=2, enqueue (0,1,2)
pop (0,1,2) -> open neighbors (0,2), (1,2): mark both 2, enqueue (0,2,3), (1,2,3)
pop (0,2,3) -> all 8 neighbors out of bounds, blocked, or already 2
pop (1,2,3) -> open neighbor (2,2): mark grid[2][2]=2, enqueue (2,2,4)
pop (2,2,4) -> (2,2) == (n-1, m-1) -> return 4
```

## Complexity

**Time.** Let $n$ be the number of rows and $m$ be the number of columns (for a square matrix, $m = n$). Each cell transitions from `0` to `2` at most once, enters the queue at most once, and inspects at most $8$ neighbors in $O(1)$ time per neighbor:

$$
T(n, m) = O(n \cdot m) = O(n^2)
$$

**Space.** Visited cells are marked in place by overwriting `0` with `2`. The BFS queue holds at most $O(n \cdot m)$ frontier cells in the worst case (for an $n \times n$ grid, $O(n^2)$):

$$
S(n, m) = O(n \cdot m) = O(n^2)
$$

If mutating the input matrix is disallowed, a separate `visited` boolean grid adds $O(n \cdot m)$ auxiliary space without changing the asymptotic bound.

## Variants and Follow-Ups

- **Rotting Oranges** ([rotting-oranges.md](rotting-oranges.md)): extends grid BFS to multiple simultaneous starting sources using 4-directional edges.
- **Shortest Path in a Grid with Obstacles Elimination** ([shortest-path-in-grid-with-obstacles-elimination.md](shortest-path-in-grid-with-obstacles-elimination.md)): augments the BFS state with remaining obstacle-removal quota `(row, col, k)`.
- **A* Heuristic Search:** On large sparse grids, replacing the FIFO queue with a min-heap prioritized by `dist + max(|n - 1 - r|, |m - 1 - c|)` (Chebyshev distance, which is admissible and consistent for 8-directional moves) prunes exploration away from the target while preserving shortest-path optimality.
