# 1.7 Find Peak Element (Safe Boundaries)

> **Source:** [`src/main/kotlin/binarysearch/FindPeakElementBetterSolution.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/FindPeakElementBetterSolution.kt)
> **Pattern:** monotone slope descent, boundary-safe · **Variant page**

## The Problem

The specification is identical to [1.6](find-peak-element.md): given a 0-indexed integer array `nums` of length `n` where adjacent elements are distinct (`nums[i] != nums[i + 1]` for all valid `i`) and out-of-bounds neighbors are treated as $-\infty$, return the index of **any** peak element (an element strictly greater than both of its immediate neighbors). Whereas the minimal formulation relies implicitly on the loop invariant to keep `mid + 1` in bounds, this boundary-safe variant guards *both* neighbor reads explicitly with sentinel values and returns immediately upon certifying a peak rather than waiting for the search window to collapse to a single element.

- Constraints: $1 \le n \le 10^4$, with adjacent elements distinct.

## Examples

```
Example 1
Input:  nums = [1, 2, 1, 3, 5, 6, 4]
Output: 5
Explanation: Index 5 holds 6, which is strictly greater than both neighbors (nums[4] = 5 and nums[6] = 4). Index 1 (value 2, with neighbors 1 and 1) is also a valid peak; returning either 1 or 5 satisfies the specification.

Example 2
Input:  nums = [3, 2, 1]
Output: 0
Explanation: Treating the out-of-bounds left neighbor nums[-1] as -infinity, nums[0] = 3 satisfies -infinity < 3 > 2, so index 0 is a valid peak.
```

<figure>
<img src="../figures/ch01_find_peak_element_safe.svg" alt="Find Peak Element (Safe Boundaries) diagram"/>
</figure>

## Intuition

Trace `nums = [1, 2, 1, 3, 5, 6, 4]` when both neighbors are read at each midpoint. At `mid = 3`, `nums[3] = 3` sits between `1` and `5`, so it is climbing right and advances `left = 4`. At `mid = 5`, `nums[5] = 6` sits between `5` and `4`; checking both neighbors immediately certifies `6` as a peak and returns `5` without waiting for `left == right`. On a decreasing edge case such as `[3, 2, 1]`, once `mid = 0` is probed, the explicit left sentinel $-\infty$ certifies `3 > -∞` and `3 > 2` directly.

The minimal formulation in [1.6](find-peak-element.md) achieves $O(\log n)$ time with a single neighbor read per iteration, but it certifies the peak only by waiting for `[left, right]` to collapse to a single element. In safety-critical or defensive codebases, making the boundary sentinels and peak definition explicit at every probe improves readability and permits immediate early return whenever `mid` lands directly on a peak.

The two formulations contrast cleanly in *how and when* they certify a peak:

| Property | Minimal Convergence ([1.6](find-peak-element.md)) | Explicit Boundary-Safe (this page) |
|---|---|---|
| Neighbors read per step | 1 (`nums[mid + 1]`) | 2 (`leftNeighbor`, `rightNeighbor`) |
| Boundary handling | Implicit via `left < right` invariant | Explicit `Int.MIN_VALUE` sentinel guards |
| Early return on peak hit | No (always runs $\lceil \log_2 n \rceil$ steps) | Yes (returns as soon as `mid` is a peak) |
| Empty-array handling | Requires caller precondition | Returns `null` / `-1` explicitly |
| Worst-case time | $O(\log n)$ | $O(\log n)$ |

<div class="callout keyidea">
<span class="label">Key idea</span>

Evaluating both <code>leftNeighbor</code> and <code>rightNeighbor</code> with explicit <code>-infinity</code> sentinels turns each probe into a direct certification test: if <code>nums[mid] &gt; leftNeighbor &amp;&amp; nums[mid] &gt; rightNeighbor</code>, return <code>mid</code> immediately; otherwise, step toward the strictly higher neighbor to preserve the peak-existence invariant.

</div>

Inspecting two neighbors instead of one remains $O(1)$ work per iteration, so the asymptotic time complexity stays $O(\log n)$ while interior peaks are often found in fewer iterations.

<div class="callout warn">
<span class="label">Boundary Condition</span>

Substituting <code>Int.MIN_VALUE</code> as the exterior sentinel is safe when all array elements exceed <code>Int.MIN_VALUE</code>. If an input array can legitimately contain <code>Int.MIN_VALUE</code> at index <code>0</code> or index <code>n - 1</code> (for example, <code>[Int.MIN_VALUE]</code>), strict inequality <code>nums[mid] &gt; Int.MIN_VALUE</code> evaluates to <code>false</code>; in that case, either widen the sentinel to 64-bit <code>Long.MIN_VALUE</code> or guard the boundary with boolean conditions (<code>mid == 0 || nums[mid] &gt; nums[mid - 1]</code>).

</div>

## Approach: Boundary-Safe Slope Descent

```kotlin
/**
 * @param nums the input array (boundaries treated as -infinity)
 * @return     the index of any peak element, or null if nums is empty
 */
fun findPeakElement(nums: IntArray): Int? {
    if (nums.isEmpty()) return null

    var (left, right) = 0 to nums.size - 1

    while (left < right) {
        val mid = left + (right - left) / 2

        // Read both neighbors with explicit sentinel values at the edges.
        val leftNeighbor  = if (mid > 0) nums[mid - 1] else Int.MIN_VALUE
        val rightNeighbor = if (mid < nums.size - 1) nums[mid + 1] else Int.MIN_VALUE

        when {
            // Direct hit: strictly greater than both neighbors.
            nums[mid] > leftNeighbor && nums[mid] > rightNeighbor -> return mid
            // Rising to the right -> a peak exists strictly to the right.
            nums[mid] < rightNeighbor -> left = mid + 1
            // Falling to the left -> a peak exists at or to the left.
            else -> right = mid
        }
    }
    return left
}
```

```java
public class FindPeakElementSafe {
    /**
     * @param nums the input array (boundaries treated as -infinity)
     * @return     the index of any peak element, or -1 if nums is empty
     */
    public int findPeakElement(int[] nums) {
        if (nums.length == 0) return -1;
        int left = 0, right = nums.length - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            int leftNeighbor  = mid > 0 ? nums[mid - 1] : Integer.MIN_VALUE;
            int rightNeighbor = mid < nums.length - 1 ? nums[mid + 1] : Integer.MIN_VALUE;
            if (nums[mid] > leftNeighbor && nums[mid] > rightNeighbor) return mid;
            if (nums[mid] < rightNeighbor) left = mid + 1;
            else right = mid;
        }

        return left;
    }
}
```

```cpp
#include <vector>
#include <climits>

class FindPeakElementSafe {
public:
    /**
     * @param nums the input array (boundaries treated as -infinity)
     * @return     the index of any peak element, or -1 if nums is empty
     */
    int findPeakElement(const std::vector<int>& nums) {
        if (nums.empty()) return -1;
        int left = 0, right = (int)nums.size() - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            int leftNeighbor  = mid > 0 ? nums[mid - 1] : INT_MIN;
            int rightNeighbor = mid < (int)nums.size() - 1 ? nums[mid + 1] : INT_MIN;
            if (nums[mid] > leftNeighbor && nums[mid] > rightNeighbor) return mid;
            if (nums[mid] < rightNeighbor) left = mid + 1;
            else right = mid;
        }

        return left;
    }
};
```

```python
def find_peak_element(nums: list[int]) -> int:
    """
    @param nums: the input array (boundaries treated as -infinity)
    @return:     the index of any peak element, or -1 if nums is empty
    """
    if not nums:
        return -1
    left, right = 0, len(nums) - 1

    while left < right:
        mid = left + (right - left) // 2
        left_neighbor  = nums[mid - 1] if mid > 0 else float("-inf")
        right_neighbor = nums[mid + 1] if mid < len(nums) - 1 else float("-inf")
        if nums[mid] > left_neighbor and nums[mid] > right_neighbor:
            return mid                     # direct hit
        if nums[mid] < right_neighbor:
            left = mid + 1                 # rising -> peak to the right
        else:
            right = mid                    # falling -> peak at or left

    return left
```

```rust
impl Solution {
    /// @param nums the input array (boundaries treated as -infinity)
    /// @return     the index of any peak element, or -1 if nums is empty
    pub fn find_peak_element(nums: Vec<i32>) -> i32 {
        if nums.is_empty() {
            return -1;
        }
        let (mut left, mut right) = (0usize, nums.len() - 1);

        while left < right {
            let mid = left + (right - left) / 2;
            let left_neighbor  = if mid > 0 { nums[mid - 1] } else { i32::MIN };
            let right_neighbor = if mid + 1 < nums.len() { nums[mid + 1] } else { i32::MIN };
            if nums[mid] > left_neighbor && nums[mid] > right_neighbor {
                return mid as i32;
            }
            if nums[mid] < right_neighbor {
                left = mid + 1;
            } else {
                right = mid;
            }
        }
        left as i32
    }
}
```

## Dry Run

**Input:** `nums = [1, 2, 1, 3, 5, 6, 4]`

```
left=0  right=6  mid=3  nums[3]=3, L=1, R=5
  3 > 1 && 3 > 5? NO  |  3 < 5 (rising) -> left=4
left=4  right=6  mid=5  nums[5]=6, L=5, R=4
  6 > 5 && 6 > 4? YES -> return 5 ✓
```

**Input:** `nums = [1, 2, 3]` (strictly increasing; peak at the right boundary)

```
left=0  right=2  mid=1  nums[1]=2, L=1, R=3
  2 > 1 && 2 > 3? NO  |  2 < 3 -> left=2
left=2  right=2  -> return 2 ✓   (the loop never probes the boundary read; it converges)
```

**Input:** `nums = [3, 2, 1]` (strictly decreasing; peak at the left boundary)

```
left=0  right=2  mid=1  nums[1]=2, L=3, R=1
  2 > 3 && 2 > 1? NO  |  2 < 1? NO -> right=1
left=0  right=1  mid=0  nums[0]=3, L=-inf, R=2
  3 > -inf && 3 > 2? YES -> return 0 ✓   (the left sentinel kicks in exactly here)
```

The final trace illustrates the utility of the explicit sentinel: when `mid` reaches index `0`, the left sentinel directly certifies `nums[0] = 3` as a valid peak without relying on implicit loop termination.

## Complexity

**Time.** $O(\log n)$, performing at most two neighbor comparisons per halving step.

**Space.** $O(1)$ auxiliary space.

## Variants and Follow-Ups

- **Find Peak Element** ([1.6](find-peak-element.md)): The minimal one-neighbor formulation, which performs one array comparison per iteration and relies on window convergence to certify boundary peaks.
- **Valley Element** ([1.20](valley-element.md)): Applies the symmetric boundary-safe structure to locate a local minimum, substituting `Int.MAX_VALUE` sentinels at the boundaries.
- **Enumerating all peaks:** Returning *every* peak in the array cannot be accelerated by binary search, because up to $\lceil n / 2 \rceil$ elements can simultaneously be peaks (as in a sawtooth sequence). The output size alone imposes an $\Omega(n)$ lower bound, requiring a linear scan.
