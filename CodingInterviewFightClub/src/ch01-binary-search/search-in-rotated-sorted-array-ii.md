# 1.16 Search In Rotated Sorted Array II

> **Source:** [`src/main/kotlin/binarysearch/SearchInRotatedArray_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/SearchInRotatedArray_II.kt)
> **Pattern:** rotated binary search with duplicates · **Core page**

## The Problem

Given an integer array `nums` sorted in **non-decreasing** order that has been rotated at an unknown pivot index $k$ (so the array becomes `[nums[k], ..., nums[n-1], nums[0], ..., nums[k-1]]`) and may contain **duplicate** values, determine whether a given integer `target` appears in `nums`. Return `true` if `target` is present and `false` otherwise, minimizing operations compared to a linear scan whenever possible.

- Constraints: $1 \le n \le 5000$, $-10^4 \le nums[i], target \le 10^4$.

## Examples

```
Example 1
Input:  nums = [2, 5, 6, 0, 0, 1, 2], target = 0
Output: true
Explanation: The original non-decreasing array [0, 0, 1, 2, 2, 5, 6] was rotated at pivot index 4. Value 0 appears at indices 3 and 4, so the search returns true.

Example 2
Input:  nums = [2, 5, 6, 0, 0, 1, 2], target = 3
Output: false
Explanation: Neither sorted run ([2, 5, 6] nor [0, 0, 1, 2]) contains 3, so the search terminates with false.
```

<figure>
<img src="../figures/ch01_search_in_rotated_sorted_array_ii.svg" alt="Search In Rotated Sorted Array II diagram"/>
</figure>

## Intuition: Shrinking the Window on Ambiguous Ties

Compare `nums = [1, 0, 1, 1, 1]` and `nums = [1, 1, 1, 0, 1]` when searching for `target = 0`. At `left = 0`, `right = 4`, and `mid = 2`, both arrays have `nums[left] = 1` and `nums[mid] = 1`, yet the `0` sits to the left of `mid` in the first array and to the right of `mid` in the second. Because `nums[mid] = 1 != 0`, the tied left endpoint `nums[left] = 1` is also guaranteed not to equal `0`. Advancing `left` from `0` to `1` discards that single non-matching duplicate and exposes `nums[1] = 0 < nums[2] = 1`, immediately restoring standard rotated-array halving.

In [1.17](search-in-rotated-sorted-array.md), all elements are distinct, so comparing `nums[left]` with `nums[mid]` always identifies which half of `[left, right]` is monotonically sorted. When **duplicates** are permitted, a single tie `nums[left] == nums[mid]` breaks that guarantee, making it impossible to determine from the endpoints alone which half contains the rotation cliff.

The resolution relies on a safe elimination invariant. Before inspecting `nums[left]`, the loop already verified that `nums[mid] != target`. Whenever `nums[left] == nums[mid]`, it follows immediately that `nums[left] != target` as well. Incrementing `left` by one therefore discards a provably non-matching duplicate without ever losing `target`, restoring progress until strict inequality separates the two halves again:

<div class="callout keyidea">
<span class="label">Key idea</span>

When <code>nums[mid] != target</code> and <code>nums[left] == nums[mid]</code>, the boundary element <code>nums[left]</code> is guaranteed not to equal <code>target</code>. Advancing <code>left++</code> shrinks the ambiguous prefix safely; once <code>nums[left] != nums[mid]</code> holds again, standard rotated-array halving resumes.

</div>

```kotlin
while (left <= right) {
    val mid = left + (right - left) / 2

    when {
        nums[mid] == target -> return true
        nums[left] == nums[mid] -> left++      // ambiguous: shrink
        nums[left] < nums[mid] -> {            // left half sorted
            if (target in nums[left]..nums[mid]) right = mid - 1
            else left = mid + 1
        }
        else -> {                              // right half sorted
            if (target in nums[mid]..nums[right]) left = mid + 1
            else right = mid - 1
        }
    }
}
return false
```

The table below traces how the ambiguity shrink resolves `nums = [1, 0, 1, 1, 1]` with `target = 0`:

| Step | `left` | `right` | `mid` | `nums[left]` | `nums[mid]` | Branch taken | Next interval |
|---|---|---|---|---|---|---|---|
| 1 | `0` | `4` | `2` | `1` | `1` | Ambiguous tie (`nums[left] == nums[mid]`) | `left = 1` (`[1, 4]`) |
| 2 | `1` | `4` | `2` | `0` | `1` | Left half `[0, 1]` sorted; `0 in [0..1]` | `right = 1` (`[1, 1]`) |
| 3 | `1` | `1` | `1` | `0` | `0` | Exact match (`nums[mid] == target`) | return `true` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

The worst-case running time degrades to <code>O(n)</code> on adversarial inputs consisting of <code>n - 1</code> identical values and a single distinct element (for example, <code>[1, 1, ..., 1, 0, 1]</code>). This linear lower bound is information-theoretic: without reading every position, no comparison algorithm can distinguish whether the lone <code>0</code> is present.

</div>

## Approach 1: Binary Search with Ambiguity Shrink (Optimal)

```kotlin
class SearchInRotatedArray_II {
    /**
     * @param nums   rotated sorted array with duplicates
     * @param target search value
     * @return       true iff found
     */
    fun search(nums: IntArray, target: Int): Boolean {
        var left = 0
        var right = nums.lastIndex

        while (left <= right) {
            val mid = left + (right - left) / 2

            when {
                nums[mid] == target -> return true
                nums[left] == nums[mid] -> left++
                nums[left] < nums[mid] -> {
                    if (target in nums[left]..nums[mid]) right = mid - 1
                    else left = mid + 1
                }
                else -> {
                    if (target in nums[mid]..nums[right]) left = mid + 1
                    else right = mid - 1
                }
            }
        }
        return false
    }
}
```

```java
public class SearchInRotatedSortedArrayII {
    /**
     * @param nums   rotated sorted array with duplicates
     * @param target search value
     * @return       true iff found
     */
    public boolean search(int[] nums, int target) {
        int left = 0, right = nums.length - 1;

        while (left <= right) {
            int mid = left + (right - left) / 2;

            if (nums[mid] == target) return true;

            if (nums[left] == nums[mid]) left++;
            else if (nums[left] < nums[mid]) {
                if (target >= nums[left] && target <= nums[mid]) right = mid - 1;
                else left = mid + 1;
            } else {
                if (target >= nums[mid] && target <= nums[right]) left = mid + 1;
                else right = mid - 1;
            }
        }

        return false;
    }
}
```

```cpp
#include <vector>

class SearchInRotatedSortedArrayII {
public:
    /**
     * @param nums   rotated sorted array with duplicates
     * @param target search value
     * @return       true iff found
     */
    bool search(std::vector<int>& nums, int target) {
        int left = 0, right = nums.size() - 1;

        while (left <= right) {
            int mid = left + (right - left) / 2;

            if (nums[mid] == target) return true;

            if (nums[left] == nums[mid]) left++;
            else if (nums[left] < nums[mid]) {
                if (target >= nums[left] && target <= nums[mid]) right = mid - 1;
                else left = mid + 1;
            } else {
                if (target >= nums[mid] && target <= nums[right]) left = mid + 1;
                else right = mid - 1;
            }
        }

        return false;
    }
};
```

```python
def search(nums: list[int], target: int) -> bool:
    """
    @param nums:   rotated sorted array with duplicates
    @param target: search value
    @return:       true iff found
    """
    left, right = 0, len(nums) - 1

    while left <= right:
        mid = (left + right) // 2

        if nums[mid] == target:
            return True

        if nums[left] == nums[mid]:
            left += 1
        elif nums[left] < nums[mid]:
            if nums[left] <= target <= nums[mid]:
                right = mid - 1
            else:
                left = mid + 1
        else:
            if nums[mid] <= target <= nums[right]:
                left = mid + 1
            else:
                right = mid - 1

    return False
```

```rust
impl Solution {
    /// @param nums   rotated sorted array with duplicates
    /// @param target search value
    /// @return       true iff found
    pub fn search(nums: Vec<i32>, target: i32) -> bool {
        if nums.is_empty() {
            return false;
        }
        let (mut left, mut right) = (0usize, nums.len() - 1);

        while left <= right {
            let mid = left + (right - left) / 2;
            if nums[mid] == target {
                return true;
            }

            if nums[left] == nums[mid] {
                left += 1;
            } else if nums[left] < nums[mid] {
                if (nums[left]..=nums[mid]).contains(&target) {
                    if mid == 0 { break; }
                    right = mid - 1;
                } else {
                    left = mid + 1;
                }
            } else if (nums[mid]..=nums[right]).contains(&target) {
                left = mid + 1;
            } else {
                if mid == 0 { break; }
                right = mid - 1;
            }
        }

        false
    }
}
```

## Dry Run

**Input:** `nums = [2,5,6,0,0,1,2], target = 0`.

```
left=0, right=6.  mid=3 (0).  found -> true ✓

Input: [1,0,1,1,1], target = 0: mid=2 (1).  nums[0]==1 == mid -> left=1.
  mid=(1+4)/2=2 (1): nums[1]=0 != 1.  nums[1] < nums[2]: right-half check: 0 in [1..1]? no
  -> right=1.  mid=1 (0): found ✓
```

## Complexity

**Time.** $O(\log n)$ on average; $O(n)$ in the worst case (when all elements are identical except possibly one):

$$
T_{\text{avg}}(n) = O(\log n), \qquad T_{\text{worst}}(n) = O(n)
$$

**Space.** Constant auxiliary storage:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Search In Rotated Sorted Array ([1.17](search-in-rotated-sorted-array.md)):** The distinct-element variant that guarantees $O(\log n)$ worst-case time.
- **Interview follow-up:** "Why can duplicates prevent $O(\log n)$ worst-case time?" Consider an array of $n - 1$ copies of `1` and a single `0` placed at an arbitrary index. Any comparison-based algorithm must inspect $\Omega(n)$ positions in the worst case to distinguish whether `0` is present, so the $O(n)$ bound is tight.
