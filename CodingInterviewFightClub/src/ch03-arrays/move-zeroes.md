# 3.3 Move Zeroes

> **Source:** [`src/main/kotlin/array/MoveZeroes.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/MoveZeroes.kt)
> **Pattern:** in-place partition (write pointer) · **Core page: in-place two-pointer**

## The Problem

Given an integer array `nums`, move all `0` elements to the end of the array while preserving the relative order of the non-zero elements. Perform the transformation in place with $O(1)$ auxiliary space.

- Constraints: $1 \le n \le 10^4$.

## Examples

```
Example 1
Input:  nums = [0, 1, 0, 3, 12]
Output: [1, 3, 12, 0, 0]
Explanation: The non-zero elements in original relative order are 1, 3, and 12.
  Compacting them to indices 0 through 2 places the two 0s at indices 3 and 4.

Example 2
Input:  nums = [0]
Output: [0]
Explanation: The array contains a single zero and no non-zero elements, so it remains [0].
```

<figure>
<img src="../figures/ch03_move_zeroes.svg" alt="Move Zeroes diagram"/>
</figure>

## Intuition: Separating Read and Write Pointers

Consider `nums = [0, 1, 0, 3, 12]`. Imagine scanning the array from left to right and packing every non-zero value tightly into the front slots: skip `0` at index `0`, place `1` at index `0`, skip `0` at index `2`, place `3` at index `1`, and place `12` at index `2`. After that single pass, the three non-zero values `[1, 3, 12]` occupy indices `0` through `2` in their original order, and filling the remaining two tail slots at indices `3` and `4` with `0` produces `[1, 3, 12, 0, 0]`.

For an input array of length $n$, a baseline implementation that allocates a second array, appends every non-zero value, and pads the remainder with zeros runs in $O(n)$ time but consumes $O(n)$ auxiliary memory, violating the in-place requirement. Conversely, an in-place approach that shifts all subsequent elements left by one slot whenever a `0` is encountered degrades to $O(n^2)$ time because each zero can trigger up to $O(n)$ element moves.

To achieve both $O(n)$ time and $O(1)$ auxiliary space, the algorithm decouples reading from writing using the in-place partition pattern introduced in [Section 3.0](pattern-primer.md), which shares the same structural invariant as Lomuto partitioning in quicksort:

- A **read pointer** (`read`) visits every index from `0` to `n - 1` exactly once.
- A **write pointer** (`write`) marks the next destination index for a retained non-zero element.

During Phase 1 (compaction), whenever `nums[read] != 0`, the element is written to `nums[write]` and `write` increments by one; when `nums[read] == 0`, `write` remains stationary. Because `write` increments at most once per increment of `read`, the inequality `write <= read` holds at every iteration. Physically, this invariant ensures that `nums[write]` always targets either `nums[read]` itself or a slot already inspected by `read`, so no unexamined non-zero element is ever overwritten and the original relative order is preserved. Once Phase 1 completes, `write` equals the exact count $k$ of non-zero elements, which now occupy `nums[0..k-1]`. Phase 2 then overwrites the tail `nums[k..n-1]` with `0`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Partition the array into three regions during Phase 1: <code>nums[0..write-1]</code> holds all non-zero elements discovered so far in their original relative order, <code>nums[write..read-1]</code> holds discarded slots whose values are no longer needed, and <code>nums[read..n-1]</code> holds unexamined elements. Maintaining <code>write &lt;= read</code> makes in-place compaction both stable and linear-time.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Verify three degenerate inputs: an all-zero array leaves <code>write == 0</code> after Phase 1 so Phase 2 writes zeros across the entire array; an array with no zeros ends Phase 1 with <code>write == n</code> so Phase 2 performs zero iterations; and a single-element array completes both phases with at most one self-assignment and zero out-of-bounds accesses.

</div>

The table below traces `nums = [0, 1, 0, 3, 12]` across both phases:

| Phase | `read` | `nums[read]` | Action | `write` (after) | Array State |
| :--- | :---: | :---: | :--- | :---: | :--- |
| Init | - | - | initialize `write = 0` | `0` | `[0, 1, 0, 3, 12]` |
| Phase 1 | `0` | `0` | skip zero | `0` | `[0, 1, 0, 3, 12]` |
| Phase 1 | `1` | `1` | `nums[0] = 1`, `write++` | `1` | `[1, 1, 0, 3, 12]` |
| Phase 1 | `2` | `0` | skip zero | `1` | `[1, 1, 0, 3, 12]` |
| Phase 1 | `3` | `3` | `nums[1] = 3`, `write++` | `2` | `[1, 3, 0, 3, 12]` |
| Phase 1 | `4` | `12` | `nums[2] = 12`, `write++` | `3` | `[1, 3, 12, 3, 12]` |
| Phase 2 | - | - | `nums[3] = 0`, `write++` | `4` | `[1, 3, 12, 0, 12]` |
| Phase 2 | - | - | `nums[4] = 0`, `write++` | `5` | `[1, 3, 12, 0, 0]` |

## Approach 1: Copy to an Auxiliary Array

Constructing a new array containing all non-zero elements followed by the corresponding count of zeros and copying it back runs in $O(n)$ time and $O(n)$ space. This violates the $O(1)$ auxiliary space requirement.

## Approach 2: Two-Pass In-Place Compaction (Optimal)

```kotlin
/**
 * @param nums the array to modify in place
 * @return     Unit; nums is mutated so all zeros are moved to the end
 */
fun moveZeroes(nums: IntArray) {
    var nonZeroPointer = 0

    // Phase 1: move every non-zero element to the front, in order.
    for (i in nums.indices) {
        if (nums[i] != 0) {
            nums[nonZeroPointer++] = nums[i]
        }
    }

    // Phase 2: fill the remaining tail with zeros.
    while (nonZeroPointer < nums.size) {
        nums[nonZeroPointer++] = 0
    }
}
```

```java
public class MoveZeroes {
    /**
     * @param nums the array to modify in place
     *             (mutated so all zeros are moved to the end)
     */
    public void moveZeroes(int[] nums) {
        int write = 0;

        for (int read = 0; read < nums.length; read++) {
            if (nums[read] != 0) {
                nums[write++] = nums[read];       // compact kept elements
            }
        }

        while (write < nums.length) {
            nums[write++] = 0;                    // zero-fill the tail
        }
    }
}
```

```cpp
#include <vector>

class MoveZeroes {
public:
    /**
     * @param nums the array to modify in place
     *             (mutated so all zeros are moved to the end)
     */
    void moveZeroes(std::vector<int>& nums) {
        int write = 0;

        for (int read = 0; read < (int)nums.size(); read++) {
            if (nums[read] != 0) {
                nums[write++] = nums[read];
            }
        }

        while (write < (int)nums.size()) {
            nums[write++] = 0;
        }
    }
};
```

```python
def move_zeroes(nums: list[int]) -> None:
    """
    @param nums: the array to modify in place
                 (mutated so all zeros are moved to the end)
    """
    write = 0

    for read, value in enumerate(nums):
        if value != 0:
            nums[write] = value          # compact kept elements
            write += 1
    while write < len(nums):
        nums[write] = 0                  # zero-fill the tail
        write += 1
```

```rust
impl Solution {
    /// @param nums the array to modify in place
    ///             (mutated so all zeros are moved to the end)
    pub fn move_zeroes(nums: &mut Vec<i32>) {
        let mut write = 0;

        for read in 0..nums.len() {
            if nums[read] != 0 {
                nums[write] = nums[read];
                write += 1;
            }
        }
        nums[write..].fill(0);
    }
}
```

## Dry Run

**Input:** `nums = [0, 1, 0, 3, 12]`

```
Phase 1 (compact):
read=0: nums[0]=0   -> skip
read=1: nums[1]=1   -> nums[0]=1, write=1      array: [1, 1, 0, 3, 12]
read=2: nums[2]=0   -> skip
read=3: nums[3]=3   -> nums[1]=3, write=2      array: [1, 3, 0, 3, 12]
read=4: nums[4]=12  -> nums[2]=12, write=3     array: [1, 3, 12, 3, 12]
Phase 2 (zero-fill):
write=3 -> nums[3]=0, write=4                  array: [1, 3, 12, 0, 12]
write=4 -> nums[4]=0, write=5                  array: [1, 3, 12, 0, 0]  ✓
```

Because `write <= read` holds at every step, overwrites occur only at positions already examined by the read pointer. The resulting array places all non-zero elements in their original relative order, followed by the zeros.

## Complexity

**Time.** Letting $n$ denote the length of `nums`, the algorithm performs two linear sweeps over the array:

$$
T(n) = O(n)
$$

Phase 1 advances `read` across all $n$ indices, and Phase 2 advances `write` across the remaining tail slots to fill them with zeros, performing exactly $n$ total writes across both phases.

**Space.** Constant auxiliary space, $O(1)$, since all modifications are performed in place using only the `read` and `write` index variables.

## Variants and Follow-Ups

- **Remove Element and Remove Duplicates from Sorted Array** ([`src/main/kotlin/array/RemoveElement.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/RemoveElement.kt), `array/twopointer/RemoveDuplicateElementsFromSortedArray.kt`): Both use the same read-write pointer skeleton with a different retention predicate.
- **Interview follow-up:** "How can this be done in a single pass using swaps?" Maintain `write = 0`; for each `read`, if `nums[read] != 0`, swap `nums[read]` and `nums[write]` and increment `write`. Both variants run in $O(n)$ time and $O(1)$ space. The two-pass compaction performs fewer writes when the array has many leading non-zero elements, whereas the swap variant avoids a second pass over the tail.
- **Interview follow-up:** "Why is sorting by a zero/non-zero comparator suboptimal?" Standard comparison sorting runs in $O(n \log n)$ time, and unstable sorting algorithms (such as quicksort) do not preserve the relative order of non-zero elements. The write-pointer partition achieves $O(n)$ time while maintaining stability.
