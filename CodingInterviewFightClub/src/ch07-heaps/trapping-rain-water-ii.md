# 7.4 Trapping Rain Water II

> **Source:** [`src/main/kotlin/heap/TrappingRainWater_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/TrappingRainWater_II.kt)
> **Pattern:** min-heap boundary expansion · **Core page**

## The Problem

Given an `m x n` 2D integer matrix `heightMap` where `heightMap[r][c]` represents the elevation of a unit `1 x 1` cell at row `r` and column `c`, return the total volume of rainwater that the elevation map can trap after raining. Water flows orthogonally (up, down, left, and right; diagonal neighbors do not block or conduct water). Cells on the outer perimeter drain directly off the grid and trap `0` water. An interior cell traps water up to the minimum possible maximum-wall height encountered along any 4-directional path from that cell to the outer perimeter, minus its own elevation (or `0` if its elevation is already at least that wall height).

- Constraints: $1 \le m, n \le 200$; $0 \le \text{heightMap}[r][c] \le 2 \times 10^4$.

## Examples

**Example 1:**
```
Input:  heightMap = [[1, 4, 3, 1, 3, 2],
                     [3, 2, 1, 3, 2, 4],
                     [2, 3, 3, 2, 3, 1]]
Output: 4
```
**Explanation:** All 14 perimeter cells drain off the boundary and hold `0` water. Evaluating the four interior cells in row `1`:
- `(1, 1)` has elevation `2`; every 4-directional escape path to the perimeter crosses a cell of height at least `3` (for example `(1, 0) = 3`), so water fills to height `3`, trapping `3 - 2 = 1` unit.
- `(1, 2)` has elevation `1`; its lowest escape path passes through `(1, 1)` and `(1, 0)` with bottleneck height `3`, so water fills to height `3`, trapping `3 - 1 = 2` units.
- `(1, 3)` has elevation `3` and borders `(0, 3) = 1`, so it traps `0` units.
- `(1, 4)` has elevation `2` and is surrounded by neighbors `(0, 4) = 3`, `(1, 3) = 3`, `(1, 5) = 4`, and `(2, 4) = 3`, so water fills to height `3`, trapping `3 - 2 = 1` unit.

Summing across all cells yields `1 + 2 + 0 + 1 = 4`.

**Example 2:**
```
Input:  heightMap = [[3, 3, 3, 3, 3],
                     [3, 2, 2, 2, 3],
                     [3, 2, 1, 2, 3],
                     [3, 2, 2, 2, 3],
                     [3, 3, 3, 3, 3]]
Output: 10
```
**Explanation:** The outer border forms a uniform rim of height `3`, so every interior cell in the `3 x 3` basin fills to water level `3`. The eight interior cells of elevation `2` each trap `3 - 2 = 1` unit (`8 * 1 = 8`), and the center cell `(2, 2)` of elevation `1` traps `3 - 1 = 2` units. Total trapped volume is `8 + 2 = 10`.

<figure>
<img src="../figures/ch07_trapping_rain_water_ii.svg" alt="Trapping Rain Water II diagram"/>
</figure>

## Intuition: Boundary Contraction Through the Weakest Wall

Picture the $3 \times 6$ elevation grid `[[1,4,3,1,3,2], [3,2,1,3,2,4], [2,3,3,2,3,1]]` as a terrain surrounded by a watertight ring along its outer border. Water poured over the terrain always escapes over the **lowest** fence post on that enclosing ring first. After the lowest border posts of height `1` and `2` are checked, the lowest fence post adjacent to the unvisited interior is `(1, 0)` at height `3`. Because no remaining border post is lower than `3`, its unvisited interior neighbor `(1, 1)` (ground height `2`) cannot drain below `3`; it therefore traps `3 - 2 = 1` unit of water and joins the enclosing fence at effective height `3`. That raised fence post `(1, 1)` then reaches `(1, 2)` (ground height `1`), which traps `3 - 1 = 2` units of water and joins the fence at effective height `3` as well.

In one dimension, water above a bar is bounded solely by the tallest walls to its left and right, permitting a single linear pass. In two dimensions, on an $m \times n$ grid, water at an interior cell $(r, c)$ can escape along *any* four-directional path to the outer perimeter. Computing the independent minimax bottleneck path for every interior cell via repeated flood fills costs $O(mn)$ per cell and $O((mn)^2)$ overall, which times out on $200 \times 200$ grids ($4 \times 10^4$ cells).

Inverting the direction of search eliminates all redundant path exploration. Rather than tracing outward from each interior cell, the algorithm models the entire outer perimeter as a contracting boundary wall stored in a **min-heap** ordered by effective wall height. Every perimeter cell is inserted into the min-heap and marked visited. Repeatedly popping the minimum-height boundary cell $(h, r, c)$ contracts the frontier inward through the weakest wall currently exposed.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Minimax weakest-wall invariant:** Let $h$ be the minimum effective elevation across all cells currently on the boundary heap, and let $(nr, nc)$ be an unvisited four-directional neighbor of the popped boundary cell with ground elevation $\text{heightMap}[nr][nc]$. Because no escape path to the outer perimeter can pass through a boundary cell strictly lower than $h$, the exact equilibrium water surface at $(nr, nc)$ is $\max(h, \text{heightMap}[nr][nc])$. Physically, this means the loop adds $\max(0, h - \text{heightMap}[nr][nc])$ to `water` and pushes $(nr, nc)$ onto the min-heap with effective wall height $\max(h, \text{heightMap}[nr][nc])$ so that trapped water acts as part of the retaining wall for deeper interior cells.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two implementation errors commonly break correctness: (1) pushing `heightMap[nr][nc]` instead of `max(h, heightMap[nr][nc])` into the min-heap forgets that trapped water raises the effective retaining wall for deeper interior neighbors; and (2) marking cells visited upon extraction rather than upon enqueue allows the same interior cell to be discovered multiple times from different walls, double-counting trapped water and inflating heap size.

</div>

Tracing the contracting frontier on the $3 \times 6$ example `[[1,4,3,1,3,2], [3,2,1,3,2,4], [2,3,3,2,3,1]]` shows how each interior cell is settled exactly once when the lowest enclosing wall reaches it:

| Stage | Popped Frontier Cell(s) | Unvisited Interior Neighbor | Ground Height | Trapped Water | Pushed Effective Height | Cumulative Water |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Seed | 14 perimeter cells | None | N/A | `0` | Border heights (`1..4`) | `0` |
| 1 | `h = 1` at `(0,0),(0,3),(2,5)` | `(1,3)` via `(0,3)` | `3` | `max(0, 1 - 3) = 0` | `(3, 1, 3)` | `0` |
| 2 | `h = 2` at `(0,5),(2,0),(2,3)` | None unvisited | N/A | `0` | None | `0` |
| 3 | `h = 3` at `(1,0)` | `(1,1)` | `2` | `max(0, 3 - 2) = 1` | `(3, 1, 1)` | `1` |
| 4 | `h = 3` at `(1,1)` | `(1,2)` | `1` | `max(0, 3 - 1) = 2` | `(3, 1, 2)` | `3` |
| 5 | `h = 3` at `(0,4)` | `(1,4)` | `2` | `max(0, 3 - 2) = 1` | `(3, 1, 4)` | `4` |

<figure>
<img src="../figures/ch07_trapping_rain_water_ii_trace.svg" alt="Trapping Rain Water II Min-Heap Perimeter Contraction Trace"/>
</figure>

This mechanism instantiates the [priority processing](pattern-primer.md) pattern (and mirrors Dijkstra's greedy settlement order from [Chapter 6](../ch06-graphs/network-delay-time.md), replacing path sums with path maxima). Every cell enters and leaves the min-heap once, reducing total time from $O((mn)^2)$ to $O(mn \log(mn))$.

## Approach 1: Per-Cell Flood Fill (Quadratic Baseline)

Evaluating the bottleneck escape height independently for each interior cell via graph search requires $O(mn)$ work per cell and $O((mn)^2)$ time overall. Although conceptually direct, this approach exceeds time limits for $200 \times 200$ grids ($4 \times 10^4$ cells).

## Approach 2: Min-Heap Boundary Expansion (Optimal)

```kotlin
import java.util.*

private data class Cell(val height: Int, val r: Int, val c: Int)

fun trapRainWater(heightMap: Array<IntArray>): Int {
    if (heightMap.isEmpty() || heightMap[0].isEmpty()) return 0

    val rows = heightMap.size
    val cols = heightMap[0].size
    val visited = Array(rows) { BooleanArray(cols) }
    val pq = PriorityQueue<Cell>(compareBy { it.height })     // boundary, weakest wall on top

    // Seed the boundary: all border cells
    for (r in 0 until rows) {
        pq.offer(Cell(heightMap[r][0], r, 0))
        pq.offer(Cell(heightMap[r][cols - 1], r, cols - 1))
        visited[r][0] = true
        visited[r][cols - 1] = true
    }
    for (c in 1 until cols - 1) {
        pq.offer(Cell(heightMap[0][c], 0, c))
        pq.offer(Cell(heightMap[rows - 1][c], rows - 1, c))
        visited[0][c] = true
        visited[rows - 1][c] = true
    }

    var water = 0
    val d = intArrayOf(0, 1, 0, -1, 0)                          // 4-directional deltas

    while (pq.isNotEmpty()) {
        val (h, r, c) = pq.poll()                               // the weakest wall now

        for (i in 0 until 4) {
            val nr = r + d[i]
            val nc = c + d[i + 1]

            if (nr in 0 until rows && nc in 0 until cols && !visited[nr][nc]) {
                visited[nr][nc] = true
                water += maxOf(0, h - heightMap[nr][nc])        // trapped up to the wall
                pq.offer(Cell(maxOf(h, heightMap[nr][nc]), nr, nc))   // boundary grows
            }
        }
    }
    return water
}
```

```java
import java.util.*;

public class TrappingRainWaterII {
    private record Cell(int height, int r, int c) {}

    /**
     * @param heightMap m x n matrix of ground heights
     * @return          total water volume trapped
     */
    public int trapRainWater(int[][] heightMap) {
        if (heightMap.length == 0 || heightMap[0].length == 0) return 0;

        int rows = heightMap.length, cols = heightMap[0].length;
        boolean[][] visited = new boolean[rows][cols];
        PriorityQueue<Cell> pq = new PriorityQueue<>(Comparator.comparingInt(Cell::height));

        for (int r = 0; r < rows; r++) {                 // seed the boundary
            pq.offer(new Cell(heightMap[r][0], r, 0));
            pq.offer(new Cell(heightMap[r][cols - 1], r, cols - 1));
            visited[r][0] = visited[r][cols - 1] = true;
        }

        for (int c = 1; c < cols - 1; c++) {
            pq.offer(new Cell(heightMap[0][c], 0, c));
            pq.offer(new Cell(heightMap[rows - 1][c], rows - 1, c));
            visited[0][c] = visited[rows - 1][c] = true;
        }

        int water = 0;
        int[] d = {0, 1, 0, -1, 0};

        while (!pq.isEmpty()) {
            Cell cell = pq.poll();                       // the weakest wall now

            for (int i = 0; i < 4; i++) {
                int nr = cell.r() + d[i], nc = cell.c() + d[i + 1];
                if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && !visited[nr][nc]) {
                    visited[nr][nc] = true;
                    water += Math.max(0, cell.height() - heightMap[nr][nc]);
                    pq.offer(new Cell(Math.max(cell.height(), heightMap[nr][nc]), nr, nc));
                }
            }
        }

        return water;
    }
}
```

```cpp
#include <functional>
#include <queue>
#include <vector>

class TrappingRainWaterII {
    struct Cell {
        int height, r, c;
        bool operator>(const Cell& o) const { return height > o.height; }
    };

public:
    /**
     * @param heightMap m x n matrix of ground heights
     * @return          total water volume trapped
     */
    int trapRainWater(std::vector<std::vector<int>>& heightMap) {
        int rows = heightMap.size(), cols = heightMap[0].size();
        std::vector<std::vector<bool>> visited(rows, std::vector<bool>(cols, false));
        std::priority_queue<Cell, std::vector<Cell>, std::greater<Cell>> pq;

        for (int r = 0; r < rows; r++) {                 // seed the boundary
            pq.push({heightMap[r][0], r, 0});
            pq.push({heightMap[r][cols - 1], r, cols - 1});
            visited[r][0] = visited[r][cols - 1] = true;
        }

        for (int c = 1; c < cols - 1; c++) {
            pq.push({heightMap[0][c], 0, c});
            pq.push({heightMap[rows - 1][c], rows - 1, c});
            visited[0][c] = visited[rows - 1][c] = true;
        }

        int water = 0;
        int dr[4] = {0, 1, 0, -1}, dc[4] = {1, 0, -1, 0};

        while (!pq.empty()) {
            auto [h, r, c] = pq.top();                   // the weakest wall now
            pq.pop();

            for (int i = 0; i < 4; i++) {
                int nr = r + dr[i], nc = c + dc[i];
                if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && !visited[nr][nc]) {
                    visited[nr][nc] = true;
                    water += std::max(0, h - heightMap[nr][nc]);
                    pq.push({std::max(h, heightMap[nr][nc]), nr, nc});
                }
            }
        }

        return water;
    }
};
```

```python
import heapq

def trap_rain_water(height_map: list[list[int]]) -> int:
    """
    @param height_map: m x n matrix of ground heights
    @return:           total water volume trapped
    """
    if not height_map or not height_map[0]:
        return 0

    rows, cols = len(height_map), len(height_map[0])
    visited = [[False] * cols for _ in range(rows)]
    pq = []                                        # (height, r, c) min-heap

    for r in range(rows):                          # seed the boundary
        for c in (0, cols - 1):
            heapq.heappush(pq, (height_map[r][c], r, c))
            visited[r][c] = True
    for c in range(1, cols - 1):
        for r in (0, rows - 1):
            heapq.heappush(pq, (height_map[r][c], r, c))
            visited[r][c] = True

    water = 0

    while pq:
        h, r, c = heapq.heappop(pq)                # the weakest wall now

        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc]:
                visited[nr][nc] = True
                water += max(0, h - height_map[nr][nc])
                heapq.heappush(pq, (max(h, height_map[nr][nc]), nr, nc))

    return water
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param height_map m x n matrix of ground heights
    /// @return          total water volume trapped
    pub fn trap_rain_water(height_map: Vec<Vec<i32>>) -> i32 {
        let (rows, cols) = (height_map.len(), height_map[0].len());
        let mut visited = vec![vec![false; cols]; rows];
        // BinaryHeap is a max-heap; Reverse makes it a min-heap on (height, r, c)
        let mut pq: BinaryHeap<Reverse<(i32, usize, usize)>> = BinaryHeap::new();

        for r in 0..rows {                           // seed the boundary
            for &c in &[0, cols - 1] {
                pq.push(Reverse((height_map[r][c], r, c)));
                visited[r][c] = true;
            }
        }

        for c in 1..cols - 1 {
            for &r in &[0, rows - 1] {
                pq.push(Reverse((height_map[r][c], r, c)));
                visited[r][c] = true;
            }
        }

        let mut water = 0;

        while let Some(Reverse((h, r, c))) = pq.pop() {   // the weakest wall now
            for (nr, nc) in [(r + 1, c), (r.wrapping_sub(1), c), (r, c + 1), (r, c.wrapping_sub(1))] {
                if nr < rows && nc < cols && !visited[nr][nc] {
                    visited[nr][nc] = true;
                    water += (h - height_map[nr][nc]).max(0);
                    pq.push(Reverse((h.max(height_map[nr][nc]), nr, nc)));
                }
            }
        }

        water
    }
}
```

> **Rust implementation note:** Calling `wrapping_sub(1)` prevents unsigned underflow panics when `r == 0` or `c == 0`; the wrapped value `usize::MAX` immediately fails the `nr < rows && nc < cols` bounds check, keeping indexing safe without signed coordinate conversions.

## Dry Run

**Input:** the bowl `[[3,3,3,3,3],[3,2,2,2,3],[3,2,1,2,3],[3,2,2,2,3],[3,3,3,3,3]]`. All 9 interior cells have elevation at most 2 and are enclosed by a rim of height 3, so each interior cell traps `3 - height` units of water.

```
Seed: 16 border cells (all height 3) in pq.
Border pops (in any order among ties) discover the interior:

pop (3, 1,0) -> neighbor (1,1)=2: water += 1, push (3,1,1).          total=1
pop (3, 3,0) -> neighbor (3,1)=2: water += 1, push (3,3,1).          total=2
pop (3, 1,4) -> neighbor (1,3)=2: water += 1, push (3,1,3).          total=3
pop (3, 3,4) -> neighbor (3,3)=2: water += 1, push (3,3,3).          total=4
pop (3, 0,2) -> neighbor (1,2)=2: water += 1, push (3,1,2).          total=5
pop (3, 2,0) -> neighbor (2,1)=2: water += 1, push (3,2,1).          total=6
pop (3, 2,4) -> neighbor (2,3)=2: water += 1, push (3,2,3).          total=7
pop (3, 4,2) -> neighbor (3,2)=2: water += 1, push (3,3,2).          total=8
(remaining border pops find only visited neighbors -> nothing)

Interior walls (height 3) pop now:
pop (3,1,1): all 4 neighbors visited -> nothing
pop (3,1,2): neighbor (2,2)=1 unseen: water += 3-1 = 2, push (3,2,2).  total=10
pop (3,1,3), (3,2,1), (3,2,3), (3,3,1), (3,3,2), (3,3,3): all neighbors visited
pop (3,2,2): all neighbors visited -> nothing

Total = 10 ✓
```

The center cell `(2, 2)` is reached last because it is separated from the outer rim by the ring of interior cells. Because every pushed interior cell carries an effective wall height of 3, `(2, 2)` receives `3 - 1 = 2` units of water. Each interior cell is visited once from a boundary of height 3, producing a total volume of 10.

## Complexity

Let $m$ be the number of rows and $n$ be the number of columns in `heightMap`.

**Time.** Every cell in the $m \times n$ grid is inserted into and extracted from the priority queue at most once, with each heap operation costing $O(\log(mn))$:

$$
T(m, n) = O(mn \log(mn))
$$

In the algorithm, marking `visited[nr][nc] = true` upon enqueue guarantees that each of the $mn$ cells triggers one `pq.offer`, one `pq.poll`, and four constant-time neighbor checks.

**Space.** The visited matrix and the priority queue frontier each require space proportional to the grid area:

$$
S(m, n) = O(mn)
$$

Both `visited` and `pq` hold at most one entry per grid cell, keeping memory linear in total cell count $mn$.

## Variants and Follow-Ups

One-dimensional **Trapping Rain Water** is the special case in which the boundary consists of two endpoints rather than a closed perimeter ring; maintaining two pointers suffices because the frontier has size two rather than $O(m + n)$. Unweighted multi-source BFS problems (such as island-expansion grids or **Minimum Time to Collect All Apples**) share the same ring-expansion structure but replace the min-heap with a FIFO queue because all edge weights are uniform.

More broadly, this algorithm is structurally identical to **Dijkstra's minimax path algorithm** (also known as the widest-path or bottleneck-path problem): whenever a frontier expands greedily through the minimum-cost boundary element, a priority queue converts $O(mn)$ frontier scans into $O(\log(mn))$ extractions. A common interview question asks why the entire outer border must be seeded before starting the loop. Because water can drain across any perimeter cell, every border cell represents a valid outlet; omitting any section of the border would hide potential low-elevation outlets and cause the algorithm to overestimate the trapped water level for interior basins connected to the omitted edge.
