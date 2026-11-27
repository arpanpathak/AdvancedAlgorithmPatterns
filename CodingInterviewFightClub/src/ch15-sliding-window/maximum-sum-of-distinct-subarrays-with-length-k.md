# Maximum Sum of Distinct Subarrays With Length K

> **Source:** [`src/main/kotlin/sliding_window/MaximumSumOfDistinctSubarraysWithLengthK.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/MaximumSumOfDistinctSubarraysWithLengthK.kt)
> **Pattern:** sliding window with hash set uniqueness guard · **Core page**

## The Problem

Given an integer array `nums` and a positive integer `k`, return the **maximum subarray sum** among all contiguous subarrays of `nums` that satisfy both:

1. The subarray has length exactly `k`.
2. All `k` elements in the subarray are pairwise distinct.

If no such subarray exists, return `0`.

- Constraints: $1 \le k \le |\text{nums}| \le 10^5$; $1 \le \text{nums}[i] \le 10^5$. Because the sum of up to $10^5$ elements each up to $10^5$ can reach $10^{10}$, the return type is a 64-bit integer (`Long` / `long long` / `i64`).

## Examples

```
Input:  nums = [1, 5, 4, 2, 9, 9, 9], k = 3
Output: 15
Explanation:
  [1, 5, 4] -> distinct, sum = 10
  [5, 4, 2] -> distinct, sum = 11
  [4, 2, 9] -> distinct, sum = 15 (maximum)
  [2, 9, 9] -> duplicate 9 (invalid)
  [9, 9, 9] -> duplicate 9 (invalid)
```

```
Input:  nums = [4, 4, 4], k = 3
Output: 0
Explanation: No length-3 subarray contains 3 distinct elements.
```

<figure>
<img src="../figures/ch15_maximum_sum_of_distinct_subarrays_with_length_k.svg" alt="Maximum Sum of Distinct Subarrays With Length K diagram"/>
</figure>

## Intuition: Maintaining a Duplicate-Free Window Bounded by $k$

Trace `nums = [1, 5, 4, 2, 9, 9, 9]` with `k = 3`. Maintain a hash set `window` of the elements currently in `[windowStart, i]` and their running 64-bit sum `windowSum`.

- `i = 0, 1, 2` (`1, 5, 4`): none is in `window` and size stays `< 3` before insertion. After adding `4`, `window = {1, 5, 4}` has size `3`, `windowSum = 10`, `maxSum = 10`.
- `i = 3` (`2`): `window.size == 3`, so evict `nums[0] = 1` (`windowSum = 9`, `windowStart = 1`), then insert `2`. Now `window = {5, 4, 2}`, `windowSum = 11`, `maxSum = 11`.
- `i = 4` (`9`): `window.size == 3`, so evict `nums[1] = 5` (`windowSum = 6`, `windowStart = 2`), then insert `9`. Now `window = {4, 2, 9}`, `windowSum = 15`, `maxSum = 15`.
- `i = 5` (`9`): `9` is already in `window`. The `while` loop evicts `4`, `2`, and `9` in sequence (`windowStart` advances to `5`, `windowSum = 0`), then inserts the new `9`. Now `window = {9}`, size `1 < 3`.
- `i = 6` (`9`): again evicts the previous `9` (`windowStart = 6`), leaving `window = {9}`, size `1`. Final `maxSum = 15`.

### Why the Baseline Fails

Let $n = |\text{nums}|$ and $k$ be the required subarray length. Testing each of the $n - k + 1$ length-$k$ windows from scratch by building a fresh hash set and summing its $k$ elements takes $O(n \cdot k)$ time, which reaches $2.5 \times 10^9$ operations when $n = 10^5$ and $k = 5 \times 10^4$.

### The Structural Invariant

At every index `i` after executing the `while` loop and inserting `nums[i]`, three invariants hold simultaneously:

1. **Uniqueness:** Every element in `nums[windowStart..i]` is pairwise distinct, so `window.size == i - windowStart + 1`.
2. **Length cap:** Because the `while` loop shrinks whenever `window.size == k`, the window size after insertion never exceeds `k`.
3. **Exact running sum:** `windowSum` equals $\sum_{j = \text{windowStart}}^{i} \text{nums}[j]$ in 64-bit arithmetic.

Whenever `window.size == k`, the subarray `nums[windowStart..i]` is guaranteed to be a valid distinct length-$k$ subarray, and updating `maxSum = max(maxSum, windowSum)` captures every valid candidate ending at `i`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Combining `window.contains(nums[i]) || window.size == k` into a single `while` condition enforces both the distinctness invariant and the length-$k$ cap simultaneously, eliminating the need for a frequency map or a separate duplicate counter.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Both `windowSum` and `maxSum` must use 64-bit signed integers (`Long` in Kotlin/Java, `long long` in C++, `i64` in Rust). With $k = 10^5$ and values up to $10^5$, the window sum can reach $10^{10}$, overflowing a 32-bit signed integer ($2.14 \times 10^9$).

</div>

### Intermediate State Progression (`nums = [1, 5, 4, 2, 9, 9, 9]`, `k = 3`)

| `i` | `nums[i]` | Evicted from Left | `windowStart` | `window` | `windowSum` | `maxSum` |
|-----|-----------|-------------------|---------------|----------|-------------|----------|
| 0 | `1` | none | `0` | `{1}` | `1` | `0` |
| 1 | `5` | none | `0` | `{1, 5}` | `6` | `0` |
| 2 | `4` | none | `0` | `{1, 5, 4}` | `10` | `10` |
| 3 | `2` | `1` (size cap) | `1` | `{5, 4, 2}` | `11` | `11` |
| 4 | `9` | `5` (size cap) | `2` | `{4, 2, 9}` | `15` | `15` |
| 5 | `9` | `4, 2, 9` (dup) | `5` | `{9}` | `9` | `15` |
| 6 | `9` | `9` (dup) | `6` | `{9}` | `9` | `15` |

## Approach 1: Brute-Force Window Verification ($O(n \cdot k)$ Time, $O(k)$ Space)

For every starting index `start` in `0 .. n - k`, iterate over `start .. start + k - 1`, inserting elements into a fresh hash set and accumulating their sum. If all `k` elements are distinct, update `maxSum`. This performs $O(k)$ work per window, totaling $O(n \cdot k)$ time.

## Approach 2: Sliding Window with Hash Set (Optimal)

```kotlin
class MaximumSumOfDistinctSubarraysWithLengthK {
    fun maximumSubarraySum(nums: IntArray, k: Int): Long {
        if (nums.size < k) {
            return 0
        }

        val window = mutableSetOf<Int>()
        var (windowSum, maxSum) = 0L to 0L
        var windowStart = 0

        for (i in nums.indices) {

            // If the current element is already in the set or the set size has reached 'k',
            // then we slide the window to the right until the set can accommodate the current element

            while (window.contains(nums[i]) || window.size == k) {
                window.remove(nums[windowStart])
                windowSum -= nums[windowStart++]
            }

            windowSum += nums[i]
            window.add(nums[i])

            if (window.size == k) {
                maxSum = maxOf(maxSum, windowSum)
            }
        }

        return maxSum
    }
}
```

```java
import java.util.HashSet;
import java.util.Set;

public class MaximumSumOfDistinctSubarraysWithLengthK {
    public long maximumSubarraySum(int[] nums, int k) {
        if (nums.length < k) {
            return 0L;
        }

        Set<Integer> window = new HashSet<>();
        long windowSum = 0L;
        long maxSum = 0L;
        int windowStart = 0;

        for (int i = 0; i < nums.length; i++) {
            while (window.contains(nums[i]) || window.size() == k) {
                window.remove(nums[windowStart]);
                windowSum -= nums[windowStart++];
            }

            windowSum += nums[i];
            window.add(nums[i]);

            if (window.size() == k) {
                maxSum = Math.max(maxSum, windowSum);
            }
        }

        return maxSum;
    }
}
```

```cpp
#include <algorithm>
#include <unordered_set>
#include <vector>

class MaximumSumOfDistinctSubarraysWithLengthK {
public:
    long long maximumSubarraySum(const std::vector<int>& nums, int k) {
        if (static_cast<int>(nums.size()) < k) {
            return 0;
        }

        std::unordered_set<int> window;
        long long windowSum = 0;
        long long maxSum = 0;
        int windowStart = 0;

        for (int i = 0; i < static_cast<int>(nums.size()); i++) {
            while (window.count(nums[i]) || static_cast<int>(window.size()) == k) {
                window.erase(nums[windowStart]);
                windowSum -= nums[windowStart++];
            }

            windowSum += nums[i];
            window.insert(nums[i]);

            if (static_cast<int>(window.size()) == k) {
                maxSum = std::max(maxSum, windowSum);
            }
        }

        return maxSum;
    }
};
```

```python
class MaximumSumOfDistinctSubarraysWithLengthK:
    def maximum_subarray_sum(self, nums: list[int], k: int) -> int:
        if len(nums) < k:
            return 0

        window: set[int] = set()
        window_sum = 0
        max_sum = 0
        window_start = 0

        for num in nums:
            while num in window or len(window) == k:
                left_val = nums[window_start]
                window.remove(left_val)
                window_sum -= left_val
                window_start += 1

            window_sum += num
            window.add(num)

            if len(window) == k:
                max_sum = max(max_sum, window_sum)

        return max_sum
```

```rust
use std::collections::HashSet;

impl Solution {
    pub fn maximum_subarray_sum(nums: Vec<i32>, k: i32) -> i64 {
        let k = k as usize;
        if nums.len() < k {
            return 0;
        }

        let mut window: HashSet<i32> = HashSet::with_capacity(k);
        let mut window_sum: i64 = 0;
        let mut max_sum: i64 = 0;
        let mut window_start: usize = 0;

        for &num in &nums {
            while window.contains(&num) || window.len() == k {
                let left_val = nums[window_start];
                window.remove(&left_val);
                window_sum -= left_val as i64;
                window_start += 1;
            }

            window_sum += num as i64;
            window.insert(num);

            if window.len() == k {
                max_sum = max_sum.max(window_sum);
            }
        }

        max_sum
    }
}
```

## Dry Run

**Input:** `nums = [1, 5, 4, 2, 9, 9, 9]`, `k = 3`.

```
i=0 (1): add 1                | win={1}      sum=1   max=0
i=1 (5): add 5                | win={1,5}    sum=6   max=0
i=2 (4): add 4                | win={1,5,4}  sum=10  size==3 -> max=10
i=3 (2): evict 1; add 2       | win={5,4,2}  sum=11  size==3 -> max=11
i=4 (9): evict 5; add 9       | win={4,2,9}  sum=15  size==3 -> max=15
i=5 (9): evict 4,2,9; add 9   | win={9}      sum=9   size==1
i=6 (9): evict 9; add 9       | win={9}      sum=9   size==1

Output: 15
```

## Complexity

Let $n = |\text{nums}|$ and $k$ be the target subarray length.

**Time.** Each element is inserted into `window` once and removed from `window` at most once as `windowStart` advances monotonically from `0` to at most $n$:

$$
T(n) = O(n)
$$

with $O(1)$ expected time per hash-set lookup, insertion, and deletion.

**Space.** The hash set `window` never exceeds $k$ distinct elements:

$$
S(n, k) = O(k)
$$

## Variants and Follow-Ups

- **Maximum Erasure Value** ([maximum-erasure-value.md](maximum-erasure-value.md)): drops the fixed-length constraint `k`, maximizing the sum of *any* distinct-element subarray using the same hash-set sliding window.
- **Longest Substring Without Repeating Characters** ([longest-substring-without-repeating-characters.md](longest-substring-without-repeating-characters.md)): maximizes window length rather than sum under the identical distinctness invariant.
- **Fixed-width frequency map variant:** Maintaining a frequency map over `[i - k + 1, i]` and checking `freq.size == k` achieves the same $O(n)$ time and $O(k)$ space, and generalizes directly to requiring at least $m$ distinct elements inside every length-$k$ window.
