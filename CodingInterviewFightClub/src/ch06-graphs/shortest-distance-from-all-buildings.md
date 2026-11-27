# 6.30 Shortest Distance From All Buildings

> **Source**: [`src/main/kotlin/grid/ShortestDistanceFromAllBuildings.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/ShortestDistanceFromAllBuildings.kt)
> **Pattern**: multi-source BFS with reach counts · **Core page**

## The Problem

Given an $R \times C$ grid where `0` represents empty land that can be traversed freely, `1` represents a building that cannot be passed through, and `2` represents an impassable obstacle, choose a single empty land cell (`0`) that minimizes the **sum of shortest-path distances** to every building in the grid. Movement is four-directional (up, down, left, or right) with each step costing distance `1`, and paths may pass only through empty land cells (`0`). Return the minimum total distance, or `-1` if no empty land cell can reach all buildings.

- Constraints: $1 \le R, C \le 100$; cell values are `0`, `1`, or `2`; at least one building exists in the grid.

## Examples

```
Input:  grid = [[1,0,2,0,1],[0,0,0,0,0],[0,0,1,0,0]]
Output: 7
Explanation: The three buildings sit at (0,0), (0,4), and (2,2), with an obstacle
             at (0,2). Empty cell (1,2) is at shortest-path distance 3 from (0,0),
             3 from (0,4), and 1 from (2,2), yielding a total distance of
             3 + 3 + 1 = 7, which is minimal among all empty cells.

Input:  grid = [[1,2,0]]
Output: -1
Explanation: The obstacle at (0,1) blocks the only empty cell (0,2) from reaching
             the building at (0,0), so no valid site exists and the result is -1.
```

<figure>
<img src="../figures/ch06_shortest_distance_from_all_buildings.svg" alt="Shortest Distance From All Buildings diagram"/>
</figure>

## Intuition: Per-Building BFS with Decrementing Reachability Markers

Consider `grid = [[1,0,2,0,1],[0,0,0,0,0],[0,0,1,0,0]]`, which has three buildings at `(0, 0)`, `(0, 4)`, and `(2, 2)` and an obstacle at `(0, 2)`. Launching a BFS from `(0, 0)` reaches the central empty cell `(1, 2)` in `3` steps and stamps it `-1`; the second BFS from `(0, 4)` enters only cells stamped `-1`, reaches `(1, 2)` in `3` steps (raising its running total to `6`), and stamps it `-2`; the third BFS from `(2, 2)` enters only cells stamped `-2`, reaches `(1, 2)` in `1` step (running total `7`), and stamps it `-3`. Any cell that finishes with stamp `-3` is reachable from all three buildings, and `(1, 2)` achieves the minimum sum `7`.

### Why Baseline Approaches Fail

On an $R \times C$ grid with $R$ rows, $C$ columns, $E$ empty land cells (`0`), and $B$ buildings (`1`), running a breadth-first search from every empty cell to measure its distance to all buildings takes $O(E \cdot R \cdot C)$ time. In typical grids with few buildings and many open cells ($E \gg B$), searching from empty land performs far more traversals than searching from buildings. Even when reversing the direction to run one BFS per building, an unfiltered traversal allocates a fresh `visited` matrix for every building and repeatedly explores pockets of empty land that are already unreachable from earlier buildings.

### Structural Invariant

Let $B$ be the total number of buildings, and for each 1-based building index $i \in \{1, \dots, B\}$, let $R_i$ denote the set of empty cells reachable from the $i$-th building without passing through obstacles (`2`) or other buildings (`1`). A candidate cell is valid if and only if it belongs to the common intersection $\bigcap_{i=1}^{B} R_i$. Maintain an integer marker `emptyLandValue` initialized to `0` and decremented by $1$ after each building's BFS. During the $i$-th BFS (where `emptyLandValue == -(i - 1)`), expand only into adjacent cells whose grid value equals `emptyLandValue`, immediately updating each visited cell to `emptyLandValue - 1` and adding the current BFS level `distance` to `totalDistance[nr][nc]`. By induction on $i$, after $i$ traversals, a cell holds value $-i$ if and only if it belongs to $\bigcap_{j=1}^{i} R_j$, and `totalDistance[r][c]` equals the exact sum of shortest-path distances from the first $i$ buildings. In the algorithm, the single guard `grid[nr][nc] == emptyLandValue` enforces this intersection directly: any pocket missed by an earlier building retains a larger marker, so later traversals skip it without enqueuing or updating `totalDistance`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Decrementing the expected `emptyLandValue` marker (`0`, `-1`, `-2`, ...) in place unifies three roles in a single grid write: it acts as the per-BFS visited flag, tracks how many buildings have reached each cell, and prunes dead regions unreachable from earlier buildings.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Paths may traverse only empty land, never buildings (`1`) or obstacles (`2`). Restricting transitions to `grid[nr][nc] == emptyLandValue` enforces both impassability and visited-state checks simultaneously. Note also that the `distance` counter starts at `1` for neighbors of the source building and increments once per completed BFS level.

</div>

### Intermediate State Progression

Tracing `grid = [[1,0,2,0,1],[0,0,0,0,0],[0,0,1,0,0]]` (buildings at `(0,0)`, `(0,4)`, and `(2,2)`, obstacle at `(0,2)`) across the central candidate cells `(1,1)`, `(1,2)`, and `(1,3)`:

| Building | Source Cell | Expected Marker | Written Marker | `d(1,1)` | `d(1,2)` | `d(1,3)` | `totalDistance` at `(1,1), (1,2), (1,3)` |
|---|---|---|---|---|---|---|---|
| 1 | `(0,0)` | `0` | `-1` | `2` | `3` | `4` | `[2, 3, 4]` |
| 2 | `(0,4)` | `-1` | `-2` | `4` | `3` | `2` | `[6, 6, 6]` |
| 3 | `(2,2)` | `-2` | `-3` | `2` | `1` | `2` | `[8, 7, 8]` |
| Scan | Cells `== -3` | `-3` | None | None | None | None | Minimum is `7` at `(1,2)` |

The outer loop iterates over buildings and invokes one level-fenced BFS per building:

```kotlin
val totalDistance = Array(rows) { IntArray(cols) }
var emptyLandValue = 0

for (r in 0 until rows) {
    for (c in 0 until cols) {
        if (grid[r][c] == 1) {
            // BFS from (r, c); mark reachable empties with emptyLandValue
            // ... standard multi-source accumulation with the emptyLandValue trick
        }
    }
}
```

**Why use a decrementing `emptyLandValue` marker?** Running an unfiltered BFS from each building would repeatedly explore empty cells that were already unreachable from earlier buildings. By requiring the $i$-th BFS to traverse only cells equal to `emptyLandValue` (starting at `0` and decrementing to `-1`, `-2`, and so on after each building) and updating each visited cell to `emptyLandValue - 1`, each traversal restricts itself to cells reached by every preceding building. This combines the grid BFS structure of [6.14](rotting-oranges.md) with incremental reachability pruning.

## Approach 1: Per-Building BFS with Reachability Filtering (Reference Implementation, Optimal)

```kotlin
class ShortestDistanceFromAllBuildings {
    private val directions = listOf(0 to 1, 1 to 0, 0 to -1, -1 to 0)

    /**
     * @param grid 0/1/2 grid
     * @return      min total distance or -1
     */
    fun shortestDistance(grid: Array<IntArray>): Int {
        val rows = grid.size
        val cols = grid[0].size
        val totalDistance = Array(rows) { IntArray(cols) }
        var emptyLandValue = 0
        var buildingCount = 0

        for (r in 0 until rows) {
            for (c in 0 until cols) {
                if (grid[r][c] == 1) {
                    buildingCount++
                    val queue = ArrayDeque<Pair<Int, Int>>()
                    queue.add(r to c)
                    var distance = 1

                    while (queue.isNotEmpty()) {
                        repeat(queue.size) {
                            val (cr, cc) = queue.removeFirst()

                            for ((dr, dc) in directions) {
                                val nr = cr + dr
                                val nc = cc + dc

                                if (nr in 0 until rows && nc in 0 until cols &&
                                    grid[nr][nc] == emptyLandValue) {
                                    grid[nr][nc] = emptyLandValue - 1
                                    totalDistance[nr][nc] += distance
                                    queue.add(nr to nc)
                                }
                            }
                        }
                        distance++
                    }

                    emptyLandValue--
                }
            }
        }

        var best = Int.MAX_VALUE
        for (r in 0 until rows) {
            for (c in 0 until cols) {
                if (grid[r][c] == emptyLandValue && totalDistance[r][c] < best) {
                    best = totalDistance[r][c]
                }
            }
        }
        return if (best == Int.MAX_VALUE) -1 else best
    }
}
```

```java
import java.util.*;

public class ShortestDistanceFromAllBuildings {
    private static final int[][] DIRS = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};

    /**
     * @param grid 0/1/2 grid
     * @return      min total distance or -1
     */
    public int shortestDistance(int[][] grid) {
        int rows = grid.length, cols = grid[0].length;
        int[][] total = new int[rows][cols];
        int marker = 0, buildings = 0;

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == 1) {
                    buildings++;
                    Queue<int[]> queue = new LinkedList<>();
                    queue.offer(new int[]{r, c});
                    int dist = 1;

                    while (!queue.isEmpty()) {
                        for (int i = 0; i < queue.size(); i++) {
                            int[] cur = queue.poll();

                            for (int[] d : DIRS) {
                                int nr = cur[0] + d[0], nc = cur[1] + d[1];

                                if (nr >= 0 && nc >= 0 && nr < rows && nc < cols
                                        && grid[nr][nc] == marker) {
                                    grid[nr][nc] = marker - 1;
                                    total[nr][nc] += dist;
                                    queue.offer(new int[]{nr, nc});
                                }
                            }
                        }
                        dist++;
                    }
                    marker--;
                }
            }
        }

        int best = Integer.MAX_VALUE;

        for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++)
                if (grid[r][c] == marker) best = Math.min(best, total[r][c]);

        return best == Integer.MAX_VALUE ? -1 : best;
    }
}
```

```cpp
#include <vector>
#include <queue>
#include <climits>

class ShortestDistanceFromAllBuildings {
    int dirs[4][2] = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};

public:
    /**
     * @param grid 0/1/2 grid
     * @return      min total distance or -1
     */
    int shortestDistance(std::vector<std::vector<int>>& grid) {
        int rows = grid.size(), cols = grid[0].size();
        std::vector<std::vector<int>> total(rows, std::vector<int>(cols, 0));
        int marker = 0, buildings = 0;

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == 1) {
                    buildings++;
                    std::queue<std::pair<int, int>> q;
                    q.push({r, c});
                    int dist = 1;

                    while (!q.empty()) {
                        int size = q.size();

                        while (size--) {
                            auto [cr, cc] = q.front(); q.pop();

                            for (auto& d : dirs) {
                                int nr = cr + d[0], nc = cc + d[1];

                                if (nr >= 0 && nc >= 0 && nr < rows && nc < cols
                                        && grid[nr][nc] == marker) {
                                    grid[nr][nc] = marker - 1;
                                    total[nr][nc] += dist;
                                    q.push({nr, nc});
                                }
                            }
                        }
                        dist++;
                    }
                    marker--;
                }
            }
        }

        int best = INT_MAX;

        for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++)
                if (grid[r][c] == marker) best = std::min(best, total[r][c]);

        return best == INT_MAX ? -1 : best;
    }
};
```

```python
from collections import deque

def shortest_distance(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1/2 grid
    @return:      min total distance or -1
    """
    rows, cols = len(grid), len(grid[0])
    total = [[0] * cols for _ in range(rows)]
    dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))
    marker = 0
    buildings = 0

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                buildings += 1
                queue = deque([(r, c)])
                dist = 1

                while queue:
                    for _ in range(len(queue)):
                        cr, cc = queue.popleft()

                        for dr, dc in dirs:
                            nr, nc = cr + dr, cc + dc

                            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == marker:
                                grid[nr][nc] = marker - 1
                                total[nr][nc] += dist
                                queue.append((nr, nc))

                    dist += 1

                marker -= 1

    best = float("inf")

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == marker:
                best = min(best, total[r][c])

    return -1 if best == float("inf") else best
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param grid 0/1/2 grid
    /// @return      min total distance or -1
    pub fn shortest_distance(mut grid: Vec<Vec<i32>>) -> i32 {
        let (rows, cols) = (grid.len(), grid[0].len());
        let mut total = vec![vec![0; cols]; rows];
        let dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)];
        let mut marker = 0;
        let mut buildings = 0;

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] == 1 {
                    buildings += 1;
                    let mut queue: VecDeque<(usize, usize)> = VecDeque::new();
                    queue.push_back((r, c));
                    let mut dist = 1;

                    while !queue.is_empty() {
                        for _ in 0..queue.len() {
                            let (cr, cc) = queue.pop_front().unwrap();

                            for (dr, dc) in dirs {
                                let nr = cr as i32 + dr;
                                let nc = cc as i32 + dc;

                                if nr >= 0 && nc >= 0 && (nr as usize) < rows && (nc as usize) < cols
                                    && grid[nr as usize][nc as usize] == marker {
                                    grid[nr as usize][nc as usize] = marker - 1;
                                    total[nr as usize][nc as usize] += dist;
                                    queue.push_back((nr as usize, nc as usize));
                                }
                            }
                        }
                        dist += 1;
                    }
                    marker -= 1;
                }
            }
        }

        let mut best = i32::MAX;

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] == marker { best = best.min(total[r][c]); }
            }
        }
        if best == i32::MAX { -1 } else { best }
    }
}
```

## Dry Run

**Input:** `grid = [[1,0,2,0,1],[0,0,0,0,0],[0,0,1,0,0]]`.

```
Buildings at (0,0), (0,4), and (2,2); obstacle at (0,2).
BFS 1 from (0,0) (marker  0 -> -1): d(1,1)=2, d(1,2)=3, d(1,3)=4
BFS 2 from (0,4) (marker -1 -> -2): d(1,1)=4, d(1,2)=3, d(1,3)=2  -> totals: 6, 6, 6
BFS 3 from (2,2) (marker -2 -> -3): d(1,1)=2, d(1,2)=1, d(1,3)=2  -> totals: 8, 7, 8
Final scan over cells equal to -3: minimum total distance is 7 at (1,2)
```

## Complexity

**Time.** Let $B$ be the number of buildings on an $R \times C$ grid with $R$ rows and $C$ columns. Running one BFS per building takes:

$$
T = O(B \cdot R \cdot C)
$$

Each of the $B$ buildings launches a level-fenced BFS that decrements `grid[nr][nc]` and accumulates `totalDistance[nr][nc]` at most once per cell across the $R \cdot C$ grid.

**Space.** The distance matrix and BFS queue require:

$$
S = O(R \cdot C)
$$

The `totalDistance` array stores one running sum per grid cell and the BFS queue holds at most $R \cdot C$ coordinates, while the decrementing reachability markers overwrite `grid` in place.

## Variants and Follow-Ups

- **Walls And Gates** ([17.11](../ch17-advanced-graphs/walls-and-gates.md)): computes minimum distance to the nearest gate using a single multi-source BFS rather than summing distances across all sources.
- **Interview follow-up:** "Why use the decrementing marker instead of a separate `reachCount` matrix?" Empty cells unreachable from any single building cannot be optimal candidates. Decrementing the expected cell value after each building filters out unreachable cells during the traversal itself, pruning dead regions early and eliminating the need for a separate visited matrix per BFS.
