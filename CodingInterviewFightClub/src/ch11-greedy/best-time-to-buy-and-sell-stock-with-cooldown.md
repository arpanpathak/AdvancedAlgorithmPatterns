# 11.18 Best Time To Buy And Sell Stock With Cooldown

> **Source:** [`src/main/kotlin/stock_market/dp/BestTimeToBuyAndSellStockWithCooldown.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stock_market/dp/BestTimeToBuyAndSellStockWithCooldown.kt)
> **Pattern:** buy-index memo · **Core page**

## The Problem

Given a 0-indexed integer array `prices` where `prices[i]` is the stock price on day `i`, compute the **maximum total profit** achievable with unlimited non-overlapping transactions subject to a mandatory **one-day cooldown** after each sale. Specifically, at most one share may be held at any time, and after selling a share on day `d`, no new share may be purchased on day `d + 1` (the earliest eligible next buy day is `d + 2`). If no profitable transaction exists, return `0`.

- Constraints: $1 \le n \le 5000$; $0 \le \text{prices}[i] \le 1000$.

## Examples

```
Example 1:
Input:  prices = [1, 2, 3, 0, 2]
Output: 3
Explanation:
  Buy on day 0 (price = 1) and sell on day 1 (price = 2): profit = 2 - 1 = 1.
  Day 2 is a mandatory cooldown day (no purchase allowed).
  Buy on day 3 (price = 0) and sell on day 4 (price = 2): profit = 2 - 0 = 2.
  Total profit = 1 + 2 = 3. (Holding until day 2 to sell at 3 would earn 3 - 1 = 2,
  but day 3 would become a cooldown day, preventing the purchase at 0.)

Example 2:
Input:  prices = [1]
Output: 0
Explanation:
  Only one day is available, so no buy-then-sell pair can be completed. The maximum profit is 0.
```

<figure>
<img src="../figures/ch11_best_time_to_buy_and_sell_stock_with_cooldown.svg" alt="Best Time To Buy And Sell Stock With Cooldown diagram"/>
</figure>

## Intuition: choose the sell day that maximizes the current trade plus the remaining suffix

On `prices = [1, 2, 3, 0, 2]`, a one-day cooldown immediately breaks the greedy adjacent-difference sum from [11.8](best-time-to-buy-and-sell-stock-ii.md). Selling on day `1` (price `2`) earns `2 - 1 = 1` now and leaves day `3` open to buy at `0` and sell at `2` for `+2` (total `3`). Holding until day `2` (price `3`) earns a larger first profit of `3 - 1 = 2`, but forces a cooldown on day `3` and blocks buying at `0`, leaving `0` profit afterward (total `2`). Thus, the best sell day depends on the profit still reachable after the cooldown.

Let $n$ denote the number of days in `prices`. Exploring all valid buy-sell schedules via unmemoized recursion branches over every future sell day and incurs exponential $O(2^n)$ time complexity.

Optimal substructure over suffixes restores polynomial time. Define $\text{solve}(\text{buyAt})$ as the maximum profit obtainable when opening a position on day `buyAt` (or abstaining from trading from day `buyAt` onward). Once a position is opened on day `buyAt` and closed on a later day `sellAt` (with $\text{buyAt} < \text{sellAt} < n$), the mandatory cooldown forbids buying on day `sellAt + 1`, so the earliest eligible re-entry day is `sellAt + 2`:

$$
\text{solve}(\text{buyAt}) = \max\Bigl(0,\; \max_{\text{sellAt} = \text{buyAt} + 1}^{n - 1} \bigl(\text{prices}[\text{sellAt}] - \text{prices}[\text{buyAt}] + \text{solve}(\text{sellAt} + 2)\bigr)\Bigr)
$$

In the algorithm, the inner loop sweeps `sellAt` from `buyAt + 1` to `n - 1`, pairs each candidate gain `prices[sellAt] - prices[buyAt]` with the cached suffix value `solve(sellAt + 2)`, and keeps the maximum in `best`. Caching each `buyAt` index collapses overlapping subproblems across distinct trade prefixes into $O(n)$ unique states with up to $O(n)$ candidate sell transitions per state, achieving $O(n^2)$ total time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Embedding the mandatory rest day directly into the recurrence transition (`sellAt + 2`) isolates the remaining suffix as an independent subproblem indexed solely by the next eligible buy day.

</div>

The state-progression table below evaluates `solve(buyAt)` in reverse dependency order on `prices = [1, 2, 3, 0, 2]`:

| `buyAt` | `prices[buyAt]` | Candidate sells `sellAt`: gain + `solve(sellAt + 2)` | Best `solve(buyAt)` |
| --- | --- | --- | --- |
| 4 | 2 | none (`sellAt` range empty) | 0 |
| 3 | 0 | `sellAt = 4`: $(2 - 0) + \text{solve}(6) = 2 + 0 = 2$ | 2 |
| 2 | 3 | `sellAt = 3`: $-3 + 0$; `sellAt = 4`: $-1 + 0$ | 0 |
| 1 | 2 | `sellAt = 2`: $1 + 0 = 1$; `sellAt = 3`: $-2 + 0$; `sellAt = 4`: $0 + 0$ | 1 |
| 0 | 1 | `sellAt = 1`: $1 + \text{solve}(3) = 3$; `sellAt = 2`: $2 + \text{solve}(4) = 2$; `sellAt = 3`: $-1$; `sellAt = 4`: $1$ | 3 |

<div class="callout warn">
<span class="label">Watch out</span>

Two subtle traps arise in buy-index memoization. First, advancing to `sellAt + 1` instead of `sellAt + 2` violates the mandatory cooldown day. Second, every computed state must be written back to the memoization cache before returning (as performed in the Java, C++, Python, and Rust implementations below); omitting the cache write degrades worst-case runtime back to exponential. Furthermore, if the optimal schedule skips purchasing on day `buyAt` altogether (for example, when `prices[0]` is a peak), a complete recurrence must also consider `solve(buyAt + 1)` or compress the transition into the $O(n)$ three-state (`hold`, `sold`, `rest`) automaton.

</div>

In the repository's buy-index memoization, `maxProfit(buyAt)` expresses this transition directly:

```kotlin
fun maxProfit(prices: IntArray, buyAt: Int): Int {
    return when {
        buyAt > prices.lastIndex -> 0
        dp.containsKey(buyAt) -> dp[buyAt]!!
        else -> {
            var maxProfit = 0
            for (sellAt in buyAt + 1..prices.lastIndex) {
                maxProfit = maxOf(
                    maxProfit,
                    prices[sellAt] - prices[buyAt] + maxProfit(prices, sellAt + 2)  // +1 cooldown
                )
            }
            maxProfit
        }
    }
}
```

**Why `sellAt + 2`:** After selling on day `sellAt`, day `sellAt + 1` is the mandatory cooldown day, so the earliest legal subsequent purchase is day `sellAt + 2`. The recursion index directly encodes the dynamic programming state, following the memoized formulation from [2.0](../ch02-dynamic-programming/pattern-primer.md) with the cooldown embedded in the state transition.

**Why enumerate sell days:** The net gain of the active trade depends on the chosen `sellAt` as well as the optimal suffix beginning at `sellAt + 2`. Evaluating every valid `sellAt` and caching results by `buyAt` yields an $O(n^2)$ memoized solution.

## Approach 1: Buy-index memoization (repository version)

```kotlin
class BestTimeToBuyAndSellStockWithCooldown {
    val dp = mutableMapOf<Int, Int>()

    /**
     * @param prices daily prices
     * @return      max profit with one-day cooldown
     */
    fun maxProfit(prices: IntArray): Int {
        return maxProfit(prices, 0)
    }

    fun maxProfit(prices: IntArray, buyAt: Int): Int {
        return when {
            buyAt > prices.lastIndex -> 0
            dp.containsKey(buyAt) -> dp[buyAt]!!
            else -> {
                var maxProfit = 0
                for (sellAt in buyAt + 1..prices.lastIndex) {
                    maxProfit = maxOf(
                        maxProfit,
                        prices[sellAt] - prices[buyAt] + maxProfit(prices, sellAt + 2)
                    )
                }
                maxProfit
            }
        }
    }
}
```

```java
import java.util.*;

public class BestTimeToBuyAndSellStockWithCooldown {
    private Map<Integer, Integer> memo = new HashMap<>();

    private int solve(int[] prices, int buyAt) {
        if (buyAt >= prices.length) return 0;
        if (memo.containsKey(buyAt)) return memo.get(buyAt);

        int best = 0;

        for (int sellAt = buyAt + 1; sellAt < prices.length; sellAt++) {
            best = Math.max(best, prices[sellAt] - prices[buyAt] + solve(prices, sellAt + 2));
        }
        memo.put(buyAt, best);
        return best;
    }

    /**
     * @param prices daily prices
     * @return      max profit with one-day cooldown
     */
    public int maxProfit(int[] prices) {
        return solve(prices, 0);
    }
}
```

```cpp
#include <vector>
#include <unordered_map>

class BestTimeToBuyAndSellStockWithCooldown {
    std::unordered_map<int, int> memo;

    int solve(std::vector<int>& prices, int buyAt) {
        if (buyAt >= (int)prices.size()) return 0;
        if (memo.count(buyAt)) return memo[buyAt];

        int best = 0;

        for (int sellAt = buyAt + 1; sellAt < (int)prices.size(); sellAt++) {
            best = std::max(best, prices[sellAt] - prices[buyAt] + solve(prices, sellAt + 2));
        }

        return memo[buyAt] = best;
    }

public:
    /**
     * @param prices daily prices
     * @return      max profit with one-day cooldown
     */
    int maxProfit(std::vector<int>& prices) {
        return solve(prices, 0);
    }
};
```

```python
from functools import lru_cache

def max_profit(prices: list[int]) -> int:
    """
    @param prices: daily prices
    @return:       max profit with one-day cooldown
    """
    @lru_cache(None)
    def solve(buy_at: int) -> int:
        if buy_at >= len(prices):
            return 0

        return max(
            [0] + [prices[sell] - prices[buy_at] + solve(sell + 2)
                   for sell in range(buy_at + 1, len(prices))]
        )

    return solve(0)
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param prices daily prices
    /// @return      max profit with one-day cooldown
    pub fn max_profit(prices: Vec<i32>) -> i32 {
        fn solve(prices: &[i32], buy_at: usize, memo: &mut HashMap<usize, i32>) -> i32 {
            if buy_at >= prices.len() {
                return 0;
            }
            if let Some(&v) = memo.get(&buy_at) {
                return v;
            }

            let best = ((buy_at + 1)..prices.len())
                .map(|sell| prices[sell] - prices[buy_at] + solve(prices, sell + 2, memo))
                .fold(0, i32::max);
            memo.insert(buy_at, best);
            best
        }

        solve(&prices, 0, &mut HashMap::new())
    }
}
```

## Dry run

**Input:** `prices = [1,2,3,0,2]`.

```
solve(0): try sells:
  sell 1 (price 2): 1 + solve(3).  solve(3): buy 0: sell 4 (2): 2 + solve(5)=0 -> 2.
    total 1 + 2 = 3.
  sell 2 (3): 2 + solve(4): buy 2: no sells -> 0.  total 2.
  sell 3 (0): -1 + ... negative.
  best = 3 ✓
```

The `sellAt + 2` transition enforces the cooldown: after selling on day `1`, recursion resumes at day `3`, skipping the rest day `2`. Memoizing on `buyAt` collapses overlapping subproblems whenever the same buy day is reached via different preceding trade sequences.

## Complexity

**Time.** With $n$ daily prices, there are $O(n)$ states with up to $O(n)$ transitions per state:

$$
T(n) = O(n^2)
$$

**Space.** Memoization table and recursion stack:

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **Best Time I and III** ([11.16](best-time-to-buy-and-sell-stock.md), [11.17](best-time-to-buy-and-sell-stock-iii.md)): single-transaction and two-transaction variants.
- **With Transaction Fee** ([11.19](best-time-to-buy-and-sell-stock-with-transaction-fee.md)): the `hold`/`cash` state machine.
- **Interview follow-up:** "How does the `hold`/`cash` state machine compare?" Tracking `hold`, `sold`, and `rest` states per day encodes the cooldown delay directly in the transitions. The buy-index memoization expresses the problem recursively over next buy days in $O(n^2)$ time, whereas the 3-state machine eliminates the inner loop and reduces the running time to $O(n)$ with $O(1)$ space.
