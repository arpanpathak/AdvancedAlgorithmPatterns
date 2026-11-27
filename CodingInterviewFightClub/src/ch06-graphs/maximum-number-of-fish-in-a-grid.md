# Maximum Number of Fish in a Grid

> **Source:** [`src/main/kotlin/grid/MaximumNumberOfFishInAGrid.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/MaximumNumberOfFishInAGrid.kt)
> **Pattern:** 4-directional grid BFS connected-component sum · **Core page**

## The Problem

Given an $m \times n$ integer matrix `grid` where `grid[r][c] == 0` represents a land cell and `grid[r][c] > 0` represents a water cell containing `grid[r][c]` fish, a fisher may start at any water cell $(r, c)$ and repeatedly perform two actions:

1. Catch all fish in the current cell $(r, c)$.
2. Move to any 4-directionally adjacent water cell.

Return the maximum number of fish the fisher can catch across all possible starting water cells, or `0` if no water cell exists.

- Constraints: $1 \le m, n \le 10$; $0 \le \text{grid}[r][c] \le 10$.

## Examples

```
Input:  grid = [[0,2,1,0],[4,0,0,3],[1,0,0,4],[0,3,2,0]]
Output: 7
Explanation: The water component {(1,3), (2,3)} yields 3 + 4 = 7 fish.
             Other components yield 2 + 1 = 3, 4 + 1 = 5, and 3 + 2 = 5.

Input:  grid = [[1,0,0,0],[0,0,0,0],[0,0,0,0],[0,0,0,1]]
Output: 1
Explanation: Each water cell forms an isolated component of size 1.
```

<figure>
<img src="../figures/ch06_maximum_number_of_fish_in_a_grid.svg" alt="Maximum Number of Fish in a Grid diagram"/>
</figure>

## Intuition: Weighted Connected Components in a Grid

Consider the grid `[[0,2,1,0],[4,0,0,3],[1,0,0,4],[0,3,2,0]]`. Because the fisher can traverse any water cell as many times as needed within an orthogonally connected body of water, starting at `(1, 3)` (value `3`) allows collecting `(2, 3)` (value `4`) for a total of `7`, and starting at `(2, 3)` yields the exact same total of `7`. Land cells (`0`) partition the water cells into four disjoint ponds with sums `3`, `5`, `7`, and `5`. The maximum catch is therefore the largest sum among all 4-connected water components.

### Why Baseline Approaches Fail

Launching an independent traversal from every water cell without persisting visited state across runs recomputes the sum of a pond of size $k$ a total of $k$ times. When the entire $m \times n$ grid is water, each of the $m \cdot n$ starting cells traverses all $m \cdot n$ cells, resulting in $O((m \cdot n)^2)$ time.

### Structural Invariant

Define an undirected vertex-weighted graph $G = (V, E, w)$ where $V = \{(r, c) \mid \text{grid}[r][c] > 0\}$, each vertex carries weight $w(r, c) = \text{grid}[r][c]$, and an edge connects two vertices when $|r_1 - r_2| + |c_1 - c_2| = 1$.

Every pair of cells in the same connected component $C \subseteq V$ is mutually reachable, so any starting cell $u \in C$ can collect $\sum_{v \in C} w(v)$ and cannot cross into any other component $C' \neq C$. Therefore:

$$
\text{answer} = \max_{C \in \mathcal{C}(G)} \sum_{v \in C} w(v)
$$

where $\mathcal{C}(G)$ is the set of connected components of $G$ (with the maximum over an empty set defined as $0$). Zeroing `grid[r][c] = 0` upon visiting a cell permanently removes it from future traversals, guaranteeing that each component is summed exactly once.

<div class="callout keyidea">
<span class="label">Key idea</span>

Replacing every visited water cell with `0` converts the grid itself into the visited set. Once any cell in a pond is explored by BFS (or DFS), the entire pond becomes `0`, so the outer scan skips it automatically.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Marking a cell as visited (`grid[r][c] = 0`) at enqueue time rather than dequeue time prevents the same cell from being pushed into the queue multiple times by different neighbors. In the reference Kotlin implementation below, `grid[r][c]` is zeroed on dequeue; this still produces the exact sum because duplicate pops add `0`, though marking on enqueue keeps the queue strictly bounded by $O(m \cdot n)$ without duplicate entries.

</div>

### Intermediate State Progression

Tracing `grid = [[0,2,1,0],[4,0,0,3],[1,0,0,4],[0,3,2,0]]`:

| Outer Scan Trigger `(i, j)` | Cells Explored in Component | Component Fish Sum | `maxFishes` |
|---|---|---|---|
| `(0, 1)` | `(0, 1) -> (0, 2)` | `2 + 1 = 3` | `3` |
| `(1, 0)` | `(1, 0) -> (2, 0)` | `4 + 1 = 5` | `5` |
| `(1, 3)` | `(1, 3) -> (2, 3)` | `3 + 4 = 7` | `7` |
| `(3, 1)` | `(3, 1) -> (3, 2)` | `3 + 2 = 5` | `7` |

## Approach 1: Repeated Per-Cell Flood Fill ($O((mn)^2)$)

For every cell $(r, c)$ with `grid[r][c] > 0`, allocate a fresh `visited` array and run BFS or DFS to compute the reachable fish total. This produces the right answer but repeats work across every cell of each connected component, degrading to $O(m^2 n^2)$ time on an all-water grid.

## Approach 2: Single-Pass In-Place BFS Over Components (Reference Implementation, Optimal)

```kotlin
class MaximumNumberOfFishInAGrid {
    fun findMaxFish(grid: Array<IntArray>): Int {
        val directions = arrayOf(1 to 0, 0 to 1, -1 to 0, 0 to -1)
        var maxFishes = 0

        fun bfs(row: Int, col: Int): Int {
            val queue = ArrayDeque<Pair<Int, Int>>()
            queue.add(Pair(row, col))
            var totalFish = 0

            while (queue.isNotEmpty()) {
                val (r, c) = queue.removeFirst()
                totalFish += grid[r][c] // Add fish here instead of before the loop
                grid[r][c] = 0 // Mark the cell as visited when processing

                for ((dx, dy) in directions) {
                    val newRow = r + dx
                    val newCol = c + dy

                    if (newRow in grid.indices && newCol in grid[0].indices && grid[newRow][newCol] > 0) {
                        queue.add(Pair(newRow, newCol))
                    }
                }
            }

            return totalFish
        }

        for (i in grid.indices) {
            for (j in grid[i].indices) {
                if (grid[i][j] > 0) {
                    maxFishes = maxOf(maxFishes, bfs(i, j))
                }
            }
        }

        return maxFishes
    }
}
```

```java
import java.util.ArrayDeque;
import java.util.Queue;

public class MaximumNumberOfFishInAGrid {
    private static final int[][] DIRECTIONS = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}};

    public int findMaxFish(int[][] grid) {
        int rows = grid.length;
        int cols = grid[0].length;
        int maxFish = 0;

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] > 0) {
                    maxFish = Math.max(maxFish, bfs(grid, r, c));
                }
            }
        }

        return maxFish;
    }

    private int bfs(int[][] grid, int startRow, int startCol) {
        int rows = grid.length;
        int cols = grid[0].length;
        Queue<int[]> queue = new ArrayDeque<>();

        int totalFish = grid[startRow][startCol];
        grid[startRow][startCol] = 0;
        queue.offer(new int[]{startRow, startCol});

        while (!queue.isEmpty()) {
            int[] cell = queue.poll();
            int r = cell[0];
            int c = cell[1];

            for (int[] dir : DIRECTIONS) {
                int nr = r + dir[0];
                int nc = c + dir[1];
                if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] > 0) {
                    totalFish += grid[nr][nc];
                    grid[nr][nc] = 0;
                    queue.offer(new int[]{nr, nc});
                }
            }
        }

        return totalFish;
    }
}
```

```cpp
#include <algorithm>
#include <array>
#include <queue>
#include <utility>
#include <vector>

class MaximumNumberOfFishInAGrid {
public:
    int findMaxFish(std::vector<std::vector<int>>& grid) {
        int rows = static_cast<int>(grid.size());
        int cols = static_cast<int>(grid[0].size());
        int maxFish = 0;

        constexpr std::array<std::pair<int, int>, 4> directions = {{
            {1, 0}, {0, 1}, {-1, 0}, {0, -1}
        }};

        auto bfs = [&](int startRow, int startCol) -> int {
            std::queue<std::pair<int, int>> q;
            int total = grid[startRow][startCol];
            grid[startRow][startCol] = 0;
            q.emplace(startRow, startCol);

            while (!q.empty()) {
                auto [r, c] = q.front();
                q.pop();

                for (auto [dr, dc] : directions) {
                    int nr = r + dr;
                    int nc = c + dc;
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] > 0) {
                        total += grid[nr][nc];
                        grid[nr][nc] = 0;
                        q.emplace(nr, nc);
                    }
                }
            }

            return total;
        };

        for (int r = 0; r < rows; ++r) {
            for (int c = 0; c < cols; ++c) {
                if (grid[r][c] > 0) {
                    maxFish = std::max(maxFish, bfs(r, c));
                }
            }
        }

        return maxFish;
    }
};
```

```python
from collections import deque

def find_max_fish(grid: list[list[int]]) -> int:
    rows, cols = len(grid), len(grid[0])
    directions = ((1, 0), (0, 1), (-1, 0), (0, -1))
    max_fish = 0

    def bfs(start_r: int, start_c: int) -> int:
        total = grid[start_r][start_c]
        grid[start_r][start_c] = 0
        queue: deque[tuple[int, int]] = deque([(start_r, start_c)])

        while queue:
            r, c = queue.popleft()

            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] > 0:
                    total += grid[nr][nc]
                    grid[nr][nc] = 0
                    queue.append((nr, nc))

        return total

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] > 0:
                max_fish = max(max_fish, bfs(r, c))

    return max_fish
```

```rust
use std::collections::VecDeque;

impl Solution {
    pub fn find_max_fish(mut grid: Vec<Vec<i32>>) -> i32 {
        let rows = grid.len();
        let cols = grid.first().map_or(0, Vec::len);
        const DIRECTIONS: [(isize, isize); 4] = [(1, 0), (0, 1), (-1, 0), (0, -1)];

        let mut max_fish = 0;

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] <= 0 {
                    continue;
                }

                let mut total = grid[r][c];
                grid[r][c] = 0;

                let mut queue = VecDeque::new();
                queue.push_back((r, c));

                while let Some((cr, cc)) = queue.pop_front() {
                    for (dr, dc) in DIRECTIONS {
                        let Some(nr) = cr.checked_add_signed(dr) else {
                            continue;
                        };
                        let Some(nc) = cc.checked_add_signed(dc) else {
                            continue;
                        };

                        if nr >= rows || nc >= cols || grid[nr][nc] <= 0 {
                            continue;
                        }

                        total += grid[nr][nc];
                        grid[nr][nc] = 0;
                        queue.push_back((nr, nc));
                    }
                }

                max_fish = max_fish.max(total);
            }
        }

        max_fish
    }
}
```

## Dry Run

**Input:** `grid = [[0,2,1,0],[4,0,0,3],[1,0,0,4],[0,3,2,0]]`.

```
scan (0,1)=2 -> bfs: pop (0,1) [+2], push (0,2); pop (0,2) [+1]  -> sum = 3, maxFish = 3
scan (1,0)=4 -> bfs: pop (1,0) [+4], push (2,0); pop (2,0) [+1]  -> sum = 5, maxFish = 5
scan (1,3)=3 -> bfs: pop (1,3) [+3], push (2,3); pop (2,3) [+4]  -> sum = 7, maxFish = 7
scan (3,1)=3 -> bfs: pop (3,1) [+3], push (3,2); pop (3,2) [+2]  -> sum = 5, maxFish = 7
return 7
```

## Complexity

**Time.** Let $m$ be the number of rows and $n$ be the number of columns. The nested outer loops inspect every cell once, and each positive water cell is collected and zeroed once, examining at most $4$ orthogonal neighbors:

$$
T(m, n) = O(m \cdot n)
$$

**Space.** Visited status is stored in place in `grid`. The BFS queue holds at most the maximum frontier size of a component, which is bounded by $O(\min(m, n))$ on a rectangular wavefront and $O(m \cdot n)$ in general:

$$
S(m, n) = O(m \cdot n)
$$

## Variants and Follow-Ups

- **Max Area of Island** ([max-area-of-island.md](max-area-of-island.md)): identical connected-component traversal where every land cell contributes weight `1` instead of `grid[r][c]`.
- **Making a Large Island** ([making-a-large-island.md](making-a-large-island.md)): labels each component with an ID and total weight, then evaluates flipping a single `0` cell to merge up to four adjacent components.
- **Disjoint Set Union Alternative:** If cells are updated online (new fish spawning or land converting to water), maintaining component sums in a Union-Find structure supports dynamic merges in near-constant amortized time per update.
