# Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit

> **Source:** [`src/main/kotlin/sliding_window/LongestContinuousSubarrayWithAbsoluteDifferenceLessThanOrEqualToLimit.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/LongestContinuousSubarrayWithAbsoluteDifferenceLessThanOrEqualToLimit.kt)
> **Pattern:** variable sliding window with dual monotonic deques · **Core page**

## The Problem

Given an integer array `nums` and a non-negative integer `limit`, return the length of the **longest** non-empty contiguous subarray such that the absolute difference between any two elements in the subarray is at most `limit`:

$$
\max_{i \in [l, r]} \text{nums}[i] - \min_{i \in [l, r]} \text{nums}[i] \le \text{limit}
$$

- Constraints: $1 \le |\text{nums}| \le 10^5$; $1 \le \text{nums}[i] \le 10^9$; $0 \le \text{limit} \le 10^9$.

## Examples

```
Input:  nums = [8, 2, 4, 7], limit = 4
Output: 2
Explanation: Subarrays [2, 4] (|2 - 4| = 2 <= 4) and [4, 7] (|4 - 7| = 3 <= 4)
             have length 2. Any length-3 subarray exceeds limit = 4.
```

```
Input:  nums = [10, 1, 2, 4, 7, 2], limit = 5
Output: 4
Explanation: Subarray [2, 4, 7, 2] has max 7 and min 2, with 7 - 2 = 5 <= 5.
```

<figure>
<img src="../figures/ch15_longest_continuous_subarray_with_abs_diff_limit.svg" alt="Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit diagram"/>
</figure>

## Intuition: Tracking Window Extremes with Dual Monotonic Deques

Trace `nums = [8, 2, 4, 7]` with `limit = 4`. Maintain two deques over the current window `[left, right]`: `maxQueue` (monotone non-increasing, front holds the window maximum) and `minQueue` (monotone non-decreasing, front holds the window minimum).

- `right = 0` (`8`): `maxQueue = [8]`, `minQueue = [8]`. Diff `8 - 8 = 0 <= 4`. Window `[0, 0]`, length `1`.
- `right = 1` (`2`): `maxQueue = [8, 2]`, `minQueue = [2]` (`8` popped from back). Diff `8 - 2 = 6 > 4`. Shrink `left = 0` (`8`): `maxQueue.first() == 8` pops `8`, advancing `left` to `1`. Now `maxQueue = [2]`, `minQueue = [2]`, diff `0 <= 4`. Length `1`.
- `right = 2` (`4`): `maxQueue = [4]` (`2` popped), `minQueue = [2, 4]`. Diff `4 - 2 = 2 <= 4`. Window `[1, 2]`, length `2`.
- `right = 3` (`7`): `maxQueue = [7]` (`4` popped), `minQueue = [2, 4, 7]`. Diff `7 - 2 = 5 > 4`. Shrink `left = 1` (`2`): `minQueue.first() == 2` pops `2`, advancing `left` to `2`. Now `maxQueue = [7]`, `minQueue = [4, 7]`, diff `7 - 4 = 3 <= 4`. Window `[2, 3]`, length `2`.

### Why the Baseline Fails

Let $n = |\text{nums}|$. Checking every pair of endpoints $(l, r)$ takes $O(n^2)$ time even when tracking running min and max incrementally. Maintaining a balanced BST (`TreeMap` / `std::multiset`) over the active sliding window reduces each insertion and deletion to $O(\log n)$, yielding $O(n \log n)$ total time, but still pays a logarithmic factor for full sorted order when only the two extremes ($\max$ and $\min$) are queried.

### The Structural Invariant

The validity condition $\max(l, r) - \min(l, r) \le \text{limit}$ is **hereditary** (monotone under subarrays): if `[l, r]` is valid, every sub-interval `[l', r']` inside `[l, r]` is also valid because shrinking a window can only decrease its maximum and increase its minimum. Consequently, the leftmost valid boundary $l^{\star}(r)$ is monotone non-decreasing in $r$, justifying a two-pointer sliding window.

To query $\max(l, r)$ and $\min(l, r)$ in $O(1)$ time while supporting $O(1)$ amortized insertion at `right` and removal at `left`:

1. **Decreasing `maxQueue`:** Before pushing `nums[right]`, pop elements strictly smaller than `nums[right]` from the back. Retaining equal values (`>` rather than `>=`) ensures that when duplicate maxima exist in the window, evicting one copy at `left` leaves the remaining copies intact in `maxQueue`.
2. **Increasing `minQueue`:** Before pushing `nums[right]`, pop elements strictly greater than `nums[right]` from the back. Retaining equal values (`<` rather than `<=`) preserves duplicate minima on eviction.
3. **Front synchronization:** While `maxQueue.first() - minQueue.first() > limit`, if `maxQueue.first() == nums[left]` pop `maxQueue` from the front; if `minQueue.first() == nums[left]` pop `minQueue` from the front; then increment `left`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every element enters each deque once and leaves each deque at most once (either evicted from the back by dominance or removed from the front as `left` advances). Total deque operations are bounded by $4n$, achieving $O(n)$ total time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Because the deques store **values** rather than indices, the back-eviction loops must use strict inequalities (`nums[right] > maxQueue.last()` and `nums[right] < minQueue.last()`). Using `>=` or `<=` would collapse duplicate values into a single entry, causing a later `left` eviction of the first copy to prematurely remove the value while a second copy still resides inside the window.

</div>

### Intermediate State Progression (`nums = [8, 2, 4, 7]`, `limit = 4`)

| `right` | `nums[right]` | `maxQueue` after push | `minQueue` after push | Shrink `left` | Final `[left, right]` | `result` |
|---------|---------------|-----------------------|-----------------------|---------------|-----------------------|----------|
| 0 | `8` | `[8]` | `[8]` | none (`8-8=0`) | `[0, 0]` | `1` |
| 1 | `2` | `[8, 2]` | `[2]` | `left: 0 -> 1`, pop `8` from max | `[1, 1]` | `1` |
| 2 | `4` | `[4]` | `[2, 4]` | none (`4-2=2`) | `[1, 2]` | `2` |
| 3 | `7` | `[7]` | `[2, 4, 7]` | `left: 1 -> 2`, pop `2` from min | `[2, 3]` | `2` |

## Approach 1: Sliding Window with Balanced BST (`TreeMap` / `std::multiset`) ($O(n \log n)$)

Insert `nums[right]` into an ordered multiset or frequency map (`TreeMap` in Java, `std::multiset` in C++). While `lastKey() - firstKey() > limit`, decrement and remove `nums[left]` and increment `left`. Each element is inserted and removed once, costing $O(n \log n)$ time and $O(n)$ space.

## Approach 2: Sliding Window with Dual Monotonic Deques (Optimal)

```kotlin
class LongestContinuousSubarrayWithAbsoluteDifferenceLessThanOrEqualToLimit {
    fun longestSubarray(nums: IntArray, limit: Int): Int {
        val maxQueue = ArrayDeque<Int>()
        val minQueue = ArrayDeque<Int>()

        var left = 0
        var result = 0

        for (right in nums.indices) {
            // Maintain maxQueue in decreasing order
            while (maxQueue.isNotEmpty() && nums[right] > maxQueue.last()) {
                maxQueue.removeLast()
            }
            maxQueue.addLast(nums[right])

            // Maintain minQueue in increasing order
            while (minQueue.isNotEmpty() && nums[right] < minQueue.last()) {
                minQueue.removeLast()
            }
            minQueue.addLast(nums[right])

            // Shrink window if diff between max and min exceeds limit
            while (maxQueue.first() - minQueue.first() > limit) {
                if (maxQueue.first() == nums[left]) maxQueue.removeFirst()
                if (minQueue.first() == nums[left]) minQueue.removeFirst()
                left++
            }

            result = maxOf(result, right - left + 1)
        }

        return result
    }
}
```

```java
import java.util.ArrayDeque;
import java.util.Deque;

public class LongestContinuousSubarrayWithAbsoluteDifferenceLessThanOrEqualToLimit {
    public int longestSubarray(int[] nums, int limit) {
        Deque<Integer> maxQueue = new ArrayDeque<>();
        Deque<Integer> minQueue = new ArrayDeque<>();

        int left = 0;
        int result = 0;

        for (int right = 0; right < nums.length; right++) {
            while (!maxQueue.isEmpty() && nums[right] > maxQueue.peekLast()) {
                maxQueue.pollLast();
            }
            maxQueue.offerLast(nums[right]);

            while (!minQueue.isEmpty() && nums[right] < minQueue.peekLast()) {
                minQueue.pollLast();
            }
            minQueue.offerLast(nums[right]);

            while (maxQueue.peekFirst() - minQueue.peekFirst() > limit) {
                if (maxQueue.peekFirst() == nums[left]) maxQueue.pollFirst();
                if (minQueue.peekFirst() == nums[left]) minQueue.pollFirst();
                left++;
            }

            result = Math.max(result, right - left + 1);
        }

        return result;
    }
}
```

```cpp
#include <algorithm>
#include <deque>
#include <vector>

class LongestContinuousSubarrayWithAbsoluteDifferenceLessThanOrEqualToLimit {
public:
    int longestSubarray(const std::vector<int>& nums, int limit) {
        std::deque<int> maxQueue;
        std::deque<int> minQueue;

        int left = 0;
        int result = 0;

        for (int right = 0; right < static_cast<int>(nums.size()); right++) {
            while (!maxQueue.empty() && nums[right] > maxQueue.back()) {
                maxQueue.pop_back();
            }
            maxQueue.push_back(nums[right]);

            while (!minQueue.empty() && nums[right] < minQueue.back()) {
                minQueue.pop_back();
            }
            minQueue.push_back(nums[right]);

            while (maxQueue.front() - minQueue.front() > limit) {
                if (maxQueue.front() == nums[left]) maxQueue.pop_front();
                if (minQueue.front() == nums[left]) minQueue.pop_front();
                left++;
            }

            result = std::max(result, right - left + 1);
        }

        return result;
    }
};
```

```python
from collections import deque

class LongestContinuousSubarrayWithAbsoluteDifferenceLessThanOrEqualToLimit:
    def longest_subarray(self, nums: list[int], limit: int) -> int:
        max_q: deque[int] = deque()
        min_q: deque[int] = deque()

        left = 0
        result = 0

        for right, val in enumerate(nums):
            while max_q and val > max_q[-1]:
                max_q.pop()
            max_q.append(val)

            while min_q and val < min_q[-1]:
                min_q.pop()
            min_q.append(val)

            while max_q[0] - min_q[0] > limit:
                if max_q[0] == nums[left]:
                    max_q.popleft()
                if min_q[0] == nums[left]:
                    min_q.popleft()
                left += 1

            result = max(result, right - left + 1)

        return result
```

```rust
use std::collections::VecDeque;

impl Solution {
    pub fn longest_subarray(nums: Vec<i32>, limit: i32) -> i32 {
        let mut max_q: VecDeque<i32> = VecDeque::new();
        let mut min_q: VecDeque<i32> = VecDeque::new();

        let mut left = 0usize;
        let mut result = 0usize;

        for (right, &val) in nums.iter().enumerate() {
            while max_q.back().is_some_and(|&back| val > back) {
                max_q.pop_back();
            }
            max_q.push_back(val);

            while min_q.back().is_some_and(|&back| val < back) {
                min_q.pop_back();
            }
            min_q.push_back(val);

            while let (Some(&max_val), Some(&min_val)) = (max_q.front(), min_q.front()) {
                if max_val - min_val <= limit {
                    break;
                }
                if max_val == nums[left] {
                    max_q.pop_front();
                }
                if min_val == nums[left] {
                    min_q.pop_front();
                }
                left += 1;
            }

            result = result.max(right - left + 1);
        }

        result as i32
    }
}
```

## Dry Run

**Input:** `nums = [10, 1, 2, 4, 7, 2]`, `limit = 5`.

```
right=0 (10): maxQ=[10],     minQ=[10],       diff=0<=5  | [0..0] len=1, res=1
right=1 (1):  maxQ=[10,1],   minQ=[1],        diff=9>5   | pop 10, left=1
              maxQ=[1],      minQ=[1],        diff=0<=5  | [1..1] len=1, res=1
right=2 (2):  maxQ=[2],      minQ=[1,2],      diff=1<=5  | [1..2] len=2, res=2
right=3 (4):  maxQ=[4],      minQ=[1,2,4],    diff=3<=5  | [1..3] len=3, res=3
right=4 (7):  maxQ=[7],      minQ=[1,2,4,7],  diff=6>5   | pop 1, left=2
              maxQ=[7],      minQ=[2,4,7],    diff=5<=5  | [2..4] len=3, res=3
right=5 (2):  maxQ=[7,2],    minQ=[2,2],      diff=5<=5  | [2..5] len=4, res=4

Output: 4
```

At `right = 5`, `minQ` retains both copies of `2` (`[2, 2]`), ensuring safe eviction if `left` were to advance past index `2`.

## Complexity

Let $n = |\text{nums}|$.

**Time.** Each element is pushed onto `maxQueue` and `minQueue` once and popped from each at most once, while `left` advances at most $n$ times:

$$
T(n) = O(n)
$$

**Space.** In the worst case (a strictly monotone array), one of the two deques stores all $n$ elements:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Sliding Window Maximum** ([sliding-window-maximum.md](sliding-window-maximum.md)): the single-deque, fixed-width counterpart of this algorithm.
- **Count Continuous Subarrays with Diff $\le 2$:** Uses the exact same dual-deque sliding window, adding `right - left + 1` to the total subarray count at each step instead of taking the maximum.
- **Non-shrinking window optimization:** Because only the maximum length is needed, replacing `while` with `if` on the shrink check preserves the maximum window width seen so far and returns `nums.size - left` at the end.
