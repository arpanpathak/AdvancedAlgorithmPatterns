# 11.8 Best Time To Buy And Sell Stock II

> **Source:** [`src/main/kotlin/stock_market/greedy/BestTimeToBuyAndSellStock_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stock_market/greedy/BestTimeToBuyAndSellStock_II.kt)
> **Pattern:** greedy on price differences · **Core page**

## The Problem

Given an array `prices` where `prices[i]` is the stock price on day `i`, return the **maximum profit** obtainable from any number of buy and sell transactions. At most one share may be held at any time; a position must be sold before the next purchase.

- Constraints: $1 \le n \le 3 \times 10^4$; prices fit in `Int`.

## Examples

```
Input:  prices = [7,1,5,3,6,4]   -> Output: 7   (buy 1 sell 5, buy 3 sell 6)
Input:  prices = [1,2,3,4,5]     -> Output: 4   (buy 1 sell 5 -- same as each +1 step)
Input:  prices = [7,6,4,3,1]     -> Output: 0   (never profitable)
```

<figure>
<img src="../figures/ch11_best_time_to_buy_and_sell_stock_ii.svg" alt="Best Time To Buy And Sell Stock II diagram"/>
</figure>

## Intuition: every positive day-over-day difference is captured

A naive dynamic programming baseline evaluates all non-overlapping buy-sell intervals, costing $O(n^2)$ time, while an explicit peak-valley scanner must carefully track alternating local extrema and edge boundaries. Both approaches obscure an exact algebraic decomposition enabled by unlimited, fee-free transactions.

With unlimited transactions, any trade that buys on day $a$ and sells on day $b$ telescopes into the sum of consecutive daily increments across $[a, b]$:

$$
\text{prices}[b] - \text{prices}[a] = \sum_{i = a + 1}^{b} \bigl(\text{prices}[i] - \text{prices}[i - 1]\bigr)
$$

Because every non-overlapping schedule corresponds to selecting a subset of day-over-day intervals $(i - 1, i)$, the total profit of *any* valid schedule is bounded above by the sum of all positive adjacent differences:

$$
\text{profit} = \sum_{i = 1}^{n - 1} \max\bigl(0,\; \text{prices}[i] - \text{prices}[i - 1]\bigr)
$$

Conversely, this upper bound is always achievable: merging every maximal contiguous run of positive steps into a single buy at the valley and sell at the peak yields a legal non-overlapping schedule with identical profit. On `[1, 2, 3]`, buying at `1` and selling at `3` yields `2`, matching `(2 - 1) + (3 - 2) = 2`.

<div class="callout keyidea">
<span class="label">Key idea</span>

By the telescoping-sum identity, maximizing total profit over arbitrary non-overlapping trades reduces to selecting every positive day-over-day delta and discarding every non-positive delta. No explicit peak-valley state machine is required.

</div>

The state-progression table below traces `prices = [7, 1, 5, 3, 6, 4]` starting from `maxProfit = 0`:

| Day `i` | `prices[i - 1]` | `prices[i]` | Delta `prices[i] - prices[i - 1]` | Decision | Cumulative `maxProfit` |
| --- | --- | --- | --- | --- | --- |
| 1 | 7 | 1 | -6 | Skip drop | 0 |
| 2 | 1 | 5 | +4 | Bank gain | 4 |
| 3 | 5 | 3 | -2 | Skip drop | 4 |
| 4 | 3 | 6 | +3 | Bank gain | 7 |
| 5 | 6 | 4 | -2 | Skip drop | 7 |

<div class="callout warn">
<span class="label">Watch out</span>

This greedy telescoping decomposition holds strictly because transactions are unlimited, free of per-trade fees, and free of cooldown delays. Adding a transaction limit ([11.17](best-time-to-buy-and-sell-stock-iii.md)), a cooldown ([11.18](best-time-to-buy-and-sell-stock-with-cooldown.md)), or a transaction fee ([11.19](best-time-to-buy-and-sell-stock-with-transaction-fee.md)) breaks the equivalence, because decomposing a multi-day climb into separate daily trades incurs extra penalties or exhausts the transaction budget.

</div>

**Zero-profit fallback:** A strictly decreasing array contains no positive steps, yielding `0` (abstaining from all trades).

## Approach 1: Peak-valley tracking ($O(n)$)

Scanning forward to identify each local valley and subsequent local peak and adding their difference produces the same result in $O(n)$ time. Approach 2 is the algebraically compressed form.

## Approach 2: Sum positive day-differences (repository version, optimal)

```kotlin
class BestTimeToBuyAndSellStock_II {
    /**
     * @param prices daily prices
     * @return      maximum profit with unlimited transactions
     */
    fun maxProfit(prices: IntArray): Int {
        var maxProfit = 0
        for (i in 1..prices.lastIndex) {
            if (prices[i] > prices[i - 1]) {
                maxProfit += prices[i] - prices[i - 1]   // bank every up-step
            }
        }
        return maxProfit
    }
}
```

```java
public class BestTimeToBuyAndSellStockII {
    /**
     * @param prices daily prices
     * @return      maximum profit with unlimited transactions
     */
    public int maxProfit(int[] prices) {
        int profit = 0;
        for (int i = 1; i < prices.length; i++) {
            if (prices[i] > prices[i - 1]) {
                profit += prices[i] - prices[i - 1];     // bank every up-step
            }
        }
        return profit;
    }
}
```

```cpp
#include <vector>

class BestTimeToBuyAndSellStockII {
public:
    /**
     * @param prices daily prices
     * @return      maximum profit with unlimited transactions
     */
    int maxProfit(std::vector<int>& prices) {
        int profit = 0;
        for (int i = 1; i < (int)prices.size(); i++) {
            if (prices[i] > prices[i - 1]) {
                profit += prices[i] - prices[i - 1];     // bank every up-step
            }
        }
        return profit;
    }
};
```

```python
def max_profit(prices: list[int]) -> int:
    """
    @param prices: daily prices
    @return:       maximum profit with unlimited transactions
    """
    return sum(max(0, prices[i] - prices[i - 1]) for i in range(1, len(prices)))
```

```rust
impl Solution {
    /// @param prices daily prices
    /// @return      maximum profit with unlimited transactions
    pub fn max_profit(prices: Vec<i32>) -> i32 {
        prices.windows(2)
            .map(|w| (w[1] - w[0]).max(0))   // bank every up-step
            .sum()
    }
}
```

## Dry run

**Input:** `prices = [7,1,5,3,6,4]`.

```
i=1: 1 - 7 = -6 < 0 -> skip.
i=2: 5 - 1 = +4  -> profit = 4.
i=3: 3 - 5 = -2  -> skip.
i=4: 6 - 3 = +3  -> profit = 7.
i=5: 4 - 6 = -2  -> skip.

Output: 7 ✓   (buy at 1, sell at 5; buy at 3, sell at 6)
```

The positive increments `+4` and `+3` match the two optimal transactions, while negative increments are skipped to avoid holding across price drops. On `[1,2,3,4,5]`, the algorithm accumulates `+1 + 1 + 1 + 1 = 4`, decomposing the single climb into daily increments. On `[7,6,4,3,1]`, the total is `0`.

## Complexity

**Time.** One linear pass:

$$
T(n) = O(n)
$$

**Space.** One accumulator variable:

$$
S(n) = O(1)
$$

## Variants & follow-ups

- **Best Time To Buy And Sell Stock I** ([11.16](best-time-to-buy-and-sell-stock.md)): restricted to one transaction, solved by tracking the running minimum price and best spread.
- **Best Time III / With Cooldown / With Transaction Fee** (`stock_market/dp/`): once transaction limits, cooldown delays, or per-trade fees are introduced, dynamic programming over holding and cash states replaces the pure greedy sum.
- **Interview follow-up:** "Why does summing positive day-differences yield optimal trading?" By the telescoping identity, any buy-sell transaction over `[a, b]` equals the sum of all daily differences in `[a, b]`. Selecting all positive differences and excluding all negative differences is therefore globally optimal: each positive difference represents an independent profitable step, and no negative difference is ever forced into a transaction.
