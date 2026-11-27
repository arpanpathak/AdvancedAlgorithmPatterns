# 2.4 0/1 Knapsack

> **Source:** [`src/main/kotlin/dynamic_programming/01Knapsack.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/01Knapsack.kt)
> **Pattern:** capacity-state DP · **Core page: foundational knapsack recurrence**

## The Problem

Given `n` items, each with an integer `weight` and `value`, and a knapsack of integer `capacity`, select a subset of items whose total weight is at most `capacity` while maximizing total value. The "0/1" constraint specifies that each item is **either selected whole or omitted**, with neither fractional selection nor repetition permitted.

- Constraints: $n \le 100$ and `capacity` up to approximately $10^4$, so that the DP table fits within memory bounds.

## Examples

```
Example 1
Input:  items = [(w=10, v=60), (w=20, v=100), (w=30, v=120)], capacity = 50
Output: 220
Explanation:
  Taking items 2 and 3 uses weight 20 + 30 = 50 <= 50 and achieves value
  100 + 120 = 220. Taking items 1 and 3 gives 60 + 120 = 180 (weight 40),
  and taking items 1 and 2 gives 60 + 100 = 160 (weight 30), so 220 is optimal.

Example 2
Input:  items = [(w=4, v=10), (w=3, v=7), (w=2, v=5)], capacity = 5
Output: 12
Explanation:
  Taking items 2 and 3 uses weight 3 + 2 = 5 <= 5 for total value 7 + 5 = 12.
  Taking item 1 alone yields value 10 with remaining capacity 1, which cannot
  fit any other item, so 12 is optimal.
```

<figure>
<img src="../figures/ch02_zero_one_knapsack.svg" alt="0/1 Knapsack diagram"/>
</figure>

## Intuition: the binary take-or-skip decision

Consider the example `items = [(w=10, v=60), (w=20, v=100), (w=30, v=120)]` with `capacity = 50`. When deciding what to do with item 3 (`w = 30, v = 120`), there are two mutually exclusive choices: skip item 3 and keep the best total value already achievable from items 1 and 2 within capacity `50` (`60 + 100 = 160`), or take item 3 to earn `120` and add the best value achievable from items 1 and 2 in the remaining `50 - 30 = 20` units of capacity (`100`), reaching `120 + 100 = 220`. Because every item poses this exact take-or-skip fork, tracking the best value for each prefix of items and each capacity budget captures every possible combination without enumerating subsets.

### Why Exhaustive Search and Greedy Selection Fail

Exhaustive enumeration inspects every subset of the $n$ items, requiring $\Theta(2^n)$ evaluations. At $n = 100$, the search space exceeds $10^{30}$ subsets and is computationally infeasible.

A natural alternative is a greedy heuristic that sorts items by value-to-weight ratio $v_i / w_i$ (the exact strategy that solves the fractional knapsack problem). Under the 0/1 integrality constraint, greedy selection fails because choosing a high-density item can leave unusable residual capacity. Consider the first example, `items = [(w=10, v=60), (w=20, v=100), (w=30, v=120)]` with `capacity = 50`. The value densities are $6.0$, $5.0$, and $4.0$. Greedy selection takes item 1 ($w = 10, v = 60$) and item 2 ($w = 20, v = 100$), leaving $20$ units of capacity that cannot accommodate item 3, for a total value of $160$. The optimal 0/1 solution omits the highest-density item 1 and selects items 2 and 3, achieving value $220$.

### Optimal Substructure and Minimal Sufficient State

When items are processed sequentially, decisions made on the first $i$ items affect the remaining items $i + 1, \dots, n$ exclusively through the remaining capacity $c$. Two distinct subsets of the first $i$ items that consume the same weight are indistinguishable to future items, so only the maximum achievable value needs to be retained for each `(i, c)` pair.

Let $n$ be the total number of items, $W$ be the total knapsack capacity, and $(w_i, v_i)$ be the weight and value of the $i$-th item ($1 \le i \le n$). For any item prefix count $i$ ($0 \le i \le n$) and capacity budget $c$ ($0 \le c \le W$), define $dp[i][c]$ as the maximum value achievable using the **first `i` items** with **capacity at most `c`**. At item `i`, there are two mutually exclusive choices: skip item `i` or take item `i`:

$$
dp[i][c] = \max\!\big(\underset{\text{skip } i}{\underbrace{dp[i-1][c]}}, \underset{\text{take } i \text{ (if } w_i \le c\text{)}}{\underbrace{dp[i-1][c - w_i] + v_i}}\big)
$$

When computing cell `(i, c)` of the table, the algorithm reads two finalized entries from row `i - 1` (the cell directly above at column `c` for skipping, and the cell shifted left by $w_i$ at column `c - w_i` for taking) and writes the larger value into `dp[i][c]`.

- **Base cases:** $dp[0][c] = 0$ for all $0 \le c \le W$ (zero items yield zero value) and $dp[i][0] = 0$ for all $0 \le i \le n$ (zero capacity holds no positive-weight item).
- **Skip:** retain the optimal value achievable with the first `i - 1` items and unchanged capacity `c`.
- **Take:** expend $w_i$ units of capacity, add $v_i$ to the total value, and add the optimal solution for the first `i - 1` items with the remaining capacity $c - w_i$.

**Why optimal substructure holds:** Any optimal subset of the first `i` items within capacity `c` either excludes item `i` (in which case it must be optimal for the first `i - 1` items and capacity `c`) or includes item `i` (in which case the remaining items must be optimal for the first `i - 1` items and capacity $c - w_i$). No third case exists, so this exhaustive binary decomposition is complete.

<div class="callout keyidea">
<span class="label">Key idea</span>
Every entry in row <code>i</code> depends solely on row <code>i - 1</code> at the same column <code>c</code> and the strictly smaller column <code>c - w_i</code>. Collapsing the 2-D table into a single 1-D array of size <code>W + 1</code> preserves 0/1 semantics if and only if the capacity loop sweeps in <em>descending</em> order from <code>W</code> down to <code>w_i</code>, ensuring that <code>dp[c - w_i]</code> still holds the previous row's value when <code>dp[c]</code> is updated.
</div>

### 1-D Space Compression and Rolling-Array Evolution

Because row `i` reads exclusively from row `i - 1`, a single 1-D array suffices when capacity `c` is iterated in **descending** order. Descending order guarantees that when `dp[c]` reads `dp[c - w]`, the lower index `c - w < c` has *not* yet been overwritten during the current item's pass and still holds the value from row `i - 1`. In contrast, sweeping `c` in ascending order overwrites `dp[c - w]` before `dp[c]` reads it, allowing the same item to be added repeatedly (the unbounded knapsack recurrence).

<figure>
<img src="../figures/ch02_knapsack_direction.svg" alt="Rolling-Array Scan Direction: 0/1 vs. Unbounded Knapsack"/>
</figure>

The table below tracks the rolling 1-D array for `items = [(w=10, v=60), (w=20, v=100), (w=30, v=120)]` and `capacity = 50` (showing capacity multiples of 10):

| Pass | Item `(w, v)` | `dp[0]` | `dp[10]` | `dp[20]` | `dp[30]` | `dp[40]` | `dp[50]` | Key Transition (`c = 50`) |
|---|---|---|---|---|---|---|---|---|
| Init | none | 0 | 0 | 0 | 0 | 0 | 0 | Base state (zero items) |
| Row 1 | `(10, 60)` | 0 | **60** | **60** | **60** | **60** | **60** | `max(0, dp[40]+60) = 60` |
| Row 2 | `(20, 100)` | 0 | 60 | **100** | **160** | **160** | **160** | `max(60, dp[30]+100) = 160` |
| Row 3 | `(30, 120)` | 0 | 60 | 100 | 160 | **180** | **220** | `max(160, dp[20]+120) = 220` |

<div class="callout warn">
<span class="label">Boundary Condition</span>
The inner descending loop must terminate at <code>c = w_i</code> rather than <code>0</code> to prevent negative array indexing on <code>dp[c - w_i]</code>. Items with <code>w_i &gt; capacity</code> execute zero iterations and are skipped safely. In addition, the pseudo-polynomial bound <code>O(nW)</code> relies on integer capacity <code>W</code> being moderate; if <code>W</code> reaches <code>10^9</code>, allocating <code>dp[W + 1]</code> exceeds memory limits and requires value-indexed DP or meet-in-the-middle.
</div>

## Approach 1: Exhaustive enumeration

Evaluating all $2^n$ subsets requires exponential time and is intractable for $n = 100$. Introducing capacity as a state dimension trades table memory for pseudo-polynomial $O(nW)$ time.

## Approach 2: Bottom-up 2-D DP (reference implementation)

```kotlin
/**
 * @param items    each item has a weight and a value
 * @param capacity the total weight the knapsack can carry
 * @return         the maximum total value achievable with total weight <= capacity
 */
fun knapsack2D(items: List<Item>, capacity: Int): Int {
    val n = items.size
    // dp[i][c] = max value using the first i items with capacity c
    val dp = Array(n + 1) { IntArray(capacity + 1) }

    items.forEachIndexed { idx, (w, v) ->
        val i = idx + 1                // 1-indexed row
        for (c in 0..capacity) {
            dp[i][c] = if (w <= c) {
                maxOf(
                    dp[i - 1][c],          // skip item i
                    dp[i - 1][c - w] + v   // take item i (use remaining capacity c - w)
                )
            } else {
                dp[i - 1][c]               // too heavy: must skip
            }
        }
    }
    return dp[n][capacity]
}
```

## Approach 3: 1-D rolling array (space-optimal)

```kotlin
/**
 * @param items    each item has a weight and a value
 * @param capacity the total weight the knapsack can carry
 * @return         the maximum total value achievable with total weight <= capacity
 */
fun knapsack(items: List<Item>, capacity: Int): Int {
    val dp = IntArray(capacity + 1)

    items.forEach { (w, v) ->
        // DESCENDING: dp[c - w] is still the PREVIOUS item's row (not yet overwritten),
        // which enforces the 0/1 rule (each item used at most once).
        for (c in capacity downTo w) {
            dp[c] = maxOf(dp[c], dp[c - w] + v)
        }
    }
    return dp[capacity]
}
```

```java
public class ZeroOneKnapsack {
    /**
     * @param weights  the weight of each item
     * @param values   the value of each item
     * @param capacity the total weight the knapsack can carry
     * @return         the maximum total value achievable with total weight <= capacity
     */
    public int knapsack(int[] weights, int[] values, int capacity) {
        int[] dp = new int[capacity + 1];

        for (int i = 0; i < weights.length; i++) {
            for (int c = capacity; c >= weights[i]; c--) {   // descending = 0/1 semantics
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

class ZeroOneKnapsack {
public:
    /**
     * @param weights  the weight of each item
     * @param values   the value of each item
     * @param capacity the total weight the knapsack can carry
     * @return         the maximum total value achievable with total weight <= capacity
     */
    int knapsack(const std::vector<int>& weights, const std::vector<int>& values, int capacity) {
        std::vector<int> dp(capacity + 1, 0);

        for (int i = 0; i < (int)weights.size(); i++) {
            for (int c = capacity; c >= weights[i]; c--) {   // descending = 0/1 semantics
                dp[c] = std::max(dp[c], dp[c - weights[i]] + values[i]);
            }
        }

        return dp[capacity];
    }
};
```

```python
def knapsack(weights: list[int], values: list[int], capacity: int) -> int:
    """
    @param weights:  the weight of each item
    @param values:   the value of each item
    @param capacity: the total weight the knapsack can carry
    @return:         the maximum total value achievable with total weight <= capacity
    """
    dp = [0] * (capacity + 1)

    for w, v in zip(weights, values):
        for c in range(capacity, w - 1, -1):     # descending = 0/1 semantics
            dp[c] = max(dp[c], dp[c - w] + v)

    return dp[capacity]
```

```rust
impl Solution {
    /// @param weights  the weight of each item
    /// @param values   the value of each item
    /// @param capacity the total weight the knapsack can carry
    /// @return         the maximum total value achievable with total weight <= capacity
    pub fn knapsack(weights: Vec<i32>, values: Vec<i32>, capacity: i32) -> i32 {
        let cap = capacity as usize;
        let mut dp = vec![0i32; cap + 1];

        for (&w, &v) in weights.iter().zip(&values) {
            let w = w as usize;

            for c in (w..=cap).rev() { // descending = 0/1 semantics
                dp[c] = dp[c].max(dp[c - w] + v);
            }
        }
        dp[cap]
    }
}
```

## Dry run

**Input:** `weights = [10, 20, 30]`, `values = [60, 100, 120]`, `capacity = 50`.

1-D trace (row after processing each item):

```
capacity:    0  10  20  30  40  50
initial:     0   0   0   0   0   0
after item1 (w10,v60):   0  60  60  60  60  60
after item2 (w20,v100):  0  60 100 160 160 160
after item3 (w30,v120):  0  60 100 160 180 220
                                            ^ answer = 220
```

Trace the updates for item 3 (`w = 30, v = 120`):

```
c=50: dp[50] = max(dp[50]=160, dp[50-30]+120 = dp[20]+120 = 100+120 = 220) -> 220 ✓
c=40: dp[40] = max(dp[40]=160, dp[40-30]+120 = dp[10]+120 = 60+120 = 180) -> 180
c=30: dp[30] = max(dp[30]=160, dp[0]+120 = 120)                            -> 160 (skip wins)
```

Descending iteration preserves `dp[20] = 100` (from the item-2 pass) when item 3 evaluates `c = 50`. Ascending iteration would overwrite lower capacities during the item-3 pass before higher capacities read them, allowing item 3 to be counted multiple times.

## Complexity

**Time.** Let $n$ be the number of items, $W$ be the integer knapsack capacity, and $T(n, W)$ be the worst-case running time. The algorithm performs one pass over the capacity axis per item:

$$
T(n, W) = O(nW)
$$

Each of the $n$ items updates at most $W + 1$ capacity entries in constant time per cell.

**Space.** 2-D table: $\Theta(nW)$. 1-D rolling array: $O(W)$.

## Variants and follow-ups

- **Unbounded Knapsack** ([2.5](unbounded-knapsack.md)): changing the capacity loop from descending to ascending allows each item to be selected unlimited times.
- **Partition Equal Subset Sum** ([2.6](partition-equal-subset-sum.md)): 0/1 knapsack with boolean reachability (`values == weights`) testing whether exact sum $\text{total} / 2$ is achievable.
- **Target Sum / Coin Change II** ([`src/main/kotlin/array/dp/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/array/dp/)): counting variants over the same capacity-state structure.
- **Follow-up question:** "How can the chosen subset of items be reconstructed?" Retain the 2-D table (or a boolean decision table `take[i][c]`) and backtrack from `(n, capacity)`: whenever `dp[i][c] != dp[i - 1][c]`, item `i` was selected, and backtracking continues from `(i - 1, c - w_i)` in $O(n)$ time.
- **Follow-up question:** "How does the algorithm behave when `capacity` is as large as $10^9$?" Pseudo-polynomial $O(nW)$ DP becomes infeasible in both time and memory; for moderate $n$ ($n \le 40$), meet-in-the-middle over item halves solves the problem in $O(2^{n/2})$ time, as applied in Closest Subsequence Sum ([1.22](../ch12-backtracking/closest-subsequence-sum.md)).
