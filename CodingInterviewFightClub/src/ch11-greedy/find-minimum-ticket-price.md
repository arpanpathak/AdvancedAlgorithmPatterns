# 11.20 Find Minimum Ticket Price

> **Source**: [`src/main/kotlin/facebook/FindMinimumTicketPrice.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/facebook/FindMinimumTicketPrice.kt)
> **Pattern**: backward suffix-minimum sweep · **Core page**

## The Problem

Given two arrays `departure` and `returnPrices` of equal length $n$, a traveler departs on day $i$ at cost `departure[i]` and returns on day $j \ge i$ at cost `returnPrices[j]`. Return the minimum total round-trip cost $\min_{0 \le i \le j < n} (\text{departure}[i] + \text{returnPrices}[j])$.

- Constraints: both arrays have equal length $n \ge 1$; all costs are non-negative integers.

## Examples

```
Example 1:
Input:  departure = [1, 3, 2], returnPrices = [4, 1, 2]
Output: 2
Explanation:
  Valid round-trip pairs (i <= j) and their costs:
    i = 0: min return in [4, 1, 2] is 1 (day 1) -> 1 + 1 = 2.
    i = 1: min return in [1, 2]    is 1 (day 1) -> 3 + 1 = 4.
    i = 2: min return in [2]       is 2 (day 2) -> 2 + 2 = 4.
  The minimum total round-trip cost is 2.

Example 2:
Input:  departure = [5, 2, 4, 3], returnPrices = [1, 6, 3, 2]
Output: 4
Explanation:
  Although returnPrices[0] = 1 is the cheapest return ticket overall, day 0 cannot be
  paired with departure[1] = 2 because j >= i is required.
  - i = 0: 5 + min(1, 6, 3, 2) = 5 + 1 = 6.
  - i = 1: 2 + min(6, 3, 2)    = 2 + 2 = 4 (depart day 1, return day 3).
  - i = 2: 4 + min(3, 2)       = 4 + 2 = 6.
  - i = 3: 3 + min(2)          = 3 + 2 = 5.
  The minimum valid round-trip cost is 4.
```

<figure>
<img src="../figures/ch11_find_minimum_ticket_price.svg" alt="Find Minimum Ticket Price diagram"/>
</figure>

## Intuition: Pair Each Departure with the Suffix Minimum Return

Consider the example `departure = [1, 3, 2]` and `returnPrices = [4, 1, 2]`: departing on day `0` (cost `1`) and returning on day `1` (cost `1`) gives the optimal round-trip total of `2`. Now consider `departure = [5, 2, 4, 3]` and `returnPrices = [1, 6, 3, 2]`: the cheapest departure is `2` on day `1` and the cheapest return is `1` on day `0`, yet combining them is invalid because day `0` precedes day `1`. For departure day `1`, only return prices on days `1, 2, 3` (`[6, 3, 2]`) are eligible, and their minimum `2` produces the optimal valid total `2 + 2 = 4`.

Evaluating every valid pair of departure day $i$ and return day $j$ with $0 \le i \le j < n$ (where $n$ is the number of days) takes $O(n^2)$ time. Taking $\min(\text{departure}) + \min(\text{returnPrices})$ independently fails whenever the cheapest return ticket occurs strictly *before* the cheapest departure ticket, violating $j \ge i$.

Fixing the departure day $i$ factors the optimization into an outer choice over departure days and an inner minimum over eligible return days $j \ge i$:

$$
\min_{0 \le i \le j < n} \bigl(\text{departure}[i] + \text{returnPrices}[j]\bigr) = \min_{0 \le i < n} \Bigl(\text{departure}[i] + \min_{i \le j < n} \text{returnPrices}[j]\Bigr)
$$

In the algorithm, the inner minimum ranges over the suffix `[i, n - 1]`, so sweeping `i` backward from `n - 1` down to `0` extends that eligible suffix by one day per step: a single scalar `minReturnPrice` absorbs `returnPrices[i]` in $O(1)$ time and immediately updates `minCost` with `departure[i] + minReturnPrice`, removing the inner loop entirely.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sweep backward from `n - 1` down to `0`, updating `minReturnPrice = min(minReturnPrice, returnPrices[i])` before evaluating `departure[i] + minReturnPrice`. At every index `i`, `minReturnPrice` equals the minimum return cost over the exact eligible suffix `[i, n - 1]`, eliminating the inner loop.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Update `minReturnPrice` *before* computing `departure[i] + minReturnPrice`. Doing so both permits same-day round trips ($j = i$) and prevents signed integer overflow from adding `departure[i]` to the initial `Int.MAX_VALUE` sentinel on the first iteration (`i = n - 1`). Under a strict-inequality variant ($j > i$), the update order must be reversed and `i = n - 1` must be skipped when updating `minCost`.

</div>

Tracing `departure = [5, 2, 4, 3]` and `returnPrices = [1, 6, 3, 2]` shows how the backward sweep excludes the ineligible return cost `1` at day `0` from departure day `1`:

| Index `i` | `departure[i]` | `returnPrices[i]` | Suffix `minReturnPrice` | Candidate `dep + minRet` | Running `minCost` |
| --- | --- | --- | --- | --- | --- |
| 3 | 3 | 2 | 2 | $3 + 2 = 5$ | 5 |
| 2 | 4 | 3 | $\min(2, 3) = 2$ | $4 + 2 = 6$ | 5 |
| 1 | 2 | 6 | $\min(2, 6) = 2$ | $2 + 2 = 4$ | 4 |
| 0 | 5 | 1 | $\min(2, 1) = 1$ | $5 + 1 = 6$ | **4** |

For any fixed departure day $i$, the optimal return cost is $\min_{j \ge i} \text{returnPrices}[j]$, the minimum value in the suffix starting at $i$. Sweeping backward from $n - 1$ down to $0$ maintains `minReturnPrice` as that suffix minimum in $O(1)$ per step, so each departure day's optimal round-trip cost is evaluated directly as `departure[i] + minReturnPrice`:

```kotlin
var minReturnPrice = Int.MAX_VALUE
var minCost = Int.MAX_VALUE

for (i in n - 1 downTo 0) {
    minReturnPrice = minOf(minReturnPrice, returnPrices[i])     // suffix min
    minCost = minOf(minCost, departure[i] + minReturnPrice)     // this departure + best return
}
return minCost
```

**Why sweep backward?** The return day must satisfy $j \ge i$, so the eligible return prices for day $i$ form the suffix `returnPrices[i..n-1]`, rather than the entire array. Walking backward builds this suffix incrementally so that at index $i$, `minReturnPrice` reflects the exact set of valid return days.

**Why a single scalar suffices.** The optimization decomposes cleanly: once the departure day $i$ is fixed, the best return depends only on the suffix minimum from $i$ onward. No auxiliary table is needed beyond the running minimum, mirroring the running-extreme sweep of [11.16](best-time-to-buy-and-sell-stock.md) in reverse.

## Approach 1: Nested Suffix Scan ($O(n^2)$)

For each departure day $i$, scanning all $j \ge i$ to find the minimum return price is correct but runs in quadratic time.

## Approach 2: Backward Suffix-Minimum Sweep (Optimal)

```kotlin
class FindMinimumTicketPrice {
    /**
     * @param departure    departure costs by day
     * @param returnPrices return costs by day
     * @return             minimum total trip cost
     */
    fun findMinimumTicketCost(departure: IntArray, returnPrices: IntArray): Int {
        val n = returnPrices.size
        var minReturnPrice = Int.MAX_VALUE
        var minCost = Int.MAX_VALUE

        for (i in n - 1 downTo 0) {
            minReturnPrice = minOf(minReturnPrice, returnPrices[i])
            minCost = minOf(minCost, departure[i] + minReturnPrice)
        }
        return minCost
    }
}
```

```java
public class FindMinimumTicketPrice {
    /**
     * @param departure    departure costs by day
     * @param returnPrices return costs by day
     * @return             minimum total trip cost
     */
    public int findMinimumTicketCost(int[] departure, int[] returnPrices) {
        int minReturn = Integer.MAX_VALUE, minCost = Integer.MAX_VALUE;

        for (int i = returnPrices.length - 1; i >= 0; i--) {
            minReturn = Math.min(minReturn, returnPrices[i]);
            minCost = Math.min(minCost, departure[i] + minReturn);
        }

        return minCost;
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <climits>

class FindMinimumTicketPrice {
public:
    /**
     * @param departure    departure costs by day
     * @param returnPrices return costs by day
     * @return             minimum total trip cost
     */
    int findMinimumTicketCost(std::vector<int>& departure, std::vector<int>& returnPrices) {
        int minReturn = INT_MAX, minCost = INT_MAX;

        for (int i = returnPrices.size() - 1; i >= 0; i--) {
            minReturn = std::min(minReturn, returnPrices[i]);
            minCost = std::min(minCost, departure[i] + minReturn);
        }

        return minCost;
    }
};
```

```python
def find_minimum_ticket_cost(departure: list[int], return_prices: list[int]) -> int:
    """
    @param departure:     departure costs by day
    @param return_prices: return costs by day
    @return:              minimum total trip cost
    """
    min_return = float("inf")
    min_cost = float("inf")

    for i in range(len(return_prices) - 1, -1, -1):
        min_return = min(min_return, return_prices[i])
        min_cost = min(min_cost, departure[i] + min_return)

    return min_cost
```

```rust
impl Solution {
    /// @param departure     departure costs by day
    /// @param return_prices return costs by day
    /// @return              minimum total trip cost
    pub fn find_minimum_ticket_cost(departure: Vec<i32>, return_prices: Vec<i32>) -> i32 {
        let mut min_return = i32::MAX;
        let mut min_cost = i32::MAX;

        for (&dep, &ret) in departure.iter().zip(&return_prices).rev() {
            min_return = min_return.min(ret);
            min_cost = min_cost.min(dep + min_return);
        }

        min_cost
    }
}
```

## Dry Run

**Input:** `departure = [1, 3, 2]`, `returnPrices = [4, 1, 2]`.

```
i = 2: minReturn = 2,          minCost = 2 + 2 = 4
i = 1: minReturn = min(2, 1) = 1, minCost = min(4, 3 + 1) = 4
i = 0: minReturn = min(1, 4) = 1, minCost = min(4, 1 + 1) = 2

Output: 2  (depart on day 0 at cost 1, return on day 1 at cost 1)
```

At `i = 0`, `minReturn = 1` represents the lowest return price from day `0` onward, which is eligible for departure day `0`. Any cheaper return occurring strictly before a departure day is excluded automatically by the backward suffix invariant.

## Complexity

**Time.** One backward linear pass over the $n$ days:

$$
T(n) = O(n)
$$

**Space.** Two scalar variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Best Time To Buy And Sell Stock** ([11.16](best-time-to-buy-and-sell-stock.md)): the forward dual of this pattern, tracking a running prefix minimum under a buy-before-sell constraint.
- **Interview follow-up:** "Why does the suffix minimum work while the global minimum does not?" The return day must be greater than or equal to the departure day, so a cheaper return earlier in the schedule is ineligible. At each index $i$, the backward sweep's `minReturn` equals the minimum over the exact eligible suffix `returnPrices[i..]`.
