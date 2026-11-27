# 3.49 K Items With Maximum Sum

> **Source:** [`src/main/kotlin/array/greedy/KItemsWithMaximumSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/KItemsWithMaximumSum.kt)
> **Pattern:** Greedy selection order · **Core page**

## The Problem

Given a bag containing `numOnes` items labeled `1`, `numZeros` items labeled `0`, and `numNegOnes` items labeled `-1`, select exactly `k` items to maximize the sum of the selected values.

- Constraints: $0 \le \text{numOnes}, \text{numZeros}, \text{numNegOnes} \le 10^9$; $0 \le k \le \text{numOnes} + \text{numZeros} + \text{numNegOnes}$.

## Examples

```
Example 1
Input:  numOnes = 3, numZeros = 2, numNegOnes = 0, k = 2
Output: 2
Explanation: Selecting 2 items from the 3 available 1s gives 1 + 1 = 2, which is maximal.

Example 2
Input:  numOnes = 3, numZeros = 2, numNegOnes = 1, k = 4
Output: 3
Explanation: Taking all 3 ones and 1 zero uses k = 4 items and yields 1 + 1 + 1 + 0 = 3.

Example 3
Input:  numOnes = 3, numZeros = 2, numNegOnes = 1, k = 6
Output: 2
Explanation: Exhausting all 3 ones and both zeros leaves 1 remaining pick, which must be
  taken from the -1 bucket, giving 3 + 0 + (-1) = 2.
```

<figure>
<img src="../figures/ch03_k_items_with_maximum_sum.svg" alt="K Items With Maximum Sum diagram"/>
</figure>

## Intuition: Selecting in Descending Value Order

Consider a bag holding `numOnes = 3` ones, `numZeros = 2` zeros, and `numNegOnes = 1` negative one. Selecting `k = 2` items maximizes the sum by drawing two `1`s for a total of `2`. Increasing the quota to `k = 4` exhausts all three `1`s and draws one `0`, holding the total at `3`. Only when the quota reaches `k = 6` are both non-negative buckets empty, forcing one `-1` that lowers the total from `3` to `2`. Because items within each bucket are identical, the three bucket counts determine the exact maximum sum directly by arithmetic.

Letting $n = \text{numOnes} + \text{numZeros} + \text{numNegOnes}$ be the total number of items in the bag, materializing an explicit array of length $n$, sorting it in descending order, and summing the first `k` elements requires $O(n \log n)$ time and $O(n)$ memory. Even a simulation loop that decrements `k` one item at a time runs in $O(k)$ time, which exceeds time limits when each bucket contains up to $10^9$ items.

Because the bag contains only three distinct item values ordered strictly as $1 > 0 > -1$, the optimal selection follows an exact greedy exchange argument. Suppose a valid subset of size $k$ excludes an available item of higher value $v_{\text{high}}$ while including an item of strictly smaller value $v_{\text{low}}$. Replacing the item of value $v_{\text{low}}$ with the item of value $v_{\text{high}}$ preserves the cardinality $k$ while strictly increasing the sum by $v_{\text{high}} - v_{\text{low}} > 0$. This exchange property means an optimal selection must exhaust the `1`s bucket before selecting any `0`, and must exhaust both the `1`s and `0`s buckets before selecting any `-1`.

This bucket-exhaustion rule turns the total sum into a three-segment piecewise-linear function of `k`:

1. **Positive slope (`0 <= k <= numOnes`):** Every pick comes from the `1`s bucket, contributing $+1$ each for a sum of `k`.
2. **Flat plateau (`numOnes < k <= numOnes + numZeros`):** All `numOnes` positive items are selected, and the remaining `k - numOnes` picks come from the `0`s bucket, holding the sum constant at `numOnes`.
3. **Negative slope (`k > numOnes + numZeros`):** Both non-negative buckets are exhausted, forcing `k - numOnes - numZeros` picks from the `-1`s bucket. Each forced `-1` subtracts `1` from `numOnes`, yielding `numOnes - (k - numOnes - numZeros)`.

```kotlin
return when {
    k <= numOnes -> k
    k <= numOnes + numZeros -> numOnes
    else -> numOnes - (k - numOnes - numZeros)
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

The optimal sum is a closed-form piecewise-linear function over the three contiguous domains $[0, \text{numOnes}]$, $(\text{numOnes}, \text{numOnes} + \text{numZeros}]$, and $(\text{numOnes} + \text{numZeros}, \text{total}]$, allowing exact evaluation in $O(1)$ time and $O(1)$ space regardless of bucket sizes.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>k == 0</code>, the first branch returns <code>0</code> immediately. When <code>numOnes == 0</code> and <code>k &gt; numZeros</code>, the third branch returns a negative sum equal to <code>-(k - numZeros)</code>. Regarding arithmetic overflow, with $0 \le \text{numOnes}, \text{numZeros} \le 10^9$, the intermediate sum <code>numOnes + numZeros</code> is at most $2 \times 10^9$, which fits within a 32-bit signed integer (maximum $2{,}147{,}483{,}647$). If constraints exceeded $10^9$ per bucket, rewriting the second guard as <code>k - numOnes &lt;= numZeros</code> or using 64-bit integers would prevent signed overflow.

</div>

### State Progression Trace

Consider a bag with `numOnes = 3`, `numZeros = 2`, and `numNegOnes = 2` (total capacity `7`) evaluated across increasing values of `k`:

| `k` | `1`s Taken | `0`s Taken | `-1`s Taken | Active Branch | Maximum Sum |
| :---: | :---: | :---: | :---: | :--- | :---: |
| `0` | `0` | `0` | `0` | `k <= numOnes` | `0` |
| `2` | `2` | `0` | `0` | `k <= numOnes` | `2` |
| `3` | `3` | `0` | `0` | `k <= numOnes` | `3` |
| `4` | `3` | `1` | `0` | `k <= numOnes + numZeros` | `3` |
| `5` | `3` | `2` | `0` | `k <= numOnes + numZeros` | `3` |
| `6` | `3` | `2` | `1` | `else` (`3 - (6 - 3 - 2)`) | `2` |
| `7` | `3` | `2` | `2` | `else` (`3 - (7 - 3 - 2)`) | `1` |

## Approach 1: Closed-Form Greedy Case Split (Optimal)

```kotlin
class KItemsWithMaximumSum {
    /**
     * @param numOnes    count of 1s
     * @param numZeros   count of 0s
     * @param numNegOnes count of -1s
     * @param k          items to pick
     * @return           max sum
     */
    fun kItemsWithMaximumSum(numOnes: Int, numZeros: Int, numNegOnes: Int, k: Int): Int {
        return when {
            k <= numOnes -> k
            k <= numOnes + numZeros -> numOnes
            else -> numOnes - (k - numOnes - numZeros)
        }
    }
}
```

```java
public class KItemsWithMaximumSum {
    /**
     * @param numOnes    count of 1s
     * @param numZeros   count of 0s
     * @param numNegOnes count of -1s
     * @param k          items to pick
     * @return           max sum
     */
    public int kItemsWithMaximumSum(int numOnes, int numZeros, int numNegOnes, int k) {
        if (k <= numOnes) return k;
        if (k <= numOnes + numZeros) return numOnes;
        return numOnes - (k - numOnes - numZeros);
    }
}
```

```cpp
class KItemsWithMaximumSum {
public:
    /**
     * @param numOnes    count of 1s
     * @param numZeros   count of 0s
     * @param numNegOnes count of -1s
     * @param k          items to pick
     * @return           max sum
     */
    int kItemsWithMaximumSum(int numOnes, int numZeros, int numNegOnes, int k) {
        if (k <= numOnes) return k;
        if (k <= numOnes + numZeros) return numOnes;
        return numOnes - (k - numOnes - numZeros);
    }
};
```

```python
def k_items_with_maximum_sum(num_ones: int, num_zeros: int, num_neg_ones: int, k: int) -> int:
    """
    @param num_ones:    count of 1s
    @param num_zeros:   count of 0s
    @param num_neg_ones: count of -1s
    @param k:           items to pick
    @return:            max sum
    """
    if k <= num_ones:
        return k
    if k <= num_ones + num_zeros:
        return num_ones

    return num_ones - (k - num_ones - num_zeros)
```

```rust
impl Solution {
    /// @param num_ones     count of 1s
    /// @param num_zeros    count of 0s
    /// @param num_neg_ones count of -1s
    /// @param k            items to pick
    /// @return             max sum
    pub fn k_items_with_maximum_sum(
        num_ones: i32,
        num_zeros: i32,
        _num_neg_ones: i32,
        k: i32,
    ) -> i32 {
        if k <= num_ones {
            k
        } else if k <= num_ones + num_zeros {
            num_ones
        } else {
            num_ones - (k - num_ones - num_zeros)
        }
    }
}
```

## Analysis of the Three Branches

```kotlin
return when {
    k <= numOnes -> k
    k <= numOnes + numZeros -> numOnes
    else -> numOnes - (k - numOnes - numZeros)
}
```

The three branches partition the domain of `k` according to which value bucket contains the $k$-th selected item. Because $1 > 0 > -1$, an optimal strategy selects every available `1` first, then every available `0`, and selects `-1` items only when the first two buckets are exhausted.

- **Case 1 (`k <= numOnes`):** all `k` selections come from the `1`s bucket, so the sum equals `k`. For example, `k = 2, numOnes = 3` yields `2`.
- **Case 2 (`k <= numOnes + numZeros`):** all `numOnes` positive items are selected, and the remaining picks come from the `0`s bucket, leaving the sum at `numOnes`. For example, `numOnes = 3, numZeros = 2, k = 4` selects three `1`s and one `0` for a sum of `3`.
- **Case 3 (`k > numOnes + numZeros`):** all `1`s and `0`s are exhausted, and `k - numOnes - numZeros` items must be drawn from the `-1`s bucket. Each `-1` reduces the running sum by `1`, giving `numOnes - (k - numOnes - numZeros)`. For example, `numOnes = 3, numZeros = 2, k = 6` yields `3 - (6 - 3 - 2) = 2`.

The branch order enforces mutually exclusive intervals: $[0, \text{numOnes}]$, $(\text{numOnes}, \text{numOnes} + \text{numZeros}]$, and values above $\text{numOnes} + \text{numZeros}$. By an exchange argument, replacing any selected item with an unselected item of strictly smaller value strictly decreases the total sum, confirming that this closed form is optimal.

## Dry Run

**Input:** `numOnes = 3, numZeros = 2, numNegOnes = 1, k = 4`.

```
k=4 > 3 -> not first.  k <= 5 -> numOnes = 3.
Output: 3 ✓  (pick three 1s and one 0)
```

## Complexity

**Time.** Constant number of arithmetic comparisons:

$$
T = O(1)
$$

At most two threshold comparisons and one subtraction evaluate the closed-form sum directly without iterating over `k`.

**Space.** Constant auxiliary space:

$$
S = O(1)
$$

The calculation reads only the four scalar input counts and allocates no auxiliary storage.

## Variants and Follow-Ups

- **Follow-up question:** *Why is the greedy selection order uniquely optimal?* Because the item values are totally ordered ($1 > 0 > -1$), any selection that omits a higher-value item in favor of a lower-value item can be strictly improved by swapping them.
