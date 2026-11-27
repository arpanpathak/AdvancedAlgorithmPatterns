# 2.11 Minimum Cost To Merge Stones

> **Source:** [`src/main/kotlin/dynamic_programming/MinimumCostToMergeStones.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/MinimumCostToMergeStones.kt) and [`MinimumCostToMergeStones_Intuition.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/MinimumCostToMergeStones_Intuition.kt)
> **Pattern:** Three-dimensional interval dynamic programming

## The Problem

Given $n$ piles of stones arranged in a row where `stones[i]` denotes the number of stones in pile $i$, a single move merges **exactly $k$ consecutive piles** into one pile at a cost equal to the sum of stones in those $k$ piles. Find the **minimum total cost** to merge all piles into a single pile, or return `-1` if no valid sequence of merges exists.

- Constraints: $1 \le n \le 30$, $2 \le k \le 30$, $1 \le \text{stones}[i] \le 1000$.

## Examples

```
stones = [3, 2, 4, 1], k = 2
Output: 20
Explanation: Merge [3, 2] -> 5 (cost 5), giving [5, 4, 1].
             Merge [4, 1] -> 5 (cost 5), giving [5, 5].
             Merge [5, 5] -> 10 (cost 10), giving [10].
             Total cost = 5 + 5 + 10 = 20.

stones = [3, 2, 4, 1], k = 3
Output: -1
Explanation: Each merge reduces the pile count by k - 1 = 2. Starting from 4 piles,
             reachable pile counts are 4 and 2; reducing to 1 pile is impossible
             because (4 - 1) mod (3 - 1) = 3 mod 2 = 1 != 0.
```

<figure>
<img src="../figures/ch02_minimum_cost_to_merge_stones.svg" alt="Minimum Cost To Merge Stones diagram"/>
</figure>

## Intuition: Feasibility Invariant and Three-Dimensional Interval State

Consider `stones = [3, 2, 4, 1]` with `k = 2`. Merging `[3, 2]` into `5` (cost `5`) and `[4, 1]` into `5` (cost `5`) yields `[5, 5]`, whose final merge costs `10`, for a total cost of `20`. By contrast, merging `[2, 4]` first into `6` (cost `6`) yields `[3, 6, 1]`, forcing that heavier intermediate pile of `6` to be paid for again in later merges (`6 + 7 + 10 = 23` or `6 + 9 + 10 = 25`). Two structural properties stand out immediately: each merge replaces `k` adjacent piles with `1` (reducing the pile count by `k - 1`, which is why `k = 3` on `4` piles can only reach `2` piles and never `1`), and the final merge of any interval always pays the sum of all stones in that interval regardless of how its `k` constituent piles were formed.

An exhaustive search over all valid merge sequences branches over every contiguous window of $k$ piles at each step, producing an exponential/factorial search tree that explodes rapidly as $n$ approaches $30$. A local greedy strategy, repeatedly merging the $k$ consecutive piles with the smallest current sum, also fails to achieve the global minimum. Consider `stones = [6, 4, 4, 6]` with `k = 2`:
- Greedy merges the smallest adjacent pair `(4, 4)` first (cost `8`), producing `[6, 8, 6]`, then merges `(6, 8)` (cost `14`) to get `[14, 6]`, and finally merges `(14, 6)` (cost `20`), for a total cost of `8 + 14 + 20 = 42`.
- Optimal merges `(6, 4)` (cost `10`) and `(4, 6)` (cost `10`) independently to form `[10, 10]`, then combines them (cost `20`), achieving a total cost of `10 + 10 + 20 = 40`.

Solving this problem requires combining a modular feasibility invariant with a three-dimensional interval recurrence.

**Feasibility invariant.** Let $n$ be the initial number of stone piles and $k$ be the exact number of consecutive piles combined per move. Every merge replaces $k$ consecutive piles with $1$ pile, decreasing the total number of piles by exactly $k - 1$. Reducing $n$ piles to $1$ pile requires eliminating $n - 1$ piles in total, which is achievable if and only if $k - 1$ divides $n - 1$:

$$
(n - 1) \bmod (k - 1) = 0 \quad \Longleftrightarrow \quad \text{a valid merge sequence exists}
$$

Whenever this divisibility condition fails, no valid sequence of merges exists and the algorithm returns `-1` immediately before allocating the memoization table.

**Three-dimensional interval state.** Unlike binary merging ($k = 2$), an arbitrary subinterval `stones[i..j]` cannot always be collapsed directly to a single pile; it may remain as $m$ intermediate piles ($1 \le m \le k$) that later participate in a merge with neighboring subintervals. Let $i$ and $j$ ($0 \le i \le j < n$) denote the inclusive start and end indices of the subinterval `stones[i..j]`, and let $m$ ($1 \le m \le k$) denote the target number of piles remaining after merging within `[i, j]`. Defining the state to explicitly track $m$ resolves this dependency:

$$
dp[i][j][m] = \text{min cost to reduce } stones[i..j] \text{ to exactly } m \text{ piles}
$$

Each memoized entry `dp[i][j][m]` caches the minimum cumulative merge cost for reducing `stones[i..j]` to $m$ piles (or an unreachable sentinel such as `INF` when that reduction is impossible).

The transitions split into two cases:

- **Reducing to $1$ pile ($m = 1$):** An interval of length greater than $1$ becomes a single pile if and only if it is first reduced to $k$ piles and those $k$ piles are combined in one final merge. Define `prefix[t]` as the sum of the first $t$ piles (`stones[0..t-1]`, with `prefix[0] = 0`), so `prefix[j + 1] - prefix[i]` gives the total stone count of `stones[i..j]` in $O(1)$ time regardless of how the $k$ intermediate piles were formed:

$$
dp[i][j][1] = dp[i][j][k] + (prefix[j+1] - prefix[i])
$$

In the algorithm, evaluating `solve(i, j, 1)` delegates to `solve(i, j, k)` and adds the $O(1)$ prefix-sum difference for that final $k$-way merge.

- **Reducing to $m$ piles ($2 \le m \le k$):** Partition `[i, j]` at a split index $p$ ($i \le p < j$) so that the left prefix `[i, p]` collapses to $1$ pile and the right suffix `[p + 1, j]` collapses to $m - 1$ piles. No merge occurs across the boundary $p$ at this step, so the transition sums the two subproblem costs directly:

$$
dp[i][j][m] = \min_{p \in \{i, i+(k-1), i+2(k-1), \dots\}} \big(dp[i][p][1] + dp[p+1][j][m-1]\big)
$$

In the inner loop, advancing the split index $p$ in steps of $k - 1$ enforces the feasibility invariant on the left subinterval (since `[i, p]` can collapse to $1$ pile only when $(p - i) \bmod (k - 1) = 0$), which prunes infeasible splits and reduces inner-loop work by a factor of $k - 1$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Adding the target pile count $m \in [1, k]$ to the interval state decouples $k$-way merging into binary partitions: `[i, p]` always collapses to `1` pile while `[p + 1, j]` collapses to `m - 1` piles. Stepping `p` by `k - 1` enforces the modular invariant on the left prefix and reduces the total time complexity from $O(n^3 k)$ to $O(n^3)$.

</div>

Tracing `stones = [3, 2, 4, 1]` with `k = 2` (prefix sums `[0, 3, 5, 9, 10]`) shows how the intermediate `m = 2` states feed into the final `m = 1` merge costs across increasing interval lengths:

| Length | Interval `[i, j]` | Range Sum | `dp[i][j][2]` (Optimal Split `p`) | `dp[i][j][1]` (`dp[i][j][2] + sum`) |
| :---: | :---: | :---: | :---: | :---: |
| `1` | `[i, i]` | `stones[i]` | `INF` (impossible) | `0` (already 1 pile) |
| `2` | `[0, 1]` | `5` | `0` (`p = 0`) | `0 + 5 = 5` |
| `2` | `[1, 2]` | `6` | `0` (`p = 1`) | `0 + 6 = 6` |
| `2` | `[2, 3]` | `5` | `0` (`p = 2`) | `0 + 5 = 5` |
| `3` | `[0, 2]` | `9` | `min(0+6, 5+0) = 5` (`p = 1`) | `5 + 9 = 14` |
| `3` | `[1, 3]` | `7` | `min(0+5, 6+0) = 5` (`p = 1`) | `5 + 7 = 12` |
| `4` | `[0, 3]` | `10` | `min(0+12, 5+5, 14+0) = 10` (`p = 1`) | `10 + 10 = 20` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Check `(n - 1) % (k - 1) != 0` upfront and return `-1` immediately; without this guard, the final query `solve(0, n - 1, 1)` returns the unreachable sentinel `Int.MAX_VALUE`. Inside the recurrence, always verify that subproblem results are not `Int.MAX_VALUE` before adding `left + right` or adding the range sum, as adding to `Int.MAX_VALUE` causes signed 32-bit integer overflow into negative values. Finally, for a single pile (`i == j`), return `0` when `m == 1` and `Int.MAX_VALUE` for any `m > 1`.

</div>

## Approach: Three-Dimensional Memoized Interval Dynamic Programming (Optimal)

```kotlin
/**
 * @param stones the number of stones in each pile (in order)
 * @param k      exactly k consecutive piles must be merged at each step
 * @return       the minimum total merge cost, or -1 if impossible
 */
fun mergeStones(stones: IntArray, k: Int): Int {
    val n = stones.size

    // Parity check: each merge removes (k-1) piles; reaching 1 pile removes (n-1).
    if ((n - 1) % (k - 1) != 0) return -1

    val prefixSum = IntArray(n + 1)
    stones.forEachIndexed { index, stone -> prefixSum[index + 1] = prefixSum[index] + stone }

    // dp[i][j][m] = min cost to reduce stones[i..j] to exactly m piles; -1 = unknown
    val dp = Array(n) { Array(n) { IntArray(k + 1) { -1 } } }

    /**
     * @param i start index of the range
     * @param j end index of the range (inclusive)
     * @param m target pile count for this range
     * @return  min cost to reduce stones[i..j] to m piles
     */
    fun solve(i: Int, j: Int, m: Int): Int = when {
        dp[i][j][m] != -1 -> dp[i][j][m]

        i == j -> if (m == 1) 0 else Int.MAX_VALUE   // single pile: already 1 pile

        // To make 1 pile: first make k piles, then do ONE final merge of the whole range.
        m == 1 -> solve(i, j, k) + (prefixSum[j + 1] - prefixSum[i])

        // To make m piles: split [i, p] into 1 pile, [p+1, j] into (m-1) piles.
        else -> {
            var minCost = Int.MAX_VALUE
            // p must satisfy (p - i) % (k - 1) == 0 so [i, p] can collapse to 1 pile.
            for (p in i until j step k - 1) {
                val left = solve(i, p, 1)
                val right = solve(p + 1, j, m - 1)
                if (left != Int.MAX_VALUE && right != Int.MAX_VALUE) {
                    minCost = minOf(minCost, left + right)
                }
            }
            minCost
        }
    }.also { dp[i][j][m] = it }

    return solve(0, n - 1, 1)
}
```

```java
import java.util.Arrays;

public class MinimumCostToMergeStones {
    private int[] prefix;
    private int[][][] memo;
    private int k;

    /**
     * @param stones the number of stones in each pile (in order)
     * @param k      exactly k consecutive piles must be merged at each step
     * @return       the minimum total merge cost, or -1 if impossible
     */
    public int mergeStones(int[] stones, int k) {
        int n = stones.length;
        if ((n - 1) % (k - 1) != 0) return -1;            // parity check

        prefix = new int[n + 1];

        for (int i = 0; i < n; i++) prefix[i + 1] = prefix[i] + stones[i];
        memo = new int[n][n][k + 1];

        for (int[][] a : memo) for (int[] b : a) Arrays.fill(b, -1);
        this.k = k;
        return solve(0, n - 1, 1);
    }

    /**
     * @param i start index of the range
     * @param j end index of the range (inclusive)
     * @param m target pile count for this range
     * @return  min cost to reduce stones[i..j] to m piles
     */
    private int solve(int i, int j, int m) {
        if (memo[i][j][m] != -1) return memo[i][j][m];
        if (i == j) return m == 1 ? 0 : Integer.MAX_VALUE;

        int best = Integer.MAX_VALUE;
        if (m == 1) {
            int sub = solve(i, j, k);
            if (sub != Integer.MAX_VALUE) best = sub + (prefix[j + 1] - prefix[i]);
        } else {
            for (int p = i; p < j; p += k - 1) {           // step by k-1: divisibility
                int left = solve(i, p, 1);
                int right = solve(p + 1, j, m - 1);
                if (left != Integer.MAX_VALUE && right != Integer.MAX_VALUE) {
                    best = Math.min(best, left + right);
                }
            }
        }

        return memo[i][j][m] = best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <climits>

class MinimumCostToMergeStones {
    std::vector<int> prefix;
    std::vector<std::vector<std::vector<int>>> memo;
    int k;

public:
    /**
     * @param stones the number of stones in each pile (in order)
     * @param k      exactly k consecutive piles must be merged at each step
     * @return       the minimum total merge cost, or -1 if impossible
     */
    int mergeStones(const std::vector<int>& stones, int k) {
        int n = (int)stones.size();
        if ((n - 1) % (k - 1) != 0) return -1;

        prefix.assign(n + 1, 0);

        for (int i = 0; i < n; i++) prefix[i + 1] = prefix[i] + stones[i];
        memo.assign(n, std::vector<std::vector<int>>(n, std::vector<int>(k + 1, -1)));
        this->k = k;
        return solve(0, n - 1, 1);
    }

private:
    int solve(int i, int j, int m) {
        if (memo[i][j][m] != -1) return memo[i][j][m];
        if (i == j) return m == 1 ? 0 : INT_MAX;

        int best = INT_MAX;
        if (m == 1) {
            int sub = solve(i, j, k);
            if (sub != INT_MAX) best = sub + (prefix[j + 1] - prefix[i]);
        } else {
            for (int p = i; p < j; p += k - 1) {
                int left = solve(i, p, 1);
                int right = solve(p + 1, j, m - 1);
                if (left != INT_MAX && right != INT_MAX) best = std::min(best, left + right);
            }
        }

        return memo[i][j][m] = best;
    }
};
```

```python
def merge_stones(stones: list[int], k: int) -> int:
    """
    @param stones: the number of stones in each pile (in order)
    @param k:      exactly k consecutive piles must be merged at each step
    @return:       the minimum total merge cost, or -1 if impossible
    """
    n = len(stones)
    if (n - 1) % (k - 1) != 0:
        return -1                                  # parity check

    prefix = [0] * (n + 1)

    for i, s in enumerate(stones):
        prefix[i + 1] = prefix[i] + s

    from functools import lru_cache

    @lru_cache(None)
    def solve(i: int, j: int, m: int) -> int:
        """
        @param i: start index of the range
        @param j: end index of the range (inclusive)
        @param m: target pile count for this range
        @return:  min cost to reduce stones[i..j] to m piles
        """
        if i == j:
            return 0 if m == 1 else float("inf")
        if m == 1:                                 # first make k piles, then one final merge
            sub = solve(i, j, k)
            return sub + (prefix[j + 1] - prefix[i]) if sub != float("inf") else float("inf")
        best = float("inf")

        for p in range(i, j, k - 1):               # step by k-1: [i,p] must collapse to 1 pile
            left, right = solve(i, p, 1), solve(p + 1, j, m - 1)
            if left != float("inf") and right != float("inf"):
                best = min(best, left + right)

        return best

    return solve(0, n - 1, 1)
```

```rust
impl Solution {
    /// @param stones the number of stones in each pile (in order)
    /// @param k      exactly k consecutive piles must be merged at each step
    /// @return       the minimum total merge cost, or -1 if impossible
    pub fn merge_stones(stones: Vec<i32>, k: i32) -> i32 {
        let n = stones.len();
        let k = k as usize;
        if (n - 1) % (k - 1) != 0 {
            return -1;
        }
        let mut prefix = vec![0i32; n + 1];

        for i in 0..n {
            prefix[i + 1] = prefix[i] + stones[i];
        }

        let mut memo = vec![vec![vec![-1i32; k + 1]; n]; n];
        fn solve(
            memo: &mut [Vec<Vec<i32>>],
            prefix: &[i32],
            k: usize,
            i: usize,
            j: usize,
            m: usize,
        ) -> i32 {
            if memo[i][j][m] != -1 {
                return memo[i][j][m];
            }
            let result = if i == j {
                if m == 1 { 0 } else { i32::MAX }
            } else if m == 1 {
                let sub = solve(memo, prefix, k, i, j, k);
                if sub == i32::MAX { i32::MAX } else { sub + prefix[j + 1] - prefix[i] }
            } else {
                (i..j)
                    .step_by(k - 1)
                    .filter_map(|p| {
                        let left = solve(memo, prefix, k, i, p, 1);
                        let right = solve(memo, prefix, k, p + 1, j, m - 1);
                        (left != i32::MAX && right != i32::MAX).then_some(left + right)
                    })
                    .min()
                    .unwrap_or(i32::MAX)
            };
            memo[i][j][m] = result;
            result
        }
        solve(&mut memo, &prefix, k, 0, n - 1, 1)
    }
}
```

## Dry Run

**Input:** `stones = [3, 2, 4, 1]`, `k = 2`. Feasibility check: $(4 - 1) \bmod (2 - 1) = 0$.

With $k = 2$, every split index is valid (step size $1$) and $m \in \{1, 2\}$:

```
i == j cases: solve(i,i,1) = 0; solve(i,i,2) = inf

Length-2 ranges (m=1): solve(0,1,1) = solve(0,1,2) + (3+2) = (left+right)+5
   solve(0,1,2): split p=0: solve(0,0,1)=0 + solve(1,1,1)=0 = 0
   solve(0,1,1) = 0 + 5 = 5        (merge 3,2 -> cost 5)
   solve(1,2,1) = 0 + (2+4) = 6    (merge 2,4)
   solve(2,3,1) = 0 + (4+1) = 5    (merge 4,1)

Length-3 (m=1): solve(0,2,1): needs solve(0,2,2)
   solve(0,2,2): p=0: solve(0,0,1)=0 + solve(1,2,1)=6 = 6
                 p=1: solve(0,1,1)=5 + solve(2,2,1)=0 = 5  -> 5
   solve(0,2,1) = 5 + (3+2+4)=9 = 14
   solve(1,3,1): solve(1,3,2): p=1: 0 + solve(2,3,1)=5 = 5
                               p=2: solve(1,2,1)=6 + 0 = 6 -> 5
   solve(1,3,1) = 5 + (2+4+1)=7 = 12

Length-4 (the answer): solve(0,3,1): needs solve(0,3,2)
   solve(0,3,2): p=0: solve(0,0,1)=0 + solve(1,3,1)=12 = 12
                 p=1: solve(0,1,1)=5 + solve(2,3,1)=5  = 10   <- best
                 p=2: solve(0,2,1)=14 + solve(3,3,1)=0 = 14   -> 10
   solve(0,3,1) = 10 + (3+2+4+1)=10 = 20
Answer: 20
```

The trace identifies the optimal merge tree: merge `[0, 1]` ($3 + 2 = 5$, cost $5$) and merge `[2, 3]` ($4 + 1 = 5$, cost $5$) independently to produce two piles `[5, 5]`, then combine them at cost `prefix[4] - prefix[0] = 10` for a total cost of `20`.

For the infeasible case `stones = [3, 2, 4, 1]`, `k = 3`, the initial check computes $(4 - 1) \bmod (3 - 1) = 1 \neq 0$ and returns `-1` in $O(1)$ time before allocating the memoization table.

## Complexity

Let $n$ denote the number of stone piles and $k$ denote the exact number of consecutive piles merged per move.

**Time.** There are $O(n^2 k)$ states `(i, j, m)`, and each transition iterates over at most $n / (k - 1)$ split points:

$$
T(n) = O\!\left(n^2 k \cdot \frac{n}{k}\right) = O(n^3)
$$

Stepping the split index `p` by `k - 1` cancels the factor of $k$ from the third state dimension, keeping total runtime cubic in $n$. With $n \le 30$, the entire state space contains at most a few thousand reachable entries.

**Space.** Storing the three-dimensional memoization table `dp[i][j][m]` requires $O(n^2 k)$ auxiliary space.

## Variants and Follow-Ups

- **Minimum Cost to Cut a Stick ([2.10](minimum-cost-to-cut-a-stick.md)):** Shares the interval dynamic programming paradigm without requiring a third state dimension because every subinterval decomposes directly.
- **Burst Balloons ([`src/main/kotlin/array/dp/BurstBaloons.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/BurstBaloons.kt)):** Uses the same last-operation anchoring strategy on contiguous intervals.
- **Stone Game ([`src/main/kotlin/array/dp/StoneGame.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/StoneGame.kt)):** Operates on an identical linear array of stone piles but optimizes a two-player zero-sum minimax objective rather than a cooperative merge cost.
- **Ordering of the final merge for $m = 1$:** Evaluating `solve(i, j, k)` prior to adding `prefix[j + 1] - prefix[i]` reflects the structural constraint that an interval can collapse to $1$ pile only after first reducing to $k$ piles; the added range sum represents the cost of that final $k$-way merge.
- **Specialization to $k = 2$:** When $k = 2$, the divisibility check always holds, every split index $p$ is valid, and $m$ takes only values in $\{1, 2\}$, reducing the recurrence directly to classical matrix-chain multiplication and optimal binary merge trees.
