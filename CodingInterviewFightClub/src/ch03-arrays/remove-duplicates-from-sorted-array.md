# 3.18 Remove Duplicates From Sorted Array

> **Source:** [`src/main/kotlin/array/twopointer/RemoveDuplicateElementsFromSortedArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/RemoveDuplicateElementsFromSortedArray.kt)
> **Pattern:** write-pointer dedupe · **Core page**

## The Problem

Given an integer array `nums` sorted in non-decreasing order, remove duplicate elements in place so that each distinct value appears once in the prefix while preserving relative order, and return the count of unique elements.

- Constraints: $1 \le n \le 3 \times 10^4$; `nums` is sorted in non-decreasing order.

## Examples

```
Input:  nums = [0,0,1,1,1,2,2,3,3,4]   -> Output: 5, nums = [0,1,2,3,4,...]
```

<figure>
<img src="../figures/ch03_remove_duplicates_from_sorted_array.svg" alt="Remove Duplicates From Sorted Array diagram"/>
</figure>

## Intuition: Advancing a Write Pointer on Value Change

A naive in-place deletion removes each duplicate by shifting every subsequent element one position to the left. On an array of length $n$ containing many duplicates, each shift moves $O(n)$ elements, degrading total runtime to $O(n^2)$. Alternatively, allocating a second array or hash set to collect distinct values achieves $O(n)$ time, but consumes $O(n)$ auxiliary memory and violates the in-place contract.

The sorted precondition eliminates both costs. Because `nums` is arranged in non-decreasing order, all occurrences of any distinct value occupy a single contiguous run. Consequently, determining whether `nums[i]` has been observed before does not require a hash table or a backward scan over the entire prefix; it suffices to compare `nums[i]` against the single most recently retained element.

To exploit this adjacency property in place, partition the array using two indices: a fast read pointer `i` that scans every element from left to right, and a slow write pointer `index` that marks the last valid entry of the deduplicated prefix. Initially, `index = 0` because the first element `nums[0]` is guaranteed to be unique in a non-empty array. At each step `i` from `1` to `n - 1`, `nums[i]` is compared against `nums[index]`. If `nums[i] == nums[index]`, the element belongs to the current duplicate run and is bypassed while `index` remains stationary. If `nums[i] != nums[index]`, sorted order guarantees that `nums[i] > nums[index]`, meaning `nums[i]` is a new distinct value; pre-incrementing `++index` advances the frontier to the next available slot and copies `nums[i]` into it:

```kotlin
var index = 0
for (i in 1..nums.lastIndex) {
    if (nums[index] != nums[i]) {      // new value
        nums[++index] = nums[i]        // write it next
    }
}
return index + 1
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Before every iteration <code>i</code>, the prefix <code>nums[0..index]</code> contains all distinct values from <code>nums[0..i-1]</code> in strictly increasing order, and the inequality <code>index &lt; i</code> holds. Because <code>index</code> never overtakes <code>i</code>, writing to <code>nums[++index]</code> targets only positions that the read pointer has already inspected.

</div>

**Pre-increment and returned length.** Pre-incrementing `++index` advances the frontier to the next available slot and writes `nums[i]` in a single step. Because `index` is zero-based and points to the final unique element rather than the first free slot beyond it, the number of unique elements is `index + 1`. This applies the two-pointer discipline of [3.1](two-sum-ii.md) with one pointer acting as both write cursor and last-value anchor.

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>nums</code> contains a single element ($n = 1$), the loop range <code>1..nums.lastIndex</code> is empty, <code>index</code> remains <code>0</code>, and the function returns <code>1</code> without accessing out-of-bounds indices. When all elements are distinct, <code>++index</code> equals <code>i</code> on every iteration, performing a harmless self-copy while preserving the invariant.

</div>

Tracing the pointer evolution on `nums = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]` illustrates how the write frontier advances only at run boundaries:

| Step (`i`) | `nums[i]` | `nums[index]` | Action | `index` after | Compacted prefix `nums[0..index]` |
| :---: | :---: | :---: | :--- | :---: | :--- |
| init | `0` | `0` | anchor first element | `0` | `[0]` |
| `1` | `0` | `0` | equal; skip duplicate | `0` | `[0]` |
| `2` | `1` | `0` | new value; write `nums[1] = 1` | `1` | `[0, 1]` |
| `3` | `1` | `1` | equal; skip duplicate | `1` | `[0, 1]` |
| `4` | `1` | `1` | equal; skip duplicate | `1` | `[0, 1]` |
| `5` | `2` | `1` | new value; write `nums[2] = 2` | `2` | `[0, 1, 2]` |
| `6` | `2` | `2` | equal; skip duplicate | `2` | `[0, 1, 2]` |
| `7` | `3` | `2` | new value; write `nums[3] = 3` | `3` | `[0, 1, 2, 3]` |
| `8` | `3` | `3` | equal; skip duplicate | `3` | `[0, 1, 2, 3]` |
| `9` | `4` | `3` | new value; write `nums[4] = 4` | `4` | `[0, 1, 2, 3, 4]` |

At termination, `index = 4`, so `index + 1 = 5` distinct elements occupy `nums[0..4]`.

## Approach 1: Auxiliary Array Copy ($O(n)$ Space)

Collecting unique elements into a newly allocated array and copying them back runs in $O(n)$ time but uses $O(n)$ auxiliary memory, violating the in-place requirement.

## Approach 2: Write-Pointer Deduplication (Reference Implementation, Optimal)

```kotlin
class RemoveDuplicateElementsFromSortedArray {
    /**
     * @param nums sorted array (modified in place)
     * @return     new length with unique prefix
     */
    fun removeDuplicates(nums: IntArray): Int {
        var index = 0

        for (i in 1..nums.lastIndex) {
            if (nums[index] != nums[i]) {
                nums[++index] = nums[i]
            }
        }
        return index + 1
    }
}
```

```java
public class RemoveDuplicatesFromSortedArray {
    /**
     * @param nums sorted array (modified in place)
     * @return     new length with unique prefix
     */
    public int removeDuplicates(int[] nums) {
        int write = 0;

        for (int i = 1; i < nums.length; i++) {
            if (nums[write] != nums[i]) {
                nums[++write] = nums[i];
            }
        }
        return write + 1;
    }
}
```

```cpp
#include <vector>

class RemoveDuplicatesFromSortedArray {
public:
    /**
     * @param nums sorted array (modified in place)
     * @return     new length with unique prefix
     */
    int removeDuplicates(std::vector<int>& nums) {
        int write = 0;

        for (int i = 1; i < (int)nums.size(); i++) {
            if (nums[write] != nums[i]) {
                nums[++write] = nums[i];
            }
        }
        return write + 1;
    }
};
```

```python
def remove_duplicates(nums: list[int]) -> int:
    """
    @param nums: sorted array (modified in place)
    @return:     new length with unique prefix
    """
    write = 0

    for i in range(1, len(nums)):
        if nums[write] != nums[i]:
            write += 1
            nums[write] = nums[i]

    return write + 1
```

```rust
impl Solution {
    /// @param nums sorted array (modified in place)
    /// @return     new length with unique prefix
    pub fn remove_duplicates(nums: &mut Vec<i32>) -> i32 {
        let mut write = 0;

        for i in 1..nums.len() {
            if nums[write] != nums[i] {
                write += 1;
                nums[write] = nums[i];
            }
        }
        write as i32 + 1
    }
}
```

## Dry Run

**Input:** `nums = [0,0,1,1,1,2,2,3,3,4]`.

```
write=0 (nums[0]=0)
i=1 (0): nums[0]==0 -> skip.
i=2 (1): 0 != 1 -> nums[1]=1.  write=1.
i=3 (1): 1 == 1 -> skip.  i=4 (1): skip.
i=5 (2): 1 != 2 -> nums[2]=2.  write=2.
i=6 (2): skip.
i=7 (3): 2 != 3 -> nums[3]=3.  write=3.
i=8 (3): skip.
i=9 (4): 3 != 4 -> nums[4]=4.  write=4.

return write+1 = 5.  prefix = [0,1,2,3,4] ✓
```

Comparing `nums[i]` against `nums[write]` detects every transition to a new value while leaving the compacted prefix undisturbed during duplicate runs. Entries beyond index `write` retain stale values, which is permitted because the contract specifies only the first `write + 1` positions.

## Complexity

**Time.** The read pointer inspects each element once:

$$
T(n) = O(n)
$$

**Space.** Compaction occurs in place using constant auxiliary state:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Remove Duplicates From Sorted Array II** (`array/twopointer/RemoveDuplicateElementsFromSortedArray_II.kt`): permits up to two occurrences of each value by comparing against `nums[write - 2]` or tracking a run count.
- **Move Zeroes**: applies the same write-pointer compaction pattern to filter out zero entries.
- **Interview follow-up:** "Why compare against `nums[write]` rather than maintaining a separate `last` variable?" The slot `nums[write]` already stores the most recently written unique value, eliminating redundant state. Combined with sorted order, comparing against `nums[write]` is both necessary and sufficient to detect new values, and pre-incrementing `++write` advances the frontier and writes the new element atomically.
