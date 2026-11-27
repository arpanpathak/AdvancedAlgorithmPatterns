# 2.25 Cherry Pickup

> **Source:** [`src/main/kotlin/grid/dynamic_programming/CherryPickup.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/dynamic_programming/CherryPickup.kt)
> **Pattern:** two walkers as one DP · **Core page**

## The Problem

Given an $n \times n$ grid where each cell contains `1` (a cherry), `0` (an empty cell), or `-1` (a blocked cell), determine the maximum number of cherries collectible on a round trip from $(0, 0)$ to $(n - 1, n - 1)$ moving only down or right, and returning from $(n - 1, n - 1)$ to $(0, 0)$ moving only up or left. Once a cherry is collected, its cell becomes empty (`0`) and cannot be collected again. If no valid path exists between $(0, 0)$ and $(n - 1, n - 1)$, return `0`.

- Constraints: $1 \le n \le 50$.

## Examples

```
Example 1
Input:  grid = [[0, 1, -1], [1, 0, -1], [1, 1, 1]]
Output: 5
Explanation:
  Forward trip (0,0) -> (0,1) -> (1,1) -> (2,1) -> (2,2) collects 3 cherries
  at (0,1), (2,1), and (2,2), setting those cells to 0.
  Return trip  (2,2) -> (2,1) -> (2,0) -> (1,0) -> (0,0) collects the remaining
  2 cherries at (2,0) and (1,0).
  Total cherries collected: 3 + 2 = 5.

Example 2
Input:  grid = [[1, 1, -1], [1, -1, 1], [-1, 1, 1]]
Output: 0
Explanation:
  Every down/right path from (0,0) to (2,2) must cross the anti-diagonal
  (0,2), (1,1), (2,0), and all three cells are blocked (-1).
  Because no valid round trip exists, the maximum collectible cherries is 0.
```

<figure>
<img src="../figures/ch02_cherry_pickup.svg" alt="Cherry Pickup diagram"/>
</figure>

## Intuition: Two Simultaneous Forward Walkers

Consider the $3 \times 3$ example `grid = [[0,1,-1],[1,0,-1],[1,1,1]]`, which contains five cherries at `(0,1)`, `(1,0)`, `(2,0)`, `(2,1)`, and `(2,2)`. A single forward trip from `(0,0)` to `(2,2)` can collect at most `4` cherries, for instance along `(0,0) -> (1,0) -> (2,0) -> (2,1) -> (2,2)`, leaving the fifth cherry at `(0,1)` for the return trip `(2,2) -> (2,1) -> (1,1) -> (0,1) -> (0,0)` to achieve a combined total of `5`. Because every upward or leftward move on the return trip is the exact reverse of a downward or rightward move, reversing the return leg turns it into a second forward path `(0,0) -> (0,1) -> (1,1) -> (2,1) -> (2,2)`. The round-trip optimization therefore becomes a single synchronized process: two walkers start together at `(0, 0)` and advance one step at a time toward `(n - 1, n - 1)`, where $n$ is the side length of the $n \times n$ grid.

Let $(r_1, c_1)$ denote the row and column of the first walker, $(r_2, c_2)$ denote the row and column of the second walker, and $t$ denote the number of steps taken so far (where each step moves one cell down or one cell right). After $t$ steps, both walkers have traveled the same Manhattan distance from `(0, 0)`:

$$
r_1 + c_1 = r_2 + c_2 = t \implies r_2 = r_1 + c_1 - c_2
$$

Because $r_2$ is algebraically forced by the other three coordinates, the memoization key drops the fourth coordinate and tracks only the three-tuple `(row, col1, col2)` (where `row` denotes $r_1$, `col1` denotes $c_1$, and `col2` denotes $c_2$), computing `row2 = row + col1 - col2` on the fly. When both walkers occupy the same cell, its cherry is counted once:

```kotlin
fun dfs(row: Int, col1: Int, col2: Int): Int {
    val row2 = row + col1 - col2        // walker 2's row is forced: both move one row per step
    if (out of bounds || blocked) return Int.MIN_VALUE
    if (row == n - 1 && col1 == n - 1 && col2 == n - 1) return grid[n-1][n-1]

    var cherries = grid[row][col1] + if (col1 == col2) 0 else grid[row2][col2]
    cherries += maxOf(
        dfs(row + 1, col1, col2),        // ↓ ↓
        dfs(row + 1, col1, col2 + 1),    // ↓ →
        dfs(row + 1, col1 + 1, col2),    // → ↓
        dfs(row + 1, col1 + 1, col2 + 1) // → →
    )
    return cherries
}
```

**State-space reduction via Manhattan synchronization:** Because both walkers begin at $(0, 0)$ and advance by exactly one unit (either downward or rightward) on every transition, their Manhattan distances from the origin remain equal at all times: $r_1 + c_1 = r_2 + c_2$. Solving for $r_2$ yields `row2 = row + col1 - col2`. This invariant eliminates the fourth coordinate from the memoization key, reducing the state space from $O(n^4)$ to $O(n^3)$.

**Deduplicating shared cells:** Because $r_1 + c_1 = r_2 + c_2$, equality of column indices (`col1 == col2`) implies equality of row indices (`row == row2`). Thus, the condition `col1 == col2` detects every instance in which the two walkers meet on the same cell, ensuring that the cherry in that cell is credited at most once. Moreover, because both walkers advance monotonically in Manhattan distance, neither walker can later revisit a cell already traversed by the other at an earlier step.

## Approach 1: Two-Pass Sequential Dynamic Programming (Incorrect)

A natural but flawed strategy runs a standard single-path dynamic program from $(0, 0)$ to $(n - 1, n - 1)$, zeroes out the cherries along the chosen optimal path, and runs a second dynamic program for the return leg. This decomposition fails because the two passes are coupled: maximizing the first pass greedily can leave cherries scattered across incompatible diagonals, yielding a strictly smaller combined total than choosing two coordinated paths jointly.

## Approach 2: Simultaneous Two-Walker Dynamic Programming (Optimal)

```kotlin
class CherryPickup {
    private val dp = mutableMapOf<Triple<Int, Int, Int>, Int>()
    private lateinit var grid: Array<IntArray>
    private var n = 0

    /**
     * @param grid cherry grid (1 cherry, 0 empty, -1 blocked)
     * @return     max cherries collected on the round trip
     */
    fun cherryPickup(grid: Array<IntArray>): Int {
        this.grid = grid
        n = grid.size
        dp.clear()
        return maxOf(0, dfs(0, 0, 0))
    }

    private fun dfs(row: Int, col1: Int, col2: Int): Int {
        val row2 = row + col1 - col2
        if (row >= n || col1 >= n || row2 >= n || col2 >= n) return Int.MIN_VALUE
        if (grid[row][col1] == -1 || grid[row2][col2] == -1) return Int.MIN_VALUE

        val state = Triple(row, col1, col2)
        if (state in dp) return dp[state]!!

        return if (row == n - 1 && col1 == n - 1 && col2 == n - 1) {
            grid[n - 1][n - 1]
        } else {
            var cherries = grid[row][col1] + if (col1 == col2) 0 else grid[row2][col2]

            cherries += maxOf(
                dfs(row + 1, col1, col2),
                dfs(row + 1, col1, col2 + 1),
                dfs(row + 1, col1 + 1, col2),
                dfs(row + 1, col1 + 1, col2 + 1)
            )
            cherries.also { dp[state] = it }
        }
    }
}
```

```java
import java.util.*;

public class CherryPickup {
    private int n;
    private int[][] grid;
    private int[][][] memo;

    private int dfs(int row, int c1, int c2) {
        int row2 = row + c1 - c2;
        if (row >= n || c1 >= n || row2 >= n || c2 >= n) return Integer.MIN_VALUE;
        if (grid[row][c1] == -1 || grid[row2][c2] == -1) return Integer.MIN_VALUE;

        if (memo[row][c1][c2] != Integer.MIN_VALUE) return memo[row][c1][c2];
        if (row == n - 1 && c1 == n - 1 && c2 == n - 1) return grid[n - 1][n - 1];

        int cherries = grid[row][c1] + (c1 == c2 ? 0 : grid[row2][c2]);
        cherries += Math.max(Math.max(dfs(row + 1, c1, c2), dfs(row + 1, c1, c2 + 1)),
                             Math.max(dfs(row + 1, c1 + 1, c2), dfs(row + 1, c1 + 1, c2 + 1)));
        return memo[row][c1][c2] = cherries;
    }

    /**
     * @param grid cherry grid (1 cherry, 0 empty, -1 blocked)
     * @return     max cherries collected on the round trip
     */
    public int cherryPickup(int[][] grid) {
        this.grid = grid;
        n = grid.length;
        memo = new int[n][n][n];

        for (int[][] a : memo) for (int[] b : a) Arrays.fill(b, Integer.MIN_VALUE);
        return Math.max(0, dfs(0, 0, 0));
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <cstring>

class CherryPickup {
    int n;
    std::vector<std::vector<int>> grid;
    int memo[50][50][50];

    int dfs(int row, int c1, int c2) {
        int row2 = row + c1 - c2;
        if (row >= n || c1 >= n || row2 >= n || c2 >= n) return INT_MIN;
        if (grid[row][c1] == -1 || grid[row2][c2] == -1) return INT_MIN;

        if (memo[row][c1][c2] != -1) return memo[row][c1][c2];
        if (row == n - 1 && c1 == n - 1 && c2 == n - 1) return grid[n - 1][n - 1];

        int cherries = grid[row][c1] + (c1 == c2 ? 0 : grid[row2][c2]);
        cherries += std::max({dfs(row + 1, c1, c2), dfs(row + 1, c1, c2 + 1),
                              dfs(row + 1, c1 + 1, c2), dfs(row + 1, c1 + 1, c2 + 1)});
        return memo[row][c1][c2] = cherries;
    }

public:
    /**
     * @param grid cherry grid (1 cherry, 0 empty, -1 blocked)
     * @return     max cherries collected on the round trip
     */
    int cherryPickup(std::vector<std::vector<int>>& grid) {
        this->grid = grid;
        n = grid.size();
        std::memset(memo, -1, sizeof memo);
        return std::max(0, dfs(0, 0, 0));
    }
};
```

```python
def cherry_pickup(grid: list[list[int]]) -> int:
    """
    @param grid: cherry grid (1 cherry, 0 empty, -1 blocked)
    @return:     max cherries collected on the round trip
    """
    n = len(grid)
    from functools import lru_cache

    @lru_cache(None)
    def dfs(row: int, c1: int, c2: int) -> int:
        row2 = row + c1 - c2
        if row >= n or c1 >= n or row2 >= n or c2 >= n:
            return float("-inf")
        if grid[row][c1] == -1 or grid[row2][c2] == -1:
            return float("-inf")
        if row == n - 1 and c1 == n - 1 and c2 == n - 1:
            return grid[n - 1][n - 1]

        cherries = grid[row][c1] + (0 if c1 == c2 else grid[row2][c2])
        cherries += max(
            dfs(row + 1, c1, c2), dfs(row + 1, c1, c2 + 1),
            dfs(row + 1, c1 + 1, c2), dfs(row + 1, c1 + 1, c2 + 1),
        )
        return cherries

    return max(0, dfs(0, 0, 0))
```

```rust
impl Solution {
    /// @param grid cherry grid (1 cherry, 0 empty, -1 blocked)
    /// @return     max cherries collected on the round trip
    pub fn cherry_pickup(grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let mut memo = vec![vec![vec![i32::MIN; n]; n]; n];

        fn dfs(grid: &Vec<Vec<i32>>, n: usize, memo: &mut Vec<Vec<Vec<i32>>>,
               row: usize, c1: usize, c2: usize) -> i32 {
            let row2 = row + c1 - c2;
            if row >= n || c1 >= n || row2 >= n || c2 >= n { return i32::MIN; }
            if grid[row][c1] == -1 || grid[row2][c2] == -1 { return i32::MIN; }
            if memo[row][c1][c2] != i32::MIN { return memo[row][c1][c2]; }
            if row == n - 1 && c1 == n - 1 && c2 == n - 1 { return grid[n - 1][n - 1]; }

            let mut cherries = grid[row][c1] + if c1 == c2 { 0 } else { grid[row2][c2] };
            cherries += dfs(grid, n, memo, row + 1, c1, c2)
                .max(dfs(grid, n, memo, row + 1, c1, c2 + 1))
                .max(dfs(grid, n, memo, row + 1, c1 + 1, c2))
                .max(dfs(grid, n, memo, row + 1, c1 + 1, c2 + 1));
            memo[row][c1][c2] = cherries;
            cherries
        }

        dfs(&grid, n, &mut memo, 0, 0, 0).max(0)
    }
}
```

## Dry run

**Input:** `grid = [[0,1,-1],[1,0,-1],[1,1,1]]`.

```
Step 0: w1 at (0,0)=0, w2 at (0,0)=0  -> same cell (c1==c2), gain 0 (total 0)
Step 1: w1 down to (1,0)=1, w2 right to (0,1)=1 -> distinct cells, gain 2 (total 2)
Step 2: w1 down to (2,0)=1, w2 down to (1,1)=0  -> distinct cells, gain 1 (total 3)
Step 3: w1 right to (2,1)=1, w2 down to (2,1)=1 -> same cell (c1==c2==1), counted once, gain 1 (total 4)
Step 4: w1 right to (2,2)=1, w2 right to (2,2)=1 -> same cell (c1==c2==2), counted once, gain 1 (total 5)

Equivalent round trip:
  Forward: (0,0)->(1,0)->(2,0)->(2,1)->(2,2) collects 4 cherries
  Return:  (2,2)->(2,1)->(1,1)->(0,1)->(0,0) collects 1 new cherry at (0,1)

Output: 5
```

The two-walker reformulation makes the round trip tractable by converting a coupled forward-and-return traversal into a single three-dimensional dynamic program over `(row, col1, col2)`. Each of the $O(n^3)$ states evaluates four constant-time transitions corresponding to the four combinations of downward and rightward steps. Returning `Int.MIN_VALUE` propagates unreachability through blocked or out-of-bounds states, while the outer `maxOf(0, ...)` ensures that a grid with no valid path yields `0`.

## Complexity

Let $n$ denote the side length of the $n \times n$ grid.

**Time.** The state space contains $n^3$ tuples `(row, c1, c2)`, each resolved in $O(1)$ time across four transitions:

$$
T(n) = O(n^3)
$$

Each reachable `(row, c1, c2)` state is evaluated once by taking the maximum over four recursive step combinations and caching the result in the memoization table.

**Space.** The three-dimensional memoization table stores at most $n^3$ entries, and the recursion depth is $O(n)$:

$$
S(n) = O(n^3)
$$

The memoization table holds one integer per reachable `(row, c1, c2)` triple, while the call stack reaches depth at most $2n - 1$.

## Variants and Follow-Ups

- **Cherry Pickup II (`grid/dynamic_programming/CherryPickup_II.kt`):** Tracks two robots starting at opposite top corners of a rectangular grid and moving downward one row per step, yielding the same $O(n^3)$ three-dimensional state structure.
- **Minimum Path Sum:** The single-walker precursor that requires only a two-dimensional state `(row, col)`.
- **Path-Reversal Equivalence:** Reversing the return leg from $(n - 1, n - 1)$ back to $(0, 0)$ yields a valid downward-and-rightward path from $(0, 0)$ to $(n - 1, n - 1)$. Synchronizing both paths by step count guarantees that any shared cell is visited at the exact same step, allowing the overlap condition `col1 == col2` to enforce the single-pickup constraint without tracking the full set of visited cells.
