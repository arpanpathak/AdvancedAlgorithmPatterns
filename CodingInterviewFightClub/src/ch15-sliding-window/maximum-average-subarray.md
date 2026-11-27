# 15.4 Maximum Average Subarray I

> **Source:** [`src/main/kotlin/sliding_window/MaximumAverageSubarray_I.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/MaximumAverageSubarray_I.kt)
> **Pattern:** fixed-size running sum · **Core page**

## The Problem

Given an integer array `nums` (which may contain positive, negative, or zero values) and a positive integer `k`, return the maximum **average value** among all contiguous subarrays of length exactly `k`. For a window `nums[l..l+k-1]`, its average is $\frac{1}{k}\sum_{i=l}^{l+k-1} \text{nums}[i]$, returned as a floating-point value (`Double`).

- Constraints: $1 \le k \le n \le 10^5$; $-10^4 \le \text{nums}[i] \le 10^4$; window sums fit within 64-bit integers and IEEE 754 `Double` precision.

## Examples

```
Input:  nums = [1, 12, -5, -6, 50, 3], k = 4
Output: 12.75
Explanation: All contiguous length-4 windows:
  - [1, 12, -5, -6]  -> sum =  2, average =  2 / 4 =  0.50
  - [12, -5, -6, 50] -> sum = 51, average = 51 / 4 = 12.75 (maximum)
  - [-5, -6, 50, 3]  -> sum = 42, average = 42 / 4 = 10.50
```

```
Input:  nums = [5], k = 1
Output: 5.0
Explanation: The single length-1 subarray is [5], with sum 5 and average 5 / 1 = 5.0.
```

<figure>
<img src="../figures/ch15_maximum_average_subarray.svg" alt="Maximum Average Subarray I diagram"/>
</figure>

## Intuition: Fixed-Size Arithmetic Window

Trace `nums = [1, 12, -5, -6, 50, 3]` with window size `k = 4`. The first full window `[1, 12, -5, -6]` has sum `1 + 12 + (-5) + (-6) = 2` (average `0.50`). When the window shifts one slot right to `[12, -5, -6, 50]`, the three interior values `12, -5, -6` do not change at all; adding the entering `50` and subtracting the leaving `1` produces the new sum `2 + 50 - 1 = 51` (average `12.75`) in two arithmetic operations instead of re-summing four elements.

### Why the Baseline Fails

Let $n = |\text{nums}|$ be the length of the input array. Summing each contiguous length-$k$ subarray independently performs $k$ additions for every one of the $n - k + 1$ starting positions, totaling $\Theta(nk)$ operations. Adjacent windows `[i - k + 1, i]` and `[i - k + 2, i + 1]` share $k - 1$ identical elements; recomputing their sum from scratch repeats $k - 2$ additions at every step.

### The Structural Invariant

Because the window length is fixed at `k`, the left endpoint is determined arithmetically (`left = right - k + 1`) rather than conditionally, requiring no inner contraction loop. For each ending index $i \ge k - 1$, let $S_i = \sum_{j = i - k + 1}^{i} \text{nums}[j]$ denote the sum of the $k$-element window ending at index `i`, where $j$ ranges across the active indices in `[i - k + 1, i]`. Consecutive window sums satisfy the constant-time recurrence:

$$
S_{i} = S_{i - 1} + \text{nums}[i] - \text{nums}[i - k]
$$

In the algorithm, this recurrence maps directly to two updates per step: the loop adds the entering element `nums[i]` to `windowSum`, records `windowSum / k` once `i >= k - 1`, and immediately subtracts the leaving element `nums[i - k + 1]` so `windowSum` holds the partial sum of the next $k - 1$ overlapping elements. Because $k > 0$ is constant across all windows, maximizing the average $S_i / k$ is mathematically equivalent to maximizing the running sum $S_i$.

<div class="callout keyidea">
<span class="label">Key idea</span>

In any fixed-size window of width `k`, advancing the right boundary by one position changes the active multiset by exactly two elements: `nums[i]` enters and `nums[i - k + 1]` departs after the window is scored. One addition and one subtraction per step collapse $\Theta(nk)$ work to $\Theta(n)$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Initializing `maxAverage` to `0.0` fails whenever every length-$k$ subarray has a negative sum (for example, `nums = [-5, -2, -8]`, `k = 2`), because `max(0.0, -3.5)` would erroneously return `0.0`. Initialize `maxAverage` to `Double.NEGATIVE_INFINITY` (or compute the first full window sum before the loop), and accumulate sums in 64-bit `Double` or `Long` to prevent 32-bit signed integer overflow when $k \le 10^5$.

</div>

### Intermediate State Progression (`nums = [1, 12, -5, -6, 50, 3]`, `k = 4`)

| `i` | Entering `nums[i]` | `windowSum` Before Evict | Full (`i >= 3`)? | Candidate Average | Leaving `nums[i - 3]` | `windowSum` After Evict | `maxAverage` |
|-----|--------------------|--------------------------|------------------|-------------------|-----------------------|-------------------------|--------------|
| 0 | `1` | `1` | no | - | - | `1` | $-\infty$ |
| 1 | `12` | `13` | no | - | - | `13` | $-\infty$ |
| 2 | `-5` | `8` | no | - | - | `8` | $-\infty$ |
| 3 | `-6` | `2` | yes (`[1,12,-5,-6]`) | `2 / 4 = 0.50` | `nums[0] = 1` | `1` | `0.50` |
| 4 | `50` | `51` | yes (`[12,-5,-6,50]`) | `51 / 4 = 12.75` | `nums[1] = 12` | `39` | `12.75` |
| 5 | `3` | `42` | yes (`[-5,-6,50,3]`) | `42 / 4 = 10.50` | `nums[2] = -5` | `47` | `12.75` |

**Ordering of operations:** Addition occurs first; eviction occurs *after* recording the window average. For `i < k - 1`, the window is still accumulating its initial `k` elements. Once `i >= k - 1`, the window is full, so the average is evaluated and `nums[i - k + 1]` is subtracted before the next iteration.

## Approach 1: Summing Every Length-$k$ Window ($O(nk)$)

Summing `k` elements from each starting position `0..n - k` is straightforward but performs redundant additions across overlapping windows, running in $O(nk)$ time.

## Approach 2: Fixed-Size Running Sum (Optimal)

```kotlin
class MaximumAverageSubarray_I {
    /**
     * @param nums input array
     * @param k    window size
     * @return     maximum average of any length-k subarray
     */
    fun findMaxAverage(nums: IntArray, k: Int): Double {
        var windowSum = 0.0
        var maxAverage = Double.NEGATIVE_INFINITY      // not 0: negative windows must count

        for (i in nums.indices) {
            windowSum += nums[i]                       // the entering element

            if (i >= k - 1) {                          // window is full
                maxAverage = maxOf(maxAverage, windowSum / k)
                windowSum -= nums[i - k + 1]           // the leaving element
            }
        }
        return maxAverage
    }
}
```

```java
public class MaximumAverageSubarray {
    /**
     * @param nums input array
     * @param k    window size
     * @return     maximum average of any length-k subarray
     */
    public double findMaxAverage(int[] nums, int k) {
        double windowSum = 0;
        double maxAverage = Double.NEGATIVE_INFINITY;   // not 0: negative windows must count

        for (int i = 0; i < nums.length; i++) {
            windowSum += nums[i];                       // the entering element

            if (i >= k - 1) {                           // window is full
                maxAverage = Math.max(maxAverage, windowSum / k);
                windowSum -= nums[i - k + 1];           // the leaving element
            }
        }

        return maxAverage;
    }
}
```

```cpp
#include <vector>

class MaximumAverageSubarray {
public:
    /**
     * @param nums input array
     * @param k    window size
     * @return     maximum average of any length-k subarray
     */
    double findMaxAverage(std::vector<int>& nums, int k) {
        double windowSum = 0;
        double maxAverage = -1e18;                       // not 0: negative windows must count

        for (int i = 0; i < (int)nums.size(); i++) {
            windowSum += nums[i];                        // the entering element

            if (i >= k - 1) {                            // window is full
                maxAverage = std::max(maxAverage, windowSum / k);
                windowSum -= nums[i - k + 1];            // the leaving element
            }
        }

        return maxAverage;
    }
};
```

```python
def find_max_average(nums: list[int], k: int) -> float:
    """
    @param nums: input array
    @param k:    window size
    @return:     maximum average of any length-k subarray
    """
    window_sum = 0
    max_average = float("-inf")          # not 0: negative windows must count

    for i, num in enumerate(nums):
        window_sum += num                # the entering element

        if i >= k - 1:                   # window is full
            max_average = max(max_average, window_sum / k)
            window_sum -= nums[i - k + 1]   # the leaving element

    return max_average
```

```rust
impl Solution {
    /// @param nums input array
    /// @param k    window size
    /// @return     maximum average of any length-k subarray
    pub fn find_max_average(nums: Vec<i32>, k: i32) -> f64 {
        let k = k as usize;
        let mut window_sum = 0f64;
        let mut max_average = f64::NEG_INFINITY;

        for i in 0..nums.len() {
            window_sum += nums[i] as f64;

            if i >= k - 1 {
                max_average = max_average.max(window_sum / k as f64);
                window_sum -= nums[i - k + 1] as f64;
            }
        }

        max_average
    }
}
```

## Dry Run

**Input:** `nums = [1,12,-5,-6,50,3]`, `k = 4`.

```
windowSum = 0, maxAverage = -inf

i=0 (1):  sum=1.    window not full.
i=1 (12): sum=13.   not full.
i=2 (-5): sum=8.    not full.
i=3 (-6): sum=2.    FULL: avg = 2/4 = 0.5 -> max=0.5.  remove nums[0]=1 -> sum=1.
i=4 (50): sum=51.   FULL: avg = 51/4 = 12.75 -> max=12.75.  remove nums[1]=12 -> sum=39.
i=5 (3):  sum=42.   FULL: avg = 42/4 = 10.5.  max stays 12.75.

Output: 12.75 ✓   (the window [12,-5,-6,50])
```

From `i = 3` onward, each addition is paired with a subsequent subtraction so `windowSum` always equals the sum of the active length-`k` subarray. Initializing `maxAverage` to $-\infty$ ensures negative averages are compared accurately.

## Complexity

Let $n = |\text{nums}|$ denote the array length.

**Time.** One pass with $O(1)$ work per element:

$$
T(n) = O(n)
$$

Each element is added to `windowSum` once upon entry and subtracted at most once upon departure.

**Space.** Two scalar accumulators:

$$
S(n) = O(1)
$$

Only `windowSum` and `maxAverage` are maintained alongside the loop index.

## Variants and Follow-Ups

- **Maximum Sum Of Distinct Subarrays With Length K** ([`src/main/kotlin/sliding_window/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/sliding_window/)): adds a uniqueness constraint to the fixed-size window, tracked via a frequency map or set.
- **Sliding Window Maximum** ([15.6](sliding-window-maximum.md)): queries the maximum element rather than the sum over each length-`k` window, requiring a monotonic deque.
- **Maximum Erasure Value** ([15.9](maximum-erasure-value.md)): maximizes the sum over a variable-length window of distinct elements.
- **Precision note:** Tracking the maximum integer sum and dividing by `k` once at return time avoids repeated floating-point divisions and eliminates intermediate rounding, while accumulating in 64-bit `Double` (or `Long`) prevents 32-bit integer overflow.
