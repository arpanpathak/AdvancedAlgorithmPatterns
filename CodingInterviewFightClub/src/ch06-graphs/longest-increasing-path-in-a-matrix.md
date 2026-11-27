# 6.34 Longest Increasing Path In A Matrix

> **Source**: [`src/main/kotlin/array/dp/LongestIncreasingSequenceInAMatrix.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/LongestIncreasingSequenceInAMatrix.kt)
> **Pattern**: memoized DFS on a grid · **Core page**

## The Problem

Given a 0-indexed $m \times n$ integer matrix `matrix`, return a single integer equal to the length (number of cells) of the longest **strictly increasing path** in `matrix`. From any cell `(r, c)`, a valid step moves to one of its four 4-directionally adjacent neighbors `(nr, nc)` (up, down, left, or right) within grid bounds such that `matrix[nr][nc] > matrix[r][c]`. Stepping to an equal value, moving diagonally, or wrapping around grid boundaries is not permitted. A path may start and end at any cell, and every single cell forms a valid path of length `1`.

- Constraints: $1 \le m, n \le 200$; $0 \le \text{matrix}[r][c] \le 2^{31} - 1$.

## Examples

```
Input:  matrix = [[9,9,4],[6,6,8],[2,1,1]]
Output: 4
Explanation: Starting at (2, 1) with value 1, moving left to (2, 0)=2, up to (1, 0)=6,
             and up to (0, 0)=9 traces the strictly increasing path 1 -> 2 -> 6 -> 9
             of length 4. No 4-directional path visits 5 or more cells because every
             neighbor of (0, 0)=9 has value at most 9.

Input:  matrix = [[3,4,5],[3,2,6],[2,2,1]]
Output: 4
Explanation: Starting at (0, 0) with value 3, moving right to (0, 1)=4, right to
             (0, 2)=5, and down to (1, 2)=6 yields the path 3 -> 4 -> 5 -> 6 of
             length 4. Moving from (1, 1)=2 to (2, 1)=2 is forbidden because values
             must increase strictly.
```

<figure>
<img src="../figures/ch06_longest_increasing_path_in_a_matrix.svg" alt="Longest Increasing Path In A Matrix diagram"/>
</figure>

## Intuition: Memoized DFS on an Implicit DAG

Consider the example $3 \times 3$ matrix `[[9,9,4],[6,6,8],[2,1,1]]` starting from cell `(2, 1)` (value `1`). Two strictly uphill moves are available: stepping left to `(2, 0)` (value `2`), which continues `2 -> 6 -> 9` for length `3`, or stepping up to `(1, 1)` (value `6`), which continues to `9` or `8` for length `2`; choosing the longer branch gives `1 + max(3, 2) = 4` (`1 -> 2 -> 6 -> 9`). Once the longest path starting at an intermediate cell such as `(1, 0)` (value `6`, length `2`) is computed and stored in `cache[1][0]`, every earlier cell that steps into `(1, 0)` reuses that stored `2` immediately instead of re-exploring its uphill neighbors.

**Why unmemoized DFS fails.** On a grid with $m$ rows and $n$ columns, exploring every strictly increasing path from each starting cell without caching recomputes the longest suffix from shared intermediate cells exponentially many times. On a matrix whose entries increase along every row and column (for example, `matrix[i][j] = i + j`), the number of strictly increasing paths from `(0, 0)` to `(m - 1, n - 1)` equals $\binom{m + n - 2}{m - 1}$, which grows exponentially in $\min(m, n)$ because overlapping subpaths are re-walked from scratch on every branch, timing out far below the constraint $m, n \le 200$.

**Structural invariant.** Directing edges from each cell `(i, j)` to every valid orthogonal neighbor `(ni, nj)` in its 4-directional neighborhood $N(i, j)$ that satisfies `matrix[ni][nj] > matrix[i][j]` induces a directed acyclic graph (DAG), because values increase strictly along every edge and no directed cycle can form. Letting $\text{dfs}(i, j)$ denote the length of the longest strictly increasing path starting at `(i, j)`, the optimal substructure recurrence is:

$$\text{dfs}(i, j) = 1 + \max_{\substack{(ni, nj) \in N(i, j) \\\\ \text{matrix}[ni][nj] > \text{matrix}[i][j]}} \text{dfs}(ni, nj)$$

with base value $1$ when no neighbor in $N(i, j)$ has a strictly larger value. In the algorithm, each call checks at most four orthogonal neighbors, adds `1` for `(i, j)` to the largest strictly uphill neighbor's result, and writes that value into `cache[i][j]` so every subsequent arrival returns `cache[i][j]` in $O(1)$ time without re-evaluating outgoing edges.

<div class="callout keyidea">
<span class="label">Key idea</span>

Strict inequality `matrix[ni][nj] > matrix[i][j]` makes the implicit grid graph strictly acyclic. Memoizing `dfs(i, j)` in a 2D `cache` converts exponential path enumeration into a linear-time $O(m \cdot n)$ dynamic program over the DAG.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Replacing strict inequality `>` with `>=` breaks acyclicity whenever two adjacent cells hold equal values (such as the adjacent `9`s or `6`s in the example matrix), creating a 2-cycle and infinite recursion. Because strict inequality prevents any path from revisiting an ancestor on the active call stack, no separate `visited` or three-color state is required; `cache[i][j] != 0` is both necessary and sufficient.

</div>

**State progression on `matrix = [[9,9,4],[6,6,8],[2,1,1]]`.** The table below shows each cell's strictly greater neighbors and the resulting memoized value in dependency order (from local maxima down to smaller values):

| Cell `(i, j)` | Value | Strictly Greater Neighbors | Recurrence Evaluation | Cached `cache[i][j]` |
| --- | --- | --- | --- | --- |
| `(0, 0)` | `9` | None | Base case | `1` |
| `(0, 1)` | `9` | None | Base case | `1` |
| `(1, 2)` | `8` | None | Base case | `1` |
| `(0, 2)` | `4` | `(0, 1)=9`, `(1, 2)=8` | `1 + max(1, 1)` | `2` |
| `(1, 0)` | `6` | `(0, 0)=9` | `1 + cache[0][0]` | `2` |
| `(1, 1)` | `6` | `(0, 1)=9`, `(1, 2)=8` | `1 + max(1, 1)` | `2` |
| `(2, 0)` | `2` | `(1, 0)=6` | `1 + cache[1][0]` | `3` |
| `(2, 1)` | `1` | `(2, 0)=2`, `(1, 1)=6` | `1 + max(3, 2)` | `4` |
| `(2, 2)` | `1` | `(1, 2)=8` | `1 + cache[1][2]` | `2` |

The maximum across all cached entries is `cache[2][1] = 4`, corresponding to `1 -> 2 -> 6 -> 9`. Translating this recurrence into memoized DFS yields:

```kotlin
fun dfs(i: Int, j: Int): Int {
    if (cache[i][j] != 0) return cache[i][j]

    var best = 1
    for ((di, dj) in dirs) {
        val ni = i + di
        val nj = j + dj

        if (ni in 0 until m && nj in 0 until n && matrix[ni][nj] > matrix[i][j]) {
            best = maxOf(best, 1 + dfs(ni, nj))
        }
    }
    cache[i][j] = best
    return best
}
return (0 until m).maxOf { i -> (0 until n).maxOf { j -> dfs(i, j) } }
```

## Approach 1: Memoized Depth-First Search (Optimal)

```kotlin
class LongestIncreasingSequenceInAMatrix {
    /**
     * @param matrix grid
     * @return       longest increasing path
     */
    fun longestIncreasingPath(matrix: Array<IntArray>): Int {
        val (m, n) = matrix.size to matrix[0].size
        val cache = Array(m) { IntArray(n) }
        val dirs = listOf(1 to 0, -1 to 0, 0 to 1, 0 to -1)

        fun dfs(i: Int, j: Int): Int {
            if (cache[i][j] != 0) return cache[i][j]

            var best = 1
            for ((di, dj) in dirs) {
                val ni = i + di
                val nj = j + dj

                if (ni in 0 until m && nj in 0 until n && matrix[ni][nj] > matrix[i][j]) {
                    best = maxOf(best, 1 + dfs(ni, nj))
                }
            }
            cache[i][j] = best
            return best
        }

        var answer = 0
        for (i in 0 until m) {
            for (j in 0 until n) {
                answer = maxOf(answer, dfs(i, j))
            }
        }
        return answer
    }
}
```

```java
public class LongestIncreasingPathInAMatrix {
    private int[][] matrix, cache;
    private int m, n;
    private int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private int dfs(int i, int j) {
        if (cache[i][j] != 0) return cache[i][j];

        int best = 1;

        for (int[] d : dirs) {
            int ni = i + d[0], nj = j + d[1];

            if (ni >= 0 && nj >= 0 && ni < m && nj < n && matrix[ni][nj] > matrix[i][j]) {
                best = Math.max(best, 1 + dfs(ni, nj));
            }
        }

        return cache[i][j] = best;
    }

    /**
     * @param matrix grid
     * @return       longest increasing path
     */
    public int longestIncreasingPath(int[][] matrix) {
        this.matrix = matrix;
        m = matrix.length;
        n = matrix[0].length;
        cache = new int[m][n];

        int best = 0;

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                best = Math.max(best, dfs(i, j));
        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class LongestIncreasingPathInAMatrix {
    int dfs(int i, int j, std::vector<std::vector<int>>& matrix,
            std::vector<std::vector<int>>& cache) {
        if (cache[i][j]) return cache[i][j];

        int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        int best = 1;

        for (auto& d : dirs) {
            int ni = i + d[0], nj = j + d[1];

            if (ni >= 0 && nj >= 0 && ni < (int)matrix.size() && nj < (int)matrix[0].size()
                    && matrix[ni][nj] > matrix[i][j]) {
                best = std::max(best, 1 + dfs(ni, nj, matrix, cache));
            }
        }

        return cache[i][j] = best;
    }

public:
    /**
     * @param matrix grid
     * @return       longest increasing path
     */
    int longestIncreasingPath(std::vector<std::vector<int>>& matrix) {
        int m = matrix.size(), n = matrix[0].size();
        std::vector<std::vector<int>> cache(m, std::vector<int>(n, 0));
        int best = 0;

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                best = std::max(best, dfs(i, j, matrix, cache));
        return best;
    }
};
```

```python
def longest_increasing_path(matrix: list[list[int]]) -> int:
    """
    @param matrix: grid
    @return:       longest increasing path
    """
    m, n = len(matrix), len(matrix[0])
    cache = [[0] * n for _ in range(m)]
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def dfs(i: int, j: int) -> int:
        if cache[i][j]:
            return cache[i][j]

        best = 1

        for di, dj in dirs:
            ni, nj = i + di, j + dj

            if 0 <= ni < m and 0 <= nj < n and matrix[ni][nj] > matrix[i][j]:
                best = max(best, 1 + dfs(ni, nj))

        cache[i][j] = best
        return best

    return max(dfs(i, j) for i in range(m) for j in range(n))
```

```rust
impl Solution {
    /// @param matrix grid
    /// @return       longest increasing path
    pub fn longest_increasing_path(matrix: Vec<Vec<i32>>) -> i32 {
        let (m, n) = (matrix.len(), matrix[0].len());
        let mut cache = vec![vec![0; n]; m];
        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];

        fn dfs(i: usize, j: usize, matrix: &Vec<Vec<i32>>, cache: &mut Vec<Vec<i32>>,
               m: usize, n: usize, dirs: &[(i32, i32)]) -> i32 {
            if cache[i][j] != 0 { return cache[i][j]; }

            let mut best = 1;

            for (di, dj) in dirs {
                let ni = i as i32 + di;
                let nj = j as i32 + dj;

                if ni >= 0 && nj >= 0 && (ni as usize) < m && (nj as usize) < n
                    && matrix[ni as usize][nj as usize] > matrix[i][j] {
                    best = best.max(1 + dfs(ni as usize, nj as usize, matrix, cache, m, n, dirs));
                }
            }
            cache[i][j] = best;
            best
        }

        let mut best = 0;

        for i in 0..m {
            for j in 0..n {
                best = best.max(dfs(i, j, &matrix, &mut cache, m, n, &dirs));
            }
        }

        best
    }
}
```

## Dry Run

**Input:** `matrix = [[9,9,4],[6,6,8],[2,1,1]]`.

```
Cells with no strictly greater neighbors:
  dfs(0,0) = 1 (value 9)
  dfs(0,1) = 1 (value 9)
  dfs(1,2) = 1 (value 8)

Remaining cells evaluated via memoized recursion:
  dfs(0,2) [4]: neighbors (0,1)=9, (1,2)=8 -> 1 + max(1, 1) = 2
  dfs(1,0) [6]: neighbor  (0,0)=9          -> 1 + dfs(0,0)  = 2
  dfs(1,1) [6]: neighbors (0,1)=9, (1,2)=8 -> 1 + max(1, 1) = 2
  dfs(2,0) [2]: neighbor  (1,0)=6          -> 1 + dfs(1,0)  = 3
  dfs(2,1) [1]: neighbors (2,0)=2, (1,1)=6 -> 1 + max(3, 2) = 4
  dfs(2,2) [1]: neighbor  (1,2)=8          -> 1 + dfs(1,2)  = 2

Maximum across all cells: dfs(2,1) = 4  (path: (2,1)=1 -> (2,0)=2 -> (1,0)=6 -> (0,0)=9)
Output: 4
```

## Complexity

**Time.** On an $m \times n$ matrix, each cell is computed once and inspects at most four orthogonal neighbors:

$$
T(m, n) = O(m \cdot n)
$$

Once `cache[i][j]` is populated, every future call to `dfs(i, j)` returns the cached integer in $O(1)$ time, so each cell and each of its at most four uphill edges is processed once.

**Space.** The memoization table `cache` and the DFS recursion stack each require space proportional to the number of cells in the $m \times n$ grid:

$$
S(m, n) = O(m \cdot n)
$$

The `cache` table allocates one integer per cell, and a strictly increasing serpentine path through the entire grid can place up to $m \cdot n$ active frames on the call stack.

## Variants and Follow-Ups

- **Topological sort (Kahn's algorithm):** Computing the out-degree (or in-degree) of each cell in the strictly increasing DAG and peeling layers iteratively via BFS computes the same longest path length in $O(m \cdot n)$ time without recursion.
- **Acyclicity and memoization safety:** Because every valid transition satisfies `matrix[ni][nj] > matrix[i][j]`, no path can revisit a cell. The induced graph is strictly acyclic, so memoization requires no separate cycle-detection state and every cached entry is exact.
