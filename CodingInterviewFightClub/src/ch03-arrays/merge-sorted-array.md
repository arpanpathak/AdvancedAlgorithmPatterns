# 3.11 Merge Sorted Array

> **Source:** [`src/main/kotlin/array/MergeSortedArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/MergeSortedArray.kt)
> **Pattern:** reverse two-pointer merge · **Core page**

## The Problem

Given two non-decreasing integer arrays `nums1` and `nums2` with valid lengths `m` and `n`, merge `nums2` into `nums1` in place so that `nums1` contains all $m + n$ elements in non-decreasing order. The array `nums1` has total capacity $m + n$, with its first $m$ entries initialized to valid elements and its trailing $n$ entries padded with zeros.

- Constraints: $0 \le m, n \le 200$; both arrays are sorted in non-decreasing order.

## Examples

```
Example 1
Input:  nums1 = [1, 2, 3, 0, 0, 0], m = 3, nums2 = [2, 5, 6], n = 3
Output: [1, 2, 2, 3, 5, 6]
Explanation: Merging the valid prefix [1, 2, 3] of nums1 with [2, 5, 6] of nums2
  in non-decreasing order produces [1, 2, 2, 3, 5, 6] stored in place inside nums1.

Example 2
Input:  nums1 = [0], m = 0, nums2 = [1], n = 1
Output: [1]
Explanation: With m = 0, nums1 holds no valid elements and one placeholder slot.
  Copying the single element from nums2 places [1] into nums1.
```

<figure>
<img src="../figures/ch03_merge_sorted_array.svg" alt="Merge Sorted Array diagram"/>
</figure>

## Intuition: Merging from the Back

Consider `nums1 = [1, 2, 3, 0, 0, 0]` (`m = 3`) and `nums2 = [2, 5, 6]` (`n = 3`). The three empty padding slots occupy the tail of `nums1` (indices `3`, `4`, and `5`), while the valid elements `[1, 2, 3]` sit at the front. Rather than inserting small elements at index `0` and colliding with unread entries of `nums1`, fill the destination from right to left using the largest remaining element at each step. Comparing the two tail values `3` and `6` places `6` at index `5`; next `3` versus `5` places `5` at index `4`; next `3` versus `2` places `3` at index `3`; finally `2` versus `2` places `2` at index `2`. At that point `nums2` is exhausted, and the remaining prefix `[1, 2]` at indices `0..1` of `nums1` already sits in its exact final sorted positions, yielding `[1, 2, 2, 3, 5, 6]`.

By contrast, copying `nums2` into the trailing slots of `nums1` and sorting the combined array requires $O((m + n) \log(m + n))$ time, discarding the pre-sorted structure of both inputs. A standard forward two-pointer merge from index `0`, as used for linked lists in [4.3](../ch04-linked-lists/merge-two-sorted-lists.md), achieves $O(m + n)$ time but requires an $O(m)$ auxiliary copy of `nums1`'s valid prefix because writing directly to `nums1[0..m - 1]` would overwrite unread elements.

Because the $n$ unused buffer slots occupy indices `m .. m + n - 1` at the tail of `nums1`, reversing the merge direction eliminates both sorting and auxiliary allocation. Define three indices: `x = m - 1` pointing to the largest unplaced element in `nums1`, `y = n - 1` pointing to the largest unplaced element in `nums2`, and `ptr = m + n - 1` pointing to the rightmost unfilled slot in `nums1`. Each step writes the larger of `nums1[x]` and `nums2[y]` into `nums1[ptr]` and decrements `ptr` along with whichever read pointer supplied the winning value:

```
x = m - 1, y = n - 1, ptr = m + n - 1
while x >= 0 and y >= 0:
    nums1[ptr--] = max(nums1[x], nums2[y])   # put the larger tail element
while y >= 0:                                # nums2 leftovers (nums1's are already home)
    nums1[ptr--] = nums2[y--]
```

Two structural invariants guarantee correctness and memory safety:

1. **Overwrite safety:** At every iteration, `x + 1` elements remain unplaced in `nums1`, `y + 1` elements remain unplaced in `nums2`, and `ptr + 1` slots remain unfilled at the front of `nums1`. Because total remaining elements equal total remaining slots, `ptr = x + y + 1`. Whenever `y >= 0`, this identity implies `ptr > x` strictly, so every write targets either an unused padding slot or an index whose original value has already been read and relocated.
2. **Asymmetric cleanup:** If `y` drops below `0` first, all elements of `nums2` have been placed, `ptr == x`, and the remaining prefix `nums1[0..x]` already sits in its exact final sorted positions. Only when `x` drops below `0` while `y >= 0` must the remaining prefix `nums2[0..y]` be copied into `nums1[0..ptr]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Merging from back to front maintains the exact slot invariant <code>ptr = x + y + 1</code>. While <code>y &gt;= 0</code>, the write pointer stays strictly ahead of the <code>nums1</code> read pointer (<code>ptr &gt; x</code>), guaranteeing zero overwrites in $O(m + n)$ time and $O(1)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>m == 0</code>, <code>x</code> starts at <code>-1</code>, the primary loop is skipped, and the second loop copies every element of <code>nums2</code> into <code>nums1</code>. When <code>n == 0</code>, <code>y</code> starts at <code>-1</code>, both loops are skipped, and <code>nums1</code> remains unchanged. In languages with unsigned indexing such as Rust, storing 1-based counts <code>x = m</code>, <code>y = n</code>, and <code>ptr = m + n</code> and accessing <code>x - 1</code>, <code>y - 1</code>, and <code>ptr - 1</code> prevents unsigned integer underflow when a pointer reaches zero.

</div>

### State Progression Trace

Consider `nums1 = [1, 2, 3, 0, 0, 0]` (`m = 3`) and `nums2 = [2, 5, 6]` (`n = 3`):

| Step | `(x, y, ptr)` | Comparison | Write Action | `nums1` After Step |
| :---: | :---: | :--- | :--- | :--- |
| 1 | `(2, 2, 5)` | `nums1[2] (3) > nums2[2] (6)` (false) | `nums1[5] = 6`, `y--`, `ptr--` | `[1, 2, 3, 0, 0, 6]` |
| 2 | `(2, 1, 4)` | `nums1[2] (3) > nums2[1] (5)` (false) | `nums1[4] = 5`, `y--`, `ptr--` | `[1, 2, 3, 0, 5, 6]` |
| 3 | `(2, 0, 3)` | `nums1[2] (3) > nums2[0] (2)` (true) | `nums1[3] = 3`, `x--`, `ptr--` | `[1, 2, 3, 3, 5, 6]` |
| 4 | `(1, 0, 2)` | `nums1[1] (2) > nums2[0] (2)` (false) | `nums1[2] = 2`, `y--`, `ptr--` | `[1, 2, 2, 3, 5, 6]` |
| 5 | `(1, -1, 1)` | `y < 0`: loop terminates | Prefix `nums1[0..1]` already in place | `[1, 2, 2, 3, 5, 6]` |

## Approach 1: Copy and Sort ($O((m + n) \log(m + n))$)

Copying the $n$ elements of `nums2` into the trailing slots of `nums1` and sorting the combined array produces the correct result in $O((m + n) \log(m + n))$ time, but discards the pre-sorted structure of both inputs.

## Approach 2: Reverse Two-Pointer Merge (Reference Implementation, Optimal)

```kotlin
class MergeSortedArray {
    /**
     * @param nums1 destination (length m+n, first m valid)
     * @param m     valid length of nums1
     * @param nums2 source (sorted)
     * @param n     length of nums2
     */
    fun merge(nums1: IntArray, m: Int, nums2: IntArray, n: Int) {
        var (x, y, ptr) = listOf(m - 1, n - 1, m + n - 1)

        // Fill from the back: no valid nums1 element is ever overwritten
        while (x >= 0 && y >= 0) {
            nums1[ptr--] = if (nums1[x] > nums2[y]) nums1[x--] else nums2[y--]
        }

        // nums2 leftovers (nums1's leftovers are already in place)
        while (y >= 0) {
            nums1[ptr--] = nums2[y--]
        }
    }
}
```

```java
public class MergeSortedArray {
    /**
     * @param nums1 destination (length m+n, first m valid)
     * @param m     valid length of nums1
     * @param nums2 source (sorted)
     * @param n     length of nums2
     */
    public void merge(int[] nums1, int m, int[] nums2, int n) {
        int x = m - 1, y = n - 1, ptr = m + n - 1;

        while (x >= 0 && y >= 0) {                       // fill from the back
            nums1[ptr--] = nums1[x] > nums2[y] ? nums1[x--] : nums2[y--];
        }

        while (y >= 0) {                                 // nums2 leftovers
            nums1[ptr--] = nums2[y--];
        }
    }
}
```

```cpp
#include <vector>

class MergeSortedArray {
public:
    /**
     * @param nums1 destination (length m+n, first m valid)
     * @param m     valid length of nums1
     * @param nums2 source (sorted)
     * @param n     length of nums2
     */
    void merge(std::vector<int>& nums1, int m, std::vector<int>& nums2, int n) {
        int x = m - 1, y = n - 1, ptr = m + n - 1;

        while (x >= 0 && y >= 0) {                       // fill from the back
            nums1[ptr--] = nums1[x] > nums2[y] ? nums1[x--] : nums2[y--];
        }

        while (y >= 0) {                                 // nums2 leftovers
            nums1[ptr--] = nums2[y--];
        }
    }
};
```

```python
def merge(nums1: list[int], m: int, nums2: list[int], n: int) -> None:
    """
    @param nums1: destination (length m+n, first m valid)
    @param m:     valid length of nums1
    @param nums2: source (sorted)
    @param n:     length of nums2
    """
    x, y, ptr = m - 1, n - 1, m + n - 1

    while x >= 0 and y >= 0:                       # fill from the back
        if nums1[x] > nums2[y]:
            nums1[ptr] = nums1[x]
            x -= 1
        else:
            nums1[ptr] = nums2[y]
            y -= 1
        ptr -= 1

    while y >= 0:                                  # nums2 leftovers
        nums1[ptr] = nums2[y]
        y -= 1
        ptr -= 1
```

```rust
impl Solution {
    /// @param nums1 destination (length m+n, first m valid)
    /// @param m     valid length of nums1
    /// @param nums2 source (sorted)
    /// @param n     length of nums2
    pub fn merge(nums1: &mut Vec<i32>, m: i32, nums2: &mut Vec<i32>, n: i32) {
        let (mut x, mut y, mut ptr) = (m as usize, n as usize, (m + n) as usize);

        while x > 0 && y > 0 {
            if nums1[x - 1] > nums2[y - 1] {       // fill from the back
                nums1[ptr - 1] = nums1[x - 1];
                x -= 1;
            } else {
                nums1[ptr - 1] = nums2[y - 1];
                y -= 1;
            }
            ptr -= 1;
        }

        while y > 0 {                              // nums2 leftovers
            nums1[ptr - 1] = nums2[y - 1];
            y -= 1;
            ptr -= 1;
        }
    }
}
```

## Dry Run

**Input:** `nums1 = [1,2,3,0,0,0]`, `m = 3`, `nums2 = [2,5,6]`, `n = 3`.

```
x=2, y=2, ptr=5
nums1[2]=3 vs nums2[2]=6 -> 6.  nums1[5]=6.  ptr=4, y=1
nums1[2]=3 vs nums2[1]=5 -> 5.  nums1[4]=5.  ptr=3, y=0
nums1[2]=3 vs nums2[0]=2 -> 3.  nums1[3]=3.  ptr=2, x=1
nums1[1]=2 vs nums2[0]=2 -> 2.  nums1[2]=2.  ptr=1, y=-1
y < 0 -> stop.  nums1's leftover (1) is already home.

nums1 = [1,2,2,3,5,6] ✓
```

Writing from index `5` downward places the largest tail elements directly into the unused trailing slots of `nums1`. Once `y` reaches `-1`, all elements from `nums2` are placed, and the remaining prefix `[1, 2]` of `nums1` already sits in sorted order.

## Complexity

**Time.** Each element from both arrays is inspected and placed at most once:

$$
T(m, n) = O(m + n)
$$

**Space.** The merge modifies `nums1` in place using constant auxiliary state:

$$
S(m, n) = O(1)
$$

## Variants and Follow-Ups

- **Merge Two Sorted Lists** ([4.3](../ch04-linked-lists/merge-two-sorted-lists.md)): the linked-list analogue, where pointer relinking eliminates the need to reverse the merge direction.
- **Merge Intervals** ([3.4](merge-intervals.md)): merges overlapping numeric ranges via sorting and a single forward sweep, related to [11.9](../ch11-greedy/non-overlapping-intervals.md).
- **Interview follow-up:** "Why merge from the back instead of the front?" A forward in-place merge writes to `nums1[0]` before unread elements in `nums1` have been relocated, causing data loss unless an $O(m)$ auxiliary copy is allocated. Merging backward maintains `ptr >= x`, ensuring writes only target padding slots or positions whose elements have already been copied.
