# 8.14 Online Stock Span

> **Source:** [`src/main/kotlin/stack/OnlineStockSpan.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/OnlineStockSpan.kt)
> **Pattern:** Monotonic stack of `(price, span)` · **Core page**

## The Problem

Design a data structure whose `next(price)` operation returns the number of **consecutive** previous days (including the current day) for which the stock price was less than or equal to the current day's price.

- Constraints: At most $10^4$ calls to `next`.

## Examples

```
Input:  operations = ["StockSpanner","next","next","next","next","next","next","next"]
        arguments  = [[], [100], [80], [60], [70], [60], [75], [85]]
Output: [null, 1, 1, 1, 2, 1, 4, 6]
Explanation:
  next(100) -> 1  ([100])
  next(80)  -> 1  ([80]; stopped by 100 > 80)
  next(60)  -> 1  ([60]; stopped by 80 > 60)
  next(70)  -> 2  ([60, 70]; stopped by 80 > 70)
  next(60)  -> 1  ([60]; stopped by 70 > 60)
  next(75)  -> 4  ([60, 70, 60, 75]; stopped by 80 > 75)
  next(85)  -> 6  ([80, 60, 70, 60, 75, 85]; stopped by 100 > 85)

Input:  operations = ["StockSpanner","next","next","next","next"]
        arguments  = [[], [10], [10], [20], [15]]
Output: [null, 1, 2, 3, 1]
Explanation:
  next(10) -> 1  ([10])
  next(10) -> 2  ([10, 10]; equal previous prices are included in the span)
  next(20) -> 3  ([10, 10, 20])
  next(15) -> 1  ([15]; stopped by 20 > 15)
```

<figure>
<img src="../figures/ch08_online_stock_span.svg" alt="Online Stock Span diagram"/>
</figure>

## Intuition: Pop Dominated Days and Absorb Their Spans

Consider the price stream `[100, 80, 60, 70, 60, 75, 85]`. When `70` arrives on day 4, it beats the preceding `60`, so `70` records a compressed span of `2` days (`(70, 2)`). Two days later, when `75` arrives after another `60`, it beats `(60, 1)` and then beats `(70, 2)`, immediately summing `1 + 1 + 2 = 4` days without ever revisiting the earlier `60` that `70` already absorbed. By contrast, appending every historical price to a list and scanning backward on each `next(price)` call requires up to $O(n)$ work per call ($O(n^2)$ total across $n$ monotonically non-decreasing prices) because it repeatedly re-inspects earlier low prices already dominated by an intermediate day.

A day's span equals `1` plus the spans of all immediately preceding days whose prices it equals or exceeds. Maintaining a stack of `(price, span)` pairs kept **strictly decreasing by price** compresses dominated runs into single entries: when a new price arrives, popping every top entry with `top.price <= price` and adding its span to the running total computes the exact span without revisiting individual dominated days:

```kotlin
data class Stock(var price: Int, var spanDays: Int)

fun next(price: Int): Int {
    var spanDays = 1

    while (stack.isNotEmpty() && stack.last().price <= price) {
        spanDays += stack.removeLast().spanDays      // absorbed days
    }

    stack.add(Stock(price, spanDays))
    return spanDays
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Once a day is popped by a higher or equal incoming price, its entire span is absorbed into the incoming entry's `spanDays`. Any future price high enough to beat the incoming day automatically beats every day inside its absorbed span, so popped entries never need to be revisited, yielding $O(1)$ amortized time per call.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The span definition counts consecutive days with price *less than or equal to* the current price, so the pop condition must use `<=` (`stack.last().price <= price`) rather than strict `<`. Using `<` leaves equal-price entries unpopped and undercounts spans whenever consecutive or nearby days share the same price.

</div>

Tracing the price stream `[100, 80, 60, 70, 60, 75, 85]` shows span absorption at each `next` call:

| Call | `price` | Popped `(price, span)` | Returned `spanDays` | Stack After Push |
|---|---|---|---|---|
| 1 | `100` | None | `1` | `[(100, 1)]` |
| 2 | `80` | None | `1` | `[(100, 1), (80, 1)]` |
| 3 | `60` | None | `1` | `[(100, 1), (80, 1), (60, 1)]` |
| 4 | `70` | `(60, 1)` | `2` | `[(100, 1), (80, 1), (70, 2)]` |
| 5 | `60` | None | `1` | `[(100, 1), (80, 1), (70, 2), (60, 1)]` |
| 6 | `75` | `(60, 1)`, `(70, 2)` | `4` | `[(100, 1), (80, 1), (75, 4)]` |
| 7 | `85` | `(75, 4)`, `(80, 1)` | `6` | `[(100, 1), (85, 6)]` |

This inverts the strict next-greater check in [8.3](daily-temperatures.md) while carrying compressed run lengths directly on the stack, illustrating the "discard dominated state" invariant from [8.0](pattern-primer.md).

## Approach 1: Backward Scan per Query ($O(n)$ per Call)

Store all historical prices and walk backward while prices remain less than or equal to the current price. This is correct but requires $O(n^2)$ total time across $n$ calls.

## Approach 2: Monotonic Stack With Span Accumulation (Reference Implementation, Optimal)

```kotlin
class OnlineStockSpan {
    data class Stock(var price: Int, var spanDays: Int)

    private val stack = mutableListOf<Stock>()

    /**
     * @param price today's price
     * @return      consecutive days with price <= today's
     */
    fun next(price: Int): Int {
        var spanDays = 1

        while (stack.isNotEmpty() && stack.last().price <= price) {
            spanDays += stack.removeLast().spanDays
        }

        stack.add(Stock(price, spanDays))
        return spanDays
    }
}
```

```java
import java.util.*;

public class OnlineStockSpan {
    private final Deque<int[]> stack = new ArrayDeque<>();   // {price, span}

    /**
     * @param price today's price
     * @return      consecutive days with price <= today's
     */
    public int next(int price) {
        int span = 1;

        while (!stack.isEmpty() && stack.peek()[0] <= price) {
            span += stack.pop()[1];
        }

        stack.push(new int[]{price, span});
        return span;
    }
}
```

```cpp
#include <stack>
#include <utility>

class OnlineStockSpan {
    std::stack<std::pair<int, int>> stack;    // {price, span}

public:
    /**
     * @param price today's price
     * @return      consecutive days with price <= today's
     */
    int next(int price) {
        int span = 1;

        while (!stack.empty() && stack.top().first <= price) {
            span += stack.top().second;
            stack.pop();
        }

        stack.push({price, span});
        return span;
    }
};
```

```python
class StockSpanner:
    def __init__(self):
        self.stack = []                 # (price, span)

    def next(self, price: int) -> int:
        span = 1

        while self.stack and self.stack[-1][0] <= price:
            span += self.stack.pop()[1]     # absorbed days
        self.stack.append((price, span))
        return span
```

```rust
struct StockSpanner {
    stack: Vec<(i32, i32)>, // (price, span)
}

impl StockSpanner {
    fn new() -> Self {
        Self { stack: Vec::new() }
    }

    /// @param price today's price
    /// @return      consecutive days with price <= today's
    fn next(&mut self, price: i32) -> i32 {
        let mut span = 1;

        while let Some(&(p, s)) = self.stack.last() {
            if p > price {
                break;
            }
            span += s; // absorbed days
            self.stack.pop();
        }
        self.stack.push((price, span));
        span
    }
}
```

## Dry Run

**Input:** `[100, 80, 60, 70, 60, 75, 85]`.

```
100: stack [].  span=1.  push (100,1).            -> 1
80:  top 100 > 80.  span=1.  push (80,1).         -> 1
60:  top 80 > 60.  span=1.  push (60,1).          -> 1
70:  top 60 <= 70: span=1+1=2, pop.  top 80 > 70 stop.  push (70,2).   -> 2
60:  top 70 > 60.  span=1.  push (60,1).          -> 1
75:  top 60 <= 75: span=2, pop.  top 70 <= 75: span=2+2=4, pop.  top 80 > 75 stop.  push (75,4).  -> 4
85:  top 75 <= 85: span=1+4=5, pop.  top 80 <= 85: span=5+1=6, pop.  push (85,6).        -> 6
```

Span absorption is illustrated at `75`: it pops `(60, 1)` and `(70, 2)`, producing a combined span of `1 + 1 + 2 = 4` that covers `60`, `70`, and the days previously absorbed by `70`. At the end of the sequence, the stack remains strictly decreasing as `[(100, 1), (85, 6)]`, with all dominated entries discarded.

## Complexity

**Time.** Amortized $O(1)$ per call:

$$
T = O(1) \text{ amortized}
$$

**Space.** The stack holds at most $n$ entries:

$$
S = O(n)
$$

## Variants and Follow-Ups

- **Daily Temperatures** ([8.3](daily-temperatures.md)): Uses the same monotonic stack with strict greater-than resolution rather than less-than-or-equal span absorption.
- **Largest Rectangle In Histogram** ([8.5](largest-rectangle-in-histogram.md)): Applies span accumulation to compute maximal rectangular areas.
- **Interview follow-up:** "Why is each `next` call amortized $O(1)$?" Each entry is pushed onto the stack once and popped at most once, so total pops never exceed total pushes across all calls. The cumulative work of the `while` loop is bounded by the total number of `next` calls rather than $n^2$, matching the amortization argument in [7.x](../ch07-heaps/pattern-primer.md).
