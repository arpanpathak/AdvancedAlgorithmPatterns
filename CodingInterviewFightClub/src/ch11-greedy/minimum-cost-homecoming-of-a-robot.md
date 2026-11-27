# Minimum Cost Homecoming of a Robot in a Grid

> **Source:** [`src/main/kotlin/greedy/MInimumCostHomecomingOfARobot.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MInimumCostHomecomingOfARobot.kt)
> **Pattern:** path-invariant greedy Manhattan walk · **Core page**

## The Problem

An $m \times n$ grid contains a robot initially at `startPos = [startRow, startCol]` and a home cell at `homePos = [homeRow, homeCol]`. The robot may move one cell at a time in any of the four cardinal directions (up, down, left, right):

- Moving into any cell in row `r` incurs cost `rowCosts[r]`.
- Moving into any cell in column `c` incurs cost `colCosts[c]`.

All costs are non-negative integers. Return the **minimum total cost** for the robot to reach `homePos`.

- Constraints: $1 \le m, n \le 10^5$; $0 \le \text{rowCosts}[r], \text{colCosts}[c] \le 10^4$; $0 \le \text{startRow}, \text{homeRow} < m$; $0 \le \text{startCol}, \text{homeCol} < n$.

## Examples

```
Input:  startPos = [1, 0], homePos = [2, 3],
        rowCosts = [5, 4, 3], colCosts = [8, 2, 6, 7]
Output: 18
Explanation:
  Move down to (2, 0):  +rowCosts[2] = 3
  Move right to (2, 1): +colCosts[1] = 2
  Move right to (2, 2): +colCosts[2] = 6
  Move right to (2, 3): +colCosts[3] = 7
  Total = 3 + 2 + 6 + 7 = 18.
```

```
Input:  startPos = [0, 0], homePos = [0, 0],
        rowCosts = [5], colCosts = [26]
Output: 0
Explanation: The robot starts at home, so zero moves are needed.
```

<figure>
<img src="../figures/ch11_minimum_cost_homecoming_of_a_robot.svg" alt="Minimum Cost Homecoming of a Robot in a Grid diagram"/>
</figure>

## Intuition: Every Shortest Grid Path Has the Exact Same Cost

Trace `startPos = [1, 0]`, `homePos = [2, 3]` with `rowCosts = [5, 4, 3]` and `colCosts = [8, 2, 6, 7]`. Compare two different shortest paths from `(1, 0)` to `(2, 3)`:

- **Path A (down first, then right):** `(1,0) -> (2,0) -> (2,1) -> (2,2) -> (2,3)` pays `rowCosts[2] + colCosts[1] + colCosts[2] + colCosts[3] = 3 + 2 + 6 + 7 = 18`.
- **Path B (right first, then down):** `(1,0) -> (1,1) -> (1,2) -> (1,3) -> (2,3)` pays `colCosts[1] + colCosts[2] + colCosts[3] + rowCosts[2] = 2 + 6 + 7 + 3 = 18`.

The costs are identical. Moving horizontally pays only `colCosts[c]` regardless of which row the robot currently occupies, and moving vertically pays only `rowCosts[r]` regardless of which column the robot occupies.

### Why the Baseline Fails

Let $m = |\text{rowCosts}|$ and $n = |\text{colCosts}|$. Modeling the grid as an explicit weighted graph and running Dijkstra's shortest-path algorithm visits up to $m \cdot n$ cells in $O(mn \log(mn))$ time and $O(mn)$ memory. With $m, n \le 10^5$, the grid has up to $10^{10}$ cells, exceeding both time and memory limits by several orders of magnitude.

### The Structural Invariant

Let $(r_s, c_s) = \text{startPos}$ and $(r_h, c_h) = \text{homePos}$. Consider any valid path from $(r_s, c_s)$ to $(r_h, c_h)$:

1. **Axis decoupling:** Every vertical transition into row $r$ costs $\text{rowCosts}[r]$ independently of the column, and every horizontal transition into column $c$ costs $\text{colCosts}[c]$ independently of the row.
2. **Lower bound:** By discrete continuity along the row index, any path from $r_s$ to $r_h$ must enter every row strictly between $r_s$ and $r_h$, as well as $r_h$ itself, at least once. Symmetrically, it must enter every column between $c_s$ and $c_h$ (excluding $c_s$, including $c_h$) at least once.
3. **Non-negativity:** Because $\text{rowCosts}[r] \ge 0$ and $\text{colCosts}[c] \ge 0$ for all $r, c$, any detour that steps away from the target row or column only adds non-negative terms and can never reduce the total cost.

Therefore, the exact minimum cost equals the sum of `rowCosts` over the half-open interval from $r_s$ to $r_h$ (excluding $r_s$, including $r_h$) plus the sum of `colCosts` over the half-open interval from $c_s$ to $c_h$ (excluding $c_s$, including $c_h$):

$$
\text{Cost}^{\star} = \sum_{r \in (r_s, r_h]} \text{rowCosts}[r] + \sum_{c \in (c_s, c_h]} \text{colCosts}[c]
$$

where $(a, b]$ denotes $\{a + 1, \dots, b\}$ when $a < b$, $\{a - 1, \dots, b\}$ when $a > b$, and $\emptyset$ when $a = b$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Row and column transition costs are completely decoupled and non-negative. Every monotone (Manhattan-shortest) path from `startPos` to `homePos` traverses the exact same set of rows and columns and therefore incurs the exact same optimal cost, eliminating graph search altogether.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The starting cell `(startRow, startCol)` is already occupied, so neither `rowCosts[startRow]` nor `colCosts[startCol]` is charged. The pre-increment/pre-decrement (`++i` / `--i`) before indexing ensures the starting index is excluded and the destination index is included.

</div>

### Intermediate State Progression (`startPos = [1, 0]`, `homePos = [2, 3]`)

| Phase | Index `i` before | Step | Index `i` after | Cost Added | Running `totalCost` |
|-------|------------------|------|-----------------|------------|---------------------|
| Row | `1` | `++i` | `2` | `rowCosts[2] = 3` | `3` |
| Col | `0` | `++i` | `1` | `colCosts[1] = 2` | `5` |
| Col | `1` | `++i` | `2` | `colCosts[2] = 6` | `11` |
| Col | `2` | `++i` | `3` | `colCosts[3] = 7` | `18` |

## Approach 1: Dijkstra's Algorithm on the Grid ($O(mn \log(mn))$ Time, $O(mn)$ Space)

Treat every cell $(r, c)$ as a graph vertex with four directed edges weighted by `rowCosts[r']` or `colCosts[c']`, and run Dijkstra's algorithm from `startPos` to `homePos`. Although correct for arbitrary cell-dependent weights, it fails on $10^5 \times 10^5$ grids because it ignores the row/column decoupling.

## Approach 2: Direct Row and Column Summation (Optimal)

```kotlin
class MInimumCostHomecomingOfARobot {
    fun minCost(startPos: IntArray, homePos: IntArray, rowCosts: IntArray, colCosts: IntArray): Int {
        var totalCost = 0

        var i = startPos[0]

        while (i != homePos[0]) {
            when {
                i > homePos[0] -> totalCost += rowCosts[--i]
                else -> totalCost += rowCosts[++i]
            }
        }

        i = startPos[1]
        while (i != homePos[1]) {
            when {
                i > homePos[1] -> totalCost += colCosts[--i]
                else -> totalCost += colCosts[++i]
            }
        }

        return totalCost
    }
}
```

```java
public class MinimumCostHomecomingOfARobot {
    public int minCost(int[] startPos, int[] homePos, int[] rowCosts, int[] colCosts) {
        int totalCost = 0;

        int r = startPos[0];

        while (r != homePos[0]) {
            r += (r < homePos[0]) ? 1 : -1;
            totalCost += rowCosts[r];
        }

        int c = startPos[1];

        while (c != homePos[1]) {
            c += (c < homePos[1]) ? 1 : -1;
            totalCost += colCosts[c];
        }

        return totalCost;
    }
}
```

```cpp
#include <vector>

class MinimumCostHomecomingOfARobot {
public:
    int minCost(
        const std::vector<int>& startPos,
        const std::vector<int>& homePos,
        const std::vector<int>& rowCosts,
        const std::vector<int>& colCosts
    ) {
        int totalCost = 0;

        int r = startPos[0];

        while (r != homePos[0]) {
            r += (r < homePos[0]) ? 1 : -1;
            totalCost += rowCosts[r];
        }

        int c = startPos[1];

        while (c != homePos[1]) {
            c += (c < homePos[1]) ? 1 : -1;
            totalCost += colCosts[c];
        }

        return totalCost;
    }
};
```

```python
class MinimumCostHomecomingOfARobot:
    def min_cost(
        self,
        start_pos: list[int],
        home_pos: list[int],
        row_costs: list[int],
        col_costs: list[int],
    ) -> int:
        total_cost = 0

        r = start_pos[0]
        step_r = 1 if r < home_pos[0] else -1

        while r != home_pos[0]:
            r += step_r
            total_cost += row_costs[r]

        c = start_pos[1]
        step_c = 1 if c < home_pos[1] else -1

        while c != home_pos[1]:
            c += step_c
            total_cost += col_costs[c]

        return total_cost
```

```rust
impl Solution {
    pub fn min_cost(
        start_pos: Vec<i32>,
        home_pos: Vec<i32>,
        row_costs: Vec<i32>,
        col_costs: Vec<i32>,
    ) -> i32 {
        let mut total_cost = 0;

        let mut r = start_pos[0] as usize;
        let target_r = home_pos[0] as usize;

        while r != target_r {
            if r < target_r {
                r += 1;
            } else {
                r -= 1;
            }
            total_cost += row_costs[r];
        }

        let mut c = start_pos[1] as usize;
        let target_c = home_pos[1] as usize;

        while c != target_c {
            if c < target_c {
                c += 1;
            } else {
                c -= 1;
            }
            total_cost += col_costs[c];
        }

        total_cost
    }
}
```

## Dry Run

**Input:** `startPos = [2, 3]`, `homePos = [0, 1]`, `rowCosts = [5, 4, 3]`, `colCosts = [8, 2, 6, 7]`.

```
Row walk (r = 2 -> 0):
  r = 2 > 0 -> --r = 1 -> totalCost += rowCosts[1] (4) -> 4
  r = 1 > 0 -> --r = 0 -> totalCost += rowCosts[0] (5) -> 9

Col walk (c = 3 -> 1):
  c = 3 > 1 -> --c = 2 -> totalCost += colCosts[2] (6) -> 15
  c = 2 > 1 -> --c = 1 -> totalCost += colCosts[1] (2) -> 17

Output: 17
```

Both axes step strictly toward the target coordinate, accumulating only entered rows and columns.

## Complexity

Let $m = |\text{rowCosts}|$ and $n = |\text{colCosts}|$, with $\Delta r = |\text{homeRow} - \text{startRow}|$ and $\Delta c = |\text{homeCol} - \text{startCol}|$.

**Time.** The two `while` loops perform exactly $\Delta r + \Delta c$ additions:

$$
T(m, n) = O(\Delta r + \Delta c) \le O(m + n)
$$

**Space.** Only constant scalar variables are maintained:

$$
S(m, n) = O(1)
$$

## Variants and Follow-Ups

- **Grid with blocked obstacles:** If certain cells are impassable, row and column costs remain decoupled, but detours around obstacles may be forced, restoring the need for Dijkstra's algorithm or 0-1 BFS.
- **Multiple queries on fixed costs:** Precomputing 1D prefix sums over `rowCosts` and `colCosts` in $O(m + n)$ time answers each `(startPos, homePos)` query in $O(1)$ time.
- **Cell-dependent weights (Minimum Path Sum):** When each cell $(r, c)$ has an arbitrary cost `grid[r][c]`, paths are no longer cost-invariant, requiring 2D dynamic programming (for monotone moves) or Dijkstra's algorithm (for four-directional moves).
