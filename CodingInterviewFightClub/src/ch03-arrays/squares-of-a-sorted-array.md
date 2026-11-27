# 3.14 Squares of a Sorted Array

> **Source:** [`src/main/kotlin/array/sorting/SquaresOfASortedArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/sorting/SquaresOfASortedArray.kt)
> **Pattern:** two pointers from both ends · **Core page**

## The Problem

Given an integer array `nums` of length $n$ sorted in non-decreasing order (which may include negative values, zero, and positive values), return a new integer array of length $n$ containing the square `nums[i] * nums[i]` of every element, sorted in non-decreasing order. Because squaring reverses the ordering of negative numbers, the largest squares lie at the two ends of `nums`, enabling an $O(n)$ solution.

- Constraints: $1 \le n \le 10^4$; $-10^4 \le \text{nums}[i] \le 10^4$.

## Examples

```
Example 1
Input:  nums = [-4, -1, 0, 3, 10]
Output: [0, 1, 9, 16, 100]
Explanation: Squaring each element yields [16, 1, 0, 9, 100].
  Arranging these squares in non-decreasing order gives [0, 1, 9, 16, 100].

Example 2
Input:  nums = [-7, -3, 2, 3, 11]
Output: [4, 9, 9, 49, 121]
Explanation: Squaring each element yields [49, 9, 4, 9, 121].
  Sorting produces [4, 9, 9, 49, 121], retaining both copies of 9 from -3 and 3.
```

<figure>
<img src="../figures/ch03_squares_of_a_sorted_array.svg" alt="Squares of a Sorted Array diagram"/>
</figure>

## Intuition: The Largest Square Lies at One of the Ends

Take the example `nums = [-4, -1, 0, 3, 10]`. Squaring each entry in place yields `[16, 1, 0, 9, 100]`: the values decrease from `16` down to `0` across the negative prefix and then rise from `0` up to `100` across the non-negative suffix. Because the largest remaining square always sits at one of the two ends, comparing `|-4| = 4` against `|10| = 10` immediately places `100` in the final slot `result[4]`. Comparing the next pair of endpoints (`|-4| = 4` against `|3| = 3`) places `16` in `result[3]`, and repeating inward fills the entire output from right to left without ever searching for the zero crossing.

For an input of length $n$, squaring every element of `nums` and invoking a general-purpose comparison sort takes $O(n \log n)$ time because sorting ignores the non-decreasing order already guaranteed by the input. Although squaring reverses the relative order of negative numbers, it does not scramble the array arbitrarily.

Consider the sequence of squared values $f(i) = \text{nums}[i]^2$ across indices $0 \le i < n$. Because `nums` is non-decreasing, the negative prefix has non-increasing absolute values as index $i$ moves toward zero, while the non-negative suffix has non-decreasing absolute values as $i$ moves away from zero. The resulting sequence of squares is **bitonic** (first non-increasing, then non-decreasing), forming a V-shape whose minimum lies closest to zero and whose maxima sit at the two extremes.

This unimodal geometry yields a direct two-pointer invariant. For any active unprocessed window `nums[left..right]` bounded by indices `left` and `right`, every interior index $k$ satisfying $\text{left} < k < \text{right}$ obeys:

$$
|\text{nums}[k]| \le \max(|\text{nums}[\text{left}]|, |\text{nums}[\text{right}]|)
$$

Because no interior entry can exceed both endpoints in magnitude, comparing `abs(nums[left])` against `abs(nums[right])` identifies the maximum remaining square, writes it to the rightmost unoccupied slot `result[index]`, decrements `index`, and advances the winning pointer inward (`left++` or `right--`). After each step, `result[index + 1 .. n - 1]` holds the largest $n - 1 - \text{index}$ squares in sorted non-decreasing order.

<div class="callout keyidea">
<span class="label">Key idea</span>

Squaring a sorted array produces a bitonic sequence whose maximum always resides at one of the two remaining endpoints. Comparing <code>abs(nums[left])</code> and <code>abs(nums[right])</code> and filling <code>result</code> from index <code>n - 1</code> down to <code>0</code> merges both halves in a single O(n) pass without locating the zero crossing.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The loop must continue while <code>left &lt;= right</code> rather than <code>left &lt; right</code>; stopping when <code>left == right</code> would omit the smallest square belonging at <code>result[0]</code>. This formulation handles all-negative arrays, all-non-negative arrays, and single-element arrays identically without special branches. Under the problem constraints (|nums[i]| &lt;= 10^4), squares reach at most 10^8 and fit within signed 32-bit integers, though inputs exceeding 46,340 in magnitude would require 64-bit arithmetic to avoid overflow.

</div>

```kotlin
val result = IntArray(nums.size)
var (left, right, index) = listOf(0, nums.lastIndex, nums.lastIndex)

while (left <= right) {
    when {
        abs(nums[left]) > abs(nums[right]) -> { result[index--] = nums[left] * nums[left]; left++ }
        else -> { result[index--] = nums[right] * nums[right]; right-- }
    }
}
return result
```

### State Progression

Tracing `nums = [-4, -1, 0, 3, 10]` demonstrates how `left` and `right` converge while `result` fills from back to front:

| Step | `left` (`nums[left]`) | `right` (`nums[right]`) | Comparison | Write to `result[index]` | `result` Snapshot |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` (`-4`) | `4` (`10`) | `4 <= 10` | `result[4] = 100`, `right -> 3` | `[_, _, _, _, 100]` |
| 2 | `0` (`-4`) | `3` (`3`) | `4 > 3` | `result[3] = 16`, `left -> 1` | `[_, _, _, 16, 100]` |
| 3 | `1` (`-1`) | `3` (`3`) | `1 <= 3` | `result[2] = 9`, `right -> 2` | `[_, _, 9, 16, 100]` |
| 4 | `1` (`-1`) | `2` (`0`) | `1 > 0` | `result[1] = 1`, `left -> 2` | `[_, 1, 9, 16, 100]` |
| 5 | `2` (`0`) | `2` (`0`) | `0 <= 0` | `result[0] = 0`, `right -> 1` | `[0, 1, 9, 16, 100]` |

Once `right` drops below `left`, every element has been squared and placed in non-decreasing order.

## Approach 1: Square Then Sort ($O(n \log n)$)

Square every element in place or in a new array, then sort the result. This requires $O(n \log n)$ time and ignores the existing sorted structure of the input.

## Approach 2: Two-Pointer Merge (Repository Implementation, Optimal)

```kotlin
class SquaresOfASortedArray {
    /**
     * @param nums sorted array (may have negatives)
     * @return     sorted squares
     */
    fun sortedSquares(nums: IntArray): IntArray {
        val result = IntArray(nums.size)
        var (left, right, index) = listOf(0, nums.lastIndex, nums.lastIndex)

        while (left <= right) {
            when {
                abs(nums[left]) > abs(nums[right]) -> {
                    result[index--] = nums[left] * nums[left]
                    left++
                }
                else -> {
                    result[index--] = nums[right] * nums[right]
                    right--
                }
            }
        }
        return result
    }
}
```

```java
public class SquaresOfASortedArray {
    /**
     * @param nums sorted array (may have negatives)
     * @return     sorted squares
     */
    public int[] sortedSquares(int[] nums) {
        int[] result = new int[nums.length];
        int left = 0, right = nums.length - 1, index = nums.length - 1;

        while (left <= right) {
            if (Math.abs(nums[left]) > Math.abs(nums[right])) {
                result[index--] = nums[left] * nums[left];
                left++;
            } else {
                result[index--] = nums[right] * nums[right];
                right--;
            }
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <cstdlib>

class SquaresOfASortedArray {
public:
    /**
     * @param nums sorted array (may have negatives)
     * @return     sorted squares
     */
    std::vector<int> sortedSquares(std::vector<int>& nums) {
        std::vector<int> result(nums.size());
        int left = 0, right = nums.size() - 1, index = nums.size() - 1;

        while (left <= right) {
            if (std::abs(nums[left]) > std::abs(nums[right])) {
                result[index--] = nums[left] * nums[left];
                left++;
            } else {
                result[index--] = nums[right] * nums[right];
                right--;
            }
        }

        return result;
    }
};
```

```python
def sorted_squares(nums: list[int]) -> list[int]:
    """
    @param nums: sorted array (may have negatives)
    @return:     sorted squares
    """
    result = [0] * len(nums)
    left, right = 0, len(nums) - 1

    for index in range(len(nums) - 1, -1, -1):
        if abs(nums[left]) > abs(nums[right]):
            result[index] = nums[left] * nums[left]
            left += 1
        else:
            result[index] = nums[right] * nums[right]
            right -= 1

    return result
```

```rust
impl Solution {
    /// @param nums sorted array (may have negatives)
    /// @return     sorted squares
    pub fn sorted_squares(nums: Vec<i32>) -> Vec<i32> {
        if nums.is_empty() {
            return Vec::new();
        }
        let mut result = vec![0; nums.len()];
        let (mut left, mut right) = (0, nums.len() - 1);

        for slot in result.iter_mut().rev() {
            if nums[left].abs() > nums[right].abs() {
                *slot = nums[left] * nums[left];
                left += 1;
            } else {
                *slot = nums[right] * nums[right];
                right = right.saturating_sub(1);
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `nums = [-4,-1,0,3,10]`.

```
|-4| > |10|? no -> result[4]=100.  |-4| > |3|? yes -> result[3]=16.  |-1| > |3|? no -> result[2]=9.
|-1| > |0|? yes -> result[1]=1.  result[0]=0.
Output: [0,1,9,16,100] ✓
```

## Complexity

**Time.** One linear pass over the $n$ elements:

$$
T(n) = O(n)
$$

Each iteration writes one slot of `result`, decrements `index`, and advances either `left` or `right` by one, executing $n$ steps in total.

**Space.** The output array of length $n$:

$$
S(n) = O(n)
$$

Only three scalar indices (`left`, `right`, `index`) are allocated beyond the required output array.

## Variants and Follow-Ups

- **Interview follow-up:** "Why fill the output array from back to front?" Because for any value $x$, $x^2$ increases monotonically with $|x|$, the two endpoints of the remaining subarray always contain the maximum remaining square. Writing from the highest index downward produces a sorted array without locating the zero crossing first.
