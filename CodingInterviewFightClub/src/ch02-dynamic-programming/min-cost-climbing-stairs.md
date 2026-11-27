# 2.29 Min Cost Climbing Stairs

> **Source:** [`src/main/kotlin/array/dp/MinCostClimbingStaris.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/MinCostClimbingStaris.kt)
> **Pattern:** Two-step linear dynamic programming

## The Problem

Given an integer array `cost` where `cost[i]` is the cost of stepping on the $i$-th stair, find the minimum total cost required to reach the top of the floor (past the last index $n - 1$). After paying `cost[i]`, a climb may advance by either one or two steps, and traversal may begin at either index `0` or index `1` without an initial entry fee.

- Constraints: $n \ge 2$.

## Examples

```
Example 1
Input:  cost = [10, 15, 20]
Output: 15
Explanation:
  Start at index 1 with no entry fee, pay cost[1] = 15, and take a 2-step
  jump directly past the last stair to the top. Starting at index 0 costs
  at least 10 + 15 = 25 or 10 + 20 = 30.

Example 2
Input:  cost = [1, 100, 1, 1, 1, 100, 1, 1, 100, 1]
Output: 6
Explanation:
  Starting at index 0 and stepping on indices 0 -> 2 -> 4 -> 6 -> 7 -> 9 -> top
  uses only 1-step and 2-step jumps, avoids every 100-cost stair, and totals
  1 + 1 + 1 + 1 + 1 + 1 = 6.
```

<figure>
<img src="../figures/ch02_min_cost_climbing_stairs.svg" alt="Min Cost Climbing Stairs diagram"/>
</figure>

## Intuition: Two-Step Lookback Recurrence

Consider climbing the three-stair example `cost = [10, 15, 20]`. Standing before stair `0`, a climber can enter at stair `0` (paying `10`) or stair `1` (paying `15`) with no entry fee. Stepping onto stair `1` (`15`) and taking a two-step jump clears stair `2` (`20`) and reaches the unpaid top floor for a total cost of `15`, whereas starting at stair `0` (`10`) and jumping to stair `2` (`20`) totals `30`. Because every move advances by one or two stairs, reaching any stair `i` at minimum cost depends solely on the cheapest cumulative totals already paid to stand on stairs `i - 1` and `i - 2`.

**Why exhaustive recursion and greedy stepping fail.** A direct recursive search that branches on both one-step and two-step moves from each stair explores $\Theta(\phi^n)$ paths (where $n = |\text{cost}|$ is the number of stairs and $\phi = (1 + \sqrt{5}) / 2$ is the golden ratio), recomputing the same suffix subproblems exponentially many times. A local greedy policy that always moves to the cheaper of the next two stairs also fails: on `cost = [10, 15, 20]`, starting at the cheaper initial stair `0` (`cost = 10`) and then choosing the cheaper reachable stair `1` (`cost = 15`) totals `25`, whereas starting at the higher-cost stair `1` (`15`) and taking a two-step jump past the top totals `15`.

**Optimal substructure and minimal state.** Let $n = |\text{cost}|$ be the number of stairs, let $i \in \{0, \dots, n - 1\}$ be the zero-based stair index, and let `cost[i]` be the toll paid upon stepping on stair $i$. Define $dp[i]$ as the minimum total cost to reach stair $i$ and pay its toll `cost[i]`. For every stair $i \ge 2$, stair $i$ can be entered only from stair $i - 1$ (a one-step move) or stair $i - 2$ (a two-step move), so the recurrence takes the constant-lookback form shared with [2.4](house-robber.md):

$$
dp[i] = \text{cost}[i] + \min(dp[i - 1],\; dp[i - 2])
$$

At each iteration `i`, the algorithm reads the two immediately preceding entries `dp[i - 1]` and `dp[i - 2]`, picks the cheaper arrival path, and adds the current stair toll `cost[i]` to compute `dp[i]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

The top of the floor acts as an unpaid virtual state at index $n$ reachable in one step from $n - 1$ or two steps from $n - 2$. Because every stair $i \ge 2$ depends exclusively on $dp[i - 1]$ and $dp[i - 2]$, the optimal cost obeys a two-step Markov property that computes all states in $O(n)$ time and compresses to two rolling scalars (<code>prev2</code> and <code>prev1</code>) in $O(1)$ space.

</div>

**Step-by-step state progression.** On `cost = [1, 100, 1, 1, 1, 100, 1, 1, 100, 1]`, the base cases initialize `dp[0] = 1` and `dp[1] = 100`. Each subsequent stair adds its own toll to the smaller of the two preceding cumulative totals:

| Index $i$ | `cost[i]` | `dp[i - 2]` (`prev2`) | `dp[i - 1]` (`prev1`) | `dp[i] = cost[i] + min(prev1, prev2)` | Chosen predecessor |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0` | `1` | `-` | `-` | `1` | start |
| `1` | `100` | `-` | `-` | `100` | start |
| `2` | `1` | `1` | `100` | `1 + 1 = 2` | `i - 2` (`0`) |
| `3` | `1` | `100` | `2` | `1 + 2 = 3` | `i - 1` (`2`) |
| `4` | `1` | `2` | `3` | `1 + 2 = 3` | `i - 2` (`2`) |
| `5` | `100` | `3` | `3` | `100 + 3 = 103` | `i - 1` or `i - 2` |
| `6` | `1` | `3` | `103` | `1 + 3 = 4` | `i - 2` (`4`) |
| `7` | `1` | `103` | `4` | `1 + 4 = 5` | `i - 1` (`6`) |
| `8` | `100` | `4` | `5` | `100 + 4 = 104` | `i - 2` (`6`) |
| `9` | `1` | `5` | `104` | `1 + 5 = 6` | `i - 2` (`7`) |

At termination, the unpaid top floor takes `min(dp[9], dp[8]) = min(6, 104) = 6`.

<div class="callout warn">
<span class="label">Boundary Condition</span>

Returning <code>dp[n - 1]</code> instead of <code>min(dp[n - 1], dp[n - 2])</code> is a frequent off-by-one error: it forces every path to step on the final stair and pay <code>cost[n - 1]</code>, yielding <code>30</code> instead of <code>15</code> on <code>cost = [10, 15, 20]</code>. For the minimum valid length <code>n = 2</code>, the loop <code>2 until n</code> performs zero iterations, so returning <code>min(prev1, prev2)</code> directly selects the cheaper of the two starting stairs.

</div>

```kotlin
val dp = IntArray(cost.size)
dp[0] = cost[0]
dp[1] = cost[1]

for (i in 2 until cost.size) {
    dp[i] = cost[i] + minOf(dp[i - 1], dp[i - 2])
}
return minOf(dp[cost.size - 1], dp[cost.size - 2])   // finish from either top step
```

The terminal floor lies *beyond* the last stair at index $n$. Consequently, the climb can finish with a one-step move from index $n - 1$ or a two-step move from index $n - 2$, making $\min(dp[n - 1], dp[n - 2])$ the exact optimal cost. Because every state depends strictly on its two immediate predecessors, the recurrence exhibits a fixed two-step lookback that admits constant-space compression.

## Approach 1: Full Tabulation and Rolling-Variable Optimization

The Kotlin reference implementation allocates an $O(n)$ array `dp` that directly mirrors the recurrence. Because only `dp[i - 1]` and `dp[i - 2]` are referenced at iteration $i$, replacing the array with two rolling variables `prev2` and `prev1` reduces auxiliary space to $O(1)$ while preserving identical arithmetic, as demonstrated in the Java, C++, Python, and Rust implementations below.

```kotlin
class MinCostClimbingStaris {
    /**
     * @param cost step costs
     * @return     min cost to reach the top
     */
    fun minCostClimbingStairs(cost: IntArray): Int {
        if (cost.size <= 2) return cost.min()

        val dp = IntArray(cost.size)
        dp[0] = cost[0]
        dp[1] = cost[1]

        for (i in 2 until cost.size) {
            dp[i] = cost[i] + minOf(dp[i - 1], dp[i - 2])
        }
        return minOf(dp[cost.size - 1], dp[cost.size - 2])
    }
}
```

```java
public class MinCostClimbingStairs {
    /**
     * @param cost step costs
     * @return     min cost to reach the top
     */
    public int minCostClimbingStairs(int[] cost) {
        int prev2 = cost[0], prev1 = cost[1];

        for (int i = 2; i < cost.length; i++) {
            int cur = cost[i] + Math.min(prev1, prev2);
            prev2 = prev1;
            prev1 = cur;
        }

        return Math.min(prev1, prev2);
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MinCostClimbingStairs {
public:
    /**
     * @param cost step costs
     * @return     min cost to reach the top
     */
    int minCostClimbingStairs(std::vector<int>& cost) {
        int prev2 = cost[0], prev1 = cost[1];

        for (int i = 2; i < (int)cost.size(); i++) {
            int cur = cost[i] + std::min(prev1, prev2);
            prev2 = prev1;
            prev1 = cur;
        }

        return std::min(prev1, prev2);
    }
};
```

```python
def min_cost_climbing_stairs(cost: list[int]) -> int:
    """
    @param cost: step costs
    @return:     min cost to reach the top
    """
    prev2, prev1 = cost[0], cost[1]

    for c in cost[2:]:
        prev2, prev1 = prev1, c + min(prev1, prev2)

    return min(prev1, prev2)
```

```rust
impl Solution {
    /// @param cost step costs
    /// @return     min cost to reach the top
    pub fn min_cost_climbing_stairs(cost: Vec<i32>) -> i32 {
        let mut prev2 = cost[0];
        let mut prev1 = cost[1];

        for &c in cost.iter().skip(2) {
            let cur = c + prev1.min(prev2);
            prev2 = prev1;
            prev1 = cur;
        }

        prev1.min(prev2)
    }
}
```

## Code Analysis: State Initialization and Terminal Transition

```kotlin
val dp = IntArray(cost.size)
dp[0] = cost[0]
dp[1] = cost[1]
for (i in 2 until cost.size) {
    dp[i] = cost[i] + minOf(dp[i - 1], dp[i - 2])
}
return minOf(dp[cost.size - 1], dp[cost.size - 2])
```

At any step $i \ge 2$, the minimum cost to stand on step $i$ equals `cost[i]` plus the smaller of the two predecessor costs, `dp[i - 1]` and `dp[i - 2]`. Three structural details govern the implementation:

- **Base cases (`dp[0] = cost[0]` and `dp[1] = cost[1]`):** Because traversal may originate at either index `0` or index `1` without prior cost, the minimum cost to occupy either starting stair is its own toll. Neither index has two preceding stairs, so both are initialized directly before the loop.
- **Two-step recurrence (`dp[i] = cost[i] + minOf(dp[i - 1], dp[i - 2])`):** Each state reads only two historical entries. This bounded dependency window explains why the rolling-variable formulation (`prev2`, `prev1`) achieves $O(1)$ space without changing the computation order.
- **Terminal rule (`minOf(dp[n - 1], dp[n - 2])`):** The destination sits past the final element of `cost`. Reaching the top requires either a single step from `n - 1` or a two-step jump from `n - 2`, neither of which incurs an additional toll.

On `cost = [10, 15, 20]`, the base cases set `dp[0] = 10` and `dp[1] = 15`. At $i = 2$, `dp[2] = 20 + min(15, 10) = 30`. The terminal expression evaluates `min(dp[2], dp[1]) = min(30, 15) = 15`, corresponding to starting on step `1`, paying `15`, and taking a two-step jump over the top.

## Dry Run

**Input:** `cost = [10,15,20]`.

```
dp[0]=10, dp[1]=15.
i=2: dp[2] = 20 + min(15, 10) = 30.
return min(30, 15) = 15   (start at 1, pay 15, 2-step to the top)
```

## Complexity

**Time.** Let $n = |\text{cost}|$ denote the number of stairs. A single linear pass computes all states:

$$
T(n) = O(n)
$$

The loop advances index `i` from `2` to `n - 1`, performing one minimum comparison and one addition per stair.

**Space.** The full-table version uses $O(n)$ space, whereas the rolling-variable version uses constant auxiliary memory:

$$
S(n) = O(1)
$$

The two scalar variables `prev2` and `prev1` shift forward by one stair on each iteration, discarding earlier states that are never read again.

## Variants and Follow-Ups

- **Climbing Stairs:** The unweighted counting analogue, where the recurrence sums the two predecessors ($dp[i] = dp[i - 1] + dp[i - 2]$) rather than taking a minimum.
- **House Robber ([2.4](house-robber.md)):** Shares the identical two-step lookback structure, maximizing non-adjacent values with $O(1)$ rolling state.
- **Boundary condition for the top floor:** Taking `min(dp[n - 1], dp[n - 2])` reflects the fact that the top floor is an unpaid virtual state at index $n$ reachable from either of the last two stairs; equivalently, one could extend the recurrence to index $n$ with `cost[n] = 0`.
