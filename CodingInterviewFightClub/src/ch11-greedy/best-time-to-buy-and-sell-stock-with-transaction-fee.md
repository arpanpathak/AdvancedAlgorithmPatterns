# 11.19 Best Time To Buy And Sell Stock With Transaction Fee

> **Source**: [`src/main/kotlin/stock_market/dp/BestTimeToBuyAndSellStockWithTransactionFee.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stock_market/dp/BestTimeToBuyAndSellStockWithTransactionFee.kt)
> **Pattern**: hold/cash state machine · **Core page**

## The Problem

Given a 0-indexed integer array `prices` where `prices[i]` is the stock price on day `i`, and a non-negative per-transaction `fee`, determine the **maximum net profit** achievable across any number of buy-sell transactions. At most one share may be held at any time, so a previously held share must be sold before purchasing another. The fixed `fee` is charged once for each completed buy-sell transaction. If no profitable transaction exists, return `0`.

- Constraints: $1 \le n \le 5 \times 10^4$; $1 \le \text{prices}[i] < 5 \times 10^4$; $0 \le \text{fee} < 5 \times 10^4$.

## Examples

```
Example 1:
Input:  prices = [1, 3, 2, 8, 4, 9], fee = 2
Output: 8
Explanation:
  Transaction 1: Buy on day 0 (price = 1) and sell on day 3 (price = 8):
                 net profit = 8 - 1 - 2 = 5.
  Transaction 2: Buy on day 4 (price = 4) and sell on day 5 (price = 9):
                 net profit = 9 - 4 - 2 = 3.
  Total net profit = 5 + 3 = 8. (Selling at 3 and rebuying at 2 would earn
  (3 - 1 - 2) + (8 - 2 - 2) = 4 instead of 5 because of the extra fee.)

Example 2:
Input:  prices = [1, 3, 7, 5, 10, 3], fee = 3
Output: 6
Explanation:
  Buy on day 0 (price = 1) and sell on day 4 (price = 10): net profit = 10 - 1 - 3 = 6.
  Splitting at day 2 (price = 7) and rebuying at day 3 (price = 5) yields only
  (7 - 1 - 3) + (10 - 5 - 3) = 3 + 2 = 5, because the drop from 7 to 5 is smaller than fee = 3.
```

<figure>
<img src="../figures/ch11_best_time_to_buy_and_sell_stock_with_transaction_fee.svg" alt="Best Time To Buy And Sell Stock With Transaction Fee diagram"/>
</figure>

## Intuition: two states, holding a stock or holding cash

On `prices = [1, 3, 2, 8, 4, 9]` with `fee = 2`, the greedy positive-difference sum from [11.8](best-time-to-buy-and-sell-stock-ii.md) fails because splitting a climb across a shallow dip pays the fee twice. Across the prefix `[1, 3, 2, 8]`, trading the two separate rises nets $(3 - 1 - 2) + (8 - 2 - 2) = 4$, whereas holding through the small drop from `3` to `2` nets $8 - 1 - 2 = 5$. By contrast, the deeper drop from `8` to `4` exceeds `fee = 2`, so selling at `8` and rebuying at `4` to sell at `9` earns `5 + (9 - 4 - 2) = 8`.

Let $n$ denote the number of days in `prices`. Exhaustively searching all buy-sell subsets requires $O(2^n)$ time.

Finite-state dynamic programming resolves this trade-off in linear time. At the close of day $i$ ($0 \le i < n$), the entire prior trading history collapses into two optimal-profit states: let $\text{cash}\sb{i}$ denote the maximum net profit after day $i$ while holding no share, and let $\text{hold}\sb{i}$ denote the maximum net profit after day $i$ while holding one share. Recording the best transition into each state from day $i - 1$ yields the recurrence:

$$
\text{cash}\sb{i} = \max\bigl(\text{cash}\sb{i - 1},\; \text{hold}\sb{i - 1} + \text{prices}[i] - \text{fee}\bigr), \qquad \text{hold}\sb{i} = \max\bigl(\text{hold}\sb{i - 1},\; \text{cash}\sb{i - 1} - \text{prices}[i]\bigr)
$$

In the algorithm, the first assignment decides whether to stay in cash or sell the held share at `prices[i]` (paying `fee`), while the second decides whether to keep holding or buy a share from cash at `prices[i]`. Because day $i$ depends solely on day $i - 1$, the $O(n)$ DP table compresses to two scalar registers (`cash` and `hold`) updated in a single pass.

<div class="callout keyidea">
<span class="label">Key idea</span>

Collapsing the trade history into the two-state automaton `(cash, hold)` lets the algorithm decide implicitly whether to hold through a price dip or realize profit and pay `fee`, achieving $O(n)$ time and $O(1)$ space.

</div>

The state-progression table below traces `prices = [1, 3, 2, 8, 4, 9]` with `fee = 2` from initial state `cash = 0` and `hold = -1`:

| Day `i` | `prices[i]` | `cash` (before) | `hold` (before) | Sell `hold + p - fee` | `cash` (after) | Buy `cash - p` | `hold` (after) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1 | 0 | -1 | - | 0 | -1 | -1 |
| 1 | 3 | 0 | -1 | 0 | 0 | -3 | -1 |
| 2 | 2 | 0 | -1 | -1 | 0 | -2 | -1 |
| 3 | 8 | 0 | -1 | 5 | 5 | -3 | -1 |
| 4 | 4 | 5 | -1 | 1 | 5 | 1 | 1 |
| 5 | 9 | 5 | 1 | 8 | 8 | -1 | 1 |

<div class="callout warn">
<span class="label">Watch out</span>

Initializing `hold` to `0` instead of `-prices[0]` (or $-\infty$) falsely grants a zero-cost share on day `0` and corrupts every subsequent sell transition. Furthermore, updating `cash` before `hold` in place without a temporary variable is valid strictly because $\text{fee} \ge 0$: a same-day sell followed by an immediate rebuy changes profit by $-\text{fee} \le 0$ and can never improve `hold`.

</div>

```kotlin
var hold = -prices[0]
var cash = 0

for (i in 1..prices.lastIndex) {
    cash = maxOf(cash, hold + prices[i] - fee)   // sell
    hold = maxOf(hold, cash - prices[i])         // buy
}
return cash
```

**Why the two states?** The trading sequence forms a two-state finite automaton transitioning between `cash` and `hold` through buy and sell actions. Recording the maximum profit for each state across days yields the [2.0](../ch02-dynamic-programming/pattern-primer.md) state-machine dynamic programming recurrence in $O(1)$ space.

**Why `cash - price` for buying?** Strictly speaking, buying on day `i` should use the `cash` value from day `i - 1`. In the loop above, `cash` is updated first and `hold` then reads the updated `cash`, which corresponds to permitting a same-day sell-and-rebuy. Because $\text{fee} \ge 0$, any same-day round trip yields at most $-\text{fee} \le 0$ and never improves the optimum, so the in-place update order is mathematically sound.

## Approach 1: Greedy with fee-aware deltas

Summing positive `price[i+1] - price[i] - fee` segments succeeds only when profitable intervals do not need to be merged across temporary dips. The two-state machine handles arbitrary dip-and-recovery structures without splitting or overcharging fees.

## Approach 2: Hold/cash state machine (repository version, optimal)

```kotlin
class BestTimeToBuyAndSellStockWithTransactionFee {
    /**
     * @param prices daily prices
     * @param fee    per-transaction fee
     * @return       max profit
     */
    fun maxProfit(prices: IntArray, fee: Int): Int {
        if (prices.isEmpty()) return 0

        var hold = -prices[0]
        var cash = 0

        for (i in 1..prices.lastIndex) {
            cash = maxOf(cash, hold + prices[i] - fee)
            hold = maxOf(hold, cash - prices[i])
        }
        return cash
    }
}
```

```java
public class BestTimeToBuyAndSellStockWithTransactionFee {
    /**
     * @param prices daily prices
     * @param fee    per-transaction fee
     * @return       max profit
     */
    public int maxProfit(int[] prices, int fee) {
        int hold = -prices[0], cash = 0;

        for (int i = 1; i < prices.length; i++) {
            cash = Math.max(cash, hold + prices[i] - fee);   // sell
            hold = Math.max(hold, cash - prices[i]);         // buy
        }

        return cash;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class BestTimeToBuyAndSellStockWithTransactionFee {
public:
    /**
     * @param prices daily prices
     * @param fee    per-transaction fee
     * @return       max profit
     */
    int maxProfit(std::vector<int>& prices, int fee) {
        int hold = -prices[0], cash = 0;

        for (int i = 1; i < (int)prices.size(); i++) {
            cash = std::max(cash, hold + prices[i] - fee);   // sell
            hold = std::max(hold, cash - prices[i]);         // buy
        }

        return cash;
    }
};
```

```python
def max_profit(prices: list[int], fee: int) -> int:
    """
    @param prices: daily prices
    @param fee:    per-transaction fee
    @return:       max profit
    """
    hold, cash = -prices[0], 0

    for price in prices[1:]:
        cash = max(cash, hold + price - fee)   # sell
        hold = max(hold, cash - price)         # buy

    return cash
```

```rust
impl Solution {
    /// @param prices daily prices
    /// @param fee    per-transaction fee
    /// @return       max profit
    pub fn max_profit(prices: Vec<i32>, fee: i32) -> i32 {
        let Some(&first) = prices.first() else {
            return 0;
        };

        let (mut hold, mut cash) = (-first, 0);

        for &price in &prices[1..] {
            cash = cash.max(hold + price - fee);   // sell
            hold = hold.max(cash - price);         // buy
        }

        cash
    }
}
```

## Dry run

**Input:** `prices = [1,3,2,8,4,9], fee = 2`.

```
hold=-1, cash=0
3: cash = max(0, -1+3-2=0) = 0.  hold = max(-1, 0-3=-3) = -1.
2: cash = max(0, -1+2-2=-1) = 0.  hold = max(-1, 0-2) = -1.
8: cash = max(0, -1+8-2=5) = 5.  hold = max(-1, 5-8=-3) = -1.
4: cash = max(5, -1+4-2=1) = 5.  hold = max(-1, 5-4=1) = 1.   (buy at 4)
9: cash = max(5, 1+9-2=8) = 8.  hold = max(1, 8-9=-1) = 1.

Output: 8  (buy 1 sell 8, buy 4 sell 9)
```

At price 4, `hold` updates to `1` by purchasing with the realized profit of `5` from the first trade. The `(cash, hold)` pair thus tracks both completed profit and an active position within a single linear pass.

## Complexity

**Time.** One linear pass over the $n$ daily prices performs constant work per day:

$$
T(n) = O(n)
$$

**Space.** Two scalar state variables (`cash` and `hold`):

$$
S(n) = O(1)
$$

## Variants & follow-ups

- **Best Time II** ([11.8](best-time-to-buy-and-sell-stock-ii.md)): the $\text{fee} = 0$ special case, which reduces to summing positive adjacent price differences.
- **With Cooldown** ([11.18](best-time-to-buy-and-sell-stock-with-cooldown.md)): the variant that adds a mandatory one-day cooldown state after selling.
- **Interview follow-up:** "Why is updating `cash` before `hold` safe?" The buy transition reads the newly updated `cash`, which allows a same-day sell and immediate rebuy. Because $\text{fee} \ge 0$, that round trip nets $-\text{fee}$ and never improves `hold`; with a negative fee the order would require a temporary variable, but the problem constraints forbid negative fees.
