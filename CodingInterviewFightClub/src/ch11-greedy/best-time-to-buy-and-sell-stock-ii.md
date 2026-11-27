# 11.8 Best Time To Buy And Sell Stock II

> **Source:** [`src/main/kotlin/stock_market/greedy/BestTimeToBuyAndSellStock_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stock_market/greedy/BestTimeToBuyAndSellStock_II.kt)
> **Pattern:** greedy on price differences · **Core page**

## The Problem

Given a 0-indexed integer array `prices` where `prices[i]` is the stock price on day `i`, return the **maximum profit** obtainable from any number of buy and sell transactions. At most one share may be held at any time, meaning a held share must be sold before the next purchase (selling and buying again on the same day is allowed, though it adds zero net profit). If no profitable transaction exists, return `0`.

- Constraints: $1 \le n \le 3 \times 10^4$; $0 \le \text{prices}[i] \le 10^4$.

## Examples

```
Example 1:
Input:  prices = [7, 1, 5, 3, 6, 4]
Output: 7
Explanation:
  Buy on day 1 (price = 1) and sell on day 2 (price = 5): profit = 5 - 1 = 4.
  Buy on day 3 (price = 3) and sell on day 4 (price = 6): profit = 6 - 3 = 3.
  Total maximum profit = 4 + 3 = 7.

Example 2:
Input:  prices = [1, 2, 3, 4, 5]
Output: 4
Explanation:
  Buy on day 0 (price = 1) and sell on day 4 (price = 5): profit = 5 - 1 = 4.
  Equivalently, capturing every positive daily rise yields (2 - 1) + (3 - 2) + (4 - 3) + (5 - 4) = 4.

Example 3:
Input:  prices = [7, 6, 4, 3, 1]
Output: 0
Explanation:
  Prices decrease every day, so no buy-then-sell pair produces a positive profit.
  Making zero transactions yields 0.
```

<figure>
<img src="../figures/ch11_best_time_to_buy_and_sell_stock_ii.svg" alt="Best Time To Buy And Sell Stock II diagram"/>
</figure>

## Intuition: every positive day-over-day difference is captured

On `prices = [7, 1, 5, 3, 6, 4]`, the two profitable trades are buying at `1` to sell at `5` (`+4`) and buying at `3` to sell at `6` (`+3`), totaling `7`. On a steady climb such as `[1, 2, 3, 4, 5]`, buying at `1` and selling at `5` earns `4`, which equals collecting every single-day rise: `(2 - 1) + (3 - 2) + (4 - 3) + (5 - 4) = 4`. Because transactions are unlimited and carry no fee, every upward step can be banked directly without tracking valleys or peaks.

Let $n$ denote the number of days in `prices`. A dynamic programming baseline that evaluates all non-overlapping buy-sell intervals costs $O(n^2)$ time, while an explicit peak-valley scanner must track alternating local extrema and edge boundaries. Both obscure an exact algebraic decomposition: for any trade that buys on day $a$ and sells on day $b$ (with $0 \le a < b < n$), the profit telescopes into the sum of consecutive daily changes over days $i = a + 1, \dots, b$:

$$
\text{prices}[b] - \text{prices}[a] = \sum_{i = a + 1}^{b} \bigl(\text{prices}[i] - \text{prices}[i - 1]\bigr)
$$

Holding a share across a multi-day climb therefore yields the exact same profit as capturing each individual daily gain while skipping every daily drop. Because every non-overlapping schedule selects a subset of day-over-day intervals $(i - 1, i)$, the total profit of *any* valid schedule is bounded above by the sum of all positive adjacent differences across $i = 1, \dots, n - 1$:

$$
\text{profit} = \sum_{i = 1}^{n - 1} \max\bigl(0,\; \text{prices}[i] - \text{prices}[i - 1]\bigr)
$$

In the algorithm, this sum translates directly into a single loop that compares `prices[i]` against `prices[i - 1]` and adds `prices[i] - prices[i - 1]` to `maxProfit` whenever the difference is positive. Conversely, this upper bound is always achievable: merging every maximal contiguous run of positive steps into a single buy at the valley and sell at the peak yields a legal non-overlapping schedule with identical profit.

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

**Time.** One linear pass over the $n$ daily prices inspects each adjacent pair once:

$$
T(n) = O(n)
$$

**Space.** One accumulator variable (`maxProfit`):

$$
S(n) = O(1)
$$

## Variants & follow-ups

- **Best Time To Buy And Sell Stock I** ([11.16](best-time-to-buy-and-sell-stock.md)): restricted to one transaction, solved by tracking the running minimum price and best spread.
- **Best Time III / With Cooldown / With Transaction Fee** (`stock_market/dp/`): once transaction limits, cooldown delays, or per-trade fees are introduced, dynamic programming over holding and cash states replaces the pure greedy sum.
- **Interview follow-up:** "Why does summing positive day-differences yield optimal trading?" By the telescoping identity, any buy-sell transaction over `[a, b]` equals the sum of all daily differences in `[a, b]`. Selecting all positive differences and excluding all negative differences is therefore globally optimal: each positive difference represents an independent profitable step, and no negative difference is ever forced into a transaction.
