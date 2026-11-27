# 11.17 Best Time To Buy And Sell Stock III

> **Source:** [`src/main/kotlin/stock_market/dp/BestTimeToBuyAndSellStock_III.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stock_market/dp/BestTimeToBuyAndSellStock_III.kt) (canonical implementation below)
> **Pattern:** two-pass partition or 4-state machine · **Core page**

## The Problem

Given a 0-indexed integer array `prices` where `prices[i]` is the stock price on day `i`, compute the **maximum total profit** achievable with **at most two** buy-sell transactions. Transactions may not overlap: at most one share can be held at any time, so the first share must be sold before the second share is purchased. If no profitable transaction exists, return `0`.

- Constraints: $1 \le n \le 10^5$; $0 \le \text{prices}[i] \le 10^5$.

## Examples

```
Example 1:
Input:  prices = [3, 3, 5, 0, 0, 3, 1, 4]
Output: 6
Explanation:
  Transaction 1: Buy on day 0 (price = 3) and sell on day 2 (price = 5): profit = 5 - 3 = 2.
  Transaction 2: Buy on day 3 (price = 0) and sell on day 7 (price = 4): profit = 4 - 0 = 4.
  Total profit = 2 + 4 = 6. (Buying at 0 on day 3 and selling at 3 on day 5, then buying at 1
  on day 6 and selling at 4 on day 7 also yields 3 + 3 = 6.)

Example 2:
Input:  prices = [1, 2, 3, 4, 5]
Output: 4
Explanation:
  Prices increase monotonically, so a single transaction buying on day 0 (price = 1) and
  selling on day 4 (price = 5) achieves profit 5 - 1 = 4. Splitting into two trades cannot
  exceed 4 because the total rise across the array is 4.
```

<figure>
<img src="../figures/ch11_best_time_to_buy_and_sell_stock_iii.svg" alt="Best Time To Buy And Sell Stock III diagram"/>
</figure>

## Intuition: partition at a split day into prefix profit plus suffix profit

On `prices = [3, 3, 5, 0, 0, 3, 1, 4]`, the optimal schedule buys at `3` and sells at `5` on days `0..2` (profit `2`), then buys at `0` and sells at `4` on days `3..7` (profit `4`), for a total of `6`. Cutting the timeline at day `2` separates the array into a left prefix `[3, 3, 5]` (best single trade `2`) and a right suffix `[5, 0, 0, 3, 1, 4]` (best single trade `4`). Because two valid transactions cannot overlap, every valid two-trade schedule has some **partition day** `i` where the first trade finishes on or before day `i` and the second begins on or after day `i`.

Let $n$ denote the number of days in `prices`, and let $(b_1, s_1)$ and $(b_2, s_2)$ denote the buy and sell days of the first and second transactions satisfying $0 \le b_1 < s_1 \le b_2 < s_2 < n$. Enumerating all valid quadruples $(b_1, s_1, b_2, s_2)$ costs $O(n^4)$ time. Even fixing a split day `i` and running the single-transaction scan from [11.16](best-time-to-buy-and-sell-stock.md) independently on `prices[0..i]` and `prices[i..n-1]` requires $O(n)$ work per split, resulting in $O(n^2)$ total time, which exceeds the budget for $n \le 10^5$.

Precomputing two monotonic prefix and suffix tables eliminates the redundant scans across all candidate split days $i$ ($0 \le i < n$):

- `left[i]` stores the maximum single-transaction profit achievable inside the prefix `prices[0..i]`, computed left to right using a running minimum `minPrice`.
- `right[i]` stores the maximum single-transaction profit achievable inside the suffix `prices[i..n-1]`, computed right to left using a running maximum `maxPrice`.

Evaluating every candidate split day $i$ yields the global optimum:

$$
\max_{0 \le i < n} \bigl(\text{left}[i] + \text{right}[i]\bigr)
$$

In the algorithm, the forward pass fills `left` by updating `minPrice` and taking `maxOf(left[i - 1], prices[i] - minPrice)`, the backward pass fills `right` by updating `maxPrice` and taking `maxOf(right[i + 1], maxPrice - prices[i])`, and a final linear sweep picks the largest combined profit `left[i] + right[i]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Non-overlapping two-transaction schedules decompose cleanly around a separating index $i$: precomputing the prefix optimum `left[i]` (forward running minimum) and suffix optimum `right[i]` (backward running maximum) factors an $O(n^2)$ split search into three $O(n)$ linear passes.

</div>

The state-progression table below traces `prices = [3, 3, 5, 0, 0, 3, 1, 4]`, showing how the forward prefix pass and backward suffix pass combine at every candidate split day `i`:

| Split `i` | `prices[i]` | Prefix `minPrice` | `left[i]` | Suffix `maxPrice` | `right[i]` | `left[i] + right[i]` |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 3 | 3 | 0 | 5 | 4 | 4 |
| 1 | 3 | 3 | 0 | 5 | 4 | 4 |
| 2 | 5 | 3 | 2 | 5 | 4 | 6 |
| 3 | 0 | 0 | 2 | 4 | 4 | 6 |
| 4 | 0 | 0 | 2 | 4 | 4 | 6 |
| 5 | 3 | 0 | 3 | 4 | 3 | 6 |
| 6 | 1 | 0 | 3 | 4 | 3 | 6 |
| 7 | 4 | 0 | 4 | 4 | 0 | 4 |

<div class="callout warn">
<span class="label">Watch out</span>

Summing `left[i] + right[i]` permits the first trade to sell on day `i` and the second trade to buy on day `i`. This boundary reuse is algebraically equivalent to merging both trades into a single transaction and therefore never violates the at-most-two-transactions constraint. Additionally, guarding `n < 2` is essential before allocating `left` and `right` so that indexing `prices[0]` and `prices[n - 1]` cannot fail on empty or single-element arrays.

</div>

```kotlin
val left = IntArray(n)        // best single trade in [0..i]
var minPrice = prices[0]
for (i in 1 until n) {
    minPrice = minOf(minPrice, prices[i])
    left[i] = maxOf(left[i - 1], prices[i] - minPrice)
}

val right = IntArray(n)       // best single trade in [i..n-1]
var maxPrice = prices[n - 1]
for (i in n - 2 downTo 0) {
    maxPrice = maxOf(maxPrice, prices[i])
    right[i] = maxOf(right[i + 1], maxPrice - prices[i])
}

return (0 until n).maxOf { left[it] + right[it] }
```

**Why partitioning is exact:** Any pair of non-overlapping transactions has a separating boundary `i`. Precomputing `left` and `right` reduces evaluating each candidate boundary to $O(1)$ time, and maximizing over all `n` boundaries evaluates the entire feasible space. This applies the single-transaction algorithm from [11.16](best-time-to-buy-and-sell-stock.md) twice in opposite directions.

**Handling at most two transactions:** A single-transaction optimum (or zero-transaction optimum) is automatically covered by boundaries where one side contributes `0` (for example, `i = 0` or `i = n - 1`).

## Approach 1: Prefix-suffix partition arrays (canonical, optimal)

```kotlin
class BestTimeToBuyAndSellStock_III {
    /**
     * @param prices daily prices
     * @return      max profit with at most two transactions
     */
    fun maxProfit(prices: IntArray): Int {
        val n = prices.size
        if (n < 2) return 0

        val left = IntArray(n)
        var minPrice = prices[0]
        for (i in 1 until n) {
            minPrice = minOf(minPrice, prices[i])
            left[i] = maxOf(left[i - 1], prices[i] - minPrice)
        }

        val right = IntArray(n)
        var maxPrice = prices[n - 1]
        for (i in n - 2 downTo 0) {
            maxPrice = maxOf(maxPrice, prices[i])
            right[i] = maxOf(right[i + 1], maxPrice - prices[i])
        }

        var best = 0
        for (i in 0 until n) best = maxOf(best, left[i] + right[i])
        return best
    }
}
```

```java
public class BestTimeToBuyAndSellStockIII {
    /**
     * @param prices daily prices
     * @return      max profit with at most two transactions
     */
    public int maxProfit(int[] prices) {
        int n = prices.length;
        if (n < 2) return 0;

        int[] left = new int[n];
        int min = prices[0];

        for (int i = 1; i < n; i++) {
            min = Math.min(min, prices[i]);
            left[i] = Math.max(left[i - 1], prices[i] - min);
        }

        int[] right = new int[n];
        int max = prices[n - 1];

        for (int i = n - 2; i >= 0; i--) {
            max = Math.max(max, prices[i]);
            right[i] = Math.max(right[i + 1], max - prices[i]);
        }

        int best = 0;

        for (int i = 0; i < n; i++) best = Math.max(best, left[i] + right[i]);
        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class BestTimeToBuyAndSellStockIII {
public:
    /**
     * @param prices daily prices
     * @return      max profit with at most two transactions
     */
    int maxProfit(std::vector<int>& prices) {
        int n = prices.size();
        if (n < 2) return 0;

        std::vector<int> left(n), right(n);
        int min = prices[0];

        for (int i = 1; i < n; i++) {
            min = std::min(min, prices[i]);
            left[i] = std::max(left[i - 1], prices[i] - min);
        }

        int max = prices[n - 1];

        for (int i = n - 2; i >= 0; i--) {
            max = std::max(max, prices[i]);
            right[i] = std::max(right[i + 1], max - prices[i]);
        }

        int best = 0;

        for (int i = 0; i < n; i++) best = std::max(best, left[i] + right[i]);
        return best;
    }
};
```

```python
def max_profit(prices: list[int]) -> int:
    """
    @param prices: daily prices
    @return:       max profit with at most two transactions
    """
    n = len(prices)
    if n < 2:
        return 0

    left = [0] * n
    min_price = prices[0]

    for i in range(1, n):
        min_price = min(min_price, prices[i])
        left[i] = max(left[i - 1], prices[i] - min_price)

    right = [0] * n
    max_price = prices[-1]

    for i in range(n - 2, -1, -1):
        max_price = max(max_price, prices[i])
        right[i] = max(right[i + 1], max_price - prices[i])

    return max(left[i] + right[i] for i in range(n))
```

```rust
impl Solution {
    /// @param prices daily prices
    /// @return      max profit with at most two transactions
    pub fn max_profit(prices: Vec<i32>) -> i32 {
        let n = prices.len();
        if n < 2 {
            return 0;
        }

        let mut left = vec![0; n];
        let mut min_price = prices[0];

        for i in 1..n {
            min_price = min_price.min(prices[i]);
            left[i] = left[i - 1].max(prices[i] - min_price);
        }

        let mut right = vec![0; n];
        let mut max_price = prices[n - 1];

        for i in (0..n - 1).rev() {
            max_price = max_price.max(prices[i]);
            right[i] = right[i + 1].max(max_price - prices[i]);
        }

        left.iter().zip(&right).map(|(l, r)| l + r).max().unwrap_or(0)
    }
}
```

## Dry run

**Input:** `prices = [3,3,5,0,0,3,1,4]`.

```
left:  [0,0,2,2,2,3,3,4]   (best single trade in prefixes)
right: [4,4,4,4,4,3,3,0]   (best single trade in suffixes)
sums:  4,4,6,6,6,6,6,4  -> max 6 ✓

(2 transactions: 3->5 (profit 2) on days 0-2, 0->4 (profit 4) on days 3-7 -- cut at day 2)
```

## Complexity

**Time.** Three linear passes over the $n$ daily prices:

$$
T(n) = O(n)
$$

**Space.** Two auxiliary arrays of length $n$ (reducible to $O(1)$ using the 4-state machine):

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **Best Time I** ([11.16](best-time-to-buy-and-sell-stock.md)): single transaction, corresponding to one `left[]` pass.
- **Best Time With Cooldown** ([11.18](best-time-to-buy-and-sell-stock-with-cooldown.md)): state-machine and memoized dynamic programming generalization.
- **Interview follow-up:** "What is the $O(1)$-space alternative?" A 4-state machine tracks `buy1`, `sell1`, `buy2`, and `sell2` per day using `buy2 = max(buy2, sell1 - price)` and `sell2 = max(sell2, buy2 + price)`. Both formulations produce identical results; the prefix-suffix partition makes the non-overlapping structure explicit, while the 4-state machine eliminates the auxiliary arrays.
