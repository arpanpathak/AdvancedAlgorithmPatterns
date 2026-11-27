# 2.5 Unbounded Knapsack

> **Source:** [`src/main/kotlin/dynamic_programming/UnboundedKnapsack.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/UnboundedKnapsack.kt)
> **Pattern:** capacity-state DP (forward pass) · **Variant page: loop-direction contrast**

## The Problem

Given `n` item types, where item type $i$ has a positive integer weight `weights[i]` and integer value `values[i]`, together with a knapsack of integer `capacity`, select a multiset of items whose total weight is at most `capacity` while maximizing total value. Unlike the 0/1 Knapsack formulation ([2.4](zero-one-knapsack.md)), each item type has unlimited supply and may be selected **any number of times** (zero, one, or more).

- Constraints: $1 \le n \le 100$; $0 \le \text{capacity} \le 10^4$; $\text{weights}[i] \ge 1$.

## Examples

```
Example 1
Input:  items = [(w=5, v=10), (w=10, v=30), (w=15, v=20)], capacity = 100
Output: 300
Explanation:
  Take item 2 (w=10, v=30) ten times for total weight 10 * 10 = 100
  and total value 10 * 30 = 300.

Example 2
Input:  items = [(w=1, v=1), (w=50, v=30)], capacity = 100
Output: 100
Explanation:
  Taking item 1 one hundred times yields value 100 * 1 = 100 (weight 100),
  which beats taking item 2 twice (value 2 * 30 = 60, weight 100).
```

<figure>
<img src="../figures/ch02_unbounded_knapsack.svg" alt="Unbounded Knapsack diagram"/>
</figure>

## Intuition: ascending instead of descending capacity iteration

Consider the first example, `items = [(w=5, v=10), (w=10, v=30), (w=15, v=20)]` with `capacity = 100`. Because each item may be reused without limit, packing ten copies of item 2 (`w = 10, v = 30`) fills the knapsack to weight `100` for value `300`. Notice how that solution builds incrementally across smaller capacities: once capacity `10` reaches value `30` (one copy of item 2), capacity `20` stacks a second copy on top of capacity `10` to reach `60`, capacity `30` stacks a third copy on top of capacity `20` to reach `90`, and the chain continues up to `300` at capacity `100`. Allowing each capacity cell to read an already-updated smaller capacity during the same item pass is the mechanism that turns 0/1 Knapsack into Unbounded Knapsack.

### Why Exhaustive Search and Greedy Selection Fail

Let $n$ denote the number of distinct item types, $W$ denote the knapsack `capacity`, and $w_i$ and $v_i$ denote the weight and value of item $i$. Because each item $i$ can be selected any integer copy count $k_i$ from $0$ up to $\lfloor W / w_i \rfloor$, enumerating all valid multiplicity vectors $(k_1, \dots, k_n)$ requires $\prod_{i=1}^n (\lfloor W / w_i \rfloor + 1)$ combinations in the worst case, which grows exponentially in $n$.

Greedy selection by maximum value-to-weight density $v_i / w_i$ also fails under integer weights because indivisible items can leave unused slack. Consider `items = [(w=6, v=30), (w=5, v=24)]` with `capacity = 10`. Item 1 has density $5.0$, which exceeds item 2's density of $4.8$. Greedy selection picks one copy of item 1 for value $30$, leaving $4$ units of capacity that cannot fit either item. Taking two copies of item 2 fills the capacity completely and achieves value $48$.

### Optimal Substructure and the Forward-Scan Invariant

In the full 2-D formulation, let $i$ ($1 \le i \le n$) index the prefix of the first $i$ item types, let $c$ ($0 \le c \le W$) denote the current weight capacity, and let $dp[i][c]$ denote the maximum value achievable using unlimited copies of the first $i$ items within capacity $c$. At item $i$ (with weight $w_i \le c$ and value $v_i$), skipping it reads row $i - 1$, whereas taking one copy of it leaves item $i$ still available for further selection, so the take branch reads **row $i$ itself** at capacity $c - w_i$:

$$
dp[i][c] = \max\!\big(\underset{\text{skip } i}{\underbrace{dp[i-1][c]}}, \underset{\text{take } i \text{ (reusable)}}{\underbrace{dp[i][c - w_i] + v_i}}\big)
$$

In table terms, cell `dp[i][c]` either copies the value directly above it (`dp[i - 1][c]`) or adds `v_i` to an already computed cell to its left on the *same* row (`dp[i][c - w_i]`), enabling arbitrary reuse of item $i$.

Collapsing the table into a single rolling array `dp[c]` (for capacity $c$) and writing $(w, v)$ for the current item's weight and value yields the 1-D compressed recurrences for 0/1 and unbounded knapsack side by side:

$$
\text{0/1: } dp[c] = \max(dp[c],\; dp[c - w] + v) \quad \text{with } c \text{ descending}
$$

$$
\text{unbounded: } dp[c] = \max(dp[c],\; dp[c - w] + v) \quad \text{with } c \text{ ascending}
$$

The update equation is identical; *only* the loop direction changes, which controls whether `dp[c - w]` holds the previous item's row or the current item's already-updated row:

- **Descending iteration** ensures `dp[c - w]` has not yet been updated by the current item, so it reflects row $i - 1$ (previous items only). The current item can appear **at most once** in any selection (0/1 semantics).
- **Ascending iteration** allows `dp[c - w]` to already reflect row $i$ (one or more copies of the current item) because `c - w < c` was updated earlier in the same loop. The current item can appear **multiple times** (unbounded semantics).

<div class="callout keyidea">
<span class="label">Key idea</span>
Reversing the 1-D capacity sweep from descending to ascending transforms the transition dependency from <code>dp[i - 1][c - w]</code> to <code>dp[i][c - w]</code>. A single forward pass encodes arbitrary item multiplicity in <code>O(nW)</code> time, avoiding an explicit inner loop over copy counts <code>k = 1, 2, ..., floor(c / w)</code> that would degrade time complexity to <code>O(nW^2)</code>.
</div>

In the unbounded loop, when computing `dp[15]` for an item of weight $5$, the value `dp[10]` read during the transition may already incorporate two copies of that item, so `dp[15]` can incorporate three copies. The forward pass propagates repeated reuse of each item across the entire capacity axis in one linear sweep.

### State Progression Table

For `items = [(w=5, v=10), (w=10, v=30), (w=15, v=20)]` and `capacity = 30`, the rolling array evolves across multiples of 5 as follows:

| Pass | Item `(w, v)` | `dp[0]` | `dp[5]` | `dp[10]` | `dp[15]` | `dp[20]` | `dp[25]` | `dp[30]` | Multiplicity Effect |
|---|---|---|---|---|---|---|---|---|---|
| Init | none | 0 | 0 | 0 | 0 | 0 | 0 | 0 | Base state |
| Pass 1 | `(5, 10)` | 0 | **10** | **20** | **30** | **40** | **50** | **60** | Stacks 1 to 6 copies of item 1 |
| Pass 2 | `(10, 30)` | 0 | 10 | **30** | **40** | **60** | **70** | **90** | `dp[30]` reads updated `dp[20]=60` (3 copies) |
| Pass 3 | `(15, 20)` | 0 | 10 | 30 | 40 | 60 | 70 | 90 | `dp[c-15]+20` never beats existing values |

<div class="callout warn">
<span class="label">Boundary Condition</span>
Every item weight must be strictly positive (<code>w &gt;= 1</code>); a zero-weight item with positive value would yield an unbounded (infinite) maximum and cause an infinite loop or repeated self-accumulation if not filtered. Starting the ascending loop at <code>c = w</code> prevents out-of-bounds reads at <code>dp[c - w]</code> and automatically ignores any item heavier than <code>capacity</code>.
</div>

## Approach: forward-pass capacity DP (optimal)

```kotlin
/**
 * @param items    each item has a weight and a value; items can be reused any number of times
 * @param capacity the total weight the knapsack can carry
 * @return         the maximum total value achievable with total weight <= capacity
 */
fun unboundedKnapsack(items: List<Item>, capacity: Int): Int {
    val dp = IntArray(capacity + 1)

    items.forEach { (w, v) ->
        // ASCENDING: dp[c - w] was already updated by the CURRENT item earlier in this loop,
        // so the item can "stack" on itself -> unlimited copies allowed.
        for (c in w..capacity) {
            dp[c] = maxOf(dp[c], dp[c - w] + v)
        }
    }
    return dp[capacity]
}
```

```java
public class UnboundedKnapsack {
    /**
     * @param weights  the weight of each item
     * @param values   the value of each item
     * @param capacity the total weight the knapsack can carry
     * @return         the maximum total value achievable with total weight <= capacity
     */
    public int unboundedKnapsack(int[] weights, int[] values, int capacity) {
        int[] dp = new int[capacity + 1];

        for (int i = 0; i < weights.length; i++) {
            for (int c = weights[i]; c <= capacity; c++) {   // ascending = unbounded semantics
                dp[c] = Math.max(dp[c], dp[c - weights[i]] + values[i]);
            }
        }

        return dp[capacity];
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class UnboundedKnapsack {
public:
    /**
     * @param weights  the weight of each item
     * @param values   the value of each item
     * @param capacity the total weight the knapsack can carry
     * @return         the maximum total value achievable with total weight <= capacity
     */
    int unboundedKnapsack(const std::vector<int>& weights, const std::vector<int>& values, int capacity) {
        std::vector<int> dp(capacity + 1, 0);

        for (int i = 0; i < (int)weights.size(); i++) {
            for (int c = weights[i]; c <= capacity; c++) {   // ascending = unbounded semantics
                dp[c] = std::max(dp[c], dp[c - weights[i]] + values[i]);
            }
        }

        return dp[capacity];
    }
};
```

```python
def unbounded_knapsack(weights: list[int], values: list[int], capacity: int) -> int:
    """
    @param weights:  the weight of each item
    @param values:   the value of each item
    @param capacity: the total weight the knapsack can carry
    @return:         the maximum total value achievable with total weight <= capacity
    """
    dp = [0] * (capacity + 1)

    for w, v in zip(weights, values):
        for c in range(w, capacity + 1):       # ascending = unbounded semantics
            dp[c] = max(dp[c], dp[c - w] + v)

    return dp[capacity]
```

```rust
impl Solution {
    /// @param weights  the weight of each item
    /// @param values   the value of each item
    /// @param capacity the total weight the knapsack can carry
    /// @return         the maximum total value achievable with total weight <= capacity
    pub fn unbounded_knapsack(weights: Vec<i32>, values: Vec<i32>, capacity: i32) -> i32 {
        let cap = capacity as usize;
        let mut dp = vec![0i32; cap + 1];

        for (&w, &v) in weights.iter().zip(&values) {
            let w = w as usize;

            for c in w..=cap { // ascending = unbounded semantics
                dp[c] = dp[c].max(dp[c - w] + v);
            }
        }
        dp[cap]
    }
}
```

## Dry run: tracing repeated item reuse

**Input:** `weights = [5, 10, 15]`, `values = [10, 30, 20]`, `capacity = 30`.

Trace item 2 (`w = 10, v = 30`) in ascending capacity order:

```
dp before item2: capacity 0..30  ->  all from item1 (w=5,v=10): dp = [0,0,0,0,0,10,10,10,10,10,20,20,...]
c=10: dp[10] = max(20, dp[0]+30 = 30)                 = 30
c=15: dp[15] = max(10, dp[5]+30 = 10+30 = 40)         = 40
c=20: dp[20] = max(20, dp[10]+30 = 30+30 = 60)        = 60   <- two copies of item2
c=25: dp[25] = max(10, dp[15]+30 = 40+30 = 70)        = 70   <- two copies of item2 + one copy of item1
c=30: dp[30] = max(20, dp[20]+30 = 60+30 = 90)        = 90   <- three copies: 30+30+30
```

The entry `dp[20]` read at `c = 30` already contains two copies of item 2 because it was updated earlier in the same loop at `c = 20`. In the 0/1 descending variant, `dp[20]` would still hold the value from item 1 only, preventing reuse of item 2.

After processing all items, `dp[30] = 90` (three copies of item 2). For `capacity = 100`, `dp[100] = 300` (ten copies), matching the example.

## Complexity

Let $n$ denote the number of distinct item types and $W$ denote the knapsack `capacity`.

**Time.** One pass over capacity per item, identical to 0/1 Knapsack:

$$
T(n, W) = O(nW)
$$

The outer loop iterates over all $n$ items and the inner ascending loop visits at most $W$ capacities per item, performing $O(1)$ work per cell update.

**Space.** Storing the single rolling `dp` array of length $W + 1$ requires $O(W)$ auxiliary space.

## Variants and follow-ups

- **0/1 Knapsack** ([2.4](zero-one-knapsack.md)): the single-use counterpart; the contrast in capacity loop direction is the defining structural difference between the two formulations.
- **Coin Change** ([`src/main/kotlin/array/dp/CoinChange.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/CoinChange.kt)): unbounded knapsack minimizing coin count to reach an exact target sum.
- **Coin Change II** ([`src/main/kotlin/array/dp/CoinChange_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/CoinChange_II.kt)): the counting variant (`dp[c] += dp[c - coin]`) using the same ascending loop.
- **Follow-up question:** "How is the problem solved when each item $i$ has an upper bound of $K_i$ copies?" This is the *bounded* knapsack problem. Binary-splitting $K_i$ into $O(\log K_i)$ power-of-two bundles reduces it to 0/1 Knapsack in $O(nW \log K)$ time.
