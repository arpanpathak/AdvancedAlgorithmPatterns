# 14.8 Sort Colors

> **Source:** [`src/main/kotlin/array/sorting/SortColors.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/sorting/SortColors.kt)
> **Pattern:** Dutch National Flag · **Core page**

## The Problem

Given an array `nums` of length `n` whose elements belong exclusively to `{0, 1, 2}` (representing three colors: red `0`, white `1`, and blue `2`), modify the array **in place in a single pass** using $O(1)$ auxiliary space so that all `0`s appear first, followed by all `1`s, followed by all `2`s, without calling a library sort or relying on a two-pass counting sort.

- Constraints: $1 \le n \le 300$; each element is $0$, $1$, or $2$.

## Examples

```
Input:  nums = [2, 0, 2, 1, 1, 0]
Output: [0, 0, 1, 1, 2, 2]
Explanation: The input contains two 0s, two 1s, and two 2s.
             Single-pass three-way partitioning places both 0s in indices 0..1, leaves
             both 1s in indices 2..3, and moves both 2s to indices 4..5, yielding
             [0, 0, 1, 1, 2, 2].
```

```
Input:  nums = [2, 0, 1]
Output: [0, 1, 2]
Explanation: The input contains one 0, one 1, and one 2.
             Swapping nums[0] = 2 with nums[2] = 1 produces [1, 0, 2] and pulls the right
             boundary to index 1; advancing past 1 and swapping nums[1] = 0 with nums[0] = 1
             yields [0, 1, 2].
```

<figure>
<img src="../figures/ch14_sort_colors.svg" alt="Sort Colors diagram"/>
</figure>

## Intuition: Three-Way Partitioning with Three Pointers

Consider sorting `nums = [2, 0, 2, 1, 1, 0]` in place. Picture sweeping from left to right with a scanner `i` while maintaining two growing walls: a left wall `low` where every `0` is deposited, and a right wall `high` where every `2` is deposited, leaving `1`s to collect automatically in the middle. On the first step, `nums[0] = 2` swaps with `nums[5] = 0` and pulls `high` left to `4`; `i` stays at `0` because the incoming `0` arrived from the unexamined region and must still be inspected.

Formally, for an array `nums` of length $n$, a general comparison sort requires $O(n \log n)$ time and ignores that the value domain has cardinality $3$. A two-pass counting sort runs in $O(n)$ time and $O(1)$ space, but reads and rewrites the array in two separate passes rather than sorting in place in a single pass.

Edsger Dijkstra's **Dutch National Flag** algorithm achieves a single-pass, in-place partition by maintaining a four-region loop invariant across `nums` with three indices: `low` (next write slot for `0`), `i` (current index under inspection), and `high` (next write slot for `2`):

- `[0..low - 1]`: settled `0`s,
- `[low..i - 1]`: settled `1`s,
- `[i..high]`: unexamined elements,
- `[high + 1..n - 1]`: settled `2`s.

At each iteration while `i <= high`, inspecting `nums[i]` shrinks the unexamined interval length `high - i + 1` by exactly $1$:
- `nums[i] == 0`: swap `nums[i]` with `nums[low]`, then increment both `low` and `i`.
- `nums[i] == 1`: already inside the middle region; increment `i`.
- `nums[i] == 2`: swap `nums[i]` with `nums[high]`, then decrement `high` while holding `i` stationary.

Physically, every branch either moves `i` right by $1$ or moves `high` left by $1$, so the unexamined gap closes in at most $n$ steps with zero elements ever re-scanned after settling.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every iteration strictly shrinks the unexamined window `[i..high]` by $1$ (either `i` increases by $1$ or `high` decreases by $1$) while preserving all three settled boundary regions. The loop therefore terminates in at most $n$ steps with $O(1)$ auxiliary memory.

</div>

<figure>
<img src="../figures/ch14_sort_colors_trace.svg" alt="Sort Colors Dutch National Flag Four-Region Invariant"/>
</figure>

For `nums = [2, 0, 2, 1, 1, 0]`, the three pointers converge as the unexamined region collapses:

| Step | `low` | `i` | `high` | `nums[i]` | Operation | Array State |
|------|-------|-----|--------|-----------|-----------|-------------|
| `1` | `0` | `0` | `5` | `2` | `swap(0, 5)`, `high = 4` (`i` stays) | `[0, 0, 2, 1, 1, 2]` |
| `2` | `0` | `0` | `4` | `0` | `swap(0, 0)`, `low = 1`, `i = 1` | `[0, 0, 2, 1, 1, 2]` |
| `3` | `1` | `1` | `4` | `0` | `swap(1, 1)`, `low = 2`, `i = 2` | `[0, 0, 2, 1, 1, 2]` |
| `4` | `2` | `2` | `4` | `2` | `swap(2, 4)`, `high = 3` (`i` stays) | `[0, 0, 1, 1, 2, 2]` |
| `5` | `2` | `2` | `3` | `1` | `i = 3` | `[0, 0, 1, 1, 2, 2]` |
| `6` | `2` | `3` | `3` | `1` | `i = 4 > high` -> stop | `[0, 0, 1, 1, 2, 2]` |

<div class="callout warn">
<span class="label">Asymmetric pointer movement and unsigned underflow</span>

Advancing `i` after swapping a `2` with `nums[high]` is a classic bug: the element moved from `high` came from the unexamined region and could be `0` or `2`, so skipping it would corrupt the `1` region. By contrast, `nums[low]` is guaranteed by the invariant to be `1` (when `low < i`) or `0` (when `low == i`), so both `low` and `i` advance safely on a `0`-swap. In unsigned languages such as Rust, guard `if high == 0 { break; }` before `high -= 1` so single-element inputs like `[2]` do not underflow `usize`.

</div>

## Approach 1: Counting Sort (Two Passes, $O(n)$)

Counting the frequencies of `0`, `1`, and `2` in a first pass and overwriting the array in a second pass runs in $O(n)$ time and $O(1)$ space, but it performs two passes over the array rather than the single-pass in-place partition requested by the problem.

## Approach 2: Dutch National Flag Three-Way Partition (Repository Version, Optimal)

```kotlin
class SortColors {
    fun swap(i: Int, j: Int, nums: IntArray) {
        nums[i] = nums[j].also { nums[j] = nums[i] }
    }

    /**
     * @param nums array of 0s, 1s, 2s (sorted in place, one pass)
     */
    fun sortColors(nums: IntArray): Unit {
        var (low, high) = 0 to nums.size - 1
        var i = 0

        while (i <= high) {
            when (nums[i]) {
                0 -> swap(i++, low++, nums)   // move the 0 into the left region
                1 -> i++                      // already home
                2 -> swap(i, high--, nums)    // move the 2 right; i stays (incoming is unexamined)
            }
        }
    }
}
```

```java
public class SortColors {
    /**
     * @param nums array of 0s, 1s, 2s (sorted in place, one pass)
     */
    public void sortColors(int[] nums) {
        int low = 0, high = nums.length - 1, i = 0;

        while (i <= high) {
            if (nums[i] == 0) {
                swap(nums, i++, low++);       // move the 0 into the left region
            } else if (nums[i] == 1) {
                i++;                          // already home
            } else {
                swap(nums, i, high--);        // move the 2 right; i stays
            }
        }
    }

    private void swap(int[] a, int i, int j) {
        int t = a[i]; a[i] = a[j]; a[j] = t;
    }
}
```

```cpp
#include <vector>

class SortColors {
public:
    /**
     * @param nums array of 0s, 1s, 2s (sorted in place, one pass)
     */
    void sortColors(std::vector<int>& nums) {
        int low = 0, high = nums.size() - 1, i = 0;

        while (i <= high) {
            if (nums[i] == 0) {
                std::swap(nums[i++], nums[low++]);   // move the 0 into the left region
            } else if (nums[i] == 1) {
                i++;                                 // already home
            } else {
                std::swap(nums[i], nums[high--]);    // move the 2 right; i stays
            }
        }
    }
};
```

```python
def sort_colors(nums: list[int]) -> None:
    """
    @param nums: array of 0s, 1s, 2s (sorted in place, one pass)
    """
    low, high, i = 0, len(nums) - 1, 0

    while i <= high:
        if nums[i] == 0:
            nums[i], nums[low] = nums[low], nums[i]   # move the 0 into the left region
            i += 1
            low += 1
        elif nums[i] == 1:
            i += 1                                    # already home
        else:
            nums[i], nums[high] = nums[high], nums[i] # move the 2 right; i stays
            high -= 1
```

```rust
impl Solution {
    /// @param nums array of 0s, 1s, 2s (sorted in place, one pass)
    pub fn sort_colors(nums: &mut Vec<i32>) {
        let (mut low, mut high, mut i) = (0usize, nums.len() - 1, 0usize);

        while i <= high {
            match nums[i] {
                0 => { nums.swap(i, low); i += 1; low += 1; }    // 0 into the left region
                1 => { i += 1; }                                 // already home
                _ => {
                    nums.swap(i, high);
                    if high == 0 { break; }
                    high -= 1;
                }                                                // 2 right; i stays
            }
        }
    }
}
```

## Dry Run

**Input:** `nums = [2,0,2,1,1,0]`.

```
low=0, high=5, i=0
i=0 (2): swap(0,5) -> [0,0,2,1,1,2].  high=4.  i stays 0.
i=0 (0): swap(0,0) -> unchanged.  i=1, low=1.
i=1 (0): swap(1,1) -> unchanged.  i=2, low=2.
i=2 (2): swap(2,4) -> [0,0,1,1,2,2].  high=3.  i stays 2.
i=2 (1): i=3.
i=3 (1): i=4.  i(4) > high(3) -> stop.

Output: [0,0,1,1,2,2] ✓
```

At `i = 2`, swapping with `high = 4` leaves `i` stationary because the incoming value (`1`) has not yet been inspected. Conversely, every `0`-swap advances both `low` and `i` because the value swapped out of `low` is guaranteed by the region invariant to be `1` (or `0` when `low == i`). All three settled partitions remain contiguous throughout execution.

## Complexity

**Time.** Each element is examined at most once as `i` and `high` converge:

$$
T(n) = O(n)
$$

**Space.** Three scalar index pointers:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Three-way quicksort partition:** The Dutch National Flag partition generalizes the two-way partition in [14.2](kth-largest-element.md) to handle duplicate keys efficiently in quicksort.
- **Move Zeroes** ([3.3](../ch03-arrays/move-zeroes.md)): The two-region special case separating zeros from non-zeros using a single write boundary instead of two.
- **Follow-up question:** *Why must `i` remain unchanged after swapping a `2` with `nums[high]`?* The element moved from `high` to `i` belongs to the unexamined region and could be a `0` or another `2`. Incrementing `i` would leave that element misplaced inside the `1` region, violating the invariant. By contrast, `nums[low]` is already known to be a `1` (when `low < i`), so swapping a `0` into `low` places both swapped elements into valid regions immediately.
