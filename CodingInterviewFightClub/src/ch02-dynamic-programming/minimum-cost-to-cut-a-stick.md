# 2.10 Minimum Cost To Cut A Stick

> **Source:** [`src/main/kotlin/dynamic_programming/MinimumCostToCutAStick.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/MinimumCostToCutAStick.kt)
> **Pattern:** Interval dynamic programming

## The Problem

Given a wooden stick of length $n$ and an integer array `cuts` specifying the positions where cuts must be performed (in any order), determine the minimum total cost required to execute all cuts. Each cut incurs a cost equal to the length of the stick segment currently being divided.

- Constraints: $2 \le n \le 10^6$, $1 \le \text{cuts.length} \le 100$.

## Examples

```
Example 1
Input:  n = 7, cuts = [1, 3, 4, 5]
Output: 16
Explanation:
  Cut at 3 on [0, 7] (cost 7), splitting into [0, 3] and [3, 7].
  On [0, 3], cut at 1 (cost 3). On [3, 7], cut at 5 (cost 4), then at 4 (cost 2).
  Total cost: 7 + 3 + 4 + 2 = 16.

Example 2
Input:  n = 9, cuts = [5, 6, 1, 4, 2]
Output: 22
Explanation:
  Cut at 4 on [0, 9] (cost 9), splitting into [0, 4] and [4, 9].
  On [0, 4], cut at 2 (cost 4), then cut [0, 2] at 1 (cost 2).
  On [4, 9], cut at 6 (cost 5), then cut [4, 6] at 5 (cost 2).
  Total cost: 9 + 4 + 2 + 5 + 2 = 22.
```

<figure>
<img src="../figures/ch02_minimum_cost_to_cut_a_stick.svg" alt="Minimum Cost To Cut A Stick diagram"/>
</figure>

## Intuition: Interval Decomposition and Boundary Augmentation

Consider the stick `[0, 7]` of length `n = 7` with required cuts at `[1, 3, 4, 5]`. Whichever cut is executed first on the intact stick, the blade crosses the full length `7` and incurs cost `7` regardless of where the cut lands. Cutting first at `3` divides the stick permanently into two independent subsegments: `[0, 3]` (which needs a cut at `1`, costing `3`) and `[3, 7]` (which needs cuts at `4` and `5`, costing `4 + 2 = 6` when cut at `5` first). Because those two pieces never interact again, the total cost for choosing `3` first is `7 + 3 + 6 = 16`. Every subsegment obeys the same rule: pay its current length once for the first cut inside it, then add the optimal costs of the resulting left and right subsegments.

Let $c = |\text{cuts}|$ denote the number of required cuts. An exhaustive baseline that evaluates all $c!$ permutations of the $c$ cuts requires factorial time and fails long before the $c = 100$ limit. A natural greedy heuristic, repeatedly selecting the cut closest to the geometric midpoint of the current stick segment to balance the two resulting pieces, also fails to guarantee optimality. Consider `n = 8` with `cuts = [1, 3, 4, 5]`:
- The geometric midpoint of `[0, 8]` is `4`, so greedy midpoint splitting chooses `4` first (cost `8`). The left segment `[0, 4]` with cuts `{1, 3}` requires cost `4 + 3 = 7`, and the right segment `[4, 8]` with cut `{5}` requires cost `4`, giving a total cost of `8 + 7 + 4 = 19`.
- Choosing the off-center cut `3` first (cost `8`) produces `[0, 3]` with cut `{1}` (cost `3`) and `[3, 8]` with cuts `{4, 5}` (cut at `5` costing `5`, then `[3, 5]` at `4` costing `2`, for a subtotal of `7`), yielding a strictly lower total cost of `8 + 3 + 7 = 18`.

This problem exemplifies canonical **interval dynamic programming**. Augment the sorted cut coordinates with the two physical endpoints `0` and `n` of the stick to form `points = [0] + sorted(cuts) + [n]`, of length $m = c + 2$. Indexing the DP table by compressed cut indices `left` and `right` ($0 \le \text{left} < \text{right} < m$) rather than raw stick coordinates $0 \dots n$ is essential because $n \le 10^6$ while $m \le 102$. Sorting the coordinates is mandatory so that every index pair `(left, right)` corresponds to a contiguous subsegment `[points[left], points[right]]` whose internal cuts partition cleanly without cross-boundary interference.

Define $dp[\text{left}][\text{right}]$ as the minimum total cost to perform all required cuts strictly inside the intact segment bounded by `points[left]` and `points[right]`. Consider any valid cutting sequence for this segment, and focus on the dividing cut at an interior index $k \in (\text{left}, \text{right})$ that splits the intact segment `[points[left], points[right]]` into `[points[left], points[k]]` and `[points[k], points[right]]` (equivalently, when viewed in reverse time as reassembling the stick, the *last* merge that rejoins the two halves):

- Because the entire segment `[points[left], points[right]]` is intact at the moment of this split, the cost of executing the cut at $k$ is deterministically `points[right] - points[left]`, independent of the internal order used within either half.
- Once split at $k$, the left subsegment `(left, k)` and the right subsegment `(k, right)` never interact again, yielding completely independent subproblems.

Minimizing over every candidate interior split index $k$ ($\text{left} < k < \text{right}$) produces the interval recurrence:

$$
dp[left][right] = \min_{k \in (left, right)} \Big( dp[left][k] + dp[k][right] + \underset{\text{cost of splitting the intact segment}}{\underbrace{(points[right] - points[left])}} \Big)
$$

In the algorithm, evaluating `(left, right)` iterates `k` from `left + 1` to `right - 1`, queries the cached left and right subproblem costs `dp[left][k]` and `dp[k][right]`, adds the fixed segment length `points[right] - points[left]`, and stores the smallest total in `dp[left][right]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

The cost of the first cut executed inside an intact segment `[points[left], points[right]]` depends strictly on its boundary endpoints (`points[right] - points[left]`), regardless of which interior cut `k` is chosen. Because that cut decouples the stick into two non-overlapping subintervals `(left, k)` and `(k, right)`, optimizing over all `k` yields exact $O(m^3)$ interval dynamic programming.

</div>

The base case is $dp[\text{left}][\text{left} + 1] = 0$, since no cut positions exist strictly between two adjacent coordinates. The final answer is $dp[0][m - 1]$. For `n = 7` and `cuts = [1, 3, 4, 5]` (`points = [0, 1, 3, 4, 5, 7]`), the DP table evolves by increasing index span `right - left`:

| Span `right - left` | State `(left, right)` | Physical Segment | Segment Length | Optimal Split `k` (`points[k]`) | `dp[left][right]` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `2` | `(0, 2)` | `[0, 3]` | `3` | `k = 1` (`1`) | `3 + 0 + 0 = 3` |
| `2` | `(1, 3)` | `[1, 4]` | `3` | `k = 2` (`3`) | `3 + 0 + 0 = 3` |
| `2` | `(2, 4)` | `[3, 5]` | `2` | `k = 3` (`4`) | `2 + 0 + 0 = 2` |
| `2` | `(3, 5)` | `[4, 7]` | `3` | `k = 4` (`5`) | `3 + 0 + 0 = 3` |
| `3` | `(0, 3)` | `[0, 4]` | `4` | `k = 1` or `2` | `4 + 0 + 3 = 7` |
| `3` | `(1, 4)` | `[1, 5]` | `4` | `k = 2` (`3`) | `4 + 0 + 2 = 6` |
| `3` | `(2, 5)` | `[3, 7]` | `4` | `k = 4` (`5`) | `4 + 2 + 0 = 6` |
| `4` | `(0, 4)` | `[0, 5]` | `5` | `k = 2` (`3`) | `5 + 3 + 2 = 10` |
| `4` | `(1, 5)` | `[1, 7]` | `6` | `k = 2, 3,` or `4` | `6 + 3 + 3 = 12` |
| `5` | `(0, 5)` | `[0, 7]` | `7` | `k = 2` (`3`) | `7 + 3 + 6 = 16` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Failing to sort `cuts` before building `points` breaks the contiguous subsegment invariant and causes negative segment lengths. Furthermore, the DP state must be indexed over the $m = |\text{cuts}| + 2$ compressed coordinates rather than $0 \dots n$, because $n$ can be as large as $10^6$. Adjacent indices (`left + 1 >= right`) contain zero interior cuts and must return `0` without adding `points[right] - points[left]`.

</div>

## Approach 1: Exhaustive Permutation Search

Evaluating all $c!$ orderings of the $c$ cuts requires factorial time. For $c = 100$, exhaustive permutation search is completely intractable. Interval dynamic programming exploits overlapping subintervals to collapse the search space to $O(m^3)$.

## Approach 2: Interval Dynamic Programming (Optimal)

```kotlin
/**
 * @param n    the length of the stick
 * @param cuts the positions where cuts must be made (any order)
 * @return     the minimum total cost to make all cuts
 */
fun minCost(n: Int, cuts: IntArray): Int {
    val points = (intArrayOf(0) + cuts.sortedArray() + n)   // [0, ...sorted cuts..., n]
    val m = points.size
    val cache = Array(m) { IntArray(m) { -1 } }

    /**
     * @param left  index of the left boundary cut-point
     * @param right index of the right boundary cut-point
     * @return      minimum cost to fully cut the segment (points[left], points[right])
     */
    fun solve(left: Int, right: Int): Int = when {
        cache[left][right] != -1 -> cache[left][right]
        left + 1 >= right        -> 0                     // no cuts inside: free
        else -> (left + 1 until right).minOf { k ->
            // Last cut at points[k]; the two halves are solved first, then this
            // whole segment is cut once, costing its full length.
            (points[right] - points[left]) + solve(left, k) + solve(k, right)
        }.also { cache[left][right] = it }
    }

    return solve(0, m - 1)
}
```

```java
import java.util.Arrays;

public class MinimumCostToCutAStick {
    private int[] points;
    private int[][] memo;

    /**
     * @param n    the length of the stick
     * @param cuts the positions where cuts must be made (any order)
     * @return     the minimum total cost to make all cuts
     */
    public int minCost(int n, int[] cuts) {
        int[] sorted = cuts.clone();
        Arrays.sort(sorted);
        points = new int[sorted.length + 2];
        points[0] = 0;
        System.arraycopy(sorted, 0, points, 1, sorted.length);
        points[points.length - 1] = n;

        memo = new int[points.length][points.length];

        for (int[] row : memo) Arrays.fill(row, -1);
        return solve(0, points.length - 1);
    }

    /**
     * @param left  index of the left boundary cut-point
     * @param right index of the right boundary cut-point
     * @return      minimum cost to fully cut the segment (points[left], points[right])
     */
    private int solve(int left, int right) {
        if (memo[left][right] != -1) return memo[left][right];
        if (left + 1 >= right) return 0;
        int best = Integer.MAX_VALUE;

        for (int k = left + 1; k < right; k++) {
            best = Math.min(best,
                (points[right] - points[left]) + solve(left, k) + solve(k, right));
        }

        return memo[left][right] = best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <climits>

class MinimumCostToCutAStick {
    std::vector<int> points;
    std::vector<std::vector<int>> memo;

public:
    /**
     * @param n    the length of the stick
     * @param cuts the positions where cuts must be made (any order)
     * @return     the minimum total cost to make all cuts
     */
    int minCost(int n, std::vector<int> cuts) {
        std::sort(cuts.begin(), cuts.end());
        points = {0};
        points.insert(points.end(), cuts.begin(), cuts.end());
        points.push_back(n);

        int m = (int)points.size();
        memo.assign(m, std::vector<int>(m, -1));
        return solve(0, m - 1);
    }

private:
    /**
     * @param left  index of the left boundary cut-point
     * @param right index of the right boundary cut-point
     * @return      minimum cost to fully cut the segment (points[left], points[right])
     */
    int solve(int left, int right) {
        if (memo[left][right] != -1) return memo[left][right];
        if (left + 1 >= right) return 0;
        int best = INT_MAX;

        for (int k = left + 1; k < right; k++) {
            best = std::min(best,
                (points[right] - points[left]) + solve(left, k) + solve(k, right));
        }

        return memo[left][right] = best;
    }
};
```

```python
def min_cost(n: int, cuts: list[int]) -> int:
    """
    @param n:    the length of the stick
    @param cuts: the positions where cuts must be made (any order)
    @return:     the minimum total cost to make all cuts
    """
    points = [0] + sorted(cuts) + [n]
    m = len(points)
    from functools import lru_cache

    @lru_cache(None)
    def solve(left: int, right: int) -> int:
        """
        @param left:  index of the left boundary cut-point
        @param right: index of the right boundary cut-point
        @return:      minimum cost to fully cut the segment (points[left], points[right])
        """
        if left + 1 >= right:
            return 0                                   # no cuts inside: free

        return min(
            (points[right] - points[left]) + solve(left, k) + solve(k, right)

            for k in range(left + 1, right)
        )

    return solve(0, m - 1)
```

```rust
impl Solution {
    /// @param n    the length of the stick
    /// @param cuts the positions where cuts must be made (any order)
    /// @return     the minimum total cost to make all cuts
    pub fn min_cost(n: i32, mut cuts: Vec<i32>) -> i32 {
        cuts.sort_unstable();
        let mut points = Vec::with_capacity(cuts.len() + 2);
        points.push(0);
        points.extend(cuts);
        points.push(n);

        let m = points.len();
        let mut memo = vec![vec![-1; m]; m];
        fn solve(points: &[i32], memo: &mut [Vec<i32>], left: usize, right: usize) -> i32 {
            if left + 1 >= right {
                return 0;
            }
            if memo[left][right] != -1 {
                return memo[left][right];
            }
            let cost = points[right] - points[left];
            let best = (left + 1..right)
                .map(|k| cost + solve(points, memo, left, k) + solve(points, memo, k, right))
                .min()
                .unwrap_or(0);
            memo[left][right] = best;
            best
        }
        solve(&points, &mut memo, 0, m - 1)
    }
}
```

### Related Interval Formulation: `StoneGame.kt` (Zero-Sum Relative Score)

A closely related interval dynamic programming problem uses a relative-score formulation (`Current Player's Score - Opponent's Score`) to eliminate explicit turn tracking:

```kotlin
fun stoneGame(piles: IntArray): Boolean {
    // Cache stores (i to j) -> Max relative score difference for that range
    val cache = mutableMapOf<Pair<Int, Int>, Int>()

    /**
     * Returns (Current Player's Score - Opponent's Score) for the range [i, j].
     * This "Relative Score" approach avoids needing to track whose turn it is.
     */
    fun pick(i: Int, j: Int): Int = cache.getOrPut(i to j) {
        when (i) {
            j -> piles[i]                        // one pile left: take it all

            // Subtract the opponent's result: the recursive call returns the
            // advantage for the NEXT player.
            else -> maxOf(
                piles[i] - pick(i + 1, j),       // take left, subtract opponent's net gain
                piles[j] - pick(i, j - 1)        // take right, subtract opponent's net gain
            )
        }
    }

    return pick(0, piles.lastIndex) >= 0
}
```

In `piles[i] - pick(i + 1, j)`, negating the recursive call encodes the role swap between players without introducing a boolean turn dimension. The base case `when (i) { j -> piles[i] }` handles the single-pile boundary. This formulation belongs to the same interval dynamic programming family ([2.0](../ch02-dynamic-programming/pattern-primer.md)) as stick cutting, distinguished by its zero-sum minimax transition.

## Dry Run

**Input:** `n = 7`, `cuts = [1, 3, 4, 5]`, giving `points = [0, 1, 3, 4, 5, 7]`.

Evaluating subproblems in order of increasing interval width:

```
Width 1 (adjacent): solve(0,1)=solve(1,2)=...=0      (no cuts inside)
Width 2:
  solve(0,2): segment [0,3], cut at 1: cost (3-0) + 0 + 0 = 3
  solve(1,3): segment [1,4], cut at 3: cost (4-1) + 0 + 0 = 3
  solve(2,4): segment [3,5], cut at 4: cost (5-3) + 0 + 0 = 2
  solve(3,5): segment [4,7], cut at 5: cost (7-4) + 0 + 0 = 3
Width 3:
  solve(0,3): segment [0,4], cuts at {1,3}:
      k=1 (cut 1): (4-0) + solve(0,1)=0 + solve(1,3)=3 = 7
      k=2 (cut 3): (4-0) + solve(0,2)=3 + solve(2,3)=0 = 7   => 7
  solve(1,4): segment [1,5], cuts at {3,4}:
      k=2 (cut 3): (5-1) + solve(1,2)=0 + solve(2,4)=2 = 6
      k=3 (cut 4): (5-1) + solve(1,3)=3 + solve(3,4)=0 = 7   => 6
  solve(2,5): segment [3,7], cuts at {4,5}:
      k=3 (cut 4): (7-3) + solve(2,3)=0 + solve(3,5)=3 = 7
      k=4 (cut 5): (7-3) + solve(2,4)=2 + solve(4,5)=0 = 6   => 6
Width 4:
  solve(0,4): segment [0,5], cuts at {1,3,4}:
      k=1: 5 + solve(0,1)=0 + solve(1,4)=6  = 11
      k=2: 5 + solve(0,2)=3 + solve(2,4)=2  = 10
      k=3: 5 + solve(0,3)=7 + solve(3,4)=0  = 12             => 10
  solve(1,5): segment [1,7], cuts at {3,4,5}:
      k=2: 6 + solve(1,2)=0 + solve(2,5)=6  = 12
      k=3: 6 + solve(1,3)=3 + solve(3,5)=3  = 12
      k=4: 6 + solve(1,4)=6 + solve(4,5)=0  = 12             => 12
Width 5 (the answer):
  solve(0,5): segment [0,7], cuts at {1,3,4,5}:
      k=1: 7 + solve(0,1)=0 + solve(1,5)=12 = 19
      k=2: 7 + solve(0,2)=3 + solve(2,5)=6  = 16   <- best
      k=3: 7 + solve(0,3)=7 + solve(3,5)=3  = 17
      k=4: 7 + solve(0,4)=10 + solve(4,5)=0 = 17
Answer: 16 (split at 3 costing 7; left [0,3] costs 3, right [3,7] costs 6)
```

The optimal plan reads directly from the trace: divide `[0, 7]` at `3` (cost `7`), then cut `[0, 3]` at `1` (cost `3`) and `[3, 7]` at `5` followed by `4` (cost `4 + 2 = 6`), totaling `16`.

## Complexity

**Time.** Let $m = |\text{cuts}| + 2$ denote the number of augmented boundary coordinates in `points`. There are $O(m^2)$ interval states `(left, right)`, and each state evaluates $O(m)$ interior split positions $k$:

$$
T(n) = O(m^3), \qquad m = \#cuts + 2
$$

Each of the $\binom{m}{2}$ interval pairs `(left, right)` is computed and cached once, and its inner loop scans at most $m - 2$ split indices `k` with $O(1)$ table lookups per candidate. With $|\text{cuts}| \le 100$, the cubic bound requires at most roughly $10^6$ operations. Note that the stick length $n$ does not enter the asymptotic complexity; it affects only the arithmetic values stored in `points`.

**Space.** The two-dimensional memoization table requires $O(m^2)$ space, and the recursion stack depth is at most $O(m)$.

## Variants and Follow-Ups

- **Minimum Cost to Merge Stones ([2.11](minimum-cost-to-merge-stones.md)):** Extends the same interval dynamic programming structure by adding a third dimension for intermediate pile counts.
- **Burst Balloons ([`src/main/kotlin/array/dp/BurstBaloons.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/BurstBaloons.kt)):** Applies the dual reverse-time technique by fixing the *last* balloon burst inside an interval so that its boundary neighbors are deterministic and the left and right subintervals decouple.
- **Segment cost invariance:** The term `points[right] - points[left]` depends exclusively on the interval boundaries rather than `points[k + 1] - points[k - 1]` because the cut at $k$ operates on the entire intact segment `[points[left], points[right]]` before any interior cuts subdivide it.
- **Bottom-up tabulation:** Replacing memoized recursion with an iterative loop over increasing interval width (`for (len in 2 until m) for (left in 0 until m - len) { val right = left + len; ... }`) guarantees that every strictly shorter subinterval `(left, k)` and `(k, right)` is already populated before `(left, right)` is computed.
