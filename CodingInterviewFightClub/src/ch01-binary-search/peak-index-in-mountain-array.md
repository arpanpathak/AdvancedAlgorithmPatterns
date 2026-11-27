# 1.13 Peak Index In A Mountain Array

> **Source:** [`src/main/kotlin/binarysearch/PeakIndexInMountainArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/PeakIndexInMountainArray.kt)
> **Pattern:** monotone slope descent (unimodal) · **Variant page**

## The Problem

A **mountain array** is an array that strictly increases up to a peak index `i`, then strictly decreases:

$$
arr[0] < arr[1] < \cdots < arr[i] > arr[i+1] > \cdots > arr[n-1]
$$

The input `arr` is guaranteed to be a mountain array. Return the **peak index** `i`.

- Constraints: $3 \le n \le 10^4$, and `arr` is a mountain by construction.

## Examples

```
Example 1
Input:  arr = [0, 1, 0]
Output: 1
Explanation: The values strictly increase from arr[0] = 0 to arr[1] = 1 and strictly decrease to arr[2] = 0, so the unique peak index is 1.

Example 2
Input:  arr = [0, 2, 1, 0]
Output: 1
Explanation: arr[0] = 0 < arr[1] = 2 > arr[2] = 1 > arr[3] = 0, so the maximum occurs at 0-based index 1.

Example 3
Input:  arr = [0, 1, 2, 3, 6, 5, 4, 3]
Output: 4
Explanation: The array climbs strictly through indices 0..4 (0 < 1 < 2 < 3 < 6) and descends strictly through indices 4..7 (6 > 5 > 4 > 3), placing the peak at index 4.
```

<figure>
<img src="../figures/ch01_peak_index_in_mountain_array.svg" alt="Peak Index In A Mountain Array diagram"/>
</figure>

## Intuition

Take the mountain array `arr = [0, 1, 2, 3, 6, 5, 4, 3]` and probe the midpoint `mid = 3`. Comparing `arr[3] = 3` against its right neighbor `arr[4] = 6` shows `3 < 6`, meaning index `3` still sits on the uphill left ramp; the summit must lie strictly to the right, so indices `0..3` are discarded immediately (`left = 4`). Next, probing `mid = 5` reads `arr[5] = 5 > arr[6] = 4`, meaning index `5` already sits on the downhill right ramp; the summit lies at or to the left, so `right` contracts leftward until the search pins down index `4` (`6`).

A linear scan walks from left to right until `arr[i] > arr[i + 1]`, taking $O(n)$ time. That baseline inspects every ascending element individually even though the global shape of the array allows eliminating half of the indices at every step.

This problem specializes [1.6](find-peak-element.md) with a stronger structural guarantee: the array is **unimodal**, meaning it strictly increases up to a unique peak index $p$ and strictly decreases thereafter. For any candidate index $i \in [0, n - 2]$, define the local slope predicate $P(i) \equiv (\text{arr}[i] > \text{arr}[i + 1])$. Because the sequence rises everywhere to the left of $p$ and falls everywhere at or to the right of $p$, $P(i)$ is **strictly monotone**:

```
slope:  /  /  /  /  |  \  \  \
P(i):   F  F  F  F  T  T  T
                    ^
                peak = first true
```

In the loop, evaluating `arr[mid + 1] > arr[mid]` tests whether $P(\text{mid})$ is `false` (still climbing, so `left = mid + 1` discards the ascending prefix) or `true` (at or past the summit, so `right = mid - 1` pulls the upper bound leftward until `left` settles on $p$).

<div class="callout keyidea">
<span class="label">Key idea</span>

Comparing <code>arr[mid]</code> with its immediate right neighbor <code>arr[mid + 1]</code> determines which side of the unique mountain summit <code>mid</code> occupies. If <code>arr[mid + 1] &gt; arr[mid]</code>, the index lies on the ascending ramp and the peak must lie strictly to the right (<code>left = mid + 1</code>); otherwise, <code>mid</code> lies on or past the summit, so the peak lies at or to the left of <code>mid</code>.

</div>

Unlike a general array with multiple local maxima, where slope descent guarantees only that *some* peak resides in the retained half, unimodality ensures that every comparison eliminates half of the domain relative to the *single* global maximum.

The table below traces the closed-interval pointer evolution on `arr = [0, 1, 2, 3, 6, 5, 4, 3]`:

| Step | `left` | `right` | `mid` | `arr[mid]` vs. `arr[mid + 1]` | Local slope | Update |
|---|---|---|---|---|---|---|
| 1 | `0` | `7` | `3` | `3 < 6` | Ascending | `left = 4` |
| 2 | `4` | `7` | `5` | `5 > 4` | Descending | `right = 4` |
| 3 | `4` | `4` | `4` | `6 > 5` | Descending (at summit) | `right = 3` |
| Done | `4` | `3` | `-` | `-` | Loop ends (`left > right`) | return `left = 4` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

The comparison accesses <code>arr[mid + 1]</code>. Under the problem constraints, <code>n &gt;= 3</code> and the peak lies strictly inside <code>[1, n - 2]</code>, so <code>mid</code> never reaches <code>n - 1</code> while the loop invariant holds. If the input were not guaranteed to be a strict mountain (for example, monotonically increasing or containing flat plateaus), <code>arr[mid + 1]</code> could read out of bounds or misclassify a plateau; in that setting, use the boundary-safe two-neighbor guard from <a href="find-peak-element-safe.md">1.7</a>.

</div>

## Approach 1: Linear Scan

Scan from left to right until `arr[i] > arr[i + 1]`; that index `i` is the peak. This runs in $O(n)$ time. The $O(\log n)$ time requirement makes binary search the expected solution.

## Approach 2: Slope-Descent Binary Search (Optimal)

```kotlin
/**
 * @param arr a mountain array (strictly increases then strictly decreases)
 * @return    the index of the single peak
 */
fun peakIndexInMountainArray(arr: IntArray): Int {
    var (left, right) = 0 to arr.lastIndex

    while (left <= right) {
        val mid = left + (right - left) / 2
        when {
            arr[mid + 1] > arr[mid] -> left = mid + 1   // still rising -> peak is to the right
            else                    -> right = mid - 1  // falling -> peak is at or left of mid
        }
    }
    return left
}
```

```java
public class PeakIndexInMountainArray {
    /**
     * @param arr a mountain array (strictly increases then strictly decreases)
     * @return    the index of the single peak
     */
    public int peakIndexInMountainArray(int[] arr) {
        int left = 0, right = arr.length - 1;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            if (arr[mid + 1] > arr[mid]) {
                left = mid + 1;       // still rising -> peak is to the right
            } else {
                right = mid - 1;      // falling -> peak is at or left of mid
            }
        }

        return left;
    }
}
```

```cpp
#include <vector>

class PeakIndexInMountainArray {
public:
    /**
     * @param arr a mountain array (strictly increases then strictly decreases)
     * @return    the index of the single peak
     */
    int peakIndexInMountainArray(const std::vector<int>& arr) {
        int left = 0, right = (int)arr.size() - 1;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            if (arr[mid + 1] > arr[mid]) left = mid + 1;
            else right = mid - 1;
        }

        return left;
    }
};
```

```python
def peak_index_in_mountain_array(arr: list[int]) -> int:
    """
    @param arr: a mountain array (strictly increases then strictly decreases)
    @return:    the index of the single peak
    """
    left, right = 0, len(arr) - 1

    while left <= right:
        mid = left + (right - left) // 2
        if arr[mid + 1] > arr[mid]:
            left = mid + 1        # still rising -> peak is to the right
        else:
            right = mid - 1       # falling -> peak is at or left of mid

    return left
```

```rust
impl Solution {
    /// @param arr a mountain array (strictly increases then strictly decreases)
    /// @return    the index of the single peak
    pub fn peak_index_in_mountain_array(arr: Vec<i32>) -> i32 {
        let (mut left, mut right) = (0usize, arr.len() - 1);

        while left <= right {
            let mid = left + (right - left) / 2;
            if arr[mid + 1] > arr[mid] {
                left = mid + 1;
            } else if mid == 0 {
                break;
            } else {
                right = mid - 1;
            }
        }
        left as i32
    }
}
```

> **Note on `mid + 1`:** The loop reads `arr[mid + 1]`. Because `arr` is a mountain array with $n \ge 3$, the peak is neither at index `0` nor at `arr.lastIndex`, so `mid` never equals `arr.lastIndex` while `left <= right` holds; the access remains in bounds. To avoid relying on this invariant, use the two-neighbor boundary-safe form from [1.7](find-peak-element-safe.md).

## Dry Run

**Input:** `arr = [0, 1, 2, 3, 6, 5, 4, 3]`

```
left=0  right=7  mid=3  arr[4]=6 > arr[3]=3  -> left=4   (rising; peak right)
left=4  right=7  mid=5  arr[6]=4 > arr[5]=5? NO -> right=4  (falling; peak at/left)
left=4  right=4  mid=4  arr[5]=5 > arr[4]=6? NO -> right=3
left=4  right=3  -> loop ends, return 4 ✓
```

**Input:** `arr = [0, 2, 1, 0]`

```
left=0  right=3  mid=1  arr[2]=1 > arr[1]=2? NO -> right=0
left=0  right=0  mid=0  arr[1]=2 > arr[0]=0  YES -> left=1
left=1  right=0  -> return 1 ✓
```

## Complexity

**Time.** Each iteration halves the search interval, and each step performs a constant number of array accesses:

$$
T(n) = O(\log n)
$$

**Space.** $O(1)$ auxiliary space.

## Variants and Follow-Ups

- **[1.6](find-peak-element.md):** The general multi-peak formulation, in which returning any local peak is valid.
- **Find in Mountain Array (LeetCode 1095):** Combine this search to locate the peak with two standard binary searches, one on the ascending prefix and one on the descending suffix.
- **Interview follow-up:** "What if the array could contain flat plateaus?" The strict mountain guarantee no longer holds; the `arr[mid + 1] > arr[mid]` test becomes ambiguous on a flat run, requiring a fallback to the boundary-safe neighbor comparison in [1.7](find-peak-element-safe.md) or a linear scan in the worst case.
