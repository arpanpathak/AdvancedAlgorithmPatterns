# 11.27 Maximum Value Of An Ordered Triplet II

> **Source**: [`src/main/kotlin/greedy/MaximumValueOfAnOrderedTriplet_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MaximumValueOfAnOrderedTriplet_II.kt)
> **Pattern**: running max + max-difference · **Core page**

## The Problem

Given a 0-indexed integer array `nums` of length `n`, return the **maximum value** of the expression `(nums[i] - nums[j]) * nums[k]` over all strictly increasing index triples `0 <= i < j < k < n`. If every valid triplet produces a negative value, return `0`. Because products can exceed 32-bit signed range, return the answer as a 64-bit integer.

- Constraints: $3 \le n \le 10^5$; $1 \le \text{nums}[i] \le 10^6$.

## Examples

```
Example 1:
Input:  nums = [12, 6, 1, 2, 7]
Output: 77
Explanation:
  Choosing (i, j, k) = (0, 2, 4) yields (nums[0] - nums[2]) * nums[4] = (12 - 1) * 7 = 77.
  No other ordered triple (i < j < k) produces a larger product.

Example 2:
Input:  nums = [1, 10, 3, 4, 19]
Output: 133
Explanation:
  Choosing (i, j, k) = (1, 2, 4) yields (nums[1] - nums[2]) * nums[4] = (10 - 3) * 19 = 133.

Example 3:
Input:  nums = [1, 2, 3]
Output: 0
Explanation:
  The only valid index triple is (0, 1, 2), with value (1 - 2) * 3 = -3.
  Because all triplet values are negative, return 0.
```

<figure>
<img src="../figures/ch11_maximum_value_of_an_ordered_triplet_ii.svg" alt="Maximum Value Of An Ordered Triplet II diagram"/>
</figure>

## Intuition: Maintaining Running Maximum and Maximum Difference

Walk through `nums = [12, 6, 1, 2, 7]` from left to right. When the scan reaches the final element `7` (acting as `nums[k]`), maximizing `(nums[i] - nums[j]) * 7` does not require remembering every earlier pair `(i, j)`; it needs only the single largest difference `nums[i] - nums[j]` observed before index `4`, which is `12 - 1 = 11`, giving `11 * 7 = 77`. Likewise, when `1` was visited earlier as a candidate `nums[j]`, finding its best difference needed only the single largest value observed before index `2`, which was `12`.

For an array of length $n$, evaluating `(nums[i] - nums[j]) * nums[k]` over all $\binom{n}{3}$ index triples takes $O(n^3)$ time and times out for $n = 10^5$. Fixing the middle index `j` and scanning left for $\max_{i < j} \text{nums}[i]$ and right for $\max_{k > j} \text{nums}[k]$ reduces the runtime to $O(n^2)$, or $O(n)$ time with $O(n)$ auxiliary prefix and suffix arrays.

The auxiliary arrays can be eliminated by composing two nested prefix extremes in a single left-to-right pass over index `k` ($0 \le k < n$). For a fixed third index `k`, maximizing `(nums[i] - nums[j]) * nums[k]` over all prior pairs `i < j < k` depends solely on the largest prior difference `maxDifference` $= \max_{i < j < k} (\text{nums}[i] - \text{nums}[j])$ (because positive `nums[k]` scales the difference monotonically and negative triplet values are clamped to `0`). In turn, updating `maxDifference` when `nums[k]` acts as a candidate `nums[j]` for future indices depends solely on the largest prior value `maxValueSoFar` $= \max_{i < k} \text{nums}[i]$. Physically, executing three updates in strict order at each index `k` (score `maxDifference * nums[k]`, then refresh `maxDifference`, then refresh `maxValueSoFar`) enforces `i < j < k` in $O(1)$ space.

Tracing `nums = [12, 6, 1, 2, 7]`:

| Index `k` | `nums[k]` | `maxDifference * nums[k]` | New `maxTripletValue` | `maxValueSoFar - nums[k]` | New `maxDifference` | New `maxValueSoFar` |
| --- | --- | --- | --- | --- | --- | --- |
| `0` | `12` | `0 * 12 = 0` | `0` | `0 - 12 = -12` | `0` | `12` |
| `1` | `6` | `0 * 6 = 0` | `0` | `12 - 6 = 6` | `6` | `12` |
| `2` | `1` | `6 * 1 = 6` | `6` | `12 - 1 = 11` | `11` | `12` |
| `3` | `2` | `11 * 2 = 22` | `22` | `12 - 2 = 10` | `11` | `12` |
| `4` | `7` | `11 * 7 = 77` | `77` | `12 - 7 = 5` | `11` | `12` |

<div class="callout keyidea">
<span class="label">Key idea</span>

Two nested prefix invariants summarize the entire prefix `nums[0..k - 1]`: `maxValueSoFar` tracks $\max_{i < k} \text{nums}[i]$ and `maxDifference` tracks $\max_{i < j < k} (\text{nums}[i] - \text{nums}[j])$. Evaluating `maxDifference * nums[k]` first, then updating `maxDifference`, and finally updating `maxValueSoFar` enforces $i < j < k$ in $O(n)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two traps cause silent failures: first, with element values up to $10^6$, the product `(nums[i] - nums[j]) * nums[k]` can reach $10^{12}$ and overflow signed 32-bit integers, so all three accumulators and operands must use 64-bit integers (`Long` / `i64`); second, updating `maxDifference` before `maxTripletValue` allows `j == k`, violating the strict inequality `i < j < k`.

</div>

The three-variable state transition runs in one pass:

```kotlin
var maxTripletValue: Long = 0
var maxValueSoFar: Long = 0       // max nums[i] seen
var maxDifference: Long = 0       // max (nums[i] - nums[j]) seen

for (k in 0 until n) {
    maxTripletValue = maxOf(maxTripletValue, maxDifference * nums[k].toLong())

    maxDifference = maxOf(maxDifference, maxValueSoFar - nums[k].toLong())
    maxValueSoFar = maxOf(maxValueSoFar, nums[k].toLong())
}
return maxTripletValue
```

**Update order invariant.** At index `k`, the candidate product must be evaluated first using `maxDifference` computed strictly from indices prior to `k`. Only afterward does `nums[k]` update `maxDifference` (acting as `nums[j]` for future indices) and then `maxValueSoFar` (acting as `nums[i]` for future pairs). This extends the running-extreme pattern of [11.16](best-time-to-buy-and-sell-stock.md) by composing two nested prefix recurrences.

**64-bit arithmetic.** Because `(nums[i] - nums[j]) * nums[k]` can exceed the 32-bit signed integer range, intermediate values are widened to 64-bit integers, consistent with the overflow safeguards in [11.0](pattern-primer.md).

## Approach 1: Running Maximum and Maximum Difference (Optimal)

Maintain `maxValueSoFar`, `maxDifference`, and `maxTripletValue` in a single $O(n)$ scan with constant auxiliary space.

```kotlin
class MaximumValueOfAnOrderedTriplet_II {
    /**
     * @param nums input array
     * @return     max (nums[i] - nums[j]) * nums[k]
     */
    fun maximumTripletValue(nums: IntArray): Long {
        val n = nums.size
        var maxTripletValue: Long = 0
        var maxValueSoFar: Long = 0
        var maxDifference: Long = 0

        for (k in 0 until n) {
            maxTripletValue = maxOf(maxTripletValue, maxDifference * nums[k].toLong())

            maxDifference = maxOf(maxDifference, maxValueSoFar - nums[k].toLong())
            maxValueSoFar = maxOf(maxValueSoFar, nums[k].toLong())
        }
        return maxTripletValue
    }
}
```

```java
public class MaximumValueOfAnOrderedTripletII {
    /**
     * @param nums input array
     * @return     max (nums[i] - nums[j]) * nums[k]
     */
    public long maximumTripletValue(int[] nums) {
        long best = 0, maxValue = 0, maxDiff = 0;

        for (int k : nums) {
            best = Math.max(best, maxDiff * k);

            maxDiff = Math.max(maxDiff, maxValue - k);
            maxValue = Math.max(maxValue, k);
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MaximumValueOfAnOrderedTripletII {
public:
    /**
     * @param nums input array
     * @return     max (nums[i] - nums[j]) * nums[k]
     */
    long long maximumTripletValue(std::vector<int>& nums) {
        long long best = 0, maxValue = 0, maxDiff = 0;

        for (int k : nums) {
            best = std::max(best, maxDiff * k);

            maxDiff = std::max(maxDiff, maxValue - k);
            maxValue = std::max(maxValue, (long long)k);
        }

        return best;
    }
};
```

```python
def maximum_triplet_value(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     max (nums[i] - nums[j]) * nums[k]
    """
    best = max_value = max_diff = 0

    for k in nums:
        best = max(best, max_diff * k)

        max_diff = max(max_diff, max_value - k)
        max_value = max(max_value, k)

    return best
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     max (nums[i] - nums[j]) * nums[k]
    pub fn maximum_triplet_value(nums: Vec<i32>) -> i64 {
        let (mut best, mut max_value, mut max_diff) = (0i64, 0i64, 0i64);

        for x in nums {
            let val = x as i64;
            best = best.max(max_diff * val);
            max_diff = max_diff.max(max_value - val);
            max_value = max_value.max(val);
        }

        best
    }
}
```

## Dry Run

**Input:** `nums = [12,6,1,2,7]`.

```
k=12: best 0.  maxDiff = max(0, 0-12) = 0.  maxValue = 12.
k=6:  best 0.  maxDiff = max(0, 12-6) = 6.  maxValue = 12.
k=1:  best = max(0, 6*1) = 6.  maxDiff = max(6, 12-1) = 11.  maxValue = 12.
k=2:  best = max(6, 11*2) = 22.  maxDiff = max(11, 12-2) = 11.
k=7:  best = max(22, 11*7) = 77.  maxDiff = max(11, 12-7) = 11.

Output: 77 ✓  ((12-1)*7)
```

The two rolling variables summarize the best prefix pair `(i, j)` for all future elements: `maxDifference` records the maximum `nums[i] - nums[j]` observed prior to `k`. Each element first acts as the multiplier `nums[k]`, then updates `maxDifference` as a candidate `nums[j]`, and finally updates `maxValueSoFar` as a candidate `nums[i]`.

## Complexity

Let $n$ denote the length of `nums`.

**Time.** Single linear pass updating three scalar variables per element:

$$
T(n) = O(n)
$$

**Space.** Three scalar state variables (`maxTripletValue`, `maxValueSoFar`, and `maxDifference`):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Best Time To Buy And Sell Stock ([11.16](best-time-to-buy-and-sell-stock.md)):** The single-level running-extreme precursor that tracks one running minimum or maximum.
- **Ordering of state updates:** Evaluating `maxDifference * nums[k]` before updating `maxDifference` and `maxValueSoFar` enforces the strict index ordering `i < j < k`. Updating `maxDifference` first would permit `j == k`, violating the problem constraint.
