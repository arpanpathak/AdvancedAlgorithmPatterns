# 15.9 Maximum Erasure Value

> **Source:** [`src/main/kotlin/sliding_window/MaximumErasureValue.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/MaximumErasureValue.kt)
> **Pattern:** all-unique window with a sum · **Core page**

## The Problem

Given an array of positive integers `nums`, erase one contiguous subarray whose elements are **all pairwise distinct**. The score (erasure value) gained is equal to the sum of the elements in that erased subarray. Return the **maximum score** achievable from a single valid subarray.

- Constraints: $1 \le n \le 10^5$; $1 \le \text{nums}[i] \le 10^4$; elements are strictly positive integers whose sums fit in 32-bit signed `Int`.

## Examples

```
Input:  nums = [4, 2, 4, 5, 6]
Output: 17
Explanation: The entire array repeats 4 and is invalid. The optimal all-distinct
  contiguous subarray is [2, 4, 5, 6] (indices [1, 4]), yielding sum
  2 + 4 + 5 + 6 = 17.
```

```
Input:  nums = [5, 2, 1, 2, 5, 2, 1, 2, 5]
Output: 8
Explanation: The maximum-sum all-distinct subarrays are [5, 2, 1] (indices [0, 2])
  and [1, 2, 5] (indices [2, 4] and [6, 8]), each with sum 5 + 2 + 1 = 8.
  Any longer subarray repeats at least one value.
```

<figure>
<img src="../figures/ch15_maximum_erasure_value.svg" alt="Maximum Erasure Value diagram"/>
</figure>

## Intuition: All-Unique Window with Running Sum

Trace `nums = [4, 2, 4, 5, 6]` concretely. Expanding from index `0` builds `[4]` (sum `4`) and `[4, 2]` (sum `6`). When a second `4` arrives at index `2`, the window cannot hold two `4`s, so the left boundary evicts `nums[0] = 4` (subtracting `4` from the sum) while preserving `2` inside the window. Inserting the new `4` yields `[2, 4]` (sum `6`), which then expands cleanly across `5` and `6` to form `[2, 4, 5, 6]` with maximum sum `17`.

### Why the Baseline Fails

Let $n = |\text{nums}|$ denote the array length. Evaluating every subarray by starting a fresh hash set and running sum at each index `left` requires $O(n^2)$ time in the worst case (for example, when all elements are distinct). When a duplicate is encountered at `right`, restarting at `left + 1` discards the distinctness and partial sum already established for `nums[left + 1..right - 1]`.

### The Structural Invariant

The uniqueness constraint matches [15.1](longest-substring-without-repeating-characters.md), while the objective shifts from maximizing length to maximizing **sum**. Because all elements of `nums` are positive (`nums[i] > 0`), extending a valid unique window strictly increases its sum, and contracting a window removes elements from the left without introducing duplicates. Physically, whenever the incoming element `num` is already in `set`, the inner `while` loop advances `windowStart`, removes `nums[windowStart]` from `set`, and subtracts it from `windowSum` until the earlier duplicate is evicted. The algorithm couples the hash set and `windowStart` with the running `windowSum`:

```
for num in nums:
    while set.contains(num):          # shrink until the duplicate is out
        windowSum -= nums[windowStart]
        set.remove(nums[windowStart++])
    windowSum += num
    maxSum = max(maxSum, windowSum)
    set.add(num)
return maxSum
```

<div class="callout keyidea">
<span class="label">Key idea</span>

The hash set and `windowSum` are updated in strict lockstep on every insertion and eviction. Immediately after the contraction loop evicts the earlier copy of `num` and inserts the new `num`, the window `[windowStart, right]` is the *longest* duplicate-free subarray ending at `right`; because all entries are positive, it is also the *maximum-sum* valid subarray ending at `right`.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The optimality of keeping `windowStart` as far left as possible depends on every element being positive (`nums[i] > 0`). If negative integers were permitted, a shorter suffix of `[windowStart, right]` could achieve a strictly larger sum than the maximal unique window ending at `right`, breaking the greedy sum invariant.

</div>

### Intermediate State Progression (`nums = [4, 2, 4, 5, 6]`)

| Index | Incoming `num` | Duplicate in `set`? | Evicted Elements | Active Window | `windowSum` | `maxSum` |
|-------|----------------|---------------------|------------------|---------------|-------------|----------|
| 0 | `4` | no | none | `[4]` | `4` | `4` |
| 1 | `2` | no | none | `[4, 2]` | `6` | `6` |
| 2 | `4` | yes | `nums[0] = 4` (`start = 1`) | `[2, 4]` | `6` | `6` |
| 3 | `5` | no | none | `[2, 4, 5]` | `11` | `11` |
| 4 | `6` | no | none | `[2, 4, 5, 6]` | `17` | `17` |

**Why use a `while` loop to contract?** When an incoming element `num` duplicates an element inside the current window, every element from `windowStart` through the earlier occurrence of `num` must be evicted and subtracted from `windowSum`. Each element is inserted once and evicted at most once, bounding the total loop iterations by $2n$ in $O(1)$ amortized time per element, analogous to [15.5](minimum-size-subarray-sum.md).

## Approach 1: Exhaustive Subarray Checking ($O(n^2)$)

Evaluating every subarray and checking distinctness with a fresh set per start index is correct but requires quadratic time.

## Approach 2: Shrink-on-Duplicate Window with Running Sum (Optimal)

```kotlin
class MaximumErasureValue {
    /**
     * @param nums input array
     * @return     max sum of a subarray with all distinct elements
     */
    fun maximumUniqueSubarray(nums: IntArray): Int {
        val set = mutableSetOf<Int>()
        var (windowSum, windowStart, maxSum) = listOf(0, 0, 0)

        nums.forEach { num ->
            while (set.contains(num)) {           // shrink past the duplicate
                windowSum -= nums[windowStart]
                set.remove(nums[windowStart++])
            }
            windowSum += num
            maxSum = maxOf(maxSum, windowSum)
            set.add(num)
        }
        return maxSum
    }
}
```

```java
import java.util.*;

public class MaximumErasureValue {
    /**
     * @param nums input array
     * @return     max sum of a subarray with all distinct elements
     */
    public int maximumUniqueSubarray(int[] nums) {
        Set<Integer> set = new HashSet<>();
        int sum = 0, start = 0, best = 0;

        for (int num : nums) {
            while (set.contains(num)) {            // shrink past the duplicate
                sum -= nums[start];
                set.remove(nums[start++]);
            }
            sum += num;
            best = Math.max(best, sum);
            set.add(num);
        }

        return best;
    }
}
```

```cpp
#include <unordered_set>
#include <vector>

class MaximumErasureValue {
public:
    /**
     * @param nums input array
     * @return     max sum of a subarray with all distinct elements
     */
    int maximumUniqueSubarray(std::vector<int>& nums) {
        std::unordered_set<int> set;
        int sum = 0, start = 0, best = 0;

        for (int num : nums) {
            while (set.count(num)) {               // shrink past the duplicate
                sum -= nums[start];
                set.erase(nums[start++]);
            }
            sum += num;
            best = std::max(best, sum);
            set.insert(num);
        }

        return best;
    }
};
```

```python
def maximum_unique_subarray(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     max sum of a subarray with all distinct elements
    """
    seen = set()
    total = best = 0
    start = 0

    for num in nums:
        while num in seen:               # shrink past the duplicate
            total -= nums[start]
            seen.remove(nums[start])
            start += 1
        total += num
        best = max(best, total)
        seen.add(num)

    return best
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param nums input array
    /// @return     max sum of a subarray with all distinct elements
    pub fn maximum_unique_subarray(nums: Vec<i32>) -> i32 {
        let mut seen = HashSet::new();
        let (mut total, mut start, mut best) = (0, 0, 0);

        for &num in &nums {
            while seen.contains(&num) {
                total -= nums[start];
                seen.remove(&nums[start]);
                start += 1;
            }
            total += num;
            best = best.max(total);
            seen.insert(num);
        }

        best
    }
}
```

## Dry Run

**Input:** `nums = [4,2,4,5,6]`.

```
set = {}, sum = 0, start = 0, best = 0

num = 4 (idx 0): not in set -> sum = 4, best = 4, set = {4}
num = 2 (idx 1): not in set -> sum = 6, best = 6, set = {4, 2}
num = 4 (idx 2): in set -> evict nums[0] = 4: sum = 2, start = 1, set = {2}
                 4 is no longer in set -> loop stops
                 add 4: sum = 6, best = 6, set = {2, 4}   (window [2, 4])
num = 5 (idx 3): not in set -> sum = 11, best = 11, set = {2, 4, 5}
num = 6 (idx 4): not in set -> sum = 17, best = 17, set = {2, 4, 5, 6}

Output: 17 ✓   (the subarray [2, 4, 5, 6])
```

At index 2, the `while` loop stops immediately after evicting `nums[0] = 4`, because `4` is no longer in `seen`. Preserving `2` in the active window allows the subsequent elements `5` and `6` to form the optimal subarray `[2, 4, 5, 6]` of sum 17.

## Complexity

Let $n = |\text{nums}|$ denote the array length.

**Time.** Each element is inserted into and removed from the set at most once:

$$
T(n) = O(n)
$$

Because `windowStart` only moves rightward, the outer scan and inner `while` loop together perform at most $2n$ set and sum updates.

**Space.** The hash set stores at most $n$ distinct elements:

$$
S(n) = O(n)
$$

In the worst case where all elements of `nums` are distinct, `set` grows to hold all $n$ values simultaneously.

## Variants and Follow-Ups

- **Longest Substring Without Repeating Characters** ([15.1](longest-substring-without-repeating-characters.md)): optimizes length instead of sum under the identical uniqueness invariant.
- **Minimum Window Substring** ([15.2](minimum-window-substring.md)): applies variable-size contraction to satisfy a frequency-coverage predicate.
- **Prefix-sum alternative:** Combining a last-index map with a prefix-sum array allows `windowStart` to jump directly past the duplicate in $O(1)$ without a `while` loop, computing the window sum as `prefix[right + 1] - prefix[windowStart]` in the same $O(n)$ time and space.
