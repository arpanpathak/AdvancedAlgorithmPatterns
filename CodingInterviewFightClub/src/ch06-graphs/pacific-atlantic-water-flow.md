# 6.18 Pacific Atlantic Water Flow

> **Source:** [`src/main/kotlin/grid/PacificAtlanticWaterFlow.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/PacificAtlanticWaterFlow.kt)
> **Pattern:** reverse-flow multi-source BFS · **Core page**

## The Problem

Given an $m \times n$ integer matrix `heights` where `heights[r][c]` represents the elevation of 0-indexed cell `(r, c)`, rainwater on a cell can flow to any four-directionally adjacent cell (north, south, east, or west) whose elevation is **less than or equal to** the current cell's elevation. The Pacific Ocean borders the top row (`r = 0`) and left column (`c = 0`), while the Atlantic Ocean borders the bottom row (`r = m - 1`) and right column (`c = n - 1`). Return a list of all grid coordinates `[r, c]` (in any order) from which rainwater can flow to **both** the Pacific Ocean and the Atlantic Ocean.

- Constraints: $1 \le m, n \le 200$; $0 \le \text{heights}[r][c] \le 10^5$.

## Examples

```
Input:  heights = [[1,2,2,3,5],
                   [3,2,3,4,4],
                   [2,4,5,3,1],
                   [6,7,1,4,5],
                   [5,1,1,2,4]]
Output: [[0,4],[1,3],[1,4],[2,2],[3,0],[3,1],[4,0]]
Explanation: Each returned coordinate has a non-increasing four-directional path
             to both oceans. For example, (2,2) (height 5) flows left along
             5 -> 4 -> 2 to the Pacific and right along 5 -> 3 -> 1 to the Atlantic.
             Corner cells (0,4) and (4,0) touch both shorelines directly, while
             (0,0) (height 1) touches only the Pacific and is blocked by higher neighbors.

Input:  heights = [[1,2],
                   [2,1]]
Output: [[0,1],[1,0]]
Explanation: Cells (0,1) and (1,0) (both height 2) lie on both the Pacific border
             (top/left) and the Atlantic border (right/bottom), so water flows from
             both into both oceans. Cells (0,0) and (1,1) (height 1) are surrounded
             by height-2 neighbors and can drain to only one ocean each.
```

<figure>
<img src="../figures/ch06_pacific_atlantic_water_flow.svg" alt="Pacific Atlantic Water Flow diagram"/>
</figure>

## Intuition: Reverse-Flow Multi-Source Breadth-First Search

Consider the $5 \times 5$ elevation grid from the example, where `m = 5` rows and `n = 5` columns define the terrain. Look at the central ridge cell `(2, 2)` of height `5`: rainwater can flow downhill left along `(2, 2)=5 -> (2, 1)=4 -> (2, 0)=2` into the Pacific Ocean, and downhill right along `(2, 2)=5 -> (2, 3)=3 -> (2, 4)=1` into the Atlantic Ocean. By contrast, corner cell `(0, 0)=1` borders the Pacific directly, yet cannot drain to the Atlantic because every inward neighbor has elevation `2` or `3`.

Let $m$ and $n$ denote the number of grid rows and columns. Testing downhill drainage independently from every cell $(r, c)$ runs up to $m \cdot n$ separate traversals, each potentially scanning $O(m \cdot n)$ cells, for an $O((m \cdot n)^2)$ worst-case cost. Attempting to accelerate forward downhill DFS with per-cell memoization introduces a subtle correctness hazard: adjacent cells of equal elevation (such as `(0, 1)=2` and `(0, 2)=2`) form bidirectional cycles (flat plateaus), so a cell's reachability can depend on neighbors whose recursive calls are still active on the call stack.

Reversing the direction of traversal eliminates both redundant work and plateau-cycle memoization issues: **seed a multi-source BFS at each ocean's shoreline and traverse *uphill* (to neighbors with greater or equal height)**. Every cell reached from the Pacific shoreline can drain downhill to the Pacific Ocean, and symmetrically for the Atlantic Ocean.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Flow-reversal duality:** Let $h(c)$ denote the terrain elevation `heights[r][c]` of a cell $c = (r, c)$. A downhill path $c_0 \to c_1 \to \dots \to c_k$ satisfying $h(c_0) \ge h(c_1) \ge \dots \ge h(c_k)$ to an ocean shoreline cell $c_k$ exists if and only if the reversed sequence $c_k \to \dots \to c_1 \to c_0$ is a valid uphill path satisfying $h(c_{i-1}) \ge h(c_i)$ from that shoreline to $c_0$. In the algorithm, one $O(m \cdot n)$ multi-source BFS seeded with the top and left borders marks all Pacific-draining cells in `pacific[r][c]`, a second BFS seeded with the bottom and right borders populates `atlantic[r][c]`, and taking the intersection `pacific[r][c] && atlantic[r][c]` visits every cell at most twice.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two conditions are essential for correctness and linear time: (1) the uphill transition predicate must be non-strict (`heights[nr][nc] >= heights[r][c]`) rather than strict (`>`), because water can cross flat plateaus of equal height; (2) `reachable[nr][nc] = true` must be set at *enqueue time* rather than dequeue time so shared neighbors are not pushed into the BFS queue multiple times.

</div>

Tracing both reverse multi-source BFS passes by wavefront on the $5 \times 5$ example grid demonstrates how the two reachable sets expand uphill and intersect:

| Pass / Wave | Newly Reached Cells `(r, c)=height` | Key Uphill Transitions (`>=`) | Cumulative Count |
| :--- | :--- | :--- | :---: |
| Pacific Wave 0 | Row `0` and Col `0` (9 shoreline cells) | Seeded directly from Pacific borders | 9 |
| Pacific Wave 1 | `(1,1)=2`, `(1,2)=3`, `(1,3)=4`, `(2,1)=4`, `(3,1)=7` | `(0,1)->(1,1)`, `(0,2)->(1,2)`, `(0,3)->(1,3)`, `(2,0)->(2,1)`, `(3,0)->(3,1)` | 14 |
| Pacific Wave 2 | `(1,4)=4`, `(2,2)=5` | `(1,3)->(1,4)`, `(1,2)->(2,2)` | 16 |
| Atlantic Wave 0 | Row `4` and Col `4` (9 shoreline cells) | Seeded directly from Atlantic borders | 9 |
| Atlantic Wave 1 | `(1,3)=4`, `(2,3)=3`, `(3,0)=6`, `(3,1)=7`, `(3,2)=1`, `(3,3)=4` | `(1,4)->(1,3)`, `(2,4)->(2,3)`, `(4,0)->(3,0)`, `(4,1)->(3,1)`, `(4,2)->(3,2)`, `(4,3)->(3,3)` | 15 |
| Atlantic Wave 2 | `(2,2)=5` | `(2,3)->(2,2)` | 16 |
| Intersection | `(0,4)`, `(1,3)`, `(1,4)`, `(2,2)`, `(3,0)`, `(3,1)`, `(4,0)` | Cells present in both `pacific` and `atlantic` | 7 |

The high-level structure requires two BFS passes followed by a pointwise intersection:

```
pacificReachable  = bfs from all top/left edge cells
atlanticReachable = bfs from all bottom/right edge cells
answer = cells in both sets
```

**Advantage of reversing the flow:** Forward traversal from each cell risks repeated exploration across the grid, whereas reverse multi-source BFS performs one linear $O(m \cdot n)$ pass per ocean. This applies the boundary-seeded traversal technique from [Section 6.16](surrounded-regions.md) with an elevation-monotonicity predicate.

**Uphill transition condition:** Moving uphill requires `heights[nr][nc] >= heights[r][c]`, which is the exact converse of the downhill flow rule `heights[r][c] >= heights[nr][nc]`.

## Approach 1: Per-Cell Depth-First Search with Memoization

Running downhill DFS from each cell with cycle handling and memoization is feasible, but equal-height plateaus create bidirectional edges that complicate memoization and require extra state tracking.

## Approach 2: Reverse Breadth-First Search from Both Shorelines (Optimal)

```kotlin
import java.util.*

class PacificAtlanticWaterFlow {
    data class Cell(val r: Int, val c: Int)

    private val directions = listOf(1 to 0, -1 to 0, 0 to 1, 0 to -1)

    /**
     * @param heights elevation grid
     * @return        cells draining to both oceans
     */
    fun pacificAtlantic(heights: Array<IntArray>): List<List<Int>> {
        val rows = heights.size
        val cols = heights[0].size

        fun bfs(starts: List<Cell>): Array<BooleanArray> {
            val reachable = Array(rows) { BooleanArray(cols) }.apply {
                starts.forEach { (r, c) -> this[r][c] = true }
            }

            val queue: Queue<Cell> = LinkedList(starts)

            while (queue.isNotEmpty()) {
                val (r, c) = queue.poll()

                for ((dr, dc) in directions) {
                    val nr = r + dr
                    val nc = c + dc
                    if (nr in 0 until rows && nc in 0 until cols &&
                        !reachable[nr][nc] && heights[nr][nc] >= heights[r][c]) {
                        reachable[nr][nc] = true      // uphill from here
                        queue.offer(Cell(nr, nc))
                    }
                }
            }
            return reachable
        }

        val pacific = bfs(
            (0 until rows).map { Cell(it, 0) } + (0 until cols).map { Cell(0, it) }
        )
        val atlantic = bfs(
            (0 until rows).map { Cell(it, cols - 1) } + (0 until cols).map { Cell(rows - 1, it) }
        )

        return (0 until rows).flatMap { r ->
            (0 until cols).filter { c -> pacific[r][c] && atlantic[r][c] }
                .map { c -> listOf(r, c) }
        }
    }
}
```

```java
import java.util.*;

public class PacificAtlanticWaterFlow {
    private int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private boolean[][] bfs(int[][] h, Queue<int[]> starts) {
        int m = h.length, n = h[0].length;
        boolean[][] reach = new boolean[m][n];

        for (int[] s : starts) reach[s[0]][s[1]] = true;

        while (!starts.isEmpty()) {
            int[] cur = starts.poll();

            for (int[] d : dirs) {
                int nr = cur[0] + d[0], nc = cur[1] + d[1];
                if (nr >= 0 && nr < m && nc >= 0 && nc < n &&
                    !reach[nr][nc] && h[nr][nc] >= h[cur[0]][cur[1]]) {
                    reach[nr][nc] = true;
                    starts.offer(new int[]{nr, nc});
                }
            }
        }

        return reach;
    }

    /**
     * @param heights elevation grid
     * @return        cells draining to both oceans
     */
    public List<List<Integer>> pacificAtlantic(int[][] heights) {
        int m = heights.length, n = heights[0].length;

        Queue<int[]> pacificStarts = new LinkedList<>();
        Queue<int[]> atlanticStarts = new LinkedList<>();

        for (int i = 0; i < m; i++) {
            pacificStarts.offer(new int[]{i, 0});
            atlanticStarts.offer(new int[]{i, n - 1});
        }

        for (int j = 0; j < n; j++) {
            pacificStarts.offer(new int[]{0, j});
            atlanticStarts.offer(new int[]{m - 1, j});
        }

        boolean[][] pacific = bfs(heights, pacificStarts);
        boolean[][] atlantic = bfs(heights, atlanticStarts);

        List<List<Integer>> result = new ArrayList<>();

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                if (pacific[i][j] && atlantic[i][j]) result.add(Arrays.asList(i, j));
        return result;
    }
}
```

```cpp
#include <queue>
#include <vector>

class PacificAtlanticWaterFlow {
    int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    std::vector<std::vector<bool>> bfs(std::vector<std::vector<int>>& h,
                                       std::queue<std::pair<int, int>>& starts) {
        int m = h.size(), n = h[0].size();
        std::vector<std::vector<bool>> reach(m, std::vector<bool>(n, false));

        while (!starts.empty()) {
            auto [r, c] = starts.front(); starts.pop();
            reach[r][c] = true;

            for (auto& d : dirs) {
                int nr = r + d[0], nc = c + d[1];
                if (nr >= 0 && nr < m && nc >= 0 && nc < n &&
                    !reach[nr][nc] && h[nr][nc] >= h[r][c]) {
                    starts.push({nr, nc});
                }
            }
        }

        return reach;
    }

public:
    /**
     * @param heights elevation grid
     * @return        cells draining to both oceans
     */
    std::vector<std::vector<int>> pacificAtlantic(std::vector<std::vector<int>>& heights) {
        int m = heights.size(), n = heights[0].size();

        std::queue<std::pair<int, int>> ps, as;

        for (int i = 0; i < m; i++) { ps.push({i, 0}); as.push({i, n - 1}); }
        for (int j = 0; j < n; j++) { ps.push({0, j}); as.push({m - 1, j}); }

        auto pacific = bfs(heights, ps);
        auto atlantic = bfs(heights, as);

        std::vector<std::vector<int>> result;

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                if (pacific[i][j] && atlantic[i][j]) result.push_back({i, j});
        return result;
    }
};
```

```python
from collections import deque

def pacific_atlantic(heights: list[list[int]]) -> list[list[int]]:
    """
    @param heights: elevation grid
    @return:        cells draining to both oceans
    """
    rows, cols = len(heights), len(heights[0])
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def bfs(starts):
        reach = [[False] * cols for _ in range(rows)]
        queue = deque(starts)

        for r, c in starts:
            reach[r][c] = True

        while queue:
            r, c = queue.popleft()

            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if (0 <= nr < rows and 0 <= nc < cols and
                        not reach[nr][nc] and heights[nr][nc] >= heights[r][c]):
                    reach[nr][nc] = True
                    queue.append((nr, nc))

        return reach

    pacific = bfs([(r, 0) for r in range(rows)] + [(0, c) for c in range(cols)])
    atlantic = bfs([(r, cols - 1) for r in range(rows)] + [(rows - 1, c) for c in range(cols)])

    return [[r, c] for r in range(rows) for c in range(cols)
            if pacific[r][c] and atlantic[r][c]]
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param heights elevation grid
    /// @return        cells draining to both oceans
    pub fn pacific_atlantic(heights: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let (m, n) = (heights.len(), heights[0].len());

        fn bfs(starts: Vec<(usize, usize)>, h: &[Vec<i32>],
               m: usize, n: usize) -> Vec<Vec<bool>> {
            const DIRS: [(i32, i32); 4] = [(1, 0), (-1, 0), (0, 1), (0, -1)];
            let mut reach = vec![vec![false; n]; m];
            let mut queue = VecDeque::new();

            for &(r, c) in &starts { reach[r][c] = true; queue.push_back((r, c)); }

            while let Some((r, c)) = queue.pop_front() {
                for (dr, dc) in DIRS {
                    let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                    if nr >= 0 && nr < m as i32 && nc >= 0 && nc < n as i32 {
                        let (ur, uc) = (nr as usize, nc as usize);
                        if !reach[ur][uc] && h[ur][uc] >= h[r][c] {
                            reach[ur][uc] = true;
                            queue.push_back((ur, uc));
                        }
                    }
                }
            }

            reach
        }

        let pacific = bfs((0..m).map(|r| (r, 0)).chain((0..n).map(|c| (0, c))).collect(),
                          &heights, m, n);
        let atlantic = bfs((0..m).map(|r| (r, n - 1)).chain((0..n).map(|c| (m - 1, c))).collect(),
                           &heights, m, n);

        let mut result = Vec::new();

        for r in 0..m {
            for c in 0..n {
                if pacific[r][c] && atlantic[r][c] { result.push(vec![r as i32, c as i32]); }
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `heights = [[1,2,2,3,5],[3,2,3,4,4],[2,4,5,3,1],[6,7,1,4,5],[5,1,1,2,4]]`.

```
Pacific reverse BFS (uphill, h[nr][nc] >= h[r][c]):
  wave 0 (seed): row 0 {(0,0)..(0,4)} and col 0 {(1,0)..(4,0)}   [9 cells]
  wave 1:        (0,1)=2 -> (1,1)=2
                 (0,2)=2 -> (1,2)=3
                 (0,3)=3 -> (1,3)=4
                 (2,0)=2 -> (2,1)=4
                 (3,0)=6 -> (3,1)=7                              [14 cells]
  wave 2:        (1,2)=3 -> (2,2)=5
                 (1,3)=4 -> (1,4)=4                              [16 cells]
  wave 3:        no unvisited neighbors with >= height           [done]

Atlantic reverse BFS (uphill, h[nr][nc] >= h[r][c]):
  wave 0 (seed): row 4 {(4,0)..(4,4)} and col 4 {(0,4)..(3,4)}   [9 cells]
  wave 1:        (1,4)=4 -> (1,3)=4
                 (2,4)=1 -> (2,3)=3
                 (4,0)=5 -> (3,0)=6
                 (4,1)=1 -> (3,1)=7
                 (4,2)=1 -> (3,2)=1
                 (4,3)=2 -> (3,3)=4                              [15 cells]
  wave 2:        (2,3)=3 -> (2,2)=5                              [16 cells]
  wave 3:        no unvisited neighbors with >= height           [done]

intersection (pacific[r][c] && atlantic[r][c]):
  [[0,4], [1,3], [1,4], [2,2], [3,0], [3,1], [4,0]]
```

Each cell in the intersection is reachable uphill from both ocean borders, which by flow-reversal duality guarantees a downhill path to both the Pacific Ocean and the Atlantic Ocean. Cells such as `(0, 0)` (height `1`) and `(4, 4)` (height `4`) remain in only one set because interior ridges block uphill traversal from the opposite shoreline.

## Complexity

**Time.** Over an $m \times n$ grid, two breadth-first traversals visit each cell and its four incident edges at most once:

$$
T(m, n) = O(m \cdot n)
$$

Setting `reachable[nr][nc] = true` at enqueue time ensures that each cell enters each ocean's BFS queue at most once and checks at most four orthogonal neighbors before a final $O(m \cdot n)$ scan collects the intersection.

**Space.** Storing the two reachability matrices and the BFS queues requires:

$$
S(m, n) = O(m \cdot n)
$$

Both `pacific` and `atlantic` allocate $m \cdot n$ boolean flags, and the BFS queue stores at most $m \cdot n$ frontier coordinates at any point.

## Variants & Follow-Ups

- **Surrounded Regions** ([6.16](surrounded-regions.md)): Uses the same boundary-seeded reverse traversal without an elevation constraint.
- **Max Area Of Island** ([6.17](max-area-of-island.md)): Computes connected-component sizes on a grid via flood fill.
- **Design question:** *Why is reverse traversal preferable to forward search?* The forward formulation starts from $m \cdot n$ candidate cells and must resolve cycles across equal-elevation plateaus. The reverse formulation starts from $O(m + n)$ boundary cells and executes two linear-time passes, generalizing the boundary-seeded pattern of [Section 6.16](surrounded-regions.md).
