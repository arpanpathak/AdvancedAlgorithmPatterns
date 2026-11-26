# 11.16 Best Time To Buy And Sell Stock

> **Source:** [`src/main/kotlin/stock_market/dp/BestTimeToBuyAndSellStock.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stock_market/dp/BestTimeToBuyAndSellStock.kt)
> **Pattern:** running minimum + best delta · **Core page**

## The Problem

Given an array `prices` where `prices[i]` is the stock price on day `i`, compute the maximum profit achievable from at most one buy and one subsequent sell. Return `0` if no profitable transaction exists.

- Constraints: $n \le 10^5$.

## Examples

```
Input:  prices = [7,1,5,3,6,4]   -> Output: 5   (buy 1, sell 6)
Input:  prices = [7,6,4,3,1]     -> Output: 0
```

<figure>
<img src="../figures/ch11_best_time_to_buy_and_sell_stock.svg" alt="Best Time To Buy And Sell Stock diagram"/>
</figure>

## Intuition: today's best profit equals today's price minus the running minimum

An exhaustive baseline evaluates every ordered pair $(b, s)$ with $0 \le b < s < n$ and returns $\max(\text{prices}[s] - \text{prices}[b])$. Because there are $\binom{n}{2}$ such pairs, this scan requires $O(n^2)$ time and repeatedly recomputes the lowest preceding buy price for each candidate sell day, which is infeasible for $n \le 10^5$.

Factoring the double maximization by fixing the sell day $s$ exposes the structural invariant:

$$
\max_{0 \le b < s < n} \bigl(\text{prices}[s] - \text{prices}[b]\bigr) = \max_{1 \le s < n} \Bigl(\text{prices}[s] - \min_{0 \le b < s} \text{prices}[b]\Bigr)
$$

Because the inner minimum depends exclusively on the prefix $[0, s - 1]$, maintaining a single running minimum `minElement` collapses the inner scan to $O(1)$ work per day. Scanning left to right, the algorithm evaluates day `i` as a sell day against `minElement`, updates `maxProfit`, and then folds `prices[i]` into `minElement`.

<div class="callout keyidea">
<span class="label">Key idea</span>

For any fixed sell day $s$, the optimal buy day is uniquely dominated by the prefix minimum $\min_{0 \le b < s} \text{prices}[b]$. Maintaining this running-minimum invariant across a single left-to-right sweep guarantees that every valid $(b, s)$ pair is dominated in $O(n)$ time and $O(1)$ space.

</div>

The state-progression table below traces `prices = [7, 1, 5, 3, 6, 4]` with initial state `minElement = 7` and `maxProfit = 0`:

| Day `i` | `prices[i]` | `minElement` (before) | `prices[i] - minElement` | `maxProfit` | `minElement` (after) |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | 7 | -6 | 0 | 1 |
| 2 | 5 | 1 | 4 | 4 | 1 |
| 3 | 3 | 1 | 2 | 4 | 1 |
| 4 | 6 | 1 | 5 | 5 | 1 |
| 5 | 4 | 1 | 3 | 5 | 1 |

<div class="callout warn">
<span class="label">Watch out</span>

Initializing `minElement` to `0` instead of `prices[0]` (or $+\infty$) introduces a phantom buy price of `0` that inflates the computed profit whenever all stock prices are positive. Likewise, indexing `prices[0]` without an empty-array guard causes an out-of-bounds failure on empty input. Computing `prices[i] - minElement` before updating `minElement` strictly enforces $b < s$; updating `minElement` first remains safe only because `maxProfit` is floored at `0`, masking zero-profit same-day trades.

</div>

```kotlin
var (maxProfit, minElement) = (0 to prices[0])

for (i in 1..prices.lastIndex) {
    maxProfit = maxOf(maxProfit, prices[i] - minElement)
    minElement = minOf(minElement, prices[i])
}
return maxProfit
```

**Why one pass suffices:** Because the buy day must strictly precede the sell day, the running minimum over days `0..i-1` is the best eligible buy price for day `i`. This single-transaction formulation is the direct predecessor of the unlimited-transaction greedy algorithm in [11.8](best-time-to-buy-and-sell-stock-ii.md).

## Approach 1: Brute force over all pairs ($O(n^2)$)

Evaluating every `(buy, sell)` pair with `buy < sell` is exact but quadratic in $n$.

## Approach 2: Running minimum (repository version, optimal)

```kotlin
class BestTimeToBuyAndSellStock {
    /**
     * @param prices daily prices
     * @return      max profit from one buy-sell
     */
    fun maxProfit(prices: IntArray): Int {
        if (prices.isEmpty()) return 0

        var (maxProfit, minElement) = (0 to prices[0])

        for (i in 1..prices.lastIndex) {
            maxProfit = maxOf(maxProfit, prices[i] - minElement)
            minElement = minOf(minElement, prices[i])
        }
        return maxProfit
    }
}
```

```java
public class BestTimeToBuyAndSellStock {
    /**
     * @param prices daily prices
     * @return      max profit from one buy-sell
     */
    public int maxProfit(int[] prices) {
        int min = Integer.MAX_VALUE, profit = 0;

        for (int price : prices) {
            min = Math.min(min, price);
            profit = Math.max(profit, price - min);
        }
        return profit;
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <climits>

class BestTimeToBuyAndSellStock {
public:
    /**
     * @param prices daily prices
     * @return      max profit from one buy-sell
     */
    int maxProfit(std::vector<int>& prices) {
        int min = INT_MAX, profit = 0;

        for (int price : prices) {
            min = std::min(min, price);
            profit = std::max(profit, price - min);
        }
        return profit;
    }
};
```

```python
def max_profit(prices: list[int]) -> int:
    """
    @param prices: daily prices
    @return:       max profit from one buy-sell
    """
    min_price = float("inf")
    profit = 0

    for price in prices:
        min_price = min(min_price, price)
        profit = max(profit, price - min_price)

    return profit
```

```rust
impl Solution {
    /// @param prices daily prices
    /// @return      max profit from one buy-sell
    pub fn max_profit(prices: Vec<i32>) -> i32 {
        let mut min_price = i32::MAX;
        let mut profit = 0;

        for price in prices {
            min_price = min_price.min(price);
            profit = profit.max(price - min_price);
        }
        profit
    }
}
```

## Reading the code: invariant analysis

```kotlin
var (maxProfit, minElement) = (0 to prices[0])
for (i in 1..prices.lastIndex) {
    maxProfit = maxOf(maxProfit, prices[i] - minElement)
    minElement = minOf(minElement, prices[i])
}
return maxProfit
```

The ordering constraint that the buy must precede the sell permits a constant-space invariant. Walking left to right, each day `i` is evaluated as a candidate *sell* day paired with the lowest price observed on earlier days. Two scalar variables capture the entire state:

- **`minElement` tracks the lowest eligible buy price.** Updated via `minOf(minElement, prices[i])`, it holds the minimum price across days `0..i`. Computing `prices[i] - minElement` before updating `minElement` restricts the buy to days strictly before `i` (updating `minElement` first produces a zero-profit same-day delta whenever `prices[i]` sets a new low, which never exceeds `maxProfit >= 0`).
- **`maxProfit = maxOf(maxProfit, prices[i] - minElement)` scores day `i` as a sell day.** If `prices[i]` falls below `minElement`, the delta is negative and `maxOf` retains the prior maximum. Initializing `maxProfit` to `0` encodes the option to abstain from trading rather than incur a loss.
- **Every valid `(buy, sell)` pair is dominated.** For any optimal pair `(b, s)` with `b < s`, at iteration `s` the variable `minElement` satisfies `minElement <= prices[b]`. Consequently, `prices[s] - minElement >= prices[s] - prices[b]`, guaranteeing that the single pass achieves the global optimum.

Trace on `[7,1,5,3,6,4]`: day 1 updates the minimum to `1`; day 2 yields profit `5 - 1 = 4`; day 4 yields profit `6 - 1 = 5` (maximum); day 5 yields `4 - 1 = 3` (no improvement). The result is `5`.

## Dry run

**Input:** `prices = [7,1,5,3,6,4]`.

```
min=7, profit=0
7: min 7.  profit max(0, 0) = 0.
1: min 1.  profit 0.
5: min 1.  profit 4.
3: profit 4.  6: profit 5.  4: profit 5.

Output: 5 ✓  (buy at 1, sell at 6)
```

## Complexity

**Time.** One linear pass:

$$
T(n) = O(n)
$$

**Space.** Two scalar variables:

$$
S(n) = O(1)
$$

## Variants & follow-ups

- **Best Time II** ([11.8](best-time-to-buy-and-sell-stock-ii.md)): unlimited transactions, solved by summing all positive day-over-day differences.
- **Best Time III** ([11.17](best-time-to-buy-and-sell-stock-iii.md)): at most two transactions, solved by prefix/suffix partitioning using this single-transaction primitive.
- **With Cooldown** ([11.18](best-time-to-buy-and-sell-stock-with-cooldown.md)) and **With Transaction Fee** ([11.19](best-time-to-buy-and-sell-stock-with-transaction-fee.md)): state-machine generalizations.
- **Interview follow-up:** "Why is the running minimum sufficient?" For any fixed sell day, the optimal buy day is the minimum price among all preceding days. Tracking that prefix minimum captures every day's optimal trade in one pass, and taking the maximum over all sell days yields the global optimum.
