# 11.33 Minimum Replacement To Sort The Array

> **Source**: [`src/main/kotlin/greedy/MinimumReplacementToSortTheArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MinimumReplacementToSortTheArray.kt)
> **Pattern**: right-to-left split · **Core page**

## The Problem

Given a 0-indexed array of positive integers `nums`, in one operation any element `nums[i]` may be replaced in-place by **two** positive integers whose sum equals `nums[i]` (increasing the array length by 1; newly created elements may also be split in subsequent operations). Return the **minimum number of operations** required to make `nums` sorted in **non-decreasing** order (`a[0] <= a[1] <= ...`). Because the count can exceed 32-bit signed range, return a 64-bit integer.

- Constraints: $1 \le n \le 10^5$; $1 \le \text{nums}[i] \le 10^9$.

## Examples

```
Example 1:
Input:  nums = [3, 9, 3]
Output: 2
Explanation:
  - Operation 1: replace 9 with 3 and 6 -> [3, 3, 6, 3].
  - Operation 2: replace 6 with 3 and 3 -> [3, 3, 3, 3] (non-decreasing).
  Two operations are required, which is the minimum possible.

Example 2:
Input:  nums = [2, 10, 20, 19, 1]
Output: 47
Explanation:
  The trailing 1 forces every preceding element to be split into 1s:
  19 requires 18 splits, 20 requires 19 splits, 10 requires 9 splits, and 2 requires 1 split.
  Total operations = 18 + 19 + 9 + 1 = 47.

Example 3:
Input:  nums = [1, 2, 3, 4, 5]
Output: 0
Explanation:
  The array is already non-decreasing, so 0 operations are needed.
```

<figure>
<img src="../figures/ch11_minimum_replacement_to_sort_the_array.svg" alt="Minimum Replacement To Sort The Array diagram"/>
</figure>

## Intuition: Right-to-Left Greedy Splitting

Consider `nums = [5, 7, 3]`. Splitting the rightmost `3` would only shrink the ceiling allowed for `7` and `5`, so `3` stays intact as the upper bound for everything to its left. Moving left to `7`, since `7 > 3`, `7` must be broken into parts that are each at most `3`. At least 3 parts are required (2 splits), because two parts of size at most `3` sum to at most `6`. Splitting `7` as evenly as possible into `[2, 2, 3]` keeps every piece at most `3` while making the leftmost piece as large as possible (`2`), which becomes the new upper bound for `5`. Moving left to `5`, since `5 > 2`, splitting `5` into 3 balanced parts `[1, 2, 2]` (2 more splits) yields `[1, 2, 2, 2, 2, 3]` in 4 operations total.

A left-to-right greedy pass fails because splitting an earlier element cannot repair a smaller element discovered later in the array, while searching over all integer partitions of each element grows exponentially in the element values.

For an array `nums` of length $n$, splitting replaces a positive integer with strictly smaller positive integers, so splitting the rightmost element `nums[n - 1]` only tightens the upper bound imposed on all earlier elements without benefiting any suffix. Therefore, `nums[n - 1]` remains unsplit, and the array is processed from right to left. Whenever index $i$ satisfies `nums[i] > bound` (where `bound = nums[i + 1]` is the maximum allowed value for the rightmost piece of `nums[i]`), two coupled optimality requirements govern the split:

1. **Minimum split count (ceiling division):** Every resulting piece must be at most `bound`, so splitting `nums[i]` requires at least $k = \lceil \text{nums}[i] / \text{bound} \rceil$ pieces (computed in integer arithmetic as `pieces = (nums[i] + bound - 1) / bound`), costing $k - 1$ split operations.
2. **Maximum leftmost piece (floor division):** To give `nums[i - 1]` the loosest possible upper bound, the smallest (leftmost) piece among those $k$ parts must be as large as possible. By the pigeonhole principle, the minimum of $k$ positive integers summing to `nums[i]` cannot exceed $\lfloor \text{nums}[i] / k \rfloor$ (`nums[i] / pieces`). Distributing the remainder `nums[i] % pieces` across the rightmost parts achieves that exact bound while keeping every part at most `bound`.

In the backward loop, these two formulas translate directly into adding `pieces - 1` to `answer` and overwriting `nums[i]` with `nums[i] / pieces` so the next iteration at `i - 1` reads the maximized upper bound in constant time.

Tracing `nums = [5, 7, 3]` illustrates how non-divisible splits apply both ceiling division and floor division:

| Index `i` | Original `nums[i]` | `bound` (`nums[i + 1]`) | `nums[i] > bound`? | `pieces = ceil(nums[i] / bound)` | Added ops (`pieces - 1`) | Implicit split | New `nums[i]` (`floor(nums[i] / pieces)`) | Running `answer` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `1` | `7` | `3` | Yes | `(7 + 3 - 1) / 3 = 3` | `2` | `[2, 2, 3]` | `7 / 3 = 2` | `2` |
| `0` | `5` | `2` | Yes | `(5 + 2 - 1) / 2 = 3` | `2` | `[1, 2, 2]` | `5 / 2 = 1` | `4` |

The array `[5, 7, 3]` becomes `[1, 2, 2, 2, 2, 3]` in $4$ operations.

<div class="callout keyidea">
<span class="label">Key idea</span>

Scanning right to left preserves the largest possible upper bound at every index. Whenever `nums[i] > bound`, splitting `nums[i]` evenly into $k = \lceil \text{nums}[i] / \text{bound} \rceil$ pieces simultaneously minimizes the local operation count ($k - 1$) and maximizes the new upper bound $\lfloor \text{nums}[i] / k \rfloor$ handed to index `i - 1`.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The total operation count `answer` can exceed the 32-bit signed integer range (for example, $10^5$ elements near $10^9$ followed by `1` require roughly $10^{14}$ operations) and must be accumulated in a 64-bit integer (`Long` / `i64`). Furthermore, in languages with 32-bit signed arithmetic, computing `(nums[i] + bound - 1)` can overflow if `nums[i] + bound` exceeds $2^{31} - 1$; widening `nums[i]` and `bound` to 64-bit integers (as in the Rust listing) or writing `(nums[i] - 1) / bound + 1` eliminates that risk.

</div>

```kotlin
var answer = 0L
val n = nums.size

for (i in n - 2 downTo 0) {
    if (nums[i] <= nums[i + 1]) continue

    val pieces = (nums[i] + nums[i + 1] - 1) / nums[i + 1]
    answer += pieces - 1
    nums[i] = nums[i] / pieces
}
return answer
```

## Approach 1: Right-to-Left Split (Optimal)

```kotlin
class MinimumReplacementToSortTheArray {
    /**
     * @param nums input array (mutated)
     * @return     min splitting operations
     */
    fun minimumReplacement(nums: IntArray): Long {
        var answer = 0L
        val n = nums.size

        for (i in n - 2 downTo 0) {
            if (nums[i] <= nums[i + 1]) continue

            val pieces = (nums[i] + nums[i + 1] - 1) / nums[i + 1]
            answer += pieces - 1
            nums[i] = nums[i] / pieces
        }
        return answer
    }
}
```

```java
public class MinimumReplacementToSortTheArray {
    /**
     * @param nums input array (mutated)
     * @return     min splitting operations
     */
    public long minimumReplacement(int[] nums) {
        long answer = 0;
        int n = nums.length;

        for (int i = n - 2; i >= 0; i--) {
            if (nums[i] <= nums[i + 1]) continue;

            int pieces = (nums[i] + nums[i + 1] - 1) / nums[i + 1];
            answer += pieces - 1;
            nums[i] = nums[i] / pieces;
        }

        return answer;
    }
}
```

```cpp
#include <vector>

class MinimumReplacementToSortTheArray {
public:
    /**
     * @param nums input array (mutated)
     * @return     min splitting operations
     */
    long long minimumReplacement(std::vector<int>& nums) {
        long long answer = 0;
        int n = nums.size();

        for (int i = n - 2; i >= 0; i--) {
            if (nums[i] <= nums[i + 1]) continue;

            int pieces = (nums[i] + nums[i + 1] - 1) / nums[i + 1];
            answer += pieces - 1;
            nums[i] = nums[i] / pieces;
        }

        return answer;
    }
};
```

```python
def minimum_replacement(nums: list[int]) -> int:
    """
    @param nums: input array (mutated)
    @return:     min splitting operations
    """
    answer = 0

    for i in range(len(nums) - 2, -1, -1):
        if nums[i] <= nums[i + 1]:
            continue

        pieces = (nums[i] + nums[i + 1] - 1) // nums[i + 1]
        answer += pieces - 1
        nums[i] = nums[i] // pieces

    return answer
```

```rust
impl Solution {
    /// @param nums input array (mutated)
    /// @return     min splitting operations
    pub fn minimum_replacement(mut nums: Vec<i32>) -> i64 {
        let mut answer = 0i64;
        if nums.len() < 2 {
            return 0;
        }

        for i in (0..nums.len() - 1).rev() {
            if nums[i] <= nums[i + 1] {
                continue;
            }
            let curr = nums[i] as i64;
            let bound = nums[i + 1] as i64;
            let pieces = (curr + bound - 1) / bound;
            answer += pieces - 1;
            nums[i] = (curr / pieces) as i32;
        }

        answer
    }
}
```

## Dry Run

**Input:** `nums = [3,9,3]`.

```
i=1 (9): 9 > 3.  pieces = (9+3-1)/3 = 3.  answer 2.  nums[1] = 3.
i=0 (3): 3 <= 3.  done.
Output: 2 ✓  ([3,3,3,3] via splitting 9 into three 3s)
```

## Complexity

**Time.** For an array of length $n$, the single right-to-left linear pass performs constant-time arithmetic per element:

$$
T(n) = O(n)
$$

**Space.** In-place update of `nums[i]` using constant auxiliary space:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why use ceiling division for the piece count and floor division for the updated bound?" To keep every resulting part at most `nums[i + 1]`, at least $\lceil \text{nums}[i] / \text{nums}[i + 1] \rceil$ parts are required; partitioning `nums[i]` as evenly as possible across that minimum number of parts maximizes the leftmost part at $\lfloor \text{nums}[i] / \text{pieces} \rfloor$, giving the loosest possible bound for earlier elements.
