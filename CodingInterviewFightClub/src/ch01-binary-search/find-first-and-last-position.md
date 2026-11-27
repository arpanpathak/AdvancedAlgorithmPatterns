# 1.3 Find First And Last Position Of Target

> **Source:** [`src/main/kotlin/binarysearch/FindFirstAndLastPosition.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/FindFirstAndLastPosition.kt)
> **Pattern:** lower bound + upper bound · **Core page**

## The Problem

Given a **sorted** array `nums` (which may contain duplicate entries) and a `target` value, return the index of the **first** occurrence and the index of the **last** occurrence of `target`. If `target` does not appear in `nums`, return `[-1, -1]`.

- Constraints: $0 \le n \le 10^5$, and all array elements and `target` fit within a 32-bit signed integer.

## Examples

```
Example 1
Input:  nums = [5, 7, 7, 8, 8, 10], target = 8
Output: [3, 4]
Explanation: Using 0-based indexing, nums[3] = 8 and nums[4] = 8. No earlier index equals 8 (nums[2] = 7) and no later index equals 8 (nums[5] = 10), so the first and last positions are 3 and 4.

Example 2
Input:  nums = [5, 7, 7, 8, 8, 10], target = 6
Output: [-1, -1]
Explanation: Because nums is sorted and 5 < 6 < 7, the value 6 does not appear anywhere in nums, so the algorithm returns [-1, -1].

Example 3
Input:  nums = [], target = 0
Output: [-1, -1]
Explanation: An empty array contains no elements, so target cannot be found and [-1, -1] is returned.
```

<figure>
<img src="../figures/ch01_find_first_and_last_position.svg" alt="Find First And Last Position Of Target diagram"/>
</figure>

## Intuition

Consider `nums = [5, 7, 7, 8, 8, 10]` with `target = 8`. A standard binary search probes `mid = 2` (`7 < 8`, moves right) and then hits `mid = 4` (`nums[4] = 8`). Stopping at index `4` misses the earlier `8` at index `3`, while expanding outward linearly from index `4` degrades to $O(n)$ when every element in the array equals `target`. Instead, upon finding `8` at index `4`, the algorithm saves `result = 4` and keeps bisecting: narrowing leftward (`right = mid - 1`) uncovers index `3` as the first occurrence, and narrowing rightward (`left = mid + 1`) confirms index `4` as the last occurrence.

A linear scan locates both endpoints in $O(n)$ time, whereas exploiting the sorted order for *both* boundaries keeps the worst-case time strictly $O(\log n)$. The central observation is that **monotone boundary search applies symmetrically to both ends of the matching interval**. For any candidate array index $x \in [0, n - 1]$:

- **First occurrence (lower bound):** The leftmost index of `target` is the first index satisfying the monotone predicate $P_1(x) = (\text{nums}[x] \ge \text{target})$, provided that the element at that index equals `target`. Every index preceding the first `8` satisfies $\text{nums}[x] < 8$ (false), whereas every index from the first `8` onward satisfies $\text{nums}[x] \ge 8$ (true). In code, finding `nums[mid] == target` records `mid` and sets `right = mid - 1` so the search discards `[mid, right]` and checks whether an earlier copy exists.
- **Last occurrence (upper bound):** The rightmost index of `target` is the last index satisfying the anti-monotone predicate $P_2(x) = (\text{nums}[x] \le \text{target})$, equivalently one position before the first index where $\text{nums}[x] > \text{target}$ becomes true. In code, finding `nums[mid] == target` records `mid` and sets `left = mid + 1` so the search discards `[left, mid]` and checks whether a later copy exists.

<div class="callout keyidea">
<span class="label">Key idea</span>

A single parameterized Template B search locates either endpoint without linear expansion: upon hitting <code>nums[mid] == target</code>, record <code>result = mid</code> and keep narrowing the closed interval toward the desired boundary (<code>right = mid - 1</code> to hunt leftward for the first index; <code>left = mid + 1</code> to hunt rightward for the last index).

</div>

The table below contrasts both passes on `nums = [5, 7, 7, 8, 8, 10]`, `target = 8`:

| Pass | Step | `left` | `right` | `mid` | `nums[mid]` | `result` | Update |
|---|---|---|---|---|---|---|---|
| `findFirst = true` | 1 | `0` | `5` | `2` | `7 < 8` | `-1` | `left = 3` |
| `findFirst = true` | 2 | `3` | `5` | `4` | `8 == 8` | `4` | `right = 3` (keep hunting left) |
| `findFirst = true` | 3 | `3` | `3` | `3` | `8 == 8` | `3` | `right = 2` -> exit, return `3` |
| `findFirst = false` | 1 | `0` | `5` | `2` | `7 < 8` | `-1` | `left = 3` |
| `findFirst = false` | 2 | `3` | `5` | `4` | `8 == 8` | `4` | `left = 5` (keep hunting right) |
| `findFirst = false` | 3 | `5` | `5` | `5` | `10 > 8` | `4` | `right = 4` -> exit, return `4` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Short-circuit immediately when the first pass returns <code>-1</code>: if <code>target</code> has no first occurrence, it cannot have a last occurrence, avoiding a wasted second logarithmic pass and handling empty arrays cleanly. In unsigned-index languages such as Rust, guard <code>right = mid - 1</code> against <code>mid == 0</code> so that finding <code>target</code> at index <code>0</code> does not underflow <code>usize</code>.

</div>

## Approach 1: Linear Scan

Scanning left to right for the first occurrence of `target` and right to left for the last occurrence runs in $O(n)$ time and $O(1)$ auxiliary space. Although correct, this approach ignores the sorted invariant and scales poorly when `nums` contains millions or billions of entries.

## Approach 2: Two Binary Searches (Optimal)

```kotlin
/**
 * @param nums   the sorted array (may contain duplicates)
 * @param target the value whose range of occurrences to find
 * @return       an IntArray [firstIndex, lastIndex], or [-1, -1] if target is absent
 */
fun searchRange(nums: IntArray, target: Int): IntArray {
    val result = intArrayOf(-1, -1)

    // Find the first occurrence: keep shrinking right on hits.
    result[0] = binarySearch(nums, target, findFirst = true)
    // If the first occurrence is missing, the whole range is missing.
    if (result[0] == -1) return result

    // Find the last occurrence: keep growing left on hits.
    result[1] = binarySearch(nums, target, findFirst = false)
    return result
}

/**
 * @param nums      the sorted array
 * @param target    the value to locate
 * @param findFirst when true, return the leftmost occurrence; when false, the rightmost
 * @return          the requested boundary index, or -1 if target is absent
 */
private fun binarySearch(nums: IntArray, target: Int, findFirst: Boolean): Int {
    var left = 0
    var right = nums.lastIndex
    var result = -1

    while (left <= right) {
        val mid = left + (right - left) / 2
        when {
            nums[mid] == target -> {
                result = mid
                // Narrow the window past the hit, toward the side we want.
                if (findFirst) right = mid - 1  // hunt for an earlier equal element
                else            left = mid + 1  // hunt for a later equal element
            }
            nums[mid] < target -> left = mid + 1
            else                -> right = mid - 1
        }
    }
    return result
}
```

```java
public class FindFirstAndLastPosition {
    /**
     * @param nums   the sorted array (may contain duplicates)
     * @param target the value whose range of occurrences to find
     * @return       int[] {firstIndex, lastIndex}, or {-1, -1} if target is absent
     */
    public int[] searchRange(int[] nums, int target) {
        int[] result = {-1, -1};
        result[0] = binarySearch(nums, target, true);
        if (result[0] == -1) return result;
        result[1] = binarySearch(nums, target, false);
        return result;
    }

    /**
     * @param nums      the sorted array
     * @param target    the value to locate
     * @param findFirst true for leftmost occurrence, false for rightmost
     * @return          the requested boundary index, or -1 if absent
     */
    private int binarySearch(int[] nums, int target, boolean findFirst) {
        int left = 0, right = nums.length - 1, result = -1;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] == target) {
                result = mid;
                if (findFirst) right = mid - 1;
                else           left = mid + 1;
            } else if (nums[mid] < target) {
                left = mid + 1;
            } else {
                right = mid - 1;
            }
        }

        return result;
    }
}
```

```cpp
#include <vector>

class FindFirstAndLastPosition {
public:
    /**
     * @param nums   the sorted array (may contain duplicates)
     * @param target the value whose range of occurrences to find
     * @return       {firstIndex, lastIndex}, or {-1, -1} if target is absent
     */
    std::vector<int> searchRange(const std::vector<int>& nums, int target) {
        std::vector<int> result = {-1, -1};
        result[0] = binarySearch(nums, target, true);
        if (result[0] == -1) return result;
        result[1] = binarySearch(nums, target, false);
        return result;
    }

private:
    /**
     * @param nums      the sorted array
     * @param target    the value to locate
     * @param findFirst true for leftmost occurrence, false for rightmost
     * @return          the requested boundary index, or -1 if absent
     */
    int binarySearch(const std::vector<int>& nums, int target, bool findFirst) {
        int left = 0, right = (int)nums.size() - 1, result = -1;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] == target) {
                result = mid;
                if (findFirst) right = mid - 1;
                else           left = mid + 1;
            } else if (nums[mid] < target) {
                left = mid + 1;
            } else {
                right = mid - 1;
            }
        }

        return result;
    }
};
```

```python
def search_range(nums: list[int], target: int) -> list[int]:
    """
    @param nums:   the sorted array (may contain duplicates)
    @param target: the value whose range of occurrences to find
    @return:       [firstIndex, lastIndex], or [-1, -1] if target is absent
    """
    first = binary_search(nums, target, find_first=True)
    if first == -1:
        return [-1, -1]
    last = binary_search(nums, target, find_first=False)
    return [first, last]

def binary_search(nums: list[int], target: int, find_first: bool) -> int:
    """
    @param nums:       the sorted array
    @param target:     the value to locate
    @param find_first: True for leftmost occurrence, False for rightmost
    @return:           the requested boundary index, or -1 if absent
    """
    left, right, result = 0, len(nums) - 1, -1

    while left <= right:
        mid = left + (right - left) // 2
        if nums[mid] == target:
            result = mid
            if find_first:
                right = mid - 1
            else:
                left = mid + 1
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1

    return result
```

```rust
impl Solution {
    /// @param nums   the sorted array (may contain duplicates)
    /// @param target the value whose range of occurrences to find
    /// @return       [firstIndex, lastIndex], or [-1, -1] if target is absent
    pub fn search_range(nums: Vec<i32>, target: i32) -> Vec<i32> {
        let first = Self::binary_search(&nums, target, true);
        if first == -1 {
            return vec![-1, -1];
        }
        let last = Self::binary_search(&nums, target, false);
        vec![first, last]
    }

    /// @param nums       the sorted array
    /// @param target     the value to locate
    /// @param find_first true for leftmost occurrence, false for rightmost
    /// @return           the requested boundary index, or -1 if absent
    fn binary_search(nums: &[i32], target: i32, find_first: bool) -> i32 {
        if nums.is_empty() {
            return -1;
        }
        let (mut left, mut right, mut result) = (0usize, nums.len() - 1, -1i32);

        while left <= right {
            let mid = left + (right - left) / 2;
            if nums[mid] == target {
                result = mid as i32;
                if find_first {
                    if mid == 0 { break; }
                    right = mid - 1;
                } else {
                    left = mid + 1;
                }
            } else if nums[mid] < target {
                left = mid + 1;
            } else {
                if mid == 0 { break; }
                right = mid - 1;
            }
        }

        result
    }
}
```

> **Note on the Rust implementation:** Because `usize` is unsigned and cannot represent `-1`, decrementing `right` when `mid == 0` would underflow. Breaking out of the loop at `mid == 0` preserves exact equivalence, since no valid indices remain to the left of `0` and `result` already holds the best boundary discovered.

## Dry Run

**Input:** `nums = [5, 7, 7, 8, 8, 10]`, `target = 8`. First, the leftmost-occurrence pass executes:

```
left=0  right=5  mid=2  nums[2]=7 < 8  -> left=3
left=3  right=5  mid=4  nums[4]=8 == 8 -> result=4, findFirst -> right=3
left=3  right=3  mid=3  nums[3]=8 == 8 -> result=3, findFirst -> right=2
left=3  right=2  -> loop ends. return 3    (first occurrence) ✓
```

Next, the rightmost-occurrence pass executes:

```
left=0  right=5  mid=2  nums[2]=7 < 8  -> left=3
left=3  right=5  mid=4  nums[4]=8 == 8 -> result=4, findLast -> left=5
left=5  right=5  mid=5  nums[5]=10 > 8 -> right=4
left=5  right=4  -> loop ends. return 4    (last occurrence) ✓
```

Each pass inspects $\lceil \log_2 6 \rceil = 3$ elements, totaling six probes on this six-element input; as `n` grows, the logarithmic bound separates rapidly from linear scanning.

**Boundary and degenerate cases:** When `nums` is empty, `right = -1`, the loop terminates immediately, and `[-1, -1]` is returned. When `target` is strictly smaller than `nums[0]` or strictly greater than `nums[n - 1]`, the first pass returns `-1` and the second pass is skipped by the early return.

## Complexity

**Time.** Each of the two passes halves the active search interval per iteration, requiring $O(\log n)$ comparisons each:

$$
T(n) = 2 \cdot \lceil \log_2(n+1) \rceil = O(\log n)
$$

The factor of `2` corresponds to the two independent binary-search passes (one for the leftmost boundary and one for the rightmost boundary), each shrinking the interval by half on every probe.

**Space.** $O(1)$ auxiliary space for a fixed set of index variables.

## Variants and Follow-Ups

- **First Bad Version** ([1.8](first-bad-version.md)): Applies the same boundary-finding binary search against an external Boolean oracle rather than direct array comparisons.
- **Frequency counting in sorted arrays:** The number of occurrences of `target` equals `last - first + 1` (or `0` when absent), requiring only one subtraction beyond the two boundary searches.
- **Kth Missing Positive Number** ([1.11](kth-missing-positive-number.md)): Reuses the first-true boundary formulation over a monotone counting predicate.
- **Monotone threshold queries:** Locating the largest index satisfying `nums[i] <= target` corresponds directly to the rightmost boundary pass, illustrating how boundary search generalizes to arbitrary monotone predicates as detailed in [1.0](pattern-primer.md).
