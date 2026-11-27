# 3.35 Remove Duplicates From Sorted Array II

> **Source:** [`src/main/kotlin/array/twopointer/RemoveDuplicateElementsFromSortedArray_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/RemoveDuplicateElementsFromSortedArray_II.kt)
> **Pattern:** write-pointer with a run counter · **Core page**

## The Problem

Given an integer array `nums` sorted in non-decreasing order, remove excess duplicates in place using $O(1)$ auxiliary space so that each distinct value appears at most twice, while preserving the relative order of retained elements. Return the count $k$ of retained elements; the first $k$ positions of `nums` must hold the compacted result, and values beyond index $k - 1$ do not matter.

- Constraints: $1 \le n \le 3 \times 10^4$; $-10^4 \le \text{nums}[i] \le 10^4$; `nums` is sorted in non-decreasing order.

## Examples

```
Example 1
Input:  nums = [1, 1, 1, 2, 2, 3]
Output: 5, nums = [1, 1, 2, 2, 3, _]
Explanation: Value 1 appears 3 times, so 2 copies are kept and the third is dropped.
  Values 2 (2 copies) and 3 (1 copy) are kept in full, leaving k = 5 elements [1, 1, 2, 2, 3].

Example 2
Input:  nums = [0, 0, 1, 1, 1, 1, 2, 3, 3]
Output: 7, nums = [0, 0, 1, 1, 2, 3, 3, _, _]
Explanation: Value 1 appears 4 times and is capped at 2 copies. Values 0 (2 copies),
  2 (1 copy), and 3 (2 copies) remain intact, yielding k = 2 + 2 + 1 + 2 = 7 elements.
```

<figure>
<img src="../figures/ch03_remove_duplicates_from_sorted_array_ii.svg" alt="Remove Duplicates from Sorted Array II diagram"/>
</figure>

## Intuition: Extending the Write Pointer with a Run Counter

Trace `nums = [1, 1, 1, 2, 2, 3]` from the example left to right. The first two `1`s remain at slots `0` and `1` (run length `1`, then `2`). When the scan reaches the third `1` at slot `2`, the run length reaches `3`, so the write boundary pauses at slot `1` and skips that surplus `1`. At slot `3`, the value changes to `2`: the run counter resets to `1`, and the write boundary advances to slot `2` to overwrite the skipped `1` with `2`. Continuing through the second `2` and the `3` compacts the retained elements into `nums[0..4] = [1, 1, 2, 2, 3]` and returns length `5`.

For an input array `nums` of length $n$, two baseline strategies fail to meet the in-place linear-time specification. Building a frequency map or copying retained elements into a new array runs in $O(n)$ time but allocates $O(n)$ extra memory, violating the $O(1)$ space constraint. Deleting every third or subsequent duplicate in place by shifting all trailing elements left by one slot keeps space at $O(1)$ but degrades to $O(n^2)$ time when long runs of equal values appear near the front of the array.

Because `nums` is sorted in non-decreasing order, all occurrences of any distinct value form a single contiguous run. Building on the read-write pointer compaction from [Section 3.18](remove-duplicates-from-sorted-array.md), the algorithm scans `nums` with a read pointer `i` while maintaining two state variables:

- **`index`**: the last valid index of the compacted prefix `nums[0..index]`, initialized to `0` (since `nums[0]` is always retained as the first occurrence of its value).
- **`count`**: the length of the current contiguous run ending at `nums[i]`, initialized to `1`.

At each step `i` from `1` to `nums.lastIndex`:

1. **Run length update:** If `nums[i] == nums[i - 1]`, the current run extends and `count` increments by one; otherwise, a new value begins and `count` resets to `1`.
2. **Count-gated write:** If `count <= 2`, the element `nums[i]` is retained by incrementing `index` and writing `nums[index] = nums[i]`. If `count > 2`, `index` remains unchanged and the surplus duplicate is skipped.

Because `index` increments at most once per step of `i`, the invariant `index <= i` holds throughout the scan. A subtle correctness question arises when `nums[i]` is compared against `nums[i - 1]`: could an earlier write have overwritten `nums[i - 1]`? That can occur only when `index == i - 1`, which implies `index` incremented on step `i - 1` and wrote the exact value `nums[i - 1]` back onto itself. Whenever `index < i - 1`, the write targets an index strictly behind `i - 1`, leaving `nums[i - 1]` untouched. Thus `nums[i - 1]` always holds its original input value when step `i` reads it.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain the loop invariant that after processing index <code>i</code>, the prefix <code>nums[0..index]</code> contains every value from <code>nums[0..i]</code> capped at two occurrences, <code>count</code> equals the true run length of <code>nums[i]</code> in the original input, and <code>index &lt;= i</code> so writes never corrupt <code>nums[i]</code> or <code>nums[i + 1]</code> before they are read.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>nums</code> has length <code>1</code>, the loop <code>1..nums.lastIndex</code> executes zero iterations and returns <code>index + 1 = 1</code>, retaining the sole element. In languages where an empty array could be passed, guard <code>nums.isEmpty()</code> first (as in the Rust implementation) so <code>index + 1</code> does not return <code>1</code> for an empty input. Finally, because <code>index</code> is the 0-based index of the last retained element, the returned prefix length is <code>index + 1</code>, never <code>index</code>.

</div>

The table below traces `nums = [1, 1, 1, 2, 2, 3]` step by step:

| Step (`i`) | `nums[i]` | `nums[i - 1]` | `count` (after) | `count <= 2`? | `index` (after) | Compacted Prefix `nums[0..index]` |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Init | `1` | - | `1` | retained | `0` | `[1]` |
| `1` | `1` | `1` | `2` | true (`nums[1] = 1`) | `1` | `[1, 1]` |
| `2` | `1` | `1` | `3` | false (skip) | `1` | `[1, 1]` |
| `3` | `2` | `1` | `1` | true (`nums[2] = 2`) | `2` | `[1, 1, 2]` |
| `4` | `2` | `2` | `2` | true (`nums[3] = 2`) | `3` | `[1, 1, 2, 2]` |
| `5` | `3` | `2` | `1` | true (`nums[4] = 3`) | `4` | `[1, 1, 2, 2, 3]` |

The count-gated write loop implements this invariant in twelve lines:

```kotlin
var index = 0
var count = 1

for (i in 1..nums.lastIndex) {
    if (nums[i] == nums[i - 1]) count++ else count = 1

    if (count <= 2) {
        index++
        nums[index] = nums[i]
    }
}
return index + 1
```

**Why the counter resets on a new value:** Because the array is sorted, equal values are contiguous. Encountering a value distinct from `nums[i - 1]` begins a new run of length `1`, so the first two occurrences of each value are retained and any third or subsequent occurrence is skipped.

## Approach 1: Count-Gated Write Pointer (Optimal)

```kotlin
class RemoveDuplicateElementsFromSortedArray_II {
    /**
     * @param nums sorted array (mutated)
     * @return     new length with <= 2 of each value
     */
    fun removeDuplicates(nums: IntArray): Int {
        var index = 0
        var count = 1

        for (i in 1..nums.lastIndex) {
            if (nums[i] == nums[i - 1]) {
                count++
            } else {
                count = 1
            }

            if (count <= 2) {
                index++
                nums[index] = nums[i]
            }
        }
        return index + 1
    }
}
```

```java
public class RemoveDuplicatesFromSortedArrayII {
    /**
     * @param nums sorted array (mutated)
     * @return     new length with <= 2 of each value
     */
    public int removeDuplicates(int[] nums) {
        int index = 0, count = 1;

        for (int i = 1; i < nums.length; i++) {
            count = nums[i] == nums[i - 1] ? count + 1 : 1;

            if (count <= 2) {
                nums[++index] = nums[i];
            }
        }

        return index + 1;
    }
}
```

```cpp
#include <vector>

class RemoveDuplicatesFromSortedArrayII {
public:
    /**
     * @param nums sorted array (mutated)
     * @return     new length with <= 2 of each value
     */
    int removeDuplicates(std::vector<int>& nums) {
        int index = 0, count = 1;

        for (int i = 1; i < (int)nums.size(); i++) {
            count = nums[i] == nums[i - 1] ? count + 1 : 1;

            if (count <= 2) nums[++index] = nums[i];
        }

        return index + 1;
    }
};
```

```python
def remove_duplicates(nums: list[int]) -> int:
    """
    @param nums: sorted array (mutated)
    @return:     new length with <= 2 of each value
    """
    index = 0
    count = 1

    for i in range(1, len(nums)):
        count = count + 1 if nums[i] == nums[i - 1] else 1

        if count <= 2:
            index += 1
            nums[index] = nums[i]

    return index + 1
```

```rust
impl Solution {
    /// @param nums sorted array (mutated)
    /// @return     new length with <= 2 of each value
    pub fn remove_duplicates(nums: &mut Vec<i32>) -> i32 {
        if nums.is_empty() {
            return 0;
        }
        let mut index = 0;
        let mut count = 1;

        for i in 1..nums.len() {
            count = if nums[i] == nums[i - 1] { count + 1 } else { 1 };

            if count <= 2 {
                index += 1;
                nums[index] = nums[i];
            }
        }
        index as i32 + 1
    }
}
```

## Dry Run

**Input:** `nums = [1,1,1,2,2,3]`.

```
index=0, count=1.
i=1 (1): count=2.  <=2 -> nums[1]=1.  index=1.
i=2 (1): count=3.  >2 -> skip.
i=3 (2): count=1.  nums[2]=2.  index=2.
i=4 (2): count=2.  nums[3]=2.  index=3.
i=5 (3): count=1.  nums[4]=3.  index=4.

Output: 5, prefix [1,1,2,2,3] ✓
```

## Complexity

**Time.** One linear pass over the $n$ elements of `nums`:

$$
T(n) = O(n)
$$

**Space.** Constant auxiliary space, since all writes occur in place:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Remove Duplicates from Sorted Array** ([Section 3.18](remove-duplicates-from-sorted-array.md)): The at-most-one special case.
- **Interview follow-up:** "How can this algorithm be generalized to retain at most $k$ occurrences of each value?" Replace the condition `count <= 2` with `count <= k`. Alternatively, compare `nums[i]` directly against `nums[write - k]` (when `write >= k`), which generalizes to any $k \ge 1$ without an explicit run counter.
