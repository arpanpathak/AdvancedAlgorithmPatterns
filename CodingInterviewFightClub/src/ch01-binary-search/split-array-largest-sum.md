# 1.20 Split Array Largest Sum

> **Source:** [`src/main/kotlin/array/dp/SplitArrayLargestSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/SplitArrayLargestSum.kt)
> **Pattern:** minimize the maximum (binary search on the answer) · **Core page**

## The Problem

Given an array `nums` of non-negative integers and an integer `k`, partition `nums` into exactly `k` **non-empty contiguous subarrays** such that every element belongs to one subarray and the **largest subarray sum** among the `k` subarrays is minimized. Return that minimized largest sum.

- Constraints: $1 \le k \le n \le 1000$, and $0 \le nums[i] \le 10^6$.

## Examples

```
Example 1
Input:  nums = [7, 2, 5, 10, 8], k = 2
Output: 18
Explanation: The four ways to split nums into 2 non-empty contiguous subarrays are:
  [7] and [2, 5, 10, 8]  -> max(7, 25) = 25
  [7, 2] and [5, 10, 8]  -> max(9, 23) = 23
  [7, 2, 5] and [10, 8]  -> max(14, 18) = 18
  [7, 2, 5, 10] and [8]  -> max(24, 8) = 24
  The minimum largest subarray sum is 18.

Example 2
Input:  nums = [1, 2, 3, 4, 5], k = 2
Output: 9
Explanation: Splitting into [1, 2, 3] (sum 6) and [4, 5] (sum 9) gives max(6, 9) = 9. Moving 4 to the left yields [1, 2, 3, 4] (sum 10) and [5] (sum 5) with max 10, so 9 is optimal.
```

<figure>
<img src="../figures/ch01_split_array_largest_sum.svg" alt="Split Array Largest Sum diagram"/>
</figure>

## Intuition: Binary Search on the Feasibility Boundary

Consider `nums = [7, 2, 5, 10, 8]` with `k = 2` subarrays. Instead of enumerating split points, test a concrete ceiling `C = 18` by packing elements greedily from left to right: `[7, 2, 5]` sums to `14`, adding `10` would hit `24 > 18`, so start a second subarray `[10, 8]` summing to `18`. That uses `2 <= k` subarrays, so `C = 18` succeeds. Lowering the ceiling to `C = 17` splits `[10, 8]` into `[10]` and `[8]`, requiring `3 > 2` subarrays and failing. Every ceiling above `18` also succeeds, while every ceiling below `18` fails.

A dynamic programming formulation over `(index, remainingParts)` minimizes the largest subarray sum by testing every split boundary, requiring $O(n^2 k)$ time (up to $10^9$ transitions when $n = 1000$). Because every element in `nums` is non-negative, inverting the optimization into a feasibility test over a candidate cap $C$ replaces quadratic state transitions with a single linear scan.

Define the feasibility predicate $P(C)$ to hold if and only if `nums` can be partitioned into at most `k` contiguous subarrays whose sums each do not exceed $C$. If $P(C)$ holds, then any larger cap $C' > C$ also satisfies $P(C')$. This predicate is **monotone**, allowing Template A binary search ([1.0](../ch01-binary-search/pattern-primer.md)) for the smallest feasible cap in the interval `[max(nums), sum(nums)]`: when `canSplit(mid)` returns `true`, the search contracts `hi = mid` to try a tighter ceiling; when it returns `false`, the search advances `lo = mid + 1`.

```
canSplit(C): greedy-pack: walk nums, start a new part whenever the running sum would exceed C.
             feasible iff parts <= k.

binary search: lo = max(nums), hi = sum(nums)
  mid = (lo + hi) / 2
  canSplit(mid) ? hi = mid : lo = mid + 1
return lo
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Greedy left-to-right packing computes the <em>minimum</em> number of contiguous subarrays required for any candidate ceiling <code>C</code>. By an exchange argument, packing each prefix as full as possible without exceeding <code>C</code> leaves at least as much remaining suffix coverage as any alternative valid partition, so <code>greedyParts(C) &lt;= k</code> is both necessary and sufficient for feasibility.

</div>

**Why `max(nums)` is the lower bound.** Every element must belong to some subarray, so no partition can achieve a maximum subarray sum smaller than the largest single element. Any candidate `C < max(nums)` is infeasible by construction, tightening the lower bound of the search interval to `max(nums)` and the upper bound (corresponding to $k = 1$) to `sum(nums)`.

The table below traces the binary search and greedy packing on `nums = [7, 2, 5, 10, 8]`, `k = 2` (`lo = 10`, `hi = 32`):

| Step | `lo` | `hi` | `mid` (`C`) | Greedy partition under cap `C` | `parts` | `parts <= 2` | Next `[lo, hi]` |
|---|---|---|---|---|---|---|---|
| 1 | `10` | `32` | `21` | `[7, 2, 5] (14)`, `[10, 8] (18)` | `2` | `true` | `[10, 21]` |
| 2 | `10` | `21` | `15` | `[7, 2, 5] (14)`, `[10] (10)`, `[8] (8)` | `3` | `false` | `[16, 21]` |
| 3 | `16` | `21` | `18` | `[7, 2, 5] (14)`, `[10, 8] (18)` | `2` | `true` | `[16, 18]` |
| 4 | `16` | `18` | `17` | `[7, 2, 5] (14)`, `[10] (10)`, `[8] (8)` | `3` | `false` | `[18, 18]` -> return `18` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>nums</code> contains large values (up to <code>10^6</code> across <code>10^3</code> elements), the total sum <code>hi</code> and the running sum inside <code>canSplit</code> can exceed 32-bit signed integers; store <code>lo</code>, <code>hi</code>, and <code>running</code> in 64-bit integers. Note also that greedy packing requires non-negative elements; if negative numbers were permitted, adding an element could decrease a subarray sum, breaking monotonicity and requiring dynamic programming instead.

</div>

## Approach 1: Dynamic Programming over (Index, Parts)

Define `dfs(i, k)` as the minimum possible largest subarray sum when splitting `nums[i:]` into `k` contiguous subarrays, using prefix sums for $O(1)$ range-sum queries and pruning when `currentSum > best`. This runs in $O(n^2 k)$ time.

## Approach 2: Binary Search on the Answer (Optimal)

```kotlin
class SplitArrayLargestSum {
    /**
     * @param nums input array
     * @param k    number of subarrays
     * @return     minimized largest subarray sum
     */
    fun splitArray(nums: IntArray, k: Int): Int {
        var lo = 0L
        var hi = 0L
        for (num in nums) { lo = maxOf(lo, num.toLong()); hi += num }

        fun canSplit(cap: Long): Boolean {
            var parts = 1
            var running = 0L
            for (num in nums) {
                if (running + num > cap) { parts++; running = 0 }
                running += num
            }
            return parts <= k
        }

        while (lo < hi) {
            val mid = lo + (hi - lo) / 2
            if (canSplit(mid)) hi = mid
            else lo = mid + 1
        }
        return lo.toInt()
    }
}
```

```java
public class SplitArrayLargestSum {
    /**
     * @param nums input array
     * @param k    number of subarrays
     * @return     minimized largest subarray sum
     */
    public int splitArray(int[] nums, int k) {
        long lo = 0, hi = 0;

        for (int num : nums) { lo = Math.max(lo, num); hi += num; }

        while (lo < hi) {
            long mid = lo + (hi - lo) / 2;

            int parts = 1;
            long running = 0;

            for (int num : nums) {
                if (running + num > mid) { parts++; running = 0; }
                running += num;
            }

            if (parts <= k) hi = mid;
            else lo = mid + 1;
        }

        return (int) lo;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class SplitArrayLargestSum {
public:
    /**
     * @param nums input array
     * @param k    number of subarrays
     * @return     minimized largest subarray sum
     */
    int splitArray(std::vector<int>& nums, int k) {
        long lo = 0, hi = 0;

        for (int num : nums) { lo = std::max(lo, (long)num); hi += num; }

        while (lo < hi) {
            long mid = lo + (hi - lo) / 2;

            int parts = 1;
            long running = 0;

            for (int num : nums) {
                if (running + num > mid) { parts++; running = 0; }
                running += num;
            }

            if (parts <= k) hi = mid;
            else lo = mid + 1;
        }

        return (int)lo;
    }
};
```

```python
def split_array(nums: list[int], k: int) -> int:
    """
    @param nums: input array
    @param k:    number of subarrays
    @return:     minimized largest subarray sum
    """
    def can_split(cap: int) -> bool:
        parts = 1
        running = 0

        for num in nums:
            if running + num > cap:
                parts += 1
                running = 0
            running += num

        return parts <= k

    lo, hi = max(nums), sum(nums)

    while lo < hi:
        mid = (lo + hi) // 2
        if can_split(mid):
            hi = mid
        else:
            lo = mid + 1

    return lo
```

```rust
impl Solution {
    /// @param nums input array
    /// @param k    number of subarrays
    /// @return     minimized largest subarray sum
    pub fn split_array(nums: Vec<i32>, k: i32) -> i32 {
        let can_split = |cap: i64| -> bool {
            let mut parts = 1i64;
            let mut running = 0i64;

            for &num in &nums {
                let value = num as i64;
                if running + value > cap {
                    parts += 1;
                    running = 0;
                }
                running += value;
            }
            parts <= k as i64
        };

        let mut lo = nums.iter().max().map_or(0, |&v| v as i64);
        let mut hi: i64 = nums.iter().map(|&v| v as i64).sum();

        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            if can_split(mid) {
                hi = mid;
            } else {
                lo = mid + 1;
            }
        }
        lo as i32
    }
}
```

## Dry Run


<figure>
<img src="../figures/ch01_split_array_largest_sum_trace.svg" alt="Split Array Largest Sum greedy partition trace"/>
</figure>
**Input:** `nums = [7,2,5,10,8]`, `k = 2`.

```
lo = max = 10, hi = sum = 32
mid = 21: canSplit(21)? 7+2+5=14, +10=24 > 21 -> new part.  [14][10+8=18] = 2 parts ≤ 2 ✓ -> hi=21
mid = 15: 7+2+5=14, +10>15 -> [14][10], 8 -> 3 parts > 2 ✗ -> lo=16
mid = 18: 7+2+5=14, +10>18 -> [14][10], 8: 10+8=18 ≤ 18 -> [14][18] = 2 parts ✓ -> hi=18
mid = 17: 14, +10>17 -> [14][10], 8 -> 3 parts ✗ -> lo=18
lo == hi == 18.  Output: 18 ✓
```

The monotone boundary separates feasible caps from infeasible ones: a cap of 18 succeeds with 2 subarrays, whereas a cap of 17 requires 3 subarrays. Greedy packing computes the minimum subarray count for each candidate cap, and binary search converges to the exact threshold.

## Complexity

**Time.** Each feasibility check runs in $O(n)$ time across $O(\log \Sigma)$ binary search iterations, where $\Sigma = \sum \text{nums}$:

$$
T(n) = O(n \log \Sigma)
$$

This product represents one $O(n)$ greedy partition scan executed during each of the $O(\log \Sigma)$ binary-search iterations.

**Space.** Constant scalar state:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Capacity To Ship Packages** ([1.2](capacity-to-ship-packages.md)): identical minimize-the-maximum formulation using shipping days in place of subarray count.
- **Koko Eating Bananas** ([1.3](koko-eating-bananas.md)): same binary search on a monotone answer space, optimizing eating rate rather than subarray sum.
- **Follow-up question:** "Why does greedy packing produce the minimum number of subarrays?" If any valid partition exists under cap `C`, each prefix of the greedy partition covers at least as many elements as the corresponding prefix of the arbitrary partition. By induction on the subarray index, the greedy partition uses at most as many subarrays as any valid partition, so `greedyParts <= k` is both necessary and sufficient for feasibility.
