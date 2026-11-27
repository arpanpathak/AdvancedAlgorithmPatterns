# 1.19 Single Element In A Sorted Array

> **Source:** [`src/main/kotlin/binarysearch/SingleElementInASortedArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/SingleElementInASortedArray.kt)
> **Pattern:** parity-based search · **Practice page**

## The Problem

Given a **sorted** array in which every element appears **exactly twice** except for one element that appears **exactly once**, determine the value of that single element. The solution must run in $O(\log n)$ time and $O(1)$ auxiliary space.

- Constraints: $1 \le n \le 10^5$, and `n` is odd.

## Examples

```
Example 1
Input:  nums = [1, 1, 2, 3, 3, 4, 4, 8, 8]
Output: 2
Explanation: Before index 2, pairs align as (even, odd): (0, 1) -> (1, 1). Value 2 at index 2 has no duplicate, shifting all subsequent pairs to (odd, even): (3, 4) -> (3, 3), (5, 6) -> (4, 4), (7, 8) -> (8, 8). Thus 2 is the unique element.

Example 2
Input:  nums = [3, 3, 7, 7, 10, 11, 11]
Output: 10
Explanation: Pairs (0, 1) -> (3, 3) and (2, 3) -> (7, 7) are intact, while (5, 6) -> (11, 11) is shifted to (odd, even) alignment. The lone element sitting at the parity boundary is nums[4] = 10.
```

<figure>
<img src="../figures/ch01_single_element_in_a_sorted_array.svg" alt="Single Element In A Sorted Array diagram"/>
</figure>

## Intuition: Index Parity Shift

Inspect `nums = [1, 1, 2, 3, 3, 4, 4, 8, 8]`. Before the lone `2` at index `2`, the pair `(1, 1)` sits at indices `(0, 1)` (`even, odd`). Once the lone `2` occupies index `2`, every following pair shifts by one position: `(3, 3)` sits at `(3, 4)`, `(4, 4)` at `(5, 6)`, and `(8, 8)` at `(7, 8)` (`odd, even`). Probing the even midpoint `mid = 4` compares `nums[4] = 3` with `nums[5] = 4`. Because they do not match, the parity shift must have occurred at or before index `4`, immediately discarding indices `5..8` (`high = 4`).

A bitwise XOR scan cancels every duplicate pair ($x \oplus x = 0$) in $O(n)$ time and $O(1)$ space, but it ignores the sorted order and cannot break the linear barrier. Achieving $O(\log n)$ time requires finding a monotone structural property that changes exactly once at the lone element.

For any pair index $i \ge 0$, prior to the single element every duplicate pair occupies an `(even, odd)` index pair `(2i, 2i + 1)`:

```
index:  0  1  2  3  4  5  6  7  8
nums:   1  1  2  3  3  4  4  8  8
        └─┘  └────┘  └────┘  └────┘   (pairs before the lone 2 at index 2)
               ^
        first pair that is BROKEN = (index 2, 3) -> the lone element is at index 2
```

Inserting the single element shifts every subsequent index by one, so every duplicate pair after the single element occupies an `(odd, even)` index pair `(2i + 1, 2i + 2)`:

```
index:  0  1  2  3  4  5  6
nums:   3  3  7  7  10 11 11
                    └──┘  └──┘        (pairs after the lone 10 at index 4)
```

<div class="callout keyidea">
<span class="label">Key idea</span>

For any even index <code>e</code>, restricting the midpoint to even positions (<code>if (mid % 2 == 1) mid--</code>) creates a strictly anti-monotone predicate <code>P(e) = (nums[e] == nums[e + 1])</code>. Before the unique element, every even index matches its right neighbor (<code>true</code>); at and after the unique element, every even index mismatches its right neighbor (<code>false</code>). Template A locates the first broken even index in <code>O(log n)</code> time.

</div>

Because the unique element must sit at an even index (an even number of paired elements precede it), snapping `mid` down to an even index ensures that `mid` and `mid + 1` always test a candidate pair boundary:

- If `nums[mid] == nums[mid + 1]`, the pair `(mid, mid + 1)` is intact, so the single element lies strictly to the right (`low = mid + 2`).
- Otherwise, the parity shift occurred at or before `mid`, so the single element lies at `mid` or to the left (`high = mid`).

The table below traces the even-aligned parity search on `nums = [1, 1, 2, 3, 3, 4, 4, 8, 8]`:

| Step | `low` | `high` | Raw `mid` | Even `mid` | `(nums[mid], nums[mid + 1])` | Pair status | Update |
|---|---|---|---|---|---|---|---|
| 1 | `0` | `8` | `4` | `4` | `(3, 4)` | Broken (shifted) | `high = 4` |
| 2 | `0` | `4` | `2` | `2` | `(2, 3)` | Broken (shifted) | `high = 2` |
| 3 | `0` | `2` | `1` | `0` | `(1, 1)` | Intact | `low = 2` |
| Done | `2` | `2` | `-` | `-` | `low == high == 2` | Converged | return `nums[2] = 2` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Both <code>low</code> and <code>high</code> remain even throughout the loop: <code>low</code> starts at <code>0</code> and advances by <code>mid + 2</code> (even), while <code>high</code> starts at <code>n - 1</code> (even because <code>n</code> is odd) and contracts to even <code>mid</code>. Consequently, whenever <code>low &lt; high</code>, we have <code>mid &lt;= high - 2</code>, which guarantees <code>mid + 1 &lt; n</code> and prevents out-of-bounds reads on <code>nums[mid + 1]</code> without extra guards.

</div>

## Approach 1: Bitwise XOR Scan

Computing the bitwise `XOR` of all elements cancels every duplicate pair ($x \oplus x = 0$), leaving the unique value in $O(n)$ time and $O(1)$ space. While this approach has a low constant factor and does not require sorted input, it ignores the sorted order and therefore fails the $O(\log n)$ time requirement.

## Approach 2: Parity Binary Search (Optimal)

```kotlin
/**
 * @param nums the sorted array where every value repeats twice except one
 * @return     the value that appears exactly once
 */
fun singleNonDuplicate(nums: IntArray): Int {
    var low = 0
    var high = nums.size - 1

    while (low < high) {
        var mid = low + (high - low) / 2
        // Force mid to be even so we always compare the first element of a pair.
        if (mid % 2 == 1) {
            mid--
        }

        if (nums[mid] == nums[mid + 1]) {
            low = mid + 2      // pair intact -> lone element is to the right
        } else {
            high = mid         // pair broken -> lone element is at or left of mid
        }
    }
    return nums[low]
}
```

```java
public class SingleElementInSortedArray {
    /**
     * @param nums the sorted array where every value repeats twice except one
     * @return     the value that appears exactly once
     */
    public int singleNonDuplicate(int[] nums) {
        int low = 0, high = nums.length - 1;

        while (low < high) {
            int mid = low + (high - low) / 2;
            if (mid % 2 == 1) mid--;               // make mid even
            if (nums[mid] == nums[mid + 1]) {
                low = mid + 2;                     // pair intact -> right side
            } else {
                high = mid;                        // pair broken -> at or left
            }
        }

        return nums[low];
    }
}
```

```cpp
#include <vector>

class SingleElementInSortedArray {
public:
    /**
     * @param nums the sorted array where every value repeats twice except one
     * @return     the value that appears exactly once
     */
    int singleNonDuplicate(const std::vector<int>& nums) {
        int low = 0, high = (int)nums.size() - 1;

        while (low < high) {
            int mid = low + (high - low) / 2;
            if (mid % 2 == 1) mid--;
            if (nums[mid] == nums[mid + 1]) low = mid + 2;
            else high = mid;
        }

        return nums[low];
    }
};
```

```python
def single_non_duplicate(nums: list[int]) -> int:
    """
    @param nums: the sorted array where every value repeats twice except one
    @return:     the value that appears exactly once
    """
    low, high = 0, len(nums) - 1

    while low < high:
        mid = low + (high - low) // 2
        if mid % 2 == 1:
            mid -= 1                       # make mid even
        if nums[mid] == nums[mid + 1]:
            low = mid + 2                  # pair intact -> right side
        else:
            high = mid                     # pair broken -> at or left

    return nums[low]
```

```rust
impl Solution {
    /// @param nums the sorted array where every value repeats twice except one
    /// @return     the value that appears exactly once
    pub fn single_non_duplicate(nums: Vec<i32>) -> i32 {
        let (mut low, mut high) = (0usize, nums.len() - 1);

        while low < high {
            let mut mid = low + (high - low) / 2;
            if mid % 2 == 1 {
                mid -= 1;                  // make mid even
            }
            if nums[mid] == nums[mid + 1] {
                low = mid + 2;             // pair intact -> right side
            } else {
                high = mid;                // pair broken -> at or left
            }
        }
        nums[low]
    }
}
```

## Dry Run

**Input:** `nums = [1, 1, 2, 3, 3, 4, 4, 8, 8]`

```
low=0  high=8  mid=4  even -> compare nums[4]=3 vs nums[5]=4  -> 3 != 4 BROKEN -> high=4
low=0  high=4  mid=2  even -> compare nums[2]=2 vs nums[3]=3  -> 2 != 3 BROKEN -> high=2
low=0  high=2  mid=1  odd -> mid=0 -> compare nums[0]=1 vs nums[1]=1 -> 1 == 1 INTACT -> low=2
low=2  high=2  -> return nums[2] = 2 ✓
```

Each broken pair indicates that the unique element lies at `mid` or to its left; each intact pair advances the lower bound past the pair. Decrementing `mid` when odd guarantees that the comparison evaluates an even index against its partner rather than comparing across adjacent pairs.

**Input:** `nums = [3, 3, 7, 7, 10, 11, 11]`

```
low=0  high=6  mid=3  odd -> mid=2 -> compare nums[2]=7 vs nums[3]=7 -> INTACT -> low=4
low=4  high=6  mid=5  odd -> mid=4 -> compare nums[4]=10 vs nums[5]=11 -> BROKEN -> high=4
low=4  high=4  -> return nums[4] = 10 ✓
```

## Complexity

**Time.** Each iteration halves the search interval, and the parity adjustment executes in $O(1)$ time:

$$
T(n) = O(\log n)
$$

**Space.** $O(1)$.

## Variants and Follow-Ups

- **Find Minimum In Rotated Sorted Array** ([1.5](find-minimum-in-rotated-sorted-array.md)): applies a similar monotone index predicate; this problem tests pair alignment, whereas rotated-array search tests partition membership.
- **Bitwise XOR alternative:** relevant when the input array is unsorted, as it achieves $O(n)$ time and $O(1)$ space without sorting.
- **Follow-up question:** "Why must `n` be odd?" Because $n = 2t + 1$, consisting of `t` duplicate pairs plus one unique element. The even-index pair alignment relies on this structure.
- **Follow-up question:** "What changes if values may repeat more than twice (for example, triples)?" The fixed-stride pair-parity invariant no longer holds unless every non-unique element shares the exact same multiplicity $k$ (in which case the stride becomes $k$, aligning `mid` to a multiple of $k$). With arbitrary multiplicities, the monotone parity property disappears.
