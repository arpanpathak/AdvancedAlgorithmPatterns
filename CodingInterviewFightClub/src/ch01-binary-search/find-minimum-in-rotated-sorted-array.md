# 1.5 Find Minimum In Rotated Sorted Array

> **Source:** [`src/main/kotlin/binarysearch/FindMinimumInRotatedSortedArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/FindMinimumInRotatedSortedArray.kt)
> **Pattern:** rotated-array pivot · **Core page**

## The Problem

An ascending sorted array of **distinct** integers has been rotated at an unknown pivot index (for example, `[0, 1, 2, 4, 5, 6, 7]` rotated by four positions becomes `[4, 5, 6, 7, 0, 1, 2]`). Determine the **minimum** element in $O(\log n)$ time.

- Constraints: $1 \le n \le 5000$, and all elements are pairwise distinct.

## Examples

```
Example 1
Input:  nums = [3, 4, 5, 1, 2]
Output: 1
Explanation: The original sorted array [1, 2, 3, 4, 5] was rotated right by 3 positions (equivalently, left by 2). The pivot drop occurs between 5 and 1, making 1 the smallest element.

Example 2
Input:  nums = [4, 5, 6, 7, 0, 1, 2]
Output: 0
Explanation: The original sorted array [0, 1, 2, 4, 5, 6, 7] was rotated right by 4 positions. Comparing against the right endpoint 2 separates the left sorted run [4, 5, 6, 7] from the right sorted run [0, 1, 2], whose first element is 0.

Example 3
Input:  nums = [11, 13, 15, 17]
Output: 11
Explanation: The array was rotated by 0 (or 4) positions and remains strictly increasing, so the minimum element sits at index 0 with value 11.

Example 4
Input:  nums = [2, 1]
Output: 1
Explanation: The two-element sorted array [1, 2] was rotated by 1 position; index 1 holds the minimum value 1.
```

<figure>
<img src="../figures/ch01_find_minimum_in_rotated_sorted_array.svg" alt="Find Minimum In Rotated Sorted Array diagram"/>
</figure>

## Intuition: Partitioning Into Two Sorted Runs

Inspect the rotated array `[4, 5, 6, 7, 0, 1, 2]`. Probing the midpoint `mid = 3` reads `nums[3] = 7` and compares it against the rightmost element `nums[6] = 2`. Because `7 > 2`, index `3` must sit in the elevated left run (`4, 5, 6, 7`), so the wrap-around drop to the minimum (`0`) cannot lie at or to the left of `3`; the entire left half `[0..3]` is discarded in one step. On the remaining subarray `[0, 1, 2]`, probing `mid = 5` reads `1 <= 2`, which proves `1` already sits in the lower right run (`0, 1, 2`), so the minimum lies at index `5` or to its left.

A linear scan locates the global minimum in $O(n)$ time, ignoring the cyclic order preserved by rotation. Formally, a rotated sorted array consists of *two contiguous sorted runs concatenated end to end*:

```
[4, 5, 6, 7, | 0, 1, 2]
 \__run 1__/  \_run 2_/
               ^
            minimum = start of run 2
```

Because the original array was strictly increasing, every element in run 1 is **strictly greater than every element** in run 2, and in particular greater than the rightmost element `nums[right]` whenever the active subarray spans both runs. For any index $i \in [\text{left}, \text{right}]$, define the monotone predicate $P(i) = (\text{nums}[i] \le \text{nums}[\text{right}])$, which is `false` throughout run 1 and `true` throughout run 2. Comparing `nums[mid]` against the right anchor `nums[right]` directly evaluates $P(\text{mid})$ and moves the search bounds:

- If `nums[mid] > nums[right]` ($P(\text{mid})$ is `false`), then `mid` lies in run 1, so the minimum must lie strictly to the **right** of `mid`; set `left = mid + 1`.
- Otherwise (`nums[mid] < nums[right]`, since `mid < right` while `left < right` and all values are distinct, so $P(\text{mid})$ is `true`), `mid` lies in run 2, so the minimum is either at `mid` itself or to its **left**; set `right = mid`.

<div class="callout keyidea">
<span class="label">Key idea</span>

The predicate <code>P(i) = (nums[i] &lt;= nums[right])</code> evaluates to <code>false</code> throughout run 1 and <code>true</code> throughout run 2. Template A (<a href="pattern-primer.md">1.0</a>) locates the first <code>true</code> index in <code>O(log n)</code> time, which is the exact start of run 2 (and index <code>0</code> when the array is unrotated).

</div>

The table below traces how the right-anchored comparison contracts `[left, right]` on `nums = [4, 5, 6, 7, 0, 1, 2]`:

| Step | `left` | `right` | `mid` | `nums[mid]` vs. `nums[right]` | Run containing `mid` | Update | Retained subarray |
|---|---|---|---|---|---|---|---|
| 1 | `0` | `6` | `3` | `7 > 2` | Run 1 (upper) | `left = 4` | `[0, 1, 2]` |
| 2 | `4` | `6` | `5` | `1 <= 2` | Run 2 (lower) | `right = 5` | `[0, 1]` |
| 3 | `4` | `5` | `4` | `0 <= 1` | Run 2 (lower) | `right = 4` | `[0]` -> return `0` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Always anchor the comparison against <code>nums[right]</code> rather than <code>nums[left]</code>. On an unrotated subarray (such as <code>[0, 1, 2]</code>), <code>nums[mid] &gt;= nums[left]</code> holds even though the minimum lies to the left, causing a left-anchored test to discard the minimum unless a separate sortedness pre-check is added. Anchoring on <code>nums[right]</code> handles both rotated and unrotated subarrays uniformly. In addition, distinctness is essential: when duplicates are allowed, <code>nums[mid] == nums[right]</code> becomes ambiguous (see <a href="search-in-rotated-sorted-array-ii.md">1.16</a>).

</div>

## Approach 1: Linear Scan

Scanning the array sequentially for the first element smaller than its predecessor (or tracking the global minimum) requires $O(n)$ time and $O(1)$ space. While trivially correct, it does not satisfy the $O(\log n)$ time requirement.

## Approach 2: Binary Search on the Pivot (Optimal)

```kotlin
/**
 * @param nums the rotated sorted array (distinct values)
 * @return     the minimum element
 */
fun findMin(nums: IntArray): Int {
    var (left, right) = 0 to nums.size - 1

    while (left < right) {
        val mid = left + (right - left) / 2
        when {
            // mid is in the "big" left run -> the minimum is strictly to the right
            nums[mid] > nums[right] -> left = mid + 1
            // mid is in the "small" right run -> minimum is at or left of mid
            else                    -> right = mid
        }
    }
    return nums[left]
}
```

```java
public class FindMinimumInRotatedSortedArray {
    /**
     * @param nums the rotated sorted array (distinct values)
     * @return     the minimum element
     */
    public int findMin(int[] nums) {
        int left = 0, right = nums.length - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] > nums[right]) {
                left = mid + 1;          // mid is in the big left run
            } else {
                right = mid;             // mid is in the small right run
            }
        }

        return nums[left];
    }
}
```

```cpp
#include <vector>

class FindMinimumInRotatedSortedArray {
public:
    /**
     * @param nums the rotated sorted array (distinct values)
     * @return     the minimum element
     */
    int findMin(const std::vector<int>& nums) {
        int left = 0, right = (int)nums.size() - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] > nums[right]) {
                left = mid + 1;
            } else {
                right = mid;
            }
        }

        return nums[left];
    }
};
```

```python
def find_min(nums: list[int]) -> int:
    """
    @param nums: the rotated sorted array (distinct values)
    @return:     the minimum element
    """
    left, right = 0, len(nums) - 1

    while left < right:
        mid = left + (right - left) // 2
        if nums[mid] > nums[right]:
            left = mid + 1          # mid is in the big left run
        else:
            right = mid             # mid is in the small right run

    return nums[left]
```

```rust
impl Solution {
    /// @param nums the rotated sorted array (distinct values)
    /// @return     the minimum element
    pub fn find_min(nums: Vec<i32>) -> i32 {
        let (mut left, mut right) = (0usize, nums.len() - 1);

        while left < right {
            let mid = left + (right - left) / 2;
            if nums[mid] > nums[right] {
                left = mid + 1;          // mid is in the big left run
            } else {
                right = mid;             // mid is in the small right run
            }
        }
        nums[left]
    }
}
```

## Dry Run

**Input:** `nums = [3, 4, 5, 1, 2]`

```
left=0  right=4  mid=2  nums[2]=5  nums[4]=2  5 > 2 -> left=3   (5 is in the big run; min is right of it)
left=3  right=4  mid=3  nums[3]=1  nums[4]=2  1 > 2? NO -> right=3
left=3  right=3  -> return nums[3] = 1 ✓
```

**Input:** `nums = [11, 13, 15, 17]` (unrotated array)

```
left=0  right=3  mid=1  nums[1]=13  nums[3]=17  13 > 17? NO -> right=1
left=0  right=1  mid=0  nums[0]=11  nums[1]=13  11 > 13? NO -> right=0
return nums[0] = 11 ✓   (the "rotation by zero" case lands on the first element)
```

**Input:** `nums = [2, 1]` (two-element rotated array)

```
left=0  right=1  mid=0  nums[0]=2  nums[1]=1  2 > 1 -> left=1
left=1  right=1  -> return nums[1] = 1 ✓
```

Anchoring the comparison on `nums[right]` rather than `nums[left]` handles unrotated arrays without a special case. In a fully sorted array, `nums[mid] > nums[right]` is always false, causing `right` to contract leftward until `left == right == 0`, which correctly yields the minimum at index `0`. By contrast, anchoring on `nums[left]` fails on an unrotated subarray because `nums[mid] >= nums[left]` holds for both an unrotated array and run 1 of a rotated array, requiring an explicit pre-check for sortedness.

### Follow-Up: Finding the Maximum (The Rotation Peak)

The dual question asks for the **largest element** in a rotated sorted array. By the same two-run decomposition, if the array is unrotated (`arr[0] < arr[last]`), the maximum sits at the rightmost index; otherwise, locating the minimum index `left` with the right-anchored loop identifies the maximum as the immediately preceding element modulo `arr.size`:

```kotlin
fun findLargestInRotated(arr: IntArray): Int {
    require(arr.isNotEmpty()) { "Array can't be empty" }

    // Not rotated: the largest element is the right-most one
    if (arr[0] < arr[arr.lastIndex]) return arr[arr.lastIndex]

    // Find the rotation point (the minimum) with the same right-anchored loop
    var (left, right) = 0 to arr.lastIndex
    while (left < right) {
        val mid = left + (right - left) / 2
        if (arr[mid] > arr[right]) left = mid + 1   // min is in the right half
        else right = mid
    }
    // The max is the element just before the minimum (wrapping)
    return arr[(left - 1 + arr.size) % arr.size]
}
```

The guard `arr[0] < arr[arr.lastIndex]` immediately resolves any unrotated array (and all single-element arrays after wrap-around), since a strictly increasing array always has its maximum at the final index. For rotated arrays, the minimum index `left` found by Approach 2 immediately locates the peak at `(left - 1 + arr.size) % arr.size`.

## Complexity

**Time.** Each iteration halves the active search interval:

$$
T(n) = O(\log n)
$$

**Space.** $O(1)$ auxiliary space.

## Variants and Follow-Ups

- **Search In Rotated Sorted Array** ([1.17](search-in-rotated-sorted-array.md)): Builds on the same two-run structure while additionally determining which sorted half contains a given target value.
- **Search In Rotated Sorted Array II** ([1.16](search-in-rotated-sorted-array-ii.md)): Introduces duplicate elements, which can produce `nums[mid] == nums[right]` (for example, `[2, 2, 2, 0, 2]`), making it impossible to determine which run contains `mid` without shrinking the boundary by one and degrading worst-case complexity to $O(n)$.
- **Rotation count query:** Returning `left` directly instead of `nums[left]` yields the exact rotation index (the number of right rotations applied to the original sorted array, or `0` if unrotated).
