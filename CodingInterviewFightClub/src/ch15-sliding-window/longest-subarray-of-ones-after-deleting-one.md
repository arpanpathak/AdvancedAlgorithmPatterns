# 15.10 Longest Subarray Of 1s After Deleting One Element

> **Source:** [`src/main/kotlin/sliding_window/LongestSubArraysOfOneAfterDeletingOneElement.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/LongestSubArraysOfOneAfterDeletingOneElement.kt)
> **Pattern:** zero-count window with one deletion · **Core page**

## The Problem

Given a binary array `nums`, return the length of the longest non-empty contiguous subarray containing only `1`s after deleting **exactly one** element from `nums`. Deleting an element removes it from the array and joins the elements immediately before and after it. The deletion is mandatory even if `nums` contains no zeros (in which case one `1` must be removed); return `0` if no `1` remains after deletion.

- Constraints: $1 \le n \le 10^5$; `nums[i]` $\in \{0, 1\}$.

## Examples

```
Input:  nums = [1, 1, 0, 1]
Output: 3
Explanation: Deleting the 0 at index 2 leaves [1, 1, 1], a contiguous subarray
  of three 1s.
```

```
Input:  nums = [0, 1, 1, 1, 0, 1, 1, 0, 1]
Output: 5
Explanation: Deleting the 0 at index 4 merges the run [1, 1, 1] (indices [1, 3],
  length 3) with [1, 1] (indices [5, 6], length 2) into [1, 1, 1, 1, 1] of length 5.
  Deleting the 0 at index 7 merges lengths 2 and 1 into length 3, so 5 is maximum.
```

```
Input:  nums = [1, 1, 1]
Output: 2
Explanation: Exactly one element must be deleted even though no 0 is present.
  Removing any single 1 leaves [1, 1], giving length 2.
```

<figure>
<img src="../figures/ch15_longest_subarray_of_ones_after_deleting_one.svg" alt="Longest Subarray Of 1s After Deleting One Element diagram"/>
</figure>

## Intuition: A Window with at Most One Zero and Length `window - 1`

Trace `nums = [0, 1, 1, 1, 0, 1, 1, 0, 1]` concretely. A window allowed to hold at most one `0` starts at `[0, 1, 1, 1]` (4 elements, giving `4 - 1 = 3` ones after deleting the `0`). When a second `0` arrives at index `4`, evicting `nums[0] = 0` lets the window expand across indices `1..6` to `[1, 1, 1, 0, 1, 1]` (6 elements); deleting its single `0` merges the two runs of `1`s into `6 - 1 = 5` consecutive ones. On an all-ones input `[1, 1, 1]`, the window never contracts and reaches length `3`, so the same `length - 1` rule yields `3 - 1 = 2` for the mandatory deletion.

### Why the Baseline Fails

Let $n = |\text{nums}|$ be the array length. Trying every candidate deletion index $d \in [0, n - 1]$ and scanning the resulting array for the longest run of `1`s requires $\Theta(n^2)$ time. Even splitting the array into maximal runs of `1`s and merging adjacent runs separated by a single `0` requires separate boundary logic for all-ones and all-zeros inputs.

### The Structural Invariant

Deleting exactly one element to produce a contiguous run of `1`s is equivalent to finding the **longest contiguous subarray `[windowStart, i]` containing at most one `0`** and subtracting `1` from its length (`(i - windowStart + 1) - 1 = i - windowStart`) to account for the mandatory deletion. In the algorithm, whenever `zeroCount > 1`, the inner `while` loop advances `windowStart` until the older `0` exits, and each step records `i - windowStart` as the candidate count of remaining `1`s. This specializes [15.7](max-consecutive-ones-iii.md) to a zero budget of `k = 1`, with the deleted slot excluded from the final count:

```kotlin
var (zeroCount, longestWindow, windowStart) = Triple(0, 0, 0)

for (i in indices) {
    zeroCount += (1 - nums[i])              // count zeros

    while (zeroCount > 1) {                 // shrink to at most one zero
        zeroCount -= (1 - nums[windowStart++])
    }

    longestWindow = maxOf(longestWindow, i - windowStart)   // window length, minus the 0
}
return longestWindow
```

<div class="callout keyidea">
<span class="label">Key idea</span>

A valid window `[windowStart, i]` has length `i - windowStart + 1` and contains either zero or one `0`. Recording `i - windowStart` (length minus 1) handles both cases uniformly without branching: if one `0` is present, deleting it leaves `i - windowStart` ones; if no `0` is present (an all-ones array), one `1` must still be deleted, leaving `i - windowStart = n - 1` ones.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Using `i - windowStart + 1` instead of `i - windowStart` fails on all-ones inputs such as `nums = [1, 1, 1]`, where the problem requires deleting exactly one element so the correct answer is `2`, not `3`.

</div>

### Intermediate State Progression (`nums = [0, 1, 1, 1, 0, 1, 1, 0, 1]`)

| `i` | `nums[i]` | `zeroCount` Before Shrink | Contraction (`zeroCount > 1`) | Active Window `[start..i]` | `i - start` | `longestWindow` |
|-----|-----------|---------------------------|-------------------------------|----------------------------|-------------|-----------------|
| 0 | `0` | 1 | none | `[0]` | 0 | 0 |
| 1..3 | `1, 1, 1` | 1 | none | `[0, 1, 1, 1]` | 3 | 3 |
| 4 | `0` | 2 | evict `nums[0] = 0` (`start = 1`) | `[1, 1, 1, 0]` | 3 | 3 |
| 5 | `1` | 1 | none | `[1, 1, 1, 0, 1]` | 4 | 4 |
| 6 | `1` | 1 | none | `[1, 1, 1, 0, 1, 1]` | 5 | 5 |
| 7 | `0` | 2 | evict `nums[1..4]` until `0` exits (`start = 5`) | `[1, 1, 0]` | 2 | 5 |
| 8 | `1` | 1 | none | `[1, 1, 0, 1]` | 3 | 5 |

**Branchless zero counting (`1 - nums[i]`):** Because every element is either `0` or `1`, the expression `1 - bit` evaluates to `1` for `0` and `0` for `1`, updating `zeroCount` without branching. Whenever `zeroCount` exceeds 1, the `while` loop advances `windowStart` until the invariant is restored.

## Approach 1: Splitting on Zeros and Merging Adjacent Runs ($O(n)$)

Segmenting the array into maximal runs of `1`s and summing adjacent runs separated by a single `0` achieves linear time, but requires explicit handling of boundary cases such as all-ones or all-zeros inputs.

## Approach 2: Zero-Count Sliding Window (Optimal)

```kotlin
class LongestSubArraysOfOneAfterDeletingOneElement {
    /**
     * @param nums binary array
     * @return     longest subarray of 1s after deleting one element
     */
    fun longestSubarray(nums: IntArray): Int {
        var (zeroCount, longestWindow, windowStart) = Triple(0, 0, 0)

        for (i in 0 until nums.size) {
            zeroCount += (1 - nums[i])

            // Shrink while more than one zero: only one can be deleted
            while (zeroCount > 1) {
                zeroCount -= (1 - nums[windowStart++])
            }

            longestWindow = maxOf(longestWindow, i - windowStart)
        }
        return longestWindow
    }
}
```

```java
public class LongestSubarrayOfOnesAfterDeletingOneElement {
    /**
     * @param nums binary array
     * @return     longest subarray of 1s after deleting one element
     */
    public int longestSubarray(int[] nums) {
        int zeros = 0, start = 0, best = 0;

        for (int i = 0; i < nums.length; i++) {
            zeros += 1 - nums[i];

            while (zeros > 1) {
                zeros -= 1 - nums[start++];
            }

            best = Math.max(best, i - start);
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class LongestSubarrayOfOnesAfterDeletingOneElement {
public:
    /**
     * @param nums binary array
     * @return     longest subarray of 1s after deleting one element
     */
    int longestSubarray(std::vector<int>& nums) {
        int zeros = 0, start = 0, best = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            zeros += 1 - nums[i];

            while (zeros > 1) {
                zeros -= 1 - nums[start++];
            }

            best = std::max(best, i - start);
        }

        return best;
    }
};
```

```python
def longest_subarray(nums: list[int]) -> int:
    """
    @param nums: binary array
    @return:     longest subarray of 1s after deleting one element
    """
    zeros = 0
    start = 0
    best = 0

    for i, num in enumerate(nums):
        zeros += 1 - num

        while zeros > 1:
            zeros -= 1 - nums[start]
            start += 1

        best = max(best, i - start)

    return best
```

```rust
impl Solution {
    /// @param nums binary array
    /// @return     longest subarray of 1s after deleting one element
    pub fn longest_subarray(nums: Vec<i32>) -> i32 {
        let mut zeros = 0;
        let mut start = 0;
        let mut best = 0;

        for (i, &num) in nums.iter().enumerate() {
            zeros += 1 - num;

            while zeros > 1 {
                zeros -= 1 - nums[start];
                start += 1;
            }

            best = best.max((i - start) as i32);
        }

        best
    }
}
```

## Dry Run

**Input:** `nums = [0,1,1,1,0,1,1,0,1]`.

```
i=0 (0): zeros=1.  best=0.
i=1 (1): zeros=1.  best=1.
i=2 (1): best=2.
i=3 (1): best=3.        (window [0,1,1,1] -> 3 ones after deleting the 0)
i=4 (0): zeros=2 -> shrink: evict nums[0]=0, zeros=1, start=1.  best=3.  window [1,1,1,0]
i=5 (1): best=4.        (window [1,1,1,0,1] -> 4 ones, delete the 0)
i=6 (1): best=5.        (window [1,1,1,0,1,1] -> 5 ones ✓)
i=7 (0): zeros=2 -> shrink: evict nums[1]=1, zeros=1, start=2.  best=5.
i=8 (1): best=5.

Output: 5 ✓
```

At `i = 6` and `windowStart = 1`, the window `[1, 1, 1, 0, 1, 1]` has length 6, contains one `0`, and yields `6 - 1 = 5` ones after deletion. On the all-ones input `[1, 1, 1]`, the window never contracts and `i - start` evaluates to `0, 1, 2`, returning `2` to reflect the mandatory deletion. On `[1, 1, 0, 1]`, the maximum evaluates to `3`.

## Complexity

Let $n = |\text{nums}|$ denote the array length.

**Time.** Each element enters and exits the window at most once:

$$
T(n) = O(n)
$$

Because `i` advances $n$ times and `windowStart` advances monotonically at most $n$ times, the outer and inner loops perform at most $2n$ updates in total.

**Space.** Constant scalar state:

$$
S(n) = O(1)
$$

Only `zeroCount`, `longestWindow`, and `windowStart` are maintained.

## Variants and Follow-Ups

- **Max Consecutive Ones III** ([15.7](max-consecutive-ones-iii.md)): generalizes the zero budget to an arbitrary $k$ and retains the flipped positions in the length.
- **Maximum Erasure Value** ([15.9](maximum-erasure-value.md)): applies the same shrink-until-valid structure to enforce element uniqueness.
- **Formula verification:** Because the maximal window contains at most one `0` and exactly one element must be deleted, the resulting count of `1`s is always `window_length - 1 = i - windowStart`, uniformly handling both mixed and all-ones inputs without a separate branch.
