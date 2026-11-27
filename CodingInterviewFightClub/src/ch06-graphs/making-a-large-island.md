# 6.20 Making A Large Island

> **Source:** [`src/main/kotlin/grid/MakingALargeIsland.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/MakingALargeIsland.kt)
> **Pattern:** island IDs + neighbor sum · **Core page**

## The Problem

Given a 0-indexed $n \times n$ binary grid `grid` in which `1` denotes land and `0` denotes water, an **island** is a maximal 4-directionally connected (up, down, left, or right; never diagonal) component of `1` cells, and its **area** is the number of cells it contains. At most one `0` cell in `grid` may be changed to `1`. Return an integer representing the maximum area of any island achievable after performing at most one such flip. If the grid contains no `0` cells (all land), no flip is required and the maximum area is $n^2$; if the grid is entirely `0`, flipping any single cell yields area `1`.

- Constraints: $1 \le n \le 500$; `grid[r][c]` is `0` or `1`.

## Examples

```
Input:  grid = [[1,0],[0,1]]
Output: 3
Explanation: Initially there are two separate islands of area 1 at (0, 0) and (1, 1).
             Flipping the water cell at (0, 1) (or symmetrically (1, 0)) to 1 connects
             both islands orthogonally into a single island of area 1 + 1 + 1 = 3.

Input:  grid = [[1,1],[1,0]]
Output: 4
Explanation: All three land cells form one island of area 3. Flipping the only water
             cell at (1, 1) touches that same island on both its top and left sides;
             counting the island once gives area 1 + 3 = 4.
```

<figure>
<img src="../figures/ch06_making_a_large_island.svg" alt="Making A Large Island diagram"/>
</figure>

## Intuition: Component Labeling Followed by Neighbor Aggregation

Consider the first example `grid = [[1,0],[0,1]]`, where two isolated land cells sit at `(0, 0)` and `(1, 1)` separated by water at `(0, 1)` and `(1, 0)`. Painting each connected island with its own integer badge (`2` for `(0, 0)` with size `1`, and `3` for `(1, 1)` with size `1`) lets water cell `(0, 1)` glance at its four orthogonal neighbors, see the distinct badges `2` and `3`, and immediately compute the merged area `1 + 1 + 1 = 3` without re-walking either island. On the second example `grid = [[1,1],[1,0]]`, all three land cells receive badge `2` (size `3`); water cell `(1, 1)` sees badge `2` on both its top and left sides, deduplicates `{2}`, and computes `1 + 3 = 4`.

**Why per-cell flood fill fails.** For an $n \times n$ grid of side length $n$, evaluating each candidate water cell by temporarily setting `grid[r][c] = 1`, running a fresh DFS or BFS to measure the resulting connected component, and restoring `grid[r][c] = 0` performs $O(n^2)$ work per water cell across up to $O(n^2)$ water cells. The resulting $O(n^4)$ worst-case complexity reaches $6.25 \times 10^{10}$ operations at $n = 500$, exceeding practical time budgets.

**Structural invariant.** Converting a single water cell at row `r` and column `c` to land merges only the connected components of land that share an orthogonal edge with `(r, c)`, at most four distinct components. Decomposing the algorithm into two linear passes unlocks constant-time evaluation per water cell: in Pass 1, DFS labels every cell of each connected component with a unique integer identifier $id \ge 2$ (avoiding collision with `0` and `1`) and records its exact area in `islandSizes[id]`; in Pass 2, each `0` cell inspects its four orthogonal neighbors, collects the set $S(r, c)$ of *distinct* adjacent component identifiers, and computes the merged area:

$$
\text{area}(r, c) = 1 + \sum_{id \in S(r, c)} \text{islandSizes}[id]
$$

In the algorithm, the leading `1` counts the newly flipped cell `(r, c)`, and each term in the sum performs an $O(1)$ hash-map lookup into `islandSizes` for one deduplicated identifier in `neighborIds`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Stamping each land cell with its component identifier $id \ge 2$ serves simultaneously as the visited marker during Pass 1 and as an $O(1)$ lookup key into `islandSizes` during Pass 2, reducing total time from $O(n^4)$ to $O(n^2)$.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two boundary conditions require explicit handling. First, a single water cell may border the same island along two, three, or four sides (as in `[[1,1],[1,0]]`, where `(1, 1)` touches island `2` both above and to the left); neighboring identifiers must be inserted into a set so each adjacent component is counted at most once. Second, if the entire grid consists of `1` cells with no water cell to flip, Pass 2 executes zero times; updating `maxArea` during Pass 1 guarantees the all-land case returns $n^2$ rather than `0`.

</div>

**State progression on `grid = [[1,0],[0,1]]` and `[[1,1],[1,0]]`.** The table below traces component labeling in Pass 1 and deduplicated neighbor aggregation in Pass 2:

| Example | Pass | Cell `(r, c)` | Grid After Step / Distinct Neighbor IDs | `islandSizes` | `maxArea` |
| --- | --- | --- | --- | --- | --- |
| `[[1,0],[0,1]]` | Pass 1 | `(0, 0)` | Label `2`: `[[2,0],[0,1]]` | `{2: 1}` | `1` |
| `[[1,0],[0,1]]` | Pass 1 | `(1, 1)` | Label `3`: `[[2,0],[0,3]]` | `{2: 1, 3: 1}` | `1` |
| `[[1,0],[0,1]]` | Pass 2 | `(0, 1)` | Distinct IDs `{2, 3}` -> `1 + 1 + 1 = 3` | `{2: 1, 3: 1}` | `3` |
| `[[1,0],[0,1]]` | Pass 2 | `(1, 0)` | Distinct IDs `{2, 3}` -> `1 + 1 + 1 = 3` | `{2: 1, 3: 1}` | `3` |
| `[[1,1],[1,0]]` | Pass 1 | `(0, 0)` | Label `2`: `[[2,2],[2,0]]` | `{2: 3}` | `3` |
| `[[1,1],[1,0]]` | Pass 2 | `(1, 1)` | Neighbors `(0,1)=2`, `(1,0)=2` -> `{2}` -> `1 + 3 = 4` | `{2: 3}` | `4` |

The two-pass structure translates directly into the following sketch:

```kotlin
var islandId = 2
for (r, c) where grid[r][c] == 1: size = dfs(r, c, islandId); islandSizes[islandId] = size; islandId++

for (r, c) where grid[r][c] == 0:
    val neighbors = distinct island IDs around (r, c)
    candidate = 1 + neighbors.sumOf { islandSizes[it] }
    maxArea = maxOf(maxArea, candidate)
```

**Component identifiers versus destructive sinking.** Unlike the in-place sinking strategy in [6.17](max-area-of-island.md), which overwrites visited land cells with `0` and discards component boundaries, this problem requires each island's identity to persist into the second pass. Stamping each cell with a distinct `islandId` serves simultaneously as the visited marker during traversal and as the $O(1)$ lookup key into `islandSizes`.

**Deduplicating adjacent island identifiers.** A single water cell may border the same island along two, three, or four sides, as in `[[1,1],[1,0]]` where cell `(1, 1)` touches island `2` both above and to the left. Collecting neighboring identifiers into a set ensures that each adjacent component contributes its area at most once to the candidate sum.

## Approach 1: Per-Cell Flood Fill

Temporarily flipping each `0` cell to `1`, running a breadth-first or depth-first search to measure the resulting island, and restoring the cell to `0` is straightforward to implement, but evaluating $O(n^2)$ candidate water cells at $O(n^2)$ work per traversal yields $O(n^4)$ worst-case time, which is infeasible for $n = 500$.

## Approach 2: Component Labeling and Neighbor Sum (Optimal)

```kotlin
class MakingALargeIsland {
    /**
     * @param grid 0/1 grid (mutated with island IDs)
     * @return     max island area after flipping one 0
     */
    fun largestIsland(grid: Array<IntArray>): Int {
        val n = grid.size
        val directions = listOf(0 to 1, 0 to -1, 1 to 0, -1 to 0)
        val islandSizes = mutableMapOf<Int, Int>()
        var maxArea = 0
        var islandId = 2

        fun dfs(r: Int, c: Int, id: Int): Int {
            if (r !in grid.indices || c !in grid[0].indices || grid[r][c] != 1) return 0
            grid[r][c] = id
            var size = 1
            for ((dr, dc) in directions) {
                size += dfs(r + dr, c + dc, id)
            }
            return size
        }

        for (r in 0 until n) {
            for (c in 0 until n) {
                if (grid[r][c] == 1) {
                    val size = dfs(r, c, islandId)
                    islandSizes[islandId] = size
                    maxArea = maxOf(maxArea, size)
                    islandId++
                }
            }
        }

        for (r in 0 until n) {
            for (c in 0 until n) {
                if (grid[r][c] == 0) {
                    val neighborIds = mutableSetOf<Int>()
                    for ((dr, dc) in directions) {
                        val nr = r + dr
                        val nc = c + dc
                        if (nr in 0 until n && nc in 0 until n && grid[nr][nc] > 1) {
                            neighborIds.add(grid[nr][nc])
                        }
                    }
                    maxArea = maxOf(maxArea, 1 + neighborIds.sumOf { islandSizes[it] ?: 0 })
                }
            }
        }
        return maxArea
    }
}
```

```java
import java.util.*;

public class MakingALargeIsland {
    private int n;
    private int[][] grid;
    private Map<Integer, Integer> sizes = new HashMap<>();
    private int[][] dirs = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}};

    private int dfs(int r, int c, int id) {
        if (r < 0 || c < 0 || r >= n || c >= n || grid[r][c] != 1) return 0;
        grid[r][c] = id;

        int size = 1;

        for (int[] d : dirs) size += dfs(r + d[0], c + d[1], id);
        return size;
    }

    /**
     * @param grid 0/1 grid (mutated with island IDs)
     * @return     max island area after flipping one 0
     */
    public int largestIsland(int[][] grid) {
        this.grid = grid;
        n = grid.length;
        int max = 0, id = 2;

        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++)
                if (grid[r][c] == 1) {
                    int size = dfs(r, c, id);
                    sizes.put(id++, size);
                    max = Math.max(max, size);
                }

        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++)
                if (grid[r][c] == 0) {
                    Set<Integer> seen = new HashSet<>();
                    int candidate = 1;

                    for (int[] d : dirs) {
                        int nr = r + d[0], nc = c + d[1];
                        if (nr >= 0 && nr < n && nc >= 0 && nc < n && grid[nr][nc] > 1
                                && seen.add(grid[nr][nc])) {
                            candidate += sizes.get(grid[nr][nc]);
                        }
                    }
                    max = Math.max(max, candidate);
                }
        return max;
    }
}
```

```cpp
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>

class MakingALargeIsland {
    int n;
    std::vector<std::vector<int>> grid;
    std::unordered_map<int, int> sizes;
    int dirs[4][2] = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}};

    int dfs(int r, int c, int id) {
        if (r < 0 || c < 0 || r >= n || c >= n || grid[r][c] != 1) return 0;
        grid[r][c] = id;

        int size = 1;

        for (auto& d : dirs) size += dfs(r + d[0], c + d[1], id);
        return size;
    }

public:
    /**
     * @param grid 0/1 grid (mutated with island IDs)
     * @return     max island area after flipping one 0
     */
    int largestIsland(std::vector<std::vector<int>>& grid) {
        this->grid = grid;
        n = grid.size();
        int max = 0, id = 2;

        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++)
                if (grid[r][c] == 1) {
                    int size = dfs(r, c, id);
                    sizes[id++] = size;
                    max = std::max(max, size);
                }

        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++)
                if (grid[r][c] == 0) {
                    std::unordered_set<int> seen;
                    int candidate = 1;

                    for (auto& d : dirs) {
                        int nr = r + d[0], nc = c + d[1];
                        if (nr >= 0 && nr < n && nc >= 0 && nc < n && grid[nr][nc] > 1
                                && seen.insert(grid[nr][nc]).second) {
                            candidate += sizes[grid[nr][nc]];
                        }
                    }
                    max = std::max(max, candidate);
                }
        return max;
    }
};
```

```python
def largest_island(grid: list[list[int]]) -> int:
    """
    @param grid: 0/1 grid (mutated with island IDs)
    @return:      max island area after flipping one 0
    """
    n = len(grid)
    dirs = ((0, 1), (0, -1), (1, 0), (-1, 0))
    sizes = {}
    best = 0
    island_id = 2

    def dfs(r, c, iid):
        if not (0 <= r < n and 0 <= c < n) or grid[r][c] != 1:
            return 0
        grid[r][c] = iid
        return 1 + sum(dfs(r + dr, c + dc, iid) for dr, dc in dirs)

    for r in range(n):
        for c in range(n):
            if grid[r][c] == 1:
                size = dfs(r, c, island_id)
                sizes[island_id] = size
                best = max(best, size)
                island_id += 1

    for r in range(n):
        for c in range(n):
            if grid[r][c] == 0:
                seen = set()

                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] > 1:
                        seen.add(grid[nr][nc])
                best = max(best, 1 + sum(sizes[i] for i in seen))

    return best
```

```rust
use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param grid 0/1 grid (mutated with island IDs)
    /// @return     max island area after flipping one 0
    pub fn largest_island(mut grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)];
        let mut sizes: HashMap<i32, i32> = HashMap::new();
        let mut best = 0;
        let mut island_id = 2;

        fn dfs(grid: &mut Vec<Vec<i32>>, r: i32, c: i32, id: i32, dirs: &[(i32, i32)]) -> i32 {
            if r < 0 || c < 0 || r >= grid.len() as i32 || c >= grid[0].len() as i32
                || grid[r as usize][c as usize] != 1 { return 0; }
            grid[r as usize][c as usize] = id;
            1 + dirs.iter().map(|&(dr, dc)| dfs(grid, r + dr, c + dc, id, dirs)).sum::<i32>()
        }

        for r in 0..n {
            for c in 0..n {
                if grid[r][c] == 1 {
                    let size = dfs(&mut grid, r as i32, c as i32, island_id, &dirs);
                    sizes.insert(island_id, size);
                    best = best.max(size);
                    island_id += 1;
                }
            }
        }

        for r in 0..n {
            for c in 0..n {
                if grid[r][c] == 0 {
                    let mut seen = HashSet::new();

                    for (dr, dc) in dirs {
                        let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                        if nr >= 0 && nc >= 0 && nr < n as i32 && nc < n as i32 && grid[nr as usize][nc as usize] > 1 {
                            seen.insert(grid[nr as usize][nc as usize]);
                        }
                    }
                    best = best.max(1 + seen.iter().map(|i| sizes[i]).sum::<i32>());
                }
            }
        }

        best
    }
}
```

## Dry Run

**Input:** `grid = [[1,0],[0,1]]`.

```
Pass 1 (Labeling):
  (0,0) -> island 2, size 1; maxArea = 1
  (1,1) -> island 3, size 1; maxArea = 1

Pass 2 (Testing 0 cells):
  (0,1): adjacent IDs = {2, 3} -> candidate = 1 + 1 + 1 = 3; maxArea = 3
  (1,0): adjacent IDs = {2, 3} -> candidate = 1 + 1 + 1 = 3; maxArea = 3

Output: 3.

Input: [[1,1],[1,0]]:
  Pass 1: island 2 at (0,0), (0,1), (1,0) has size 3; maxArea = 3.
  Pass 2: cell (1,1) has neighbors (0,1) = 2 and (1,0) = 2 -> distinct IDs = {2}
          -> candidate = 1 + 3 = 4.
Output: 4.
```

The second example demonstrates why deduplication is required for correctness. Flipping `(1, 1)` contacts island `2` on two edges; storing neighbor identifiers in a set prevents counting island `2` twice and produces `4` rather than `5`. Furthermore, updating `maxArea` during Pass 1 handles the boundary case in which the entire grid consists of `1` cells and no `0` cell exists to flip.

## Complexity

Let $n$ denote the side length of the $n \times n$ grid.

**Time.** The labeling pass visits each cell once, and the testing pass inspects at most four orthogonal neighbors per water cell with $O(1)$ expected hash-map lookups:

$$
T(n) = O(n^2)
$$

Each of the $n^2$ cells is stamped with an identifier at most once during Pass 1 and queried once during Pass 2 with at most four `islandSizes` lookups.

**Space.** The `islandSizes` map stores at most $O(n^2)$ component entries, and the depth-first search recursion stack reaches depth $O(n^2)$ in the worst case (for example, a single serpentine island spanning the grid):

$$
S(n) = O(n^2)
$$

Both the `islandSizes` map and the active DFS call stack store at most one entry per cell of the grid.

## Variants and Follow-Ups

This two-pass labeling strategy builds directly on **Max Area Of Island** ([6.17](max-area-of-island.md)), which computes component areas via destructive sinking because component identities do not need to be queried afterward, and on **Number Of Islands**, which counts connected components without tracking areas.

An alternative implementation in the repository (`grid/MakingALargeIsland_AnotherApproach.kt`) applies the same component-labeling concept but recomputes island areas during a second traversal rather than caching them in a hash map. Storing sizes in `islandSizes` during the initial labeling pass keeps the second pass strictly $O(1)$ per water cell.

In technical discussions, the advantage of numeric ID stamping over a separate boolean visited matrix is clear: a boolean array records *whether* a cell was visited, whereas an integer identifier starting at `2` encodes *which* component owns that cell. Consequently, the testing pass checks `grid[nr][nc] > 1` directly and resolves each neighbor's component area in constant time without auxiliary coordinate-to-component indirection.
