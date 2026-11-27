# 15.5 Minimum Size Subarray Sum

> **Source:** [`src/main/kotlin/sliding_window/MinimumSizeSubarraySum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/MinimumSizeSubarraySum.kt)
> **Pattern:** shrink-until-valid · **Core page**

## The Problem

Given an array `nums` of strictly positive integers ($\text{nums}[i] \ge 1$) and a positive integer `target`, return the **minimum length** of a contiguous subarray whose element sum is greater than or equal to `target`. If the sum of the entire array is strictly less than `target`, no valid subarray exists and the function returns `0`.

- Constraints: $1 \le n \le 10^5$; $1 \le \text{nums}[i] \le 10^4$; $1 \le \text{target} \le 10^9$.

## Examples

```
Input:  target = 7, nums = [2, 3, 1, 2, 4, 3]
Output: 2
Explanation: Contiguous subarrays with sum >= 7 include [2, 3, 1, 2] (sum 8, length 4),
  [3, 1, 2, 4] (sum 10, length 4), [1, 2, 4] (sum 7, length 3), and [4, 3]
  (indices [4, 5], sum 4 + 3 = 7, length 2). No single element is >= 7, so 2 is minimal.
```

```
Input:  target = 11, nums = [1, 1, 1, 1, 1, 1]
Output: 0
Explanation: The sum of the entire array is 1 + 1 + 1 + 1 + 1 + 1 = 6 < 11, so
  no contiguous subarray reaches target = 11, and the output is 0.
```

<figure>
<img src="../figures/ch15_minimum_size_subarray_sum.svg" alt="Minimum Size Subarray Sum diagram"/>
</figure>

## Intuition: Expanding Until Valid, Then Contracting to Minimal Length

Trace `target = 7` on `nums = [2, 3, 1, 2, 4, 3]`. Expanding rightward from index `0` accumulates `2`, `5`, `6`, and reaches sum `8 >= 7` at `[2, 3, 1, 2]` (length `4`). Shedding the leftmost `2` drops the sum to `6 < 7`, so expansion resumes. Adding `4` yields `[3, 1, 2, 4]` with sum `10`, which can shed `3` (leaving sum `7`, length `3`) and then `1` (dropping to `6`). Finally, adding `3` yields `[2, 4, 3]` (sum `9`), which sheds `2` to expose `[4, 3]` (sum `7`, length `2`), the shortest valid subarray.

### Why the Baseline Fails

Let $n = |\text{nums}|$ denote the array length. An exhaustive nested scan restarts the running sum from every index `left`, spending $O(n^2)$ time. Even the prefix-sum binary search approach performs $O(\log n)$ search work for every starting index, requiring $O(n \log n)$ time and $O(n)$ auxiliary space despite the fact that the optimal right endpoint moves monotonically rightward as `left` increases.

### The Structural Invariant

Because all array values are strictly positive (`nums[i] > 0`), the subarray sum is monotonically increasing with expansion and monotonically decreasing with contraction. Once a window `[left, right]` achieves `windowSum >= target`, extending `right` further cannot produce a shorter valid window starting at the same `left`, whereas contracting from the left may yield shorter valid subarrays ending at `right`. Physically, this monotonicity means `left` never needs to retreat once it passes an index, so the inner `while` loop drains excess sum from the left boundary until `windowSum` drops strictly below `target`. This directly satisfies the variable-size template in [15.0](pattern-primer.md):

```
for right in nums.indices:
    windowSum += nums[right]                 # expand
    while windowSum >= target:               # valid: try to shrink
        minLength = min(minLength, right - left + 1)
        windowSum -= nums[left]; left++      # shrink; may drop below target
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Positivity induces a two-way monotonicity: adding `nums[right]` strictly increases `windowSum`, and subtracting `nums[left]` strictly decreases `windowSum`. Contracting with a `while` loop evaluates every minimal valid window ending at `right` while ensuring neither pointer ever moves backward, bounding total pointer movements by $2n$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Strict positivity (`nums[i] > 0`) is a mandatory precondition. If `nums` contained negative integers, evicting `nums[left]` could *increase* `windowSum`, breaking monotonicity and causing the greedy `while` loop to miss shorter valid subarrays. Furthermore, `minLength` must be initialized to a sentinel such as `Int.MAX_VALUE` and mapped to `0` at return time when no subarray reaches `target`.

</div>

### Intermediate State Progression (`target = 7`, `nums = [2, 3, 1, 2, 4, 3]`)

| `right` | `nums[right]` | Sum After Expand | Contractions (`while sum >= 7`) | Resulting `[start..right]` | `minLength` |
|---------|---------------|------------------|-----------------------------------|----------------------------|-------------|
| 0 | 2 | 2 | none | `[0..0]` (sum 2) | `MAX` |
| 1 | 3 | 5 | none | `[0..1]` (sum 5) | `MAX` |
| 2 | 1 | 6 | none | `[0..2]` (sum 6) | `MAX` |
| 3 | 2 | 8 | record len 4; evict `2` -> sum 6 | `[1..3]` (sum 6) | 4 |
| 4 | 4 | 10 | record len 4, evict `3` (sum 7); record len 3, evict `1` (sum 6) | `[3..4]` (sum 6) | 3 |
| 5 | 3 | 9 | record len 3, evict `2` (sum 7); record len 2, evict `4` (sum 3) | `[5..5]` (sum 3) | 2 |

**Why is a `while` loop required?** A single expansion may cause `windowSum` to exceed `target` by enough that several consecutive contractions remain valid. The `while` loop evaluates every valid window ending at `right` until the sum drops strictly below `target`, guaranteeing that the shortest valid subarray ending at `right` is recorded. (In contrast, [15.3](longest-repeating-character-replacement.md) maximizes length rather than minimizing it, so a single-step shift suffices there.)

## Approach 1: Prefix Sums with Binary Search ($O(n \log n)$)

Because all elements are positive, the prefix-sum array is strictly increasing. For each starting index, binary search locates the earliest ending index whose subarray sum is at least `target`, running in $O(n \log n)$ time and $O(n)$ space.

## Approach 2: Shrink-Until-Valid Sliding Window (Optimal)

```kotlin
class MinimumSizeSubarraySum {
    /**
     * @param target minimum sum required
     * @param nums   positive integers
     * @return       minimum window length with sum >= target, or 0
     */
    fun minSubArrayLen(target: Int, nums: IntArray): Int {
        var (windowStart, windowSum) = 0 to 0
        var minLength = Int.MAX_VALUE

        for (i in nums.indices) {
            windowSum += nums[i]                       // expand

            // Shrink window
            while (windowSum >= target) {              // valid: record and shrink
                minLength = minOf(minLength, i - windowStart + 1)
                windowSum -= nums[windowStart++]       // shrink
            }
        }
        return if (minLength == Int.MAX_VALUE) 0 else minLength
    }
}
```

```java
public class MinimumSizeSubarraySum {
    /**
     * @param target minimum sum required
     * @param nums   positive integers
     * @return       minimum window length with sum >= target, or 0
     */
    public int minSubArrayLen(int target, int[] nums) {
        int start = 0, sum = 0, minLen = Integer.MAX_VALUE;

        for (int i = 0; i < nums.length; i++) {
            sum += nums[i];                            // expand

            while (sum >= target) {                    // valid: record and shrink
                minLen = Math.min(minLen, i - start + 1);
                sum -= nums[start++];                  // shrink
            }
        }

        return minLen == Integer.MAX_VALUE ? 0 : minLen;
    }
}
```

```cpp
#include <vector>

class MinimumSizeSubarraySum {
public:
    /**
     * @param target minimum sum required
     * @param nums   positive integers
     * @return       minimum window length with sum >= target, or 0
     */
    int minSubArrayLen(int target, std::vector<int>& nums) {
        int start = 0, sum = 0, minLen = INT_MAX;

        for (int i = 0; i < (int)nums.size(); i++) {
            sum += nums[i];                            // expand

            while (sum >= target) {                    // valid: record and shrink
                minLen = std::min(minLen, i - start + 1);
                sum -= nums[start++];                  // shrink
            }
        }

        return minLen == INT_MAX ? 0 : minLen;
    }
};
```

```python
def min_sub_array_len(target: int, nums: list[int]) -> int:
    """
    @param target: minimum sum required
    @param nums:   positive integers
    @return:       minimum window length with sum >= target, or 0
    """
    start = 0
    total = 0
    min_len = float("inf")

    for i, num in enumerate(nums):
        total += num                            # expand

        while total >= target:                  # valid: record and shrink
            min_len = min(min_len, i - start + 1)
            total -= nums[start]                # shrink
            start += 1

    return min_len if min_len != float("inf") else 0
```

```rust
impl Solution {
    /// @param target minimum sum required
    /// @param nums   positive integers
    /// @return       minimum window length with sum >= target, or 0
    pub fn min_sub_array_len(target: i32, nums: Vec<i32>) -> i32 {
        let mut start = 0usize;
        let mut total = 0i32;
        let mut min_len = usize::MAX;

        for (i, &num) in nums.iter().enumerate() {
            total += num;

            while total >= target {
                min_len = min_len.min(i - start + 1);
                total -= nums[start];
                start += 1;
            }
        }
        if min_len == usize::MAX { 0 } else { min_len as i32 }
    }
}
```

## Dry Run

**Input:** `target = 7`, `nums = [2,3,1,2,4,3]`.

```
start=0, sum=0, minLen=MAX

i=0 (2): sum=2.    < 7.
i=1 (3): sum=5.    < 7.
i=2 (1): sum=6.    < 7.
i=3 (2): sum=8.    >= 7 -> record len 4.  sum-=2, start=1 (sum=6).  stop.
i=4 (4): sum=10.   >= 7 -> record len 4 (4-1+1).  sum-=3, start=2 (sum=7).  still >= 7:
                     record len 3 (4-2+1).  sum-=1, start=3 (sum=6).  stop.
i=5 (3): sum=9.    >= 7 -> record len 3 (5-3+1).  sum-=2, start=4 (sum=7).  still >= 7:
                     record len 2 (5-4+1).  sum-=4, start=5 (sum=3).  stop.

minLen = 2 ✓   ([4,3])
```

At `i = 4`, the window `[3, 1, 2, 4]` (sum 10) contracts twice, recording lengths 4 and 3 before dropping below 7. At `i = 5`, two contractions locate the optimal length-2 subarray `[4, 3]`.

## Complexity

Let $n = |\text{nums}|$ denote the number of elements in the array.

**Time.** Each element enters and leaves the window at most once:

$$
T(n) = O(n)
$$

Across the entire run, `i` advances $n$ times and `windowStart` advances at most $n$ times, bounding total additions and subtractions by $2n$.

**Space.** Constant scalar state:

$$
S(n) = O(1)
$$

Only `windowStart`, `windowSum`, and `minLength` are stored in memory.

## Variants and Follow-Ups

- **Maximum Erasure Value** ([15.9](maximum-erasure-value.md)): applies the same variable-size contraction discipline under a distinctness constraint.
- **Minimum Window Substring** ([15.2](minimum-window-substring.md)): replaces the numeric sum predicate with a character-coverage counter (`formed`).
- **Negative values generalization:** When `nums` may contain negative numbers, monotonicity fails; solving the shortest-subarray-with-sum-at-least-$k$ problem then requires prefix sums combined with a monotonic increasing deque of candidate start indices in $O(n)$ time.
