# 1.6 Find Peak Element

> **Source:** [`src/main/kotlin/binarysearch/FindPeakElement.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/FindPeakElement.kt)
> **Pattern:** monotone slope descent · **Core page**

## The Problem

A **peak** in an array is an element that is strictly greater than its adjacent neighbors. An array may contain multiple peaks; the task is to return the index of **any** peak. The out-of-bounds sentinels are defined as `nums[-1] = nums[n] = -∞`, so elements at the array boundaries are strictly greater than their missing exterior neighbor.

- Constraints: $1 \le n \le 10^4$, with adjacent elements distinct (the slope-descent logic also terminates on a local maximum when duplicates are present, though strict inequality is guaranteed for distinct neighbors).

## Examples

```
Example 1
Input:  nums = [1, 2, 3, 1]
Output: 2
Explanation: nums[2] = 3 is strictly greater than its left neighbor nums[1] = 2 and its right neighbor nums[3] = 1, so index 2 is the unique peak.

Example 2
Input:  nums = [1, 2, 1, 3, 5, 6, 4]
Output: 5
Explanation: nums[5] = 6 satisfies nums[4] = 5 < 6 > 4 = nums[6], so index 5 is a peak. Index 1 (value 2, bounded by 1 and 1) is also a valid peak, and either index is accepted.

Example 3
Input:  nums = [1, 2, 3]
Output: 2
Explanation: The array is strictly increasing. Using the right sentinel nums[3] = -infinity, nums[2] = 3 satisfies 2 < 3 > -infinity, making index 2 a peak.

Example 4
Input:  nums = [3, 2, 1]
Output: 0
Explanation: The array is strictly decreasing. Using the left sentinel nums[-1] = -infinity, nums[0] = 3 satisfies -infinity < 3 > 2, making index 0 a peak.
```

<figure>
<img src="../figures/ch01_find_peak_element.svg" alt="Find Peak Element diagram"/>
</figure>

## Intuition: Binary Search on the Slope

Consider `nums = [1, 2, 1, 3, 5, 6, 4]` and probe the midpoint `mid = 3`, where `nums[3] = 3` and its right neighbor is `nums[4] = 5`. Because `3 < 5`, the array is climbing uphill to the right. Walking right from `5` must reach a peak: either the values keep climbing to the end of the array (making the last element a peak above its $-\infty$ right sentinel), or they turn downward (as happens at `6 > 4`, making `6` a peak). That single comparison rules out indices `0..3` without ever inspecting them.

A linear scan checks each element against both neighbors in $O(n)$ time. Because the input array is unsorted and may contain multiple local maxima, global value comparisons against a target do not apply. Nevertheless, the array satisfies a **local slope invariant** that permits halving the search space on every iteration.

At any midpoint `mid`, comparing `nums[mid]` with its right neighbor `nums[mid + 1]` reveals the local direction of ascent and determines which pointer moves:

- **`nums[mid] < nums[mid + 1]` (ascending slope at `mid`):** A peak must exist strictly to the right of `mid`. Starting from `mid + 1`, the sequence either continues increasing to the end of the array (making index $n - 1$ a peak because `nums[n] = -∞`) or eventually drops (making the first element before the drop a peak). Discarding `[left, mid]` (`left = mid + 1`) preserves the existence of a peak in the retained interval.
- **`nums[mid] > nums[mid + 1]` (descending slope at `mid`):** Symmetrically, a peak must exist at `mid` or to its left. Walking leftward from `mid`, the sequence either rises monotonically to index `0` (making `nums[0]` a peak because `nums[-1] = -∞`) or turns downward (making the turning point a peak). Retaining `[left, mid]` (`right = mid`) preserves the invariant.

<div class="callout keyidea">
<span class="label">Key idea</span>

Binary search here maintains an <em>existence invariant</em> rather than a sorted-order invariant: at the start of every iteration, <code>nums[left - 1] &lt; nums[left]</code> and <code>nums[right] &gt; nums[right + 1]</code> (using <code>-infinity</code> at the exterior boundaries). Because the interval <code>[left, right]</code> rises into its left edge and falls out of its right edge, its global maximum is guaranteed to be a peak inside <code>[left, right]</code>.

</div>

The table below traces how the boundary-rising invariant contracts on `nums = [1, 2, 1, 3, 5, 6, 4]`:

| Step | `left` | `right` | `mid` | `nums[mid]` vs. `nums[mid + 1]` | Local slope | Update | Retained `[left, right]` |
|---|---|---|---|---|---|---|---|
| 1 | `0` | `6` | `3` | `3 < 5` | Ascending | `left = 4` | `[4, 6]` (`[5, 6, 4]`) |
| 2 | `4` | `6` | `5` | `6 > 4` | Descending | `right = 5` | `[4, 5]` (`[5, 6]`) |
| 3 | `4` | `5` | `4` | `5 < 6` | Ascending | `left = 5` | `[5, 5]` -> return `5` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

The loop condition must remain strict (<code>left &lt; right</code>) with <code>right = nums.lastIndex</code>. Under <code>left &lt; right</code>, floor division guarantees <code>mid &lt;= right - 1 &lt; n - 1</code>, so <code>nums[mid + 1]</code> is always in bounds without an explicit length check. Changing the loop condition to <code>left &lt;= right</code> would allow <code>mid == n - 1</code> and trigger an out-of-bounds read on <code>nums[mid + 1]</code>.

</div>

## Approach 1: Linear Scan

Inspect every element and compare it with its left and right neighbors. This requires $O(n)$ time and does not satisfy the $O(\log n)$ complexity bound.

## Approach 2: Slope-Descent Binary Search (Optimal)

```kotlin
/**
 * @param nums the input array (boundaries count as -infinity)
 * @return     the index of any peak element
 */
fun findPeakElement(nums: IntArray): Int {
    var left = 0
    var right = nums.lastIndex

    while (left < right) {
        val mid = left + (right - left) / 2
        if (nums[mid] > nums[mid + 1]) {
            right = mid        // falling here -> peak at or left of mid
        } else {
            left = mid + 1     // rising here -> peak strictly right of mid
        }
    }
    return left
}
```

```java
public class FindPeakElement {
    /**
     * @param nums the input array (boundaries count as -infinity)
     * @return     the index of any peak element
     */
    public int findPeakElement(int[] nums) {
        int left = 0, right = nums.length - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] > nums[mid + 1]) {
                right = mid;      // falling here -> peak at or left of mid
            } else {
                left = mid + 1;   // rising here -> peak strictly right of mid
            }
        }

        return left;
    }
}
```

```cpp
#include <vector>

class FindPeakElement {
public:
    /**
     * @param nums the input array (boundaries count as -infinity)
     * @return     the index of any peak element
     */
    int findPeakElement(const std::vector<int>& nums) {
        int left = 0, right = (int)nums.size() - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] > nums[mid + 1]) right = mid;
            else left = mid + 1;
        }

        return left;
    }
};
```

```python
def find_peak_element(nums: list[int]) -> int:
    """
    @param nums: the input array (boundaries count as -infinity)
    @return:     the index of any peak element
    """
    left, right = 0, len(nums) - 1

    while left < right:
        mid = left + (right - left) // 2
        if nums[mid] > nums[mid + 1]:
            right = mid          # falling here -> peak at or left of mid
        else:
            left = mid + 1       # rising here -> peak strictly right of mid

    return left
```

```rust
impl Solution {
    /// @param nums the input array (boundaries count as -infinity)
    /// @return     the index of any peak element
    pub fn find_peak_element(nums: Vec<i32>) -> i32 {
        let (mut left, mut right) = (0usize, nums.len().saturating_sub(1));

        while left < right {
            let mid = left + (right - left) / 2;
            if nums[mid] > nums[mid + 1] {
                right = mid;          // falling here -> peak at or left of mid
            } else {
                left = mid + 1;       // rising here -> peak strictly right of mid
            }
        }
        left as i32
    }
}
```

### Boundary-Safe Variant (`FindPeakElementBetterSolution.kt`)

While the standard formulation relies on the loop invariant `left < right` to ensure `mid + 1` stays in bounds, an alternative implementation handles array boundaries explicitly by substituting `Int.MIN_VALUE` for missing exterior neighbors:

```kotlin
class FindPeakElementBetterSolution {
    fun findPeakElement(nums: IntArray): Int? {
        if (nums.isEmpty()) return null

        var (left, right) = 0 to nums.size - 1

        while (left < right) {
            val mid = left + (right - left) / 2

            // Safely handle boundaries
            val leftNeighbor = if (mid > 0) nums[mid - 1] else Int.MIN_VALUE
            val rightNeighbor = if (mid < nums.size - 1) nums[mid + 1] else Int.MIN_VALUE

            when {
                nums[mid] > leftNeighbor && nums[mid] > rightNeighbor -> return mid   // peak
                nums[mid] < rightNeighbor -> left = mid + 1                            // go right
                else -> right = mid                                                    // go left
            }
        }
        return left
    }
}
```

Substituting `Int.MIN_VALUE` at the boundaries allows edge elements (including the sole element of a single-element array) to satisfy the peak condition directly. The nullable return type `Int?` signals an empty input explicitly, and the three-way `when` expression consolidates the explicit boundary checks discussed separately in [1.7](../ch01-binary-search/find-peak-element-safe.md) into a single method.

## Dry Run

**Input:** `nums = [1, 2, 3, 1]`

```
left=0  right=3  mid=1  nums[1]=2  nums[2]=3  2 > 3? NO -> left=2   (rising; peak to the right)
left=2  right=3  mid=2  nums[2]=3  nums[3]=1  3 > 1? YES -> right=2
left=2  right=2  -> return 2 ✓   (nums[2] = 3 is the peak)
```

**Input:** `nums = [1, 2, 3]` (monotone rising; peak is the last element)

```
left=0  right=2  mid=1  nums[1]=2  nums[2]=3  2 > 3? NO -> left=2
left=2  right=2  -> return 2 ✓   (last element; its right neighbor is -infinity)
```

**Input:** `nums = [3, 2, 1]` (monotone falling; peak is the first element)

```
left=0  right=2  mid=1  nums[1]=2  nums[2]=1  2 > 1? YES -> right=1
left=0  right=1  mid=0  nums[0]=3  nums[1]=2  3 > 2? YES -> right=0
left=0  right=0  -> return 0 ✓   (first element; its left neighbor is -infinity)
```

Tracing both monotone edge cases verifies that the boundary sentinels preserve the existence invariant on the selected side at every step.

## Complexity

**Time.**

$$
T(n) = O(\log n)
$$

**Space.** $O(1)$.

## Variants and Follow-Ups

- **[1.13](peak-index-in-mountain-array.md):** Uses the same slope-descent invariant on a *unimodal* array (strictly increasing, then strictly decreasing), which guarantees a unique peak.
- **[1.20](valley-element.md):** The dual problem, following the descending direction to locate a local minimum.
- **[1.7](find-peak-element-safe.md):** A boundary-safe formulation that inspects both neighbors explicitly without relying on the $\pm\infty$ convention.
- **Find Peak Element II (2D):** Generalizes slope descent to a matrix by finding the maximum element of the middle column and recursing into the half with the larger adjacent neighbor, achieving $O(n \log m)$ time instead of $O(nm)$.
- **Follow-up question:** *"Prove that a peak exists in every non-empty array."* Every finite non-empty array attains a global maximum. With distinct adjacent elements and exterior sentinels equal to $-\infty$, the global maximum is strictly greater than both of its neighbors and is therefore a peak. Existence is guaranteed; binary search locates one in logarithmic time.
