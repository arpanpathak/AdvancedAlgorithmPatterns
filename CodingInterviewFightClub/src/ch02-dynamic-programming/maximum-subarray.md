# 2.18 Maximum Subarray (Kadane's Algorithm)

> **Source:** [`src/main/kotlin/array/dp/KadensAlgorithm.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/KadensAlgorithm.kt) (with `array/dp/MaximumSumSubArray.kt`)
> **Pattern:** Linear dynamic programming with rolling state

## The Problem

Given an integer array `nums` containing positive, zero, or negative values, find the contiguous non-empty subarray with the largest sum and return that sum.

- Constraints: $1 \le n \le 10^5$; all intermediate and final sums fit in 32-bit signed integers.

## Examples

```
Example 1
Input:  nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
Output: 6
Explanation:
  The contiguous subarray [4, -1, 2, 1] (indices 3..6) has sum
  4 + (-1) + 2 + 1 = 6. Extending left adds -3 (net negative) and extending
  right adds -5 + 4 = -1 (net negative), so 6 is the maximum sum.

Example 2
Input:  nums = [-5, -2, -8]
Output: -2
Explanation:
  The subarray must be non-empty. Every multi-element subarray sums to a more
  negative value, so the single-element subarray [-2] achieves the maximum sum -2.
```

<figure>
<img src="../figures/ch02_maximum_subarray.svg" alt="Maximum Subarray diagram"/>
</figure>

## Intuition: Optimal Substructure on Subarray Endings

**Concrete scan on the running example.** Walk left to right across `nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]` while tracking the best sum ending at the current element. Starting at `-2`, when the scan reaches `1`, carrying the negative prefix `-2` produces `-1`, which is worse than restarting fresh at `1`. After restarting at `4`, the next element `-1` drops the running sum to `3`, yet keeping that positive prefix pays off when `2` and `1` arrive to form `[4, -1, 2, 1]` with sum `6`. A negative element is therefore worth absorbing whenever the accumulated prefix sum remains positive, whereas any negative accumulated prefix is strictly harmful and should be discarded.

**Why exhaustive and local greedy baselines fail.** Let $n$ denote the length of `nums`. Enumerating all contiguous windows $[l, r]$ with inclusive start index $l$ and end index $r$ ($0 \le l \le r < n$) inspects $n(n + 1) / 2 = \Theta(n^2)$ subarrays; for $n = 10^5$, this requires roughly $5 \times 10^9$ additions and exceeds standard time limits. A local greedy heuristic that terminates the current subarray whenever a negative element appears also fails: on `nums = [4, -1, 2, 1]`, splitting at `-1` yields `[4]` (sum `4`) and `[2, 1]` (sum `3`), missing the full subarray `[4, -1, 2, 1]` with sum `6`.

**Optimal substructure and carry-or-restart recurrence.** Kadane's algorithm formulates the problem around a local state: for each index $i$ with $0 \le i < n$, let `nums[i]` denote the element at index $i$ and let $\text{bestEnding}[i]$ denote the maximum sum of any non-empty contiguous subarray that terminates *exactly* at index $i$. For $i \ge 1$, every such subarray either consists solely of `nums[i]` or extends the optimal subarray ending at index $i - 1$:

$$
\text{bestEnding}[i] = \max(\text{nums}[i],\; \text{bestEnding}[i-1] + \text{nums}[i])
$$

At each step $i$, this recurrence reuses the single preceding state $\text{bestEnding}[i - 1]$ to decide whether to extend the active subarray by adding `nums[i]` or to discard the prior prefix and start a new subarray at index $i$.

<div class="callout keyidea">
<span class="label">Key idea</span>

For any two candidate prefix sums $a \le b$ ending at $i - 1$ and any next element $x = \text{nums}[i]$, addition preserves inequality ordering ($a \le b \implies a + x \le b + x$), so a suboptimal subarray ending at $i - 1$ can never overtake the optimal one after appending <code>nums[i]</code>. Furthermore, carrying the preceding prefix improves upon restarting at <code>nums[i]</code> if and only if $\text{bestEnding}[i - 1] > 0$; discarding any negative prefix is therefore provably optimal.

</div>

The comparison between `nums[i]` and `bestEnding[i - 1] + nums[i]` encodes a carry-or-restart decision. Whenever $\text{bestEnding}[i - 1] < 0$, carrying that prefix strictly decreases the sum relative to starting a fresh subarray at index $i$; discarding negative prefixes is therefore always optimal. In the repository's two-element array representation, `dp[0]` maintains the local state $\text{bestEnding}[i]$ while `dp[1]` maintains the global maximum observed across all indices processed so far:

```
dp[0] = max(nums[i], dp[0] + nums[i])   # best subarray ending at i
dp[1] = max(dp[1], dp[0])               # best subarray anywhere in 0..i
```

**Step-by-step state progression.** On `nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]`, both `dp[0]` and `dp[1]` initialize to `nums[0] = -2`. At each subsequent index, `dp[0]` either extends the prior local sum or restarts at `nums[i]`, and `dp[1]` records the running global peak:

| Index $i$ | `nums[i]` | `dp[0] + nums[i]` | Updated `dp[0]` (`bestEnding`) | Decision | Updated `dp[1]` (`best`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0` | `-2` | `-` | `-2` | init | `-2` |
| `1` | `1` | `-2 + 1 = -1` | `1` | restart at `1` | `1` |
| `2` | `-3` | `1 + (-3) = -2` | `-2` | carry | `1` |
| `3` | `4` | `-2 + 4 = 2` | `4` | restart at `4` | `4` |
| `4` | `-1` | `4 + (-1) = 3` | `3` | carry | `4` |
| `5` | `2` | `3 + 2 = 5` | `5` | carry | `5` |
| `6` | `1` | `5 + 1 = 6` | `6` | carry | `6` |
| `7` | `-5` | `6 + (-5) = 1` | `1` | carry | `6` |
| `8` | `4` | `1 + 4 = 5` | `5` | carry | `6` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Initializing <code>dp[0]</code> and <code>dp[1]</code> to <code>0</code> instead of <code>nums[0]</code> is a classic error on all-negative arrays such as <code>[-5, -2]</code>: a zero-initialized global maximum returns <code>0</code> (the empty subarray), violating the non-empty subarray requirement whose true answer is <code>-2</code>. Initializing both variables to <code>nums[0]</code> and iterating from <code>i = 1</code> also handles single-element inputs without entering the loop.

</div>

This formulation exhibits the same local-state, global-maximum dynamic programming structure observed in [2.1](longest-common-substring.md), reduced to one dimension. Because $\text{bestEnding}[i]$ depends exclusively on $\text{bestEnding}[i - 1]$, the full $O(n)$ table collapses into two scalar variables, matching the rolling-state compression in [2.17](house-robber.md). Furthermore, initializing both variables to `nums[0]` and applying `max(nums[i], ...)` handles all-negative inputs cleanly: on `[-5, -2]`, the recurrence restarts at every negative carry and returns `-2` (the least negative element) rather than erroneously returning `0`.

## Approach 1: Quadratic Window Enumeration

Iterating over all $\binom{n + 1}{2}$ index pairs $(l, r)$ with $0 \le l \le r < n$ while maintaining a running sum computes the exact answer in $O(n^2)$ time and $O(1)$ space. For $n = 10^5$, quadratic enumeration performs roughly $5 \times 10^9$ additions and exceeds standard time limits.

## Approach 2: Kadane's One-Pass Algorithm (Optimal)

```kotlin
class KadensAlgorithm {
    /**
     * @param nums input array (may be negative)
     * @return     max sum of a contiguous subarray
     */
    fun maxSubArray(nums: IntArray): Int {
        if (nums.isEmpty()) return 0

        // dp[0]: max sum ending at the current index
        // dp[1]: overall max sum found so far
        val dp = IntArray(2)
        dp[0] = nums[0]
        dp[1] = nums[0]

        for (i in 1 until nums.size) {
            dp[0] = maxOf(nums[i], dp[0] + nums[i])   // carry or restart
            dp[1] = maxOf(dp[1], dp[0])               // update the global best
        }
        return dp[1]
    }
}
```

```java
public class MaximumSubarray {
    /**
     * @param nums input array (may be negative)
     * @return     max sum of a contiguous subarray
     */
    public int maxSubArray(int[] nums) {
        int bestEnding = nums[0], best = nums[0];

        for (int i = 1; i < nums.length; i++) {
            bestEnding = Math.max(nums[i], bestEnding + nums[i]);   // carry or restart
            best = Math.max(best, bestEnding);
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MaximumSubarray {
public:
    /**
     * @param nums input array (may be negative)
     * @return     max sum of a contiguous subarray
     */
    int maxSubArray(std::vector<int>& nums) {
        int bestEnding = nums[0], best = nums[0];

        for (int i = 1; i < (int)nums.size(); i++) {
            bestEnding = std::max(nums[i], bestEnding + nums[i]);   // carry or restart
            best = std::max(best, bestEnding);
        }

        return best;
    }
};
```

```python
def max_sub_array(nums: list[int]) -> int:
    """
    @param nums: input array (may be negative)
    @return:     max sum of a contiguous subarray
    """
    best_ending = best = nums[0]

    for num in nums[1:]:
        best_ending = max(num, best_ending + num)   # carry or restart
        best = max(best, best_ending)

    return best
```

```rust
impl Solution {
    /// @param nums input array (may be negative)
    /// @return     max sum of a contiguous subarray
    pub fn max_sub_array(nums: Vec<i32>) -> i32 {
        let mut best_ending = nums[0];
        let mut best = nums[0];

        for &num in &nums[1..] {
            best_ending = num.max(best_ending + num);   // carry or restart
            best = best.max(best_ending);
        }

        best
    }
}
```

## Code Analysis: Local State and Global Maximum

```kotlin
val dp = IntArray(2)
dp[0] = nums[0]
dp[1] = nums[0]
for (i in 1 until nums.size) {
    dp[0] = maxOf(nums[i], dp[0] + nums[i])   // carry or restart
    dp[1] = maxOf(dp[1], dp[0])               // update the global best
}
return dp[1]
```

The two-element array `dp` separates two distinct invariants whose distinction guarantees correctness:

- **Local optimum (`dp[0]`):** Holds the maximum sum of any contiguous subarray ending *exactly* at the current index $i$. At each iteration, the transition chooses between extending the previous best-ending subarray (`dp[0] + nums[i]`) and discarding it to start a new subarray at `nums[i]`. Whenever the carried sum is negative, adding it to `nums[i]` yields a strictly smaller value than `nums[i]` alone; discarding a negative prefix can never forfeit an optimal extension later. On all-negative inputs, every iteration restarts and `dp[0]` tracks each individual element.
- **Global optimum (`dp[1]`):** Holds the maximum subarray sum found anywhere within the prefix `nums[0..i]`. Because `dp[1]` is updated via `maxOf(dp[1], dp[0])`, it is monotonically non-decreasing across the scan.
- **Completeness of a single pass:** Every contiguous subarray has a unique rightmost index $k$. At iteration $i = k$, that subarray's sum is bounded above by `dp[0]`, and `dp[1]` incorporates `dp[0]` before advancing. Therefore, scanning all endpoints once and taking the maximum over all local optima evaluates the entire space of contiguous subarrays without explicit window enumeration.

On `[-2, 1, -3, 4, -1, 2, 1, -5, 4]`, the sequence of local optima `dp[0]` is `-2, 1, -2, 4, 3, 5, 6, 1, 5`, while the global maximum `dp[1]` climbs from `-2` to `1`, `4`, `5`, and `6`, remaining at `6` through the trailing elements `-5` and `4` (corresponding to the subarray `[4, -1, 2, 1]`).

## Dry Run

**Input:** `nums = [-2,1,-3,4,-1,2,1,-5,4]`.

```
bestEnding=best=-2
i=1 (1):  bestEnding = max(1, -2+1) = 1.   best = max(-2, 1) = 1
i=2 (-3): bestEnding = max(-3, 1-3) = -2.  best = 1
i=3 (4):  bestEnding = max(4, -2+4) = 4.   best = 4
i=4 (-1): bestEnding = max(-1, 4-1) = 3.   best = 4
i=5 (2):  bestEnding = max(2, 3+2) = 5.    best = 5
i=6 (1):  bestEnding = max(1, 5+1) = 6.    best = 6
i=7 (-5): bestEnding = max(-5, 6-5) = 1.   best = 6
i=8 (4):  bestEnding = max(4, 1+4) = 5.    best = 6

Output: 6   (the subarray [4,-1,2,1])
```

At $i = 2$, the carried sum drops to `-2`. At $i = 3$, the restart branch `nums[3] = 4` exceeds `-2 + 4 = 2`, discarding the negative prefix. The global maximum `best` reaches `6` at $i = 6$ and remains unchanged through the trailing elements `-5` and `4`.

## Complexity

Let $n$ denote the length of `nums`.

**Time.** The algorithm performs a single linear pass over the array:

$$
T(n) = O(n)
$$

The loop advances index $i$ once from $1$ to $n - 1$, performing two constant-time `max` updates per element.

**Space.** Only two scalar state variables are maintained:

$$
S(n) = O(1)
$$

Rolling-state compression overwrites `dp[0]` and `dp[1]` in place rather than storing an $n$-element dynamic programming table.

## Variants and Follow-Ups

- **Maximum Product Subarray ([2.7](maximum-product-subarray.md)):** Multiplication by a negative value inverts ordering, so the recurrence tracks both the maximum and minimum products ending at each index.
- **Split Array Largest Sum (`array/dp/SplitArrayLargestSum.kt`):** Partitioning an array into $k$ contiguous subarrays to minimize the largest subarray sum replaces linear dynamic programming with binary search on the answer paired with a greedy feasibility check, following the structure in [1.2](../ch01-binary-search/capacity-to-ship-packages.md).
- **Subarray index reconstruction:** To return the optimal subarray boundaries alongside its sum, maintain a candidate `start` index that resets to `i` whenever `nums[i] > bestEnding + nums[i]`, and record `(bestStart, bestEnd) = (start, i)` whenever `bestEnding > best`. Both time and space complexities remain $O(n)$ and $O(1)$, respectively.
