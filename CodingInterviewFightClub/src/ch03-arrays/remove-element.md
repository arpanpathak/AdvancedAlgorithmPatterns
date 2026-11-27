# 3.36 Remove Element

> **Source:** [`src/main/kotlin/array/RemoveElement.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/RemoveElement.kt)
> **Pattern:** write-pointer filter · **Core page**

## The Problem

Given an integer array `nums` and an integer `val`, remove all occurrences of `val` in place and return the count $k$ of remaining elements. The first $k$ elements of `nums` must hold the retained elements, while the remaining tail positions may contain arbitrary values.

- Constraints: $n \le 100$.

## Examples

```
Example 1
Input:  nums = [3, 2, 2, 3], val = 3
Output: 2, nums = [2, 2, _, _]
Explanation: Removing both occurrences of 3 leaves two copies of 2 in indices 0 and 1,
  so the returned length is k = 2.

Example 2
Input:  nums = [0, 1, 2, 2, 3, 0, 4, 2], val = 2
Output: 5, nums = [0, 1, 3, 0, 4, _, _, _]
Explanation: Three occurrences of 2 are removed, leaving 5 elements (0, 1, 3, 0, and 4)
  compacted into the first 5 positions of nums.
```

<figure>
<img src="../figures/ch03_remove_element.svg" alt="Remove Element diagram"/>
</figure>

## Intuition: Filtering with a Write Pointer

Consider filtering `nums = [3, 2, 2, 3]` with target `val = 3`. Scanning from left to right while holding a write bookmark at index `0`, the first entry `3` matches `val` and is skipped, leaving the bookmark at `0`. The next entry `2` survives, so it is copied into slot `0` and the bookmark advances to `1`. The following `2` copies into slot `1` and advances the bookmark to `2`, and the final `3` is skipped. When the single scan ends, the surviving elements `[2, 2]` occupy `nums[0..1]`, and the bookmark value `2` gives the exact count of retained entries.

Deleting each occurrence of `val` by shifting the remaining suffix left by one index requires $O(n)$ element moves per removal on an array of length $n$, resulting in $O(n^2)$ worst-case time when `val` appears frequently. Allocating a separate output list and copying surviving elements back into `nums` runs in $O(n)$ time, but requires $O(n)$ auxiliary space and violates the in-place requirement.

Instead of shifting elements eagerly when a match is found, the algorithm decouples reading from writing using two indices that traverse `nums` of length $n$ in a single forward pass. This applies the same read-and-write pointer compaction pattern as [3.18](remove-duplicates-from-sorted-array.md), replacing the sorted-frontier comparison with an inequality predicate against `val`. The read pointer `j` inspects every index from `0` to `n - 1` once, while the write pointer `i` marks the next open slot at the end of the compacted prefix (initialized to `0`). Whenever `nums[j] != val`, the element is retained by writing it to `nums[i]` and post-incrementing `i`; whenever `nums[j] == val`, `i` stays fixed so that the next retained element overwrites that slot. Because `i` advances at most once per step while `j` advances on every step, the invariant $i \le j$ holds throughout the scan, which guarantees that every write to `nums[i]` targets an index that `j` has already read:

```kotlin
var i = 0
for (j in nums.indices) {
    if (nums[j] != `val`) {
        nums[i++] = nums[j]
    }
}
return i
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Before every iteration <code>j</code>, the prefix <code>nums[0..i-1]</code> contains every element from <code>nums[0..j-1]</code> not equal to <code>val</code> in its original relative order, and the bound <code>i &lt;= j</code> always holds. Because <code>i</code> never exceeds <code>j</code>, writing to <code>nums[i]</code> never overwrites an unread element.

</div>

Because `i` starts at `0` and post-increments once for each retained value, `i` directly represents the exact length of the compacted prefix upon termination, rather than the index of the last written element.

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>nums</code> is empty ($n = 0$) or every element equals <code>val</code>, the write condition never triggers and the function returns <code>0</code> without writing to memory. When no element equals <code>val</code>, <code>i</code> equals <code>j</code> throughout the scan, copying each element onto itself and returning <code>n</code>.

</div>

Tracing the state progression on `nums = [3, 2, 2, 3]` with `val = 3` shows how the write cursor lags behind the read cursor whenever a target element is skipped:

| Step (`j`) | `nums[j]` | `nums[j] != val` | Action | `i` after | Array prefix `nums[0..i-1]` |
| :---: | :---: | :---: | :--- | :---: | :--- |
| `0` | `3` | `false` | skip target value | `0` | `[]` |
| `1` | `2` | `true` | write `nums[0] = 2`, increment `i` | `1` | `[2]` |
| `2` | `2` | `true` | write `nums[1] = 2`, increment `i` | `2` | `[2, 2]` |
| `3` | `3` | `false` | skip target value | `2` | `[2, 2]` |

Upon loop exit, `i = 2`, so the first two entries of `nums` hold the surviving elements `[2, 2]`.

## Approach 1: Write-Pointer Filter (Reference Implementation, Optimal)

```kotlin
class RemoveElement {
    /**
     * @param nums array (mutated)
     * @param val  value to remove
     * @return     new length
     */
    fun removeElement(nums: IntArray, `val`: Int): Int {
        var i = 0

        for (j in nums.indices) {
            if (nums[j] != `val`) {
                nums[i++] = nums[j]
            }
        }
        return i
    }
}
```

```java
public class RemoveElement {
    /**
     * @param nums array (mutated)
     * @param val  value to remove
     * @return     new length
     */
    public int removeElement(int[] nums, int val) {
        int i = 0;

        for (int j = 0; j < nums.length; j++) {
            if (nums[j] != val) nums[i++] = nums[j];
        }

        return i;
    }
}
```

```cpp
#include <vector>

class RemoveElement {
public:
    /**
     * @param nums array (mutated)
     * @param val  value to remove
     * @return     new length
     */
    int removeElement(std::vector<int>& nums, int val) {
        int i = 0;

        for (int j = 0; j < (int)nums.size(); j++) {
            if (nums[j] != val) nums[i++] = nums[j];
        }

        return i;
    }
};
```

```python
def remove_element(nums: list[int], val: int) -> int:
    """
    @param nums: array (mutated)
    @param val:  value to remove
    @return:     new length
    """
    i = 0

    for j, num in enumerate(nums):
        if num != val:
            nums[i] = num
            i += 1

    return i
```

```rust
impl Solution {
    /// @param nums array (mutated)
    /// @param val  value to remove
    /// @return     new length
    pub fn remove_element(nums: &mut Vec<i32>, val: i32) -> i32 {
        let mut i = 0;

        for j in 0..nums.len() {
            if nums[j] != val { nums[i] = nums[j]; i += 1; }
        }
        i as i32
    }
}
```

## Walkthrough: Pointer Invariant and Safety

```kotlin
var i = 0
for (j in nums.indices) {
    if (nums[j] != `val`) {
        nums[i++] = nums[j]
    }
}
return i
```

The algorithm partitions responsibilities across two indices. The read pointer `j` visits every index of `nums` exactly once, classifying each element as retained (`nums[j] != val`) or discarded (`nums[j] == val`). The write pointer `i` marks the next destination slot in the compacted prefix and advances only when an element is retained. When `nums[j] == val`, `i` remains stationary so that a subsequent retained element overwrites that slot.

In-place writes remain safe because the invariant $i \le j$ holds before and after every iteration. Both pointers start at `0`, `j` increments on every step, and `i` increments at most once per step. Consequently, writing to `nums[i]` modifies only indices that `j` has already inspected and never overwrites an unread element. Upon termination, the prefix `nums[0..i-1]` holds every retained element in its original relative order, so `i` equals the exact count of surviving elements. On `nums = [3, 2, 2, 3]` with `val = 3`, index `j = 0` (`3`) is discarded with `i = 0`, index `j = 1` (`2`) writes `nums[0] = 2` and advances `i` to `1`, index `j = 2` (`2`) writes `nums[1] = 2` and advances `i` to `2`, and index `j = 3` (`3`) is discarded, returning `2` with prefix `[2, 2]`.

## Dry Run

**Input:** `nums = [3,2,2,3], val = 3`.

```
j=0 (3): skip.  j=1 (2): nums[0]=2.  j=2 (2): nums[1]=2.  j=3 (3): skip.
Output: 2, nums = [2,2,...] ✓
```

## Complexity

**Time.** Let $n$ denote the length of `nums`. The read pointer `j` visits each element once with $O(1)$ work per step:

$$
T(n) = O(n)
$$

Each surviving element is written at most once into `nums[i++]`.

**Space.** Compaction occurs in place using only the two index variables `i` and `j`:

$$
S(n) = O(1)
$$

No extra buffer is allocated.

## Variants and Follow-Ups

- **Remove Duplicates From Sorted Array** ([3.18](remove-duplicates-from-sorted-array.md)): applies the same read-and-write pointer compaction to eliminate adjacent duplicates in a sorted array.
- **Interview follow-up:** "Why does writing to `nums[i]` never corrupt unread input?" Because `i` increments only on a subset of iterations while `j` increments on every iteration, the invariant $i \le j$ always holds, guaranteeing that every write targets an already-read position.
