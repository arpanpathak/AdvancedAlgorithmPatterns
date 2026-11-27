# 6.26 Shortest Bridge

> **Source**: [`src/main/kotlin/grid/ShortestBridge.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/ShortestBridge.kt)
> **Pattern**: DFS sink + multi-source BFS · **Core page**

## The Problem

Given an $n \times n$ binary matrix `grid` where `1` represents land and `0` represents water, an **island** is a maximal four-directionally connected group of `1`s (connected horizontally or vertically, not diagonally). The grid is guaranteed to contain **exactly two** distinct islands. Return the **minimum number of `0` cells** that must be flipped to `1` to connect the two islands into a single four-directionally connected island.

- Constraints: $2 \le n \le 100$; `grid[r][c]` is `0` or `1`; the grid contains exactly two islands.

## Examples

```
Input:  grid = [[0,1],[1,0]]
Output: 1
Explanation: The two islands are single land cells at (0,1) and (1,0).
             Flipping either water cell (0,0) or (1,1) to 1 connects them
             four-directionally, so the minimum bridge length is 1.

Input:  grid = [[1,1,1,1,1],[1,0,0,0,1],[1,0,1,0,1],[1,0,0,0,1],[1,1,1,1,1]]
Output: 1
Explanation: One island forms the outer border ring and the second island is
             the isolated center cell (2,2). Flipping any single water cell
             adjacent to (2,2), such as (1,2), connects both islands in 1 flip.
```

<figure>
<img src="../figures/ch06_shortest_bridge.svg" alt="Shortest Bridge diagram"/>
</figure>

## Intuition: Label Island 1 via DFS, Then Expand via BFS to Island 2

Consider `grid = [[0,1],[1,0]]`, where the two islands are single land cells at `(0, 1)` and `(1, 0)`. Scanning from the top-left encounters `(0, 1)` first, relabels that entire first island to `2`, and pushes `(0, 1)` into the BFS queue at `distance = 0`. Expanding one concentric ring of water flips its adjacent `0` neighbors `(0, 0)` and `(1, 1)` to `2` and enqueues them for `distance = 1`; on the next step, popping `(1, 1)` sees the untouched `1` at `(1, 0)` and immediately returns a bridge length of `1`.

### Why Baseline Approaches Fail

Let $I_1$ and $I_2$ denote the sets of land cells in the two islands on an $n \times n$ grid. Identifying both islands and computing the Manhattan bridge length $|r_1 - r_2| + |c_1 - c_2| - 1$ (the minimum number of intermediate water cells between cell $(r_1, c_1) \in I_1$ and cell $(r_2, c_2) \in I_2$) across every pair $(u, v) \in I_1 \times I_2$ requires $O(|I_1| \cdot |I_2|)$ time. Because each island can contain $\Theta(n^2)$ cells, this all-pairs scan degrades to $O(n^4)$ worst-case time. Conversely, launching a single-source BFS from an arbitrary cell of $I_1$ fails because the shortest bridge may originate from a different boundary cell of that island.

### Structural Invariant

The shortest bridge length equals the minimum unweighted graph distance between the two connected components $I_1$ and $I_2$ across water cells (`0`). Isolating $I_1$ first via DFS (relabeling every cell of $I_1$ as `2` and enqueuing all of its coordinates at level `distance = 0`) turns the entire first island into a simultaneous multi-source BFS frontier. By the FIFO level-order invariant, every cell dequeued at level $d$ (after $d$ completed rings of water expansion) is reachable from $I_1$ by flipping exactly $d$ water cells. In the algorithm, each `repeat(queue.size)` pass drains ring `d`, returns `d` as soon as any neighbor equals `1` (meaning $I_2$ has been reached), and otherwise marks `0` neighbors as `2` and appends them to the queue for ring `d + 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Two-phase traversal decouples component discovery from shortest-path measurement: DFS labels the entire first island as `2` and seeds the queue, while level-fenced multi-source BFS expands concentric rings of water outward until the first cell of the second island (`1`) is reached.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The outer grid scan must terminate immediately after invoking DFS on the first encountered `1` cell (`break@outer`); continuing the scan would relabel the second island as `2` and eliminate the BFS target. In addition, each water cell must be marked `2` at enqueue time rather than dequeue time so it is never enqueued multiple times from adjacent frontier cells.

</div>

### Intermediate State Progression

Tracing `grid = [[0,1],[1,0]]`:

| Phase / Level | Action / Popped Cell | Neighbors Inspected | Grid State (after step) | Queue (after step) |
|---|---|---|---|---|
| Phase 1 (DFS) | First `1` at `(0,1)`; mark `2` | `(1,1)=0`, `(0,0)=0` | `[[0,2],[1,0]]` | `[(0,1)]` |
| Phase 2 (`distance = 0`) | Pop `(0,1)` | `(1,1)=0` (mark `2`), `(0,0)=0` (mark `2`) | `[[2,2],[1,2]]` | `[(1,1), (0,0)]` |
| Phase 2 (`distance = 1`) | Pop `(1,1)` | `(1,0)=1` (island 2 reached) | `[[2,2],[1,2]]` | Return `1` |

The two phases compose cleanly:

1. Run **DFS** from the first encountered land cell to relabel every cell of the first island as `2` while enqueuing all of its coordinates.
2. Run **multi-source BFS** from all cells labeled `2` across water (`0`) until any cell of the second island (`1`) is encountered; the BFS level count equals the minimum bridge length.

```kotlin
fun dfs(x: Int, y: Int) {
    if (x !in 0 until n || y !in 0 until n || grid[x][y] != 1) return
    grid[x][y] = 2          // mark the first island
    queue.add(x to y)       // seed the BFS
    directions.forEach { (dx, dy) -> dfs(x + dx, y + dy) }
}

// find the first 1, dfs it, then BFS the queue
var distance = 0
while (queue.isNotEmpty()) {
    repeat(queue.size) {
        val (x, y) = queue.removeFirst()
        for ((dx, dy) in directions) {
            val nx = x + dx; val ny = y + dy
            if (nx !in 0 until n || ny !in 0 until n) continue
            when (grid[nx][ny]) {
                1 -> return distance          // reached island 2!
                0 -> { grid[nx][ny] = 2; queue.add(nx to ny) }
            }
        }
    }
    distance++
}
return -1
```

**Why combine DFS with multi-source BFS?** The initial DFS isolates the entire first island so that every land cell in it becomes a simultaneous BFS source. Level-fenced expansion then measures the exact minimum number of water cells separating the two components, combining component labeling from [6.17](max-area-of-island.md) with multi-source BFS from [6.14](rotting-oranges.md).

**Why mark expanded water cells as `2`?** Writing `2` in place serves as the visited set: previously expanded water cells and original island-1 cells are both ignored by the `when` branch without allocating an auxiliary visited matrix.

## Approach 1: All-Pairs Shortest Distance ($O(n^4)$)

Compute the Manhattan distance between every pair of land cells belonging to opposite islands and take the minimum minus one. This approach is correct but requires $O(n^4)$ time in the worst case.

## Approach 2: DFS Labeling with Multi-Source BFS (Reference Implementation, Optimal)

```kotlin
class ShortestBridge {
    /**
     * @param grid 0/1 grid with two islands
     * @return     min water cells to flip
     */
    fun shortestBridge(grid: Array<IntArray>): Int {
        val directions = listOf(0 to 1, 1 to 0, 0 to -1, -1 to 0)
        val queue = ArrayDeque<Pair<Int, Int>>()
        val n = grid.size

        fun dfs(x: Int, y: Int) {
            if (x !in 0 until n || y !in 0 until n || grid[x][y] != 1) return
            grid[x][y] = 2
            queue.add(x to y)
            directions.forEach { (dx, dy) -> dfs(x + dx, y + dy) }
        }

        outer@ for (i in 0 until n) for (j in 0 until n) {
            if (grid[i][j] == 1) { dfs(i, j); break@outer }
        }

        var distance = 0
        while (queue.isNotEmpty()) {
            repeat(queue.size) {
                val (x, y) = queue.removeFirst()

                for ((dx, dy) in directions) {
                    val nx = x + dx
                    val ny = y + dy
                    if (nx !in 0 until n || ny !in 0 until n) continue

                    when (grid[nx][ny]) {
                        1 -> return distance
                        0 -> {
                            grid[nx][ny] = 2
                            queue.add(nx to ny)
                        }
                    }
                }
            }
            distance++
        }
        return -1
    }
}
```

```java
import java.util.*;

public class ShortestBridge {
    private int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
    private Queue<int[]> queue = new LinkedList<>();

    private void dfs(int[][] grid, int x, int y) {
        int n = grid.length;
        if (x < 0 || y < 0 || x >= n || y >= n || grid[x][y] != 1) return;

        grid[x][y] = 2;
        queue.offer(new int[]{x, y});

        for (int[] d : dirs) dfs(grid, x + d[0], y + d[1]);
    }

    /**
     * @param grid 0/1 grid with two islands
     * @return     min water cells to flip
     */
    public int shortestBridge(int[][] grid) {
        int n = grid.length;

        outer:
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                if (grid[i][j] == 1) { dfs(grid, i, j); break outer; }

        int distance = 0;

        while (!queue.isEmpty()) {
            int size = queue.size();

            for (int s = 0; s < size; s++) {
                int[] cell = queue.poll();

                for (int[] d : dirs) {
                    int nx = cell[0] + d[0], ny = cell[1] + d[1];
                    if (nx < 0 || ny < 0 || nx >= n || ny >= n) continue;

                    if (grid[nx][ny] == 1) return distance;
                    if (grid[nx][ny] == 0) {
                        grid[nx][ny] = 2;
                        queue.offer(new int[]{nx, ny});
                    }
                }
            }
            distance++;
        }

        return -1;
    }
}
```

```cpp
#include <vector>
#include <queue>

class ShortestBridge {
    int dirs[4][2] = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
    std::queue<std::pair<int, int>> queue;

    void dfs(std::vector<std::vector<int>>& grid, int x, int y) {
        int n = grid.size();
        if (x < 0 || y < 0 || x >= n || y >= n || grid[x][y] != 1) return;

        grid[x][y] = 2;
        queue.push({x, y});

        for (auto& d : dirs) dfs(grid, x + d[0], y + d[1]);
    }

public:
    /**
     * @param grid 0/1 grid with two islands
     * @return     min water cells to flip
     */
    int shortestBridge(std::vector<std::vector<int>>& grid) {
        int n = grid.size();

        bool found = false;

        for (int i = 0; i < n && !found; i++)
            for (int j = 0; j < n && !found; j++)
                if (grid[i][j] == 1) { dfs(grid, i, j); found = true; }

        int distance = 0;

        while (!queue.empty()) {
            int size = queue.size();

            for (int s = 0; s < size; s++) {
                auto [x, y] = queue.front(); queue.pop();

                for (auto& d : dirs) {
                    int nx = x + d[0], ny = y + d[1];
                    if (nx < 0 || ny < 0 || nx >= n || ny >= n) continue;

                    if (grid[nx][ny] == 1) return distance;
                    if (grid[nx][ny] == 0) {
                        grid[nx][ny] = 2;
                        queue.push({nx, ny});
                    }
                }
            }
            distance++;
        }

        return -1;
    }
};
```

```python
from collections import deque

def shortest_bridge(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1 grid with two islands
    @return:     min water cells to flip
    """
    n = len(grid)
    dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))
    queue = deque()

    def dfs(x, y):
        if not (0 <= x < n and 0 <= y < n) or grid[x][y] != 1:
            return
        grid[x][y] = 2
        queue.append((x, y))

        for dx, dy in dirs:
            dfs(x + dx, y + dy)

    for i in range(n):
        for j in range(n):
            if grid[i][j] == 1:
                dfs(i, j)
                break
        else:
            continue
        break

    distance = 0

    while queue:
        for _ in range(len(queue)):
            x, y = queue.popleft()

            for dx, dy in dirs:
                nx, ny = x + dx, y + dy
                if not (0 <= nx < n and 0 <= ny < n):
                    continue

                if grid[nx][ny] == 1:
                    return distance
                if grid[nx][ny] == 0:
                    grid[nx][ny] = 2
                    queue.append((nx, ny))

        distance += 1

    return -1
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param grid 0/1 grid with two islands
    /// @return     min water cells to flip
    pub fn shortest_bridge(grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)];
        let mut g = grid;
        let mut queue: VecDeque<(usize, usize)> = VecDeque::new();

        fn dfs(g: &mut Vec<Vec<i32>>, x: i32, y: i32, queue: &mut VecDeque<(usize, usize)>) {
            let n = g.len() as i32;
            if x < 0 || y < 0 || x >= n || y >= n || g[x as usize][y as usize] != 1 { return; }
            g[x as usize][y as usize] = 2;
            queue.push_back((x as usize, y as usize));

            for (dx, dy) in [(0, 1), (1, 0), (0, -1), (-1, 0)] {
                dfs(g, x + dx, y + dy, queue);
            }
        }

        'outer: for i in 0..n {
            for j in 0..n {
                if g[i][j] == 1 { dfs(&mut g, i as i32, j as i32, &mut queue); break 'outer; }
            }
        }

        let mut distance = 0;

        while !queue.is_empty() {
            for _ in 0..queue.len() {
                let (x, y) = queue.pop_front().unwrap();

                for (dx, dy) in dirs {
                    let (nx, ny) = (x as i32 + dx, y as i32 + dy);
                    if nx < 0 || ny < 0 || nx >= n as i32 || ny >= n as i32 { continue; }
                    let (ux, uy) = (nx as usize, ny as usize);

                    if g[ux][uy] == 1 { return distance; }
                    if g[ux][uy] == 0 {
                        g[ux][uy] = 2;
                        queue.push_back((ux, uy));
                    }
                }
            }
            distance += 1;
        }
        -1
    }
}
```

## Dry Run

**Input:** `grid = [[0,1],[1,0]]`.

```
dfs(0,1): mark 2.  queue [(0,1)].  neighbors (1,1)=0 not 1; (0,0)=0 -> done.
BFS distance=0: pop (0,1).  neighbors: (1,1)=0 -> mark 2, enqueue.  (0,0)=0 -> mark, enqueue.
distance=1: pop (1,1): neighbor (1,0)=1 -> return 1 ✓
```

The level fence counts concentric rings of water around the first island: `distance = 0` corresponds to the island itself, `distance = 1` corresponds to the first ring of water cells, and so forth. The first `1` encountered belongs to the second island, and the current ring index is the shortest bridge length.

## Complexity

**Time.** On an $n \times n$ grid of side length $n$, both DFS and BFS visit each grid cell at most once:

$$
T(n) = O(n^2)
$$

DFS relabels every cell of the first island from `1` to `2` once, and BFS marks every expanded water cell from `0` to `2` at enqueue time so no coordinate is processed twice.

**Space.** The recursion stack and BFS queue each hold at most $O(n^2)$ coordinates:

$$
S(n) = O(n^2)
$$

Because visited marks overwrite `grid` in place with `2`, the DFS call stack (bounded by the size of the first island) and the BFS queue (bounded by the total number of cells) dominate memory usage.

## Variants and Follow-Ups

- **Max Area Of Island** ([6.17](max-area-of-island.md)): uses the same grid DFS to explore and mark a connected component.
- **Rotting Oranges** ([6.14](rotting-oranges.md)): uses the same level-fenced multi-source BFS.
- **Interview follow-up:** "Why does the BFS ring index equal the shortest bridge length?" Every cell at BFS level $d$ is reachable from the first island by traversing exactly $d$ water cells. The first level $d$ that borders a cell of the second island identifies a minimum sequence of $d$ water cells whose conversion to land connects the two islands.
