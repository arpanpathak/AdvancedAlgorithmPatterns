# 17.11 Walls And Gates

> **Source:** [`src/main/kotlin/grid/WallsAndGates.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/WallsAndGates.kt)
> **Pattern:** multi-source BFS writing distances · **Core page**

## The Problem

Given an $m \times n$ `0`-indexed grid `rooms` modeling an unweighted 4-directional grid graph (horizontal and vertical steps of cost `1`), where `-1` denotes an impassable wall, `0` denotes a gate, and `INF` ($2^{31} - 1 = 2147483647$) denotes an empty room, modify `rooms` **in place** so that every reachable empty room contains the **shortest distance to its nearest gate**. Any empty room that cannot reach a gate remains `INF`.

- Constraints: $1 \le m, n \le 250$; grid entries are `-1`, `0`, or `2147483647`.

## Examples

```
Input:  rooms = [[INF,-1,0,INF],[INF,INF,INF,-1],[INF,-1,INF,-1],[0,-1,INF,INF]]
Output: [[3,-1,0,1],[2,2,1,-1],[1,-1,2,-1],[0,-1,3,4]]
Explanation: Multi-source BFS expands simultaneously from gates (0,2) and (3,0). Gate
             (0,2) fills (0,3) and (1,2) at distance 1, (1,1) and (2,2) at distance 2,
             (3,2) at distance 3, and (3,3) at distance 4; gate (3,0) fills (2,0) at
             distance 1, (1,0) at distance 2, and (0,0) at distance 3, while walls (-1)
             block direct shortcuts.

Input:  rooms = [[0,-1,INF],[-1,-1,INF]]
Output: [[0,-1,INF],[-1,-1,INF]]
Explanation: Column 1 consists entirely of walls (-1), isolating the empty rooms at
             (0,2) and (1,2) from the gate at (0,0). Because no 4-directional path can
             reach column 2, both empty rooms remain INF.
```

<figure>
<img src="../figures/ch17_walls_and_gates.svg" alt="Walls And Gates diagram"/>
</figure>

## Intuition: Multi-Source BFS Expanding Simultaneously from All Gates

Look at the `4 x 4` example grid with two gates at `(0, 2)` and `(3, 0)`. Instead of asking each empty room to search for a gate, imagine pouring water simultaneously from both gates at time `0`: after `1` step, `(0, 3)` and `(1, 2)` fill from `(0, 2)` while `(2, 0)` fills from `(3, 0)`; after `2` steps, `(1, 1)` and `(2, 2)` fill from `(1, 2)` while `(1, 0)` fills from `(2, 0)`; after `3` steps, `(0, 0)` fills from `(1, 0)` and `(3, 2)` fills from `(2, 2)`. Because both wavefronts expand at the exact same speed of one cell per tick, the first wavefront to touch any empty room stamps its exact shortest distance to the closest gate.

### Why the Baseline Fails

Launching a separate BFS from every empty room (`INF`) in an $m \times n$ grid to locate its closest gate visits up to $O(mn)$ cells per room, resulting in $O((mn)^2)$ worst-case time. On a $250 \times 250$ open grid, that reaches nearly $4 \times 10^9$ cell visits.

### The Structural Invariant

**Multi-source BFS** reverses the direction of search: enqueue *all gates* (`rooms[i][j] == 0`) simultaneously at distance `0` and expand outward in a single wave. Let $d$ denote the current shortest distance from any gate to a popped cell `(x, y)`. Because every grid step has unit cost `1`, the FIFO queue invariant guarantees that all rooms at distance $d$ from their nearest gate are discovered before any room at distance $d + 1$. Consequently, the first time an `INF` cell `(newX, newY)` is reached, `rooms[x][y] + 1` is provably its exact shortest distance to the closest gate.

Physically in the BFS loop, overwriting `rooms[newX][newY] = rooms[x][y] + 1` immediately upon enqueueing turns the single test `rooms[newX][newY] == Int.MAX_VALUE` into both the emptiness check and the `visited` guard, ensuring each reachable cell enters the queue once. Unlike Rotting Oranges ([6.14](../ch06-graphs/rotting-oranges.md)), explicit level-size loops are unnecessary because each cell records its own distance directly.

<div class="callout keyidea">
<span class="label">Key idea</span>

Seeding one BFS queue with every gate simultaneously computes all shortest-to-nearest-gate distances in a single $O(mn)$ pass: each reachable empty room is written and enqueued once, while walls (`-1`) and unreachable rooms (`INF`) are never enqueued.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Write the distance `rooms[newX][newY] = rooms[x][y] + 1` *before* pushing `(newX, newY)` into the queue rather than after popping it. Updating on pop allows two adjacent cells at distance `d` to both observe `rooms[newX][newY] == Int.MAX_VALUE` and enqueue the same room twice.

</div>

### Intermediate State Progression (`4 x 4` Example Grid)

| Wave Distance `d` | Cells Enqueued at Distance `d` | Newly Written Neighbors (`d + 1`) |
|-------------------|--------------------------------|-----------------------------------|
| `0` (gates) | `(0, 2)`, `(3, 0)` | `(0, 3) = 1`, `(1, 2) = 1`, `(2, 0) = 1` |
| `1` | `(0, 3)`, `(1, 2)`, `(2, 0)` | `(1, 1) = 2`, `(2, 2) = 2`, `(1, 0) = 2` |
| `2` | `(1, 1)`, `(2, 2)`, `(1, 0)` | `(3, 2) = 3`, `(0, 0) = 3` |
| `3` | `(3, 2)`, `(0, 0)` | `(3, 3) = 4` |
| `4` | `(3, 3)` | none (queue empty, grid finalized) |

## Approach 1: Individual BFS per Empty Room ($O(m^2 n^2)$)

Initiating a fresh BFS from every `INF` cell until hitting the nearest `0` is correct, but its worst-case running time is quadratic in the total number of grid cells.

## Approach 2: Multi-Source BFS from All Gates (Optimal)

```kotlin
class WallsAndGates {
    /**
     * @param rooms grid: -1 wall, 0 gate, Int.MAX_VALUE empty room (filled in place)
     */
    fun wallsAndGates(rooms: Array<IntArray>) {
        if (rooms.isEmpty() || rooms[0].isEmpty()) return

        val directions = listOf(0 to 1, 0 to -1, 1 to 0, -1 to 0)
        val queue = ArrayDeque<Pair<Int, Int>>()

        // Add all gates (0s) to the queue
        for (i in rooms.indices) {
            for (j in rooms[i].indices) {
                if (rooms[i][j] == 0) queue.add(i to j)
            }
        }

        // BFS from all gates: the first visit is the nearest distance
        while (queue.isNotEmpty()) {
            val (x, y) = queue.removeFirst()

            directions.forEach { (dx, dy) ->
                val newX = x + dx
                val newY = y + dy

                if (newX in rooms.indices && newY in rooms[0].indices
                        && rooms[newX][newY] == Int.MAX_VALUE) {
                    rooms[newX][newY] = rooms[x][y] + 1     // nearest gate found
                    queue.add(newX to newY)
                }
            }
        }
    }
}
```

```java
import java.util.*;

public class WallsAndGates {
    /**
     * @param rooms grid: -1 wall, 0 gate, Integer.MAX_VALUE empty room (filled in place)
     */
    public void wallsAndGates(int[][] rooms) {
        int m = rooms.length, n = rooms[0].length;
        int[][] dirs = {{0,1},{0,-1},{1,0},{-1,0}};
        Queue<int[]> queue = new LinkedList<>();

        for (int i = 0; i < m; i++)                          // seed all gates
            for (int j = 0; j < n; j++)
                if (rooms[i][j] == 0) queue.offer(new int[]{i, j});

        while (!queue.isEmpty()) {
            int[] cell = queue.poll();

            for (int[] d : dirs) {
                int nx = cell[0] + d[0], ny = cell[1] + d[1];
                if (nx >= 0 && nx < m && ny >= 0 && ny < n && rooms[nx][ny] == Integer.MAX_VALUE) {
                    rooms[nx][ny] = rooms[cell[0]][cell[1]] + 1;   // nearest gate found
                    queue.offer(new int[]{nx, ny});
                }
            }
        }
    }
}
```

```cpp
#include <queue>
#include <vector>
#include <climits>

class WallsAndGates {
public:
    /**
     * @param rooms grid: -1 wall, 0 gate, INT_MAX empty room (filled in place)
     */
    void wallsAndGates(std::vector<std::vector<int>>& rooms) {
        int m = rooms.size(), n = rooms[0].size();
        std::vector<std::pair<int,int>> dirs = {{0,1},{0,-1},{1,0},{-1,0}};
        std::queue<std::pair<int,int>> queue;

        for (int i = 0; i < m; i++)                          // seed all gates
            for (int j = 0; j < n; j++)
                if (rooms[i][j] == 0) queue.push({i, j});

        while (!queue.empty()) {
            auto [x, y] = queue.front(); queue.pop();

            for (auto& [dx, dy] : dirs) {
                int nx = x + dx, ny = y + dy;
                if (nx >= 0 && nx < m && ny >= 0 && ny < n && rooms[nx][ny] == INT_MAX) {
                    rooms[nx][ny] = rooms[x][y] + 1;        // nearest gate found
                    queue.push({nx, ny});
                }
            }
        }
    }
};
```

```python
from collections import deque

def walls_and_gates(rooms: list[list[int]]) -> None:
    """
    @param rooms: grid: -1 wall, 0 gate, 2^31-1 empty room (filled in place)
    """
    rows, cols = len(rooms), len(rooms[0])
    queue = deque()

    for r in range(rows):                    # seed all gates
        for c in range(cols):
            if rooms[r][c] == 0:
                queue.append((r, c))

    while queue:
        x, y = queue.popleft()

        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols and rooms[nx][ny] == 2**31 - 1:
                rooms[nx][ny] = rooms[x][y] + 1    # nearest gate found
                queue.append((nx, ny))
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param rooms grid: -1 wall, 0 gate, i32::MAX empty room (filled in place)
    pub fn walls_and_gates(rooms: &mut Vec<Vec<i32>>) {
        let (m, n) = (rooms.len(), rooms[0].len());
        let mut queue: VecDeque<(usize, usize)> = VecDeque::new();

        for i in 0..m {                                   // seed all gates
            for j in 0..n {
                if rooms[i][j] == 0 { queue.push_back((i, j)); }
            }
        }

        while let Some((x, y)) = queue.pop_front() {
            for (dx, dy) in [(0i32, 1i32), (0, -1), (1, 0), (-1, 0)] {
                let (nx, ny) = (x as i32 + dx, y as i32 + dy);
                if nx >= 0 && nx < m as i32 && ny >= 0 && ny < n as i32
                   && rooms[nx as usize][ny as usize] == i32::MAX {
                    rooms[nx as usize][ny as usize] = rooms[x][y] + 1;   // nearest gate
                    queue.push_back((nx as usize, ny as usize));
                }
            }
        }
    }
}
```

## Dry run

**Input:** `rooms = [[INF,-1,0,INF],[INF,INF,INF,-1],[INF,-1,INF,-1],[0,-1,INF,INF]]`.

```
seed: gates at (0,2) and (3,0).  queue = [(0,2),(3,0)]

level 0: pop (0,2): writes (0,3)=1, (1,2)=1.   pop (3,0): writes (2,0)=1.
level 1: (0,3): no INF neighbors.  (1,2): writes (1,1)=2.  (2,0): no neighbors (2,1 is -1).
level 2: (1,1): writes (0,1)? -1 no; (2,1)? -1; (1,0)=2.
level 3: (1,0): writes (0,0)=3.

Output: [[3,-1,0,1],[2,2,1,-1],[1,-1,2,-1],[0,-1,3,4]] ✓
```

The grid fills in concentric distance rings around both gates simultaneously: `(0, 3)` and `(1, 2)` receive distance 1 from the gate at `(0, 2)`, while `(2, 0)` receives distance 1 from the gate at `(3, 0)`. Subsequent expansions assign distance 2 to `(1, 1)` and `(1, 0)` and distance 3 to `(0, 0)`. Because the `== INF` guard permits each room to be written only once, every reachable cell receives its exact minimum gate distance.

## Complexity

**Time.** Each grid cell is enqueued and relaxed at most once:

$$
T(m, n) = O(m \cdot n)
$$

**Space.** In the worst case, the BFS queue holds $O(m \cdot n)$ coordinates:

$$
S(m, n) = O(m \cdot n)
$$

## Variants & follow-ups

- **Rotting Oranges** ([6.14](../ch06-graphs/rotting-oranges.md)): uses the same multi-source BFS pattern with level fencing to count elapsed global minutes rather than storing per-cell distances.
- **Shortest Distance From All Buildings** (`grid/ShortestDistanceFromAllBuildings.kt`): inverts the aggregation by running BFS from each building and summing distances across all buildings.
- **01 Matrix and As Far From Land As Possible:** direct instances of multi-source BFS initialized from all zero-valued cells.
- **Interview follow-up:** When asked why seeding all gates simultaneously outperforms running BFS from each room, note that per-room BFS repeatedly traverses the same corridors in $O((mn)^2)$ time, whereas multi-source BFS visits each cell at most once in $O(mn)$ time while guaranteeing optimality on the first visit. Using the `INF` sentinel as both the unvisited flag and the initial distance eliminates any separate visited matrix.
