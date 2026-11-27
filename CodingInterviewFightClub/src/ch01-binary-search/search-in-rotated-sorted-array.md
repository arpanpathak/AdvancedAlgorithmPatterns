# 1.17 Search In Rotated Sorted Array

> **Source:** [`src/main/kotlin/binarysearch/SearchInRotatedSortedArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/SearchInRotatedSortedArray.kt)
> **Pattern:** rotated-array search · **Core page**

## The Problem

A strictly increasing array of **distinct** integers has been rotated at an unknown pivot. Given the rotated array and a `target` value, return the **index** of `target`, or `-1` if it is absent. The algorithm must run in $O(\log n)$ time.

- Constraints: $1 \le n \le 5000$.

## Examples

```
Example 1
Input:  nums = [4, 5, 6, 7, 0, 1, 2], target = 0
Output: 4
Explanation: The original sorted array [0, 1, 2, 4, 5, 6, 7] was rotated right by 4 positions. The value 0 lies in the right sorted run [0, 1, 2] at 0-based index 4.

Example 2
Input:  nums = [4, 5, 6, 7, 0, 1, 2], target = 3
Output: -1
Explanation: The left sorted run covers [4, 7] and the right sorted run covers [0, 2]; neither contains 3, so the algorithm returns -1.

Example 3
Input:  nums = [1], target = 0
Output: -1
Explanation: The single-element array contains only 1 != 0, so target is absent and -1 is returned.
```

<figure>
<img src="../figures/ch01_search_in_rotated_sorted_array.svg" alt="Search In Rotated Sorted Array diagram"/>
</figure>

## Intuition: Single-Pass Sorted-Half Elimination

Inspect `nums = [4, 5, 6, 7, 0, 1, 2]` with `target = 0`. Probing the midpoint `mid = 3` (`nums[3] = 7`) splits the array into a left half `[4, 5, 6, 7]` and a right half `[7, 0, 1, 2]`. Because `nums[0] = 4 <= nums[3] = 7`, the left half is completely sorted with no wrap-around drop inside it. That immediately enables a one-line range test: does `target = 0` satisfy `4 <= 0 < 7`? No, so `0` cannot sit anywhere in `[0..3]`, and the entire left half vanishes in one step (`start = 4`). On the remaining subarray `[0, 1, 2]`, the same test locates `0` at index `4`.

A linear scan locates `target` in $O(n)$ time. A two-pass binary search first locates the rotation pivot (as in [1.5](find-minimum-in-rotated-sorted-array.md)) and then executes a standard binary search on the appropriate run in $O(\log n)$ time, at the cost of two separate search loops.

A single-pass formulation eliminates the second search by exploiting a structural invariant of any rotated sorted interval `[start, end]`: because the array contains at most one rotation cliff (where a value drops), splitting `[start, end]` at `mid` leaves **at least one of the two halves `[start, mid]` or `[mid, end]` strictly sorted**. Comparing `nums[start]` with `nums[mid]` identifies which half is sorted:

- **`nums[start] <= nums[mid]` (left half `[start, mid]` is sorted):** No rotation cliff occurs between `start` and `mid`, so `target` belongs to the left half if and only if `nums[start] <= target < nums[mid]`. If this range check holds, set `end = mid - 1`; otherwise, `target` can lie only in the right half, so set `start = mid + 1`.
- **`nums[start] > nums[mid]` (right half `[mid, end]` is sorted):** The rotation cliff lies inside `[start, mid]`, so `[mid, end]` is strictly sorted. `target` belongs to the right half if and only if `nums[mid] < target <= nums[end]`. If this range check holds, set `start = mid + 1`; otherwise, set `end = mid - 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

A sorted half supports an exact O(1) range-membership test (<code>lo &lt;= target &lt; hi</code>). Whenever <code>target</code> falls inside the sorted half, the unsorted half is discarded; whenever <code>target</code> falls outside the sorted half, the sorted half is discarded. Either way, half of the remaining candidates vanish in a single Template B iteration.

</div>

The table below traces the single-pass elimination on `nums = [4, 5, 6, 7, 0, 1, 2]` for `target = 0`:

| Step | `start` | `end` | `mid` | `nums[mid]` | Sorted half | Range check for `target = 0` | Update |
|---|---|---|---|---|---|---|---|
| 1 | `0` | `6` | `3` | `7` | Left `[4, 5, 6, 7]` (`4 <= 7`) | `4 <= 0 < 7` is `false` | `start = 4` |
| 2 | `4` | `6` | `5` | `1` | Left `[0, 1]` (`0 <= 1`) | `0 <= 0 < 1` is `true` | `end = 4` |
| 3 | `4` | `4` | `4` | `0` | Exact match (`0 == 0`) | `-` | return `4` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Use non-strict inequality <code>nums[start] &lt;= nums[mid]</code> rather than strict <code>&lt;</code>. When the remaining interval has two elements (<code>end == start + 1</code>), floor division sets <code>mid == start</code>, so <code>nums[start] == nums[mid]</code>. Strict <code>&lt;</code> would misclassify the singleton left half <code>[start, mid]</code> as unsorted and evaluate the right-half range check against the wrong endpoints.

</div>

## Approach 1: Find Pivot, Then Binary Search

1. Locate the rotation index using binary search (as in [1.5](find-minimum-in-rotated-sorted-array.md)).
2. Determine which sorted run contains `target` by comparing against `nums[0]`.
3. Run a standard binary search on the selected run.

This method runs in $O(\log n)$ time, but requires two separate search loops and additional boundary handling compared to the single-pass approach.

## Approach 2: Single-Pass Rotated Binary Search (Optimal)

```kotlin
/**
 * @param nums   the rotated sorted array (distinct values)
 * @param target the value to find
 * @return       the index of target, or -1 if it is absent
 */
fun search(nums: IntArray, target: Int): Int {
    var (start, end) = 0 to nums.lastIndex

    while (start <= end) {
        val mid = start + (end - start) / 2

        if (nums[mid] == target) return mid

        // Left half [start..mid] is fully sorted.
        if (nums[start] <= nums[mid]) {
            if (nums[start] <= target && target < nums[mid]) {
                end = mid - 1          // target inside the sorted left half
            } else {
                start = mid + 1        // target must be in the right half
            }
        } else {
            // Right half [mid..end] is fully sorted.
            if (nums[mid] < target && target <= nums[end]) {
                start = mid + 1        // target inside the sorted right half
            } else {
                end = mid - 1          // target must be in the left half
            }
        }
    }
    return -1
}
```

```java
public class SearchInRotatedSortedArray {
    /**
     * @param nums   the rotated sorted array (distinct values)
     * @param target the value to find
     * @return       the index of target, or -1 if it is absent
     */
    public int search(int[] nums, int target) {
        int start = 0, end = nums.length - 1;

        while (start <= end) {
            int mid = start + (end - start) / 2;
            if (nums[mid] == target) return mid;

            if (nums[start] <= nums[mid]) {                 // left half sorted
                if (nums[start] <= target && target < nums[mid]) {
                    end = mid - 1;
                } else {
                    start = mid + 1;
                }
            } else {                                        // right half sorted
                if (nums[mid] < target && target <= nums[end]) {
                    start = mid + 1;
                } else {
                    end = mid - 1;
                }
            }
        }

        return -1;
    }
}
```

```cpp
#include <vector>

class SearchInRotatedSortedArray {
public:
    /**
     * @param nums   the rotated sorted array (distinct values)
     * @param target the value to find
     * @return       the index of target, or -1 if it is absent
     */
    int search(const std::vector<int>& nums, int target) {
        int start = 0, end = (int)nums.size() - 1;

        while (start <= end) {
            int mid = start + (end - start) / 2;
            if (nums[mid] == target) return mid;

            if (nums[start] <= nums[mid]) {                 // left half sorted
                if (nums[start] <= target && target < nums[mid]) {
                    end = mid - 1;
                } else {
                    start = mid + 1;
                }
            } else {                                        // right half sorted
                if (nums[mid] < target && target <= nums[end]) {
                    start = mid + 1;
                } else {
                    end = mid - 1;
                }
            }
        }

        return -1;
    }
};
```

```python
def search(nums: list[int], target: int) -> int:
    """
    @param nums:   the rotated sorted array (distinct values)
    @param target: the value to find
    @return:       the index of target, or -1 if it is absent
    """
    start, end = 0, len(nums) - 1

    while start <= end:
        mid = start + (end - start) // 2
        if nums[mid] == target:
            return mid

        if nums[start] <= nums[mid]:            # left half sorted
            if nums[start] <= target < nums[mid]:
                end = mid - 1
            else:
                start = mid + 1
        else:                                   # right half sorted
            if nums[mid] < target <= nums[end]:
                start = mid + 1
            else:
                end = mid - 1

    return -1
```

```rust
impl Solution {
    /// @param nums   the rotated sorted array (distinct values)
    /// @param target the value to find
    /// @return       the index of target, or -1 if it is absent
    pub fn search(nums: Vec<i32>, target: i32) -> i32 {
        if nums.is_empty() {
            return -1;
        }
        let (mut start, mut end) = (0usize, nums.len() - 1);

        while start <= end {
            let mid = start + (end - start) / 2;
            if nums[mid] == target {
                return mid as i32;
            }

            if nums[start] <= nums[mid] { // left half sorted
                if nums[start] <= target && target < nums[mid] {
                    if mid == 0 { break; }
                    end = mid - 1;
                } else {
                    start = mid + 1;
                }
            } else if nums[mid] < target && target <= nums[end] { // right half sorted
                start = mid + 1;
            } else {
                if mid == 0 { break; }
                end = mid - 1;
            }
        }
        -1
    }
}
```

> **Rust note:** Because `usize` is unsigned and cannot represent `-1`, the `mid == 0` guards prevent underflow when narrowing `end = mid - 1`; breaking out of the loop is equivalent to exhausting the search interval.

## Dry Run


<figure>
<img src="../figures/ch01_search_in_rotated_sorted_array_trace.svg" alt="Search in Rotated Sorted Array sorted-half elimination trace"/>
</figure>
**Input:** `nums = [4, 5, 6, 7, 0, 1, 2]`, `target = 0`

```
start=0  end=6  mid=3  nums[3]=7 != 0
  nums[0]=4 <= 7  -> left half [4,5,6,7] is sorted
  is 4 <= 0 < 7? NO -> target must be right -> start=4
start=4  end=6  mid=5  nums[5]=1 != 0
  nums[4]=0 <= 1  -> left half [0,1] is sorted
  is 0 <= 0 < 1? YES -> end=4
start=4  end=4  mid=4  nums[4]=0 == 0 -> return 4 ✓
```

**Input:** `nums = [4, 5, 6, 7, 0, 1, 2]`, `target = 3`

```
start=0  end=6  mid=3  nums[3]=7 != 3
  left half sorted; is 4 <= 3 < 7? NO -> start=4
start=4  end=6  mid=5  nums[5]=1 != 3
  nums[4]=0 <= 1 -> left half [0,1] sorted; is 0 <= 3 < 1? NO -> start=6
start=6  end=6  mid=6  nums[6]=2 != 3
  nums[6]=2 <= nums[6]=2 -> left half [2] sorted; is 2 <= 3 < 2? NO -> start=7
start=7  end=6  -> loop ends, return -1 ✓
```

At every iteration, the sorted-half test is guaranteed to hold for at least one side of the midpoint, so the interval shrinks strictly without discarding the location of `target`.

## Complexity

**Time.** The search interval halves on every iteration:

$$
T(n) = O(\log n)
$$

**Space.** $O(1)$ auxiliary space.

## Variants and Follow-Ups

- **Search In Rotated Sorted Array II ([1.16](search-in-rotated-sorted-array-ii.md)):** Allowing duplicates makes `nums[start] == nums[mid]` possible, which obscures which half is sorted and degrades worst-case time to $O(n)$.
- **Find Minimum In Rotated Sorted Array ([1.5](find-minimum-in-rotated-sorted-array.md)):** Isolates the pivot-finding subproblem.
- **Interview follow-up:** "Can this loop structure locate the rotation pivot directly?" Yes. Removing the equality return and range test while retaining the `nums[mid] > nums[end]` comparison converges to the minimum element, which is the algorithm in [1.5](find-minimum-in-rotated-sorted-array.md).
- **Interview follow-up:** "Why write `nums[start] <= nums[mid]` instead of `<`?" When `start == mid` (a two-element window), `nums[start] == nums[mid]`, so `<=` treats the single-element left half `[start, mid]` as sorted and correctly routes the search into the right half when `target != nums[mid]`.
