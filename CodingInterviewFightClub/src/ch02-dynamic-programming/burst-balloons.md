# 2.20 Burst Balloons

> **Source:** [`src/main/kotlin/array/dp/BurstBallonsClean.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/BurstBallonsClean.kt) (+ `BurstBaloons.kt`)
> **Pattern:** interval DP with sentinels · **Core page**

## The Problem

Given an array `nums` of length $n$ representing balloon values, each balloon must be burst one at a time. Bursting balloon $i$ yields a score of `nums[left] * nums[i] * nums[right]`, where `left` and `right` denote the immediate unburst neighbors of balloon $i$ at the moment it is popped. Out-of-bounds neighbors are treated as having value $1$. The objective is to determine the maximum total score obtainable by bursting all balloons.

- Constraints: $1 \le n \le 300$; all intermediate and final scores fit within a 32-bit signed integer.

## Examples

```
Example 1
Input:  nums = [3, 1, 5, 8]
Output: 167
Explanation:
  Burst 1 (neighbors 3, 5) -> 3 * 1 * 5 = 15, remaining [3, 5, 8].
  Burst 5 (neighbors 3, 8) -> 3 * 5 * 8 = 120, remaining [3, 8].
  Burst 3 (neighbors 1, 8) -> 1 * 3 * 8 = 24, remaining [8].
  Burst 8 (neighbors 1, 1) -> 1 * 8 * 1 = 8, remaining [].
  Total score: 15 + 120 + 24 + 8 = 167.

Example 2
Input:  nums = [1, 5]
Output: 10
Explanation:
  Burst 1 first (padded neighbors 1, 5) -> 1 * 1 * 5 = 5, remaining [5].
  Burst 5 last  (padded neighbors 1, 1) -> 1 * 5 * 1 = 5, remaining [].
  Total score: 5 + 5 = 10 (bursting 5 first yields only 5 + 1 = 6).
```

<figure>
<img src="../figures/ch02_burst_balloons.svg" alt="Burst Balloons diagram"/>
</figure>

## Intuition: Working Backwards from the Last Balloon with Sentinels

Consider the first example `nums = [3, 1, 5, 8]`. Bursting the balloons in the order `1`, `5`, `3`, `8` produces four sequential products: popping `1` between `3` and `5` earns `3 * 1 * 5 = 15` and leaves `[3, 5, 8]`; popping `5` between `3` and `8` earns `3 * 5 * 8 = 120` and leaves `[3, 8]`; popping `3` between the left boundary `1` and `8` earns `1 * 3 * 8 = 24` and leaves `[8]`; and popping `8` last between the two unit boundaries earns `1 * 8 * 1 = 8`, for a total of `167`. Every pop fuses its left and right neighbors together, which shifts the multiplier of future pops.

Because of this shifting adjacency, an exhaustive baseline that tries every possible burst order over $n$ balloons evaluates $n!$ permutations in $O(n! \cdot n)$ time, becoming intractable well before $n = 15$. Local greedy heuristics also fail because bursting a balloon alters the adjacency of its neighbors and therefore changes future products. For example, on `nums = [3, 5, 8]`, bursting the smallest balloon (`3`) first produces `1*3*5 + 1*5*8 + 1*8*1 = 63`, and bursting the largest balloon (`8`) first produces `5*8*1 + 3*5*1 + 1*3*1 = 58`, whereas bursting the middle balloon (`5`) first yields `3*5*8 + 1*3*8 + 1*8*1 = 152`.

Attempting to decompose the problem recursively by selecting the *first* balloon to burst introduces a structural obstacle: removing an interior element causes its left and right neighbors to become adjacent, coupling the left and right subarrays so that they can no longer be solved independently. Reversing the perspective resolves this coupling. Instead of choosing which balloon bursts first, the recurrence selects which balloon $k$ bursts *last* within a given interval.

<figure>
<img src="../figures/ch02_burst_balloons_interval.svg" alt="Burst Balloons: Last-Burst Independence Invariant"/>
</figure>

Padding the $n$-element input array with unit sentinels on both ends produces the array $A = [1] + \text{nums} + [1]$ of length $n + 2$, where $A_m$ denotes the balloon value at index $m$ ($0 \le m \le n + 1$). For any open boundary pair $(left, right)$ with $0 \le left < right \le n + 1$, define $solve(left, right)$ as the maximum number of coins obtainable by bursting all balloons strictly between indices $left$ and $right$, under the invariant that the boundary balloons at $left$ and $right$ remain intact until every interior balloon has been removed. If balloon $k \in (left, right)$ is chosen as the final interior balloon to burst, then every balloon in $(left, k)$ and $(k, right)$ has already been eliminated. Consequently, the left and right subproblems are completely independent, and the immediate neighbors of $k$ at the moment it bursts are guaranteed to be $A_{left}$ and $A_{right}$:

$$
solve(left, right) = \max_{k \in (left, right)} \Big( A_{left} \cdot A_k \cdot A_{right} + solve(left, k) + solve(k, right) \Big)
$$

In the algorithm, each transition scans every candidate last index $k$ inside $(left, right)$, adds the final burst product $A_{left} \cdot A_k \cdot A_{right}$ to the already-computed optimal scores of the two independent subintervals $(left, k)$ and $(k, right)$, and stores the maximum across all choices of $k$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Fixing the <em>last</em> balloon $k$ to burst inside `[left, right]` acts as a rigid barrier: every balloon to its left bursts while `k` is still present as its right boundary, and every balloon to its right bursts while `k` is still present as its left boundary. When `k` finally bursts, all interior elements are gone, so its neighbors are deterministically `a[left - 1]` and `a[right + 1]`.

</div>

In the closed-interval indexing used by `BurstBallonsClean.kt`, `dp[left][right]` represents the maximum coins from bursting all balloons in the inclusive range `[left, right]` with intact boundaries at `left - 1` and `right + 1`. Tracing `nums = [3, 1, 5, 8]` (padded to `a = [1, 3, 1, 5, 8, 1]`) by increasing window length illustrates how shorter intervals combine into larger ones:

| Length | Interval `[left, right]` | Boundary Pair `(a[left-1], a[right+1])` | Optimal Last `k` | `dp[left][right]` |
| :---: | :---: | :---: | :---: | :---: |
| `1` | `[1, 1]` | `(1, 1)` | `k = 1` (`3`) | `1*3*1 = 3` |
| `1` | `[2, 2]` | `(3, 5)` | `k = 2` (`1`) | `3*1*5 = 15` |
| `1` | `[3, 3]` | `(1, 8)` | `k = 3` (`5`) | `1*5*8 = 40` |
| `1` | `[4, 4]` | `(5, 1)` | `k = 4` (`8`) | `5*8*1 = 40` |
| `2` | `[1, 2]` | `(1, 5)` | `k = 1` (`3`) | `1*3*5 + 0 + 15 = 30` |
| `2` | `[2, 3]` | `(3, 8)` | `k = 3` (`5`) | `3*5*8 + 15 + 0 = 135` |
| `2` | `[3, 4]` | `(1, 1)` | `k = 4` (`8`) | `1*8*1 + 40 + 0 = 48` |
| `3` | `[1, 3]` | `(1, 8)` | `k = 1` (`3`) | `1*3*8 + 0 + 135 = 159` |
| `3` | `[2, 4]` | `(3, 1)` | `k = 4` (`8`) | `3*8*1 + 135 + 0 = 159` |
| `4` | `[1, 4]` | `(1, 1)` | `k = 4` (`8`) | `1*8*1 + 159 + 0 = 167` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Three invariants keep the interval recurrence sound: (1) padding `a = [1] + nums + [1]` ensures `left - 1` and `right + 1` remain in bounds for all `1 <= left <= right <= n`; (2) empty intervals with `left > right` must evaluate to `0` (representing zero coins when `k == left` or `k == right`); and (3) bottom-up tabulation must iterate by strictly increasing window length `len = 1..n` so that both strictly shorter subintervals `dp[left][k - 1]` and `dp[k + 1][right]` are finalized before `dp[left][right]` is computed.

</div>

This formulation shares the interval dynamic programming structure of [2.10](minimum-cost-to-cut-a-stick.md), inverted from a first-cut decomposition to a last-burst decomposition. In the closed-interval indexing used by `BurstBallonsClean.kt`, `solve(left, right)` represents bursting all balloons in the inclusive range `[left, right]`, with intact boundary sentinels situated at `left - 1` and `right + 1`:

```kotlin
typealias State = Pair<Int, Int>

fun maxCoins(nums: IntArray): Int {
    val ballons = intArrayOf(1) + nums + 1        // sentinels
    val cache = mutableMapOf<State, Int>()

    fun solve(left: Int, right: Int): Int = cache.getOrPut(left to right) {
        when {
            left > right -> 0                     // empty range
            else -> (left..right).maxOf { k ->
                ballons[left - 1] * ballons[k] * ballons[right + 1] +
                        solve(left, k - 1) + solve(k + 1, right)
            }
        }
    }
    return solve(1, ballons.size - 2)
}
```

The top-down implementation expresses the entire recurrence through `getOrPut` and `maxOf`, matching the concise single-expression memoization style discussed in [pattern-primer.md](../ch02-dynamic-programming/pattern-primer.md). Invoking `solve(1, ballons.size - 2)` evaluates the full range of original balloons while keeping the sentinel values fixed at indices `0` and `ballons.size - 1`.

## Approach 1: Brute-Force Burst Permutations

An exhaustive baseline enumerates all $n!$ permutations of burst orders, simulating each removal and tracking the maximum score. While exact, this factorial search requires $O(n! \cdot n)$ time and becomes computationally intractable well before $n = 15$, let alone the constraint limit $n = 300$.

## Approach 2: Interval Dynamic Programming with Sentinels (Optimal)

```kotlin
class BurstBallonsClean {
    fun maxCoins(nums: IntArray): Int {
        val ballons = intArrayOf(1) + nums + 1
        val cache = mutableMapOf<Pair<Int, Int>, Int>()

        fun solve(left: Int, right: Int): Int = cache.getOrPut(left to right) {
            when {
                left > right -> 0
                else -> (left..right).maxOf { k ->
                    ballons[left - 1] * ballons[k] * ballons[right + 1] +
                            solve(left, k - 1) + solve(k + 1, right)
                }
            }
        }
        return solve(1, ballons.size - 2)
    }
}
```

```java
import java.util.*;

public class BurstBalloons {
    /**
     * @param nums balloon values
     * @return     max coins from bursting all balloons
     */
    public int maxCoins(int[] nums) {
        int n = nums.length;
        int[] a = new int[n + 2];
        a[0] = a[n + 1] = 1;                       // sentinels

        for (int i = 0; i < n; i++) a[i + 1] = nums[i];

        int[][] dp = new int[n + 2][n + 2];

        for (int len = 1; len <= n; len++) {       // window length
            for (int left = 1; left + len - 1 <= n; left++) {
                int right = left + len - 1;

                for (int k = left; k <= right; k++) {
                    int score = a[left - 1] * a[k] * a[right + 1]
                            + dp[left][k - 1] + dp[k + 1][right];
                    dp[left][right] = Math.max(dp[left][right], score);
                }
            }
        }

        return dp[1][n];
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class BurstBalloons {
public:
    /**
     * @param nums balloon values
     * @return     max coins from bursting all balloons
     */
    int maxCoins(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<int> a(n + 2, 1);              // sentinels

        for (int i = 0; i < n; i++) a[i + 1] = nums[i];

        std::vector<std::vector<int>> dp(n + 2, std::vector<int>(n + 2, 0));

        for (int len = 1; len <= n; len++) {
            for (int left = 1; left + len - 1 <= n; left++) {
                int right = left + len - 1;

                for (int k = left; k <= right; k++) {
                    dp[left][right] = std::max(dp[left][right],
                        a[left - 1] * a[k] * a[right + 1] + dp[left][k - 1] + dp[k + 1][right]);
                }
            }
        }

        return dp[1][n];
    }
};
```

```python
def max_coins(nums: list[int]) -> int:
    """
    @param nums: balloon values
    @return:     max coins from bursting all balloons
    """
    a = [1] + nums + [1]                     # sentinels
    n = len(nums)
    dp = [[0] * (n + 2) for _ in range(n + 2)]

    for length in range(1, n + 1):           # window length
        for left in range(1, n - length + 2):
            right = left + length - 1

            for k in range(left, right + 1):
                score = a[left - 1] * a[k] * a[right + 1] + dp[left][k - 1] + dp[k + 1][right]
                dp[left][right] = max(dp[left][right], score)

    return dp[1][n]
```

```rust
impl Solution {
    /// @param nums balloon values
    /// @return     max coins from bursting all balloons
    pub fn max_coins(nums: Vec<i32>) -> i32 {
        let n = nums.len();
        let mut a = vec![1; n + 2];          // sentinels

        for (i, &v) in nums.iter().enumerate() { a[i + 1] = v; }

        let mut dp = vec![vec![0i32; n + 2]; n + 2];

        for len in 1..=n {
            for left in 1..=(n - len + 1) {
                let right = left + len - 1;

                for k in left..=right {
                    dp[left][right] = dp[left][right].max(
                        a[left - 1] * a[k] * a[right + 1] + dp[left][k - 1] + dp[k + 1][right]);
                }
            }
        }
        dp[1][n]
    }
}
```

## Dry run

**Input:** `nums = [3,1,5,8]`. Padded: `a = [1,3,1,5,8,1]`.

```
length-1 windows: dp[1][1] = a[0]*a[1]*a[2] = 1*3*1 = 3.   (burst 3 alone: 3)
                 dp[2][2] = a[1]*a[2]*a[3] = 3*1*5 = 15.  dp[3][3] = 1*5*8 = 40.  dp[4][4] = 5*8*1 = 40.
length-2: dp[1][2] = max(k=1: a0*a1*a3 + dp[2][2] = 1*3*5+15 = 30,
                         k=2: a0*a2*a3 + dp[1][1] = 1*1*5+3 = 8)  = 30.
          dp[2][3] = max(k=2: a1*a2*a4 + dp[3][3] = 3*1*8+40 = 64,
                         k=3: a1*a3*a4 + dp[2][2] = 3*5*8+15 = 135) = 135.
          dp[3][4] = max(k=3: a2*a3*a5 + dp[4][4] = 1*5*1+40 = 45,
                         k=4: a2*a4*a5 + dp[3][3] = 1*8*1+40 = 48) = 48.
length-3: dp[1][3] = max(k=1: a0*a1*a4 + dp[2][3] = 1*3*8+135 = 159,
                         k=2: a0*a2*a4 + dp[1][1]+dp[3][3] = 1*1*8+3+40 = 51,
                         k=3: a0*a3*a4 + dp[1][2] = 1*5*8+30 = 70) = 159.
          dp[2][4] = max(k=2: a1*a2*a5 + dp[3][4] = 3*1*1+48 = 51,
                         k=3: a1*a3*a5 + dp[2][2]+dp[4][4] = 3*5*1+15+40 = 70,
                         k=4: a1*a4*a5 + dp[2][3] = 3*8*1+135 = 159) = 159.
length-4: dp[1][4] = max(k=1: a0*a1*a5 + dp[2][4] = 1*3*1+159 = 162,
                         k=2: a0*a2*a5 + dp[1][1]+dp[3][4] = 1*1*1+3+48 = 52,
                         k=3: a0*a3*a5 + dp[1][2]+dp[4][4] = 1*5*1+30+40 = 75,
                         k=4: a0*a4*a5 + dp[1][3] = 1*8*1+159 = 167) = 167.

Output: 167 ✓
```

The winning choice $k = 4$ (bursting balloon `8` last) illustrates the decomposition directly. When `8` is the final balloon remaining, its neighbors are the two unit sentinels `a[0]` and `a[5]`, contributing $1 \times 8 \times 1 = 8$ coins. Adding the optimal subproblem value `dp[1][3] = 159` for the three preceding balloons yields the total of $167$. Because `8` is fixed as the last balloon, the left subinterval `[1, 3]` is solved with `a[0] = 1` and `a[4] = 8` acting as its permanent boundary values.

## Complexity

**Time.** Let $n$ be the number of original balloons and $T(n)$ be the worst-case running time. There are $O(n^2)$ subintervals `(left, right)`, and each transition iterates over at most $n$ candidate last balloons `k`:

$$
T(n) = O(n^3)
$$

In the bottom-up table, the three nested loops sweep window length `len` from `1` to `n`, left endpoint `left`, and split index `k`, evaluating each valid `(left, right, k)` triple once.

**Space.** Let $S(n)$ denote the auxiliary memory used beyond the input. Storing the memoization map or two-dimensional interval table requires quadratic space:

$$
S(n) = O(n^2)
$$

The algorithm allocates an $(n + 2) \times (n + 2)$ table (or hash map of `(left, right)` pairs) so every subinterval score is cached and reused in constant time.

## Variants and Follow-Ups

- **Minimum Cost to Cut a Stick ([2.10](minimum-cost-to-cut-a-stick.md)):** Shares the exact $O(n^3)$ interval dynamic programming template, minimizing cost over first-cut splits rather than maximizing score over last-burst splits.
- **Stone Game:** Applies interval dynamic programming to a two-player zero-sum game, covered alongside [2.10](minimum-cost-to-cut-a-stick.md).
- **Sentinel Padding Rationale:** Without padding `[1] + nums + [1]`, balloons at the array boundaries would require separate conditional branches to handle missing left or right neighbors. Introducing unit sentinels makes every burst follow the uniform product `a[left - 1] * a[k] * a[right + 1]`, eliminating boundary special cases from the recurrence.
