# 3.29 Missing Ranges

> **Source:** [`src/main/kotlin/array/MissingRanges.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/MissingRanges.kt)
> **Pattern:** gap scanning · **Core page**

## The Problem

Given a sorted integer array `nums` and inclusive bounds `[lower, upper]`, return the list of all missing inclusive ranges within `[lower, upper]` that contain no elements from `nums`.

- Constraints: $0 \le n \le 1000$; `nums` is sorted in strictly increasing order and every element lies within `[lower, upper]`.

## Examples

```
Example 1
Input:  nums = [0, 1, 3, 50, 75], lower = 0, upper = 99
Output: [[2, 2], [4, 49], [51, 74], [76, 99]]
Explanation: Elements 0 and 1 are consecutive with no gap. Missing integers between
  1 and 3 form [2, 2]; between 3 and 50 form [4, 49]; between 50 and 75 form [51, 74];
  and above 75 through upper = 99 form [76, 99].

Example 2
Input:  nums = [-1], lower = -1, upper = -1
Output: []
Explanation: The single element -1 covers the entire interval [-1, -1], leaving no missing ranges.
```

<figure>
<img src="../figures/ch03_missing_ranges.svg" alt="Missing Ranges diagram"/>
</figure>

## Intuition: Tracking the Next Expected Value

Consider `nums = [0, 1, 3, 50, 75]` on the interval `[0, 99]`. Imagine walking along the number line from `lower = 0` to `upper = 99` while tracking the smallest integer not yet accounted for, called `currentRangePointer`, initially `0`. Seeing `0` matches the expected value and advances the pointer to `1`; seeing `1` advances it to `2`. When `3` arrives, `2` was skipped, immediately revealing the missing range `[2, 2]` and advancing the pointer to `4`. The next element `50` exposes `[4, 49]` and moves the pointer to `51`; `75` exposes `[51, 74]` and moves the pointer to `76`. Once the array ends, the remaining stretch from `76` through `upper = 99` emits the final range `[76, 99]`.

By contrast, a baseline approach that tests every candidate integer $v \in [\text{lower}, \text{upper}]$ for membership in `nums` runs in $O(\text{upper} - \text{lower} + 1)$ time. When the interval bounds span signed 32-bit integers (up to $2 \times 10^9$ distinct values), iterating over the value domain is infeasible even when `nums` has length $n \le 1000$. Because `nums` is sorted in strictly increasing order and every element lies inside $[\text{lower}, \text{upper}]$, the missing integers form contiguous maximal intervals separated exclusively by the elements of `nums`. The algorithm therefore iterates over the $n$ array elements instead of the value domain.

To emit every missing interval in a single pass, `currentRangePointer` tracks the smallest integer in $[\text{lower}, \text{upper}]$ that has neither appeared in `nums` nor been emitted in a prior gap, starting at `currentRangePointer = lower`. When the scan arrives at an element `num`:

1. **Gap detection:** If `num > currentRangePointer`, then every integer in the closed interval `[currentRangePointer, num - 1]` is absent from `nums`, because `nums` is strictly increasing and all previous elements were smaller than `currentRangePointer`. The algorithm appends `[currentRangePointer, num - 1]` as a maximal missing range.
2. **Cursor advancement:** Whether or not a gap preceded `num`, the value `num` itself is present. Consequently, the next unaccounted integer is `num + 1`, so `currentRangePointer` advances to `num + 1`.
3. **Trailing gap:** After all $n$ elements of `nums` have been processed, any integers from `currentRangePointer` through `upper` remain uncovered. If `currentRangePointer <= upper`, the algorithm appends the final range `[currentRangePointer, upper]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain the loop invariant that before examining <code>nums[i]</code>, every integer in <code>[lower, currentRangePointer - 1]</code> has been classified as either present in <code>nums[0..i-1]</code> or emitted in a prior missing range. Under this invariant, a gap exists immediately before <code>nums[i]</code> if and only if <code>nums[i] &gt; currentRangePointer</code>, and its exact endpoints are <code>[currentRangePointer, nums[i] - 1]</code>.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Three edge cases require explicit attention. First, when <code>nums</code> is empty, the loop body executes zero times and the trailing check emits <code>[lower, upper]</code>. Second, when <code>nums[0] == lower</code>, the condition <code>num &gt; currentRangePointer</code> is false, avoiding a spurious empty interval. Third, if <code>num</code> equals <code>INT_MAX</code> (2,147,483,647), computing <code>num + 1</code> in 32-bit signed arithmetic overflows to <code>INT_MIN</code>, causing the trailing condition <code>currentRangePointer &lt;= upper</code> to misbehave; widening the cursor to a 64-bit integer (as in the Java, C++, and Rust implementations) prevents overflow.

</div>

The table below traces `nums = [0, 1, 3, 50, 75]` with `lower = 0` and `upper = 99`:

| Step | Element `num` | `currentRangePointer` (before) | Condition `num > ptr` | Emitted Range | `currentRangePointer` (after) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Init | - | `0` | - | - | `0` |
| `i = 0` | `0` | `0` | `0 > 0` (false) | none | `1` |
| `i = 1` | `1` | `1` | `1 > 1` (false) | none | `2` |
| `i = 2` | `3` | `2` | `3 > 2` (true) | `[2, 2]` | `4` |
| `i = 3` | `50` | `4` | `50 > 4` (true) | `[4, 49]` | `51` |
| `i = 4` | `75` | `51` | `75 > 51` (true) | `[51, 74]` | `76` |
| Tail | `upper = 99` | `76` | `76 <= 99` (true) | `[76, 99]` | - |

The core scan translates this invariant directly into a single loop followed by the tail check:

```kotlin
var currentRangePointer = lower

for (num in nums) {
    if (num > currentRangePointer)
        result.add(listOf(currentRangePointer, num - 1))
    currentRangePointer = num + 1
}

if (currentRangePointer <= upper) {
    result.add(listOf(currentRangePointer, upper))
}
```

## Approach 1: Linear Gap Scan (Optimal)

```kotlin
class MissingRanges {
    /**
     * @param nums  sorted numbers
     * @param lower lower bound
     * @param upper upper bound
     * @return      missing ranges
     */
    fun findMissingRanges(nums: IntArray, lower: Int, upper: Int): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        var currentRangePointer = lower

        for (num in nums) {
            if (num > currentRangePointer)
                result.add(listOf(currentRangePointer, num - 1))
            currentRangePointer = num + 1
        }

        if (currentRangePointer <= upper) {
            result.add(listOf(currentRangePointer, upper))
        }
        return result
    }
}
```

```java
import java.util.*;

public class MissingRanges {
    /**
     * @param nums  sorted numbers
     * @param lower lower bound
     * @param upper upper bound
     * @return      missing ranges
     */
    public List<List<Integer>> findMissingRanges(int[] nums, int lower, int upper) {
        List<List<Integer>> result = new ArrayList<>();
        long next = lower;

        for (int num : nums) {
            if (num > next) result.add(Arrays.asList((int) next, num - 1));
            next = (long) num + 1;
        }

        if (next <= upper) result.add(Arrays.asList((int) next, upper));
        return result;
    }
}
```

```cpp
#include <vector>

class MissingRanges {
public:
    /**
     * @param nums  sorted numbers
     * @param lower lower bound
     * @param upper upper bound
     * @return      missing ranges
     */
    std::vector<std::vector<int>> findMissingRanges(std::vector<int>& nums, int lower, int upper) {
        std::vector<std::vector<int>> result;
        long next = lower;

        for (int num : nums) {
            if (num > next) result.push_back({(int)next, num - 1});
            next = (long)num + 1;
        }

        if (next <= upper) result.push_back({(int)next, upper});
        return result;
    }
};
```

```python
def find_missing_ranges(nums: list[int], lower: int, upper: int) -> list[list[int]]:
    """
    @param nums:  sorted numbers
    @param lower: lower bound
    @param upper: upper bound
    @return:      missing ranges
    """
    result = []
    pointer = lower

    for num in nums:
        if num > pointer:
            result.append([pointer, num - 1])
        pointer = num + 1

    if pointer <= upper:
        result.append([pointer, upper])

    return result
```

```rust
impl Solution {
    /// @param nums  sorted numbers
    /// @param lower lower bound
    /// @param upper upper bound
    /// @return      missing ranges
    pub fn find_missing_ranges(nums: Vec<i32>, lower: i32, upper: i32) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let mut pointer = lower as i64;

        for &num in &nums {
            if num as i64 > pointer {
                result.push(vec![pointer as i32, num - 1]);
            }
            pointer = num as i64 + 1;
        }

        if pointer <= upper as i64 {
            result.push(vec![pointer as i32, upper]);
        }

        result
    }
}
```

## Dry Run

**Input:** `nums = [0,1,3,50,75], lower = 0, upper = 99`.

```
pointer=0.  0: num == pointer -> no gap.  pointer=1.
1: no gap.  pointer=2.
3: gap [2,2].  pointer=4.
50: gap [4,49].  pointer=51.
75: gap [51,74].  pointer=76.
end: 76 <= 99 -> [76,99].

Output: [[2,2],[4,49],[51,74],[76,99]] ✓
```

## Complexity

**Time.** Letting $n$ denote the length of `nums`, the algorithm inspects each element once:

$$
T(n) = O(n)
$$

Each iteration performs one boundary comparison, at most one interval append, and one pointer update.

**Space.** Excluding the output list, the algorithm uses $O(1)$ auxiliary space. Including the output ranges (at most $n + 1$ gaps), total space is:

$$
S(n) = O(n)
$$

Every emitted range corresponds to a gap between consecutive elements of `nums` or an endpoint boundary, bounding the output size linearly in $n$.

## Variants and Follow-Ups

- **Summary Ranges:** The dual problem, which compresses contiguous present values into intervals rather than reporting missing gaps.
- **Interview follow-up:** "Why is `num + 1` assigned as the next pointer value?" Because `num` is present in the input, the smallest candidate for the next missing integer is `num + 1`. Maintaining the pointer as the next expected value ensures that every gap is given directly by `[pointer, num - 1]`. Using a 64-bit integer for the pointer prevents signed 32-bit overflow when `num` equals `INT_MAX`.
