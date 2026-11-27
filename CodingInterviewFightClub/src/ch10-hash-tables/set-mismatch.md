# 10.25 Set Mismatch

> **Source**: [`src/main/kotlin/array/hashtable/SetMismatch.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/SetMismatch.kt)
> **Pattern**: sum-arithmetic detection · **Core page**

## The Problem

Given an integer array `nums` of length $n$ that originally contained every integer from $1$ to $n$ exactly once, one value was duplicated and replaced another value that is now missing. Return `[duplicate, missing]`.

- Constraints: $2 \le n \le 10^4$.

## Examples

```
Example 1
Input:  nums = [1, 2, 2, 4]
Output: [2, 3]
Explanation:
  For n = 4, the complete set is {1, 2, 3, 4} with expected sum 4 * 5 / 2 = 10.
  In nums, 2 appears twice (duplicate = 2), and the observed sum is 1 + 2 + 2 + 4 = 9.
  Removing one copy of the duplicate leaves 9 - 2 = 7, so missing = 10 - 7 = 3.

Example 2
Input:  nums = [1, 1]
Output: [1, 2]
Explanation:
  For n = 2, the complete set is {1, 2} with expected sum 3.
  Value 1 appears twice (duplicate = 1), observed sum is 2, and
  missing = 3 - (2 - 1) = 2, returning [1, 2].
```

<figure>
<img src="../figures/ch10_set_mismatch.svg" alt="Set Mismatch diagram"/>
</figure>

## Intuition: Finding the Duplicate by Set and the Missing Value by Arithmetic

Consider `nums = [1, 2, 2, 4]` of length $n = 4$. The uncorrupted set `{1, 2, 3, 4}` sums to `1 + 2 + 3 + 4 = 10`, whereas `nums` sums to `9`. Inserting each element into a hash set catches the duplicate `2` on its second appearance; subtracting that extra `2` from the observed sum gives `9 - 2 = 7` (the sum of the distinct present values `{1, 2, 4}`), so the missing value is immediately `10 - 7 = 3`, yielding `[2, 3]` in one pass.

Comparing every pair of elements to locate the duplicate and scanning the range $1 \dots n$ for the absent integer takes $O(n^2)$ time. Sorting the array reduces this cost to $O(n \log n)$ time but mutates input order and still exceeds the linear lower bound. Building a frequency array over $1 \dots n$ achieves $O(n)$ time, yet requires a second linear pass to locate the entries with counts $2$ and $0$.

Formalizing the sum difference eliminates the second pass. Let $d$ denote the duplicated integer and $m$ denote the missing integer in an array of length $n$ whose uncorrupted multiset is $\{1, 2, \dots, n\}$. Denote the expected complete sum by $S_{\text{expected}} = \frac{n(n + 1)}{2}$ and the observed array sum by $S_{\text{actual}} = \sum_{i=0}^{n-1} \text{nums}[i]$. Because $d$ appears twice and $m$ appears zero times:

$$S_{\text{actual}} = S_{\text{expected}} + d - m \iff m = S_{\text{expected}} - (S_{\text{actual}} - d)$$

In the algorithm, this identity means a single loop over `nums` simultaneously records `duplicate` (the value rejected by `seen.add`) and accumulates `actualSum`, after which `expectedSum - (actualSum - duplicate)` recovers `missing` in $O(1)$ arithmetic without a second traversal.

<div class="callout keyidea">
<span class="label">Key idea</span>

The observed sum satisfies $S_{\text{actual}} = \frac{n(n + 1)}{2} + d - m$. Once a single hash-set pass identifies the duplicate $d$ and computes $S_{\text{actual}}$, subtracting $d$ recovers the sum of distinct present values, and $m = S_{\text{expected}} - (S_{\text{actual}} - d)$ yields the missing integer in $O(1)$ arithmetic.

</div>

<div class="callout warn">
<span class="label">Overflow boundary</span>

For $n \le 10^4$, the Gaussian sum $\frac{n(n + 1)}{2} \le 5.0005 \times 10^7$ fits safely within a 32-bit signed integer. When $n$ exceeds $65\,535$, the product $n(n + 1)$ overflows 32-bit signed arithmetic and requires 64-bit accumulators (`long` in Java, `long long` in C++, `i64` in Rust).

</div>

Tracing `nums = [1, 2, 2, 4]` ($n = 4$, `expectedSum = 10`) illustrates how both quantities emerge in one sweep:

| Step | `num` | `seen.add(num)` | `seen` | `duplicate` | `actualSum` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `-` | `-` | `{}` | `-1` | `0` |
| 1 | `1` | `true` | `{1}` | `-1` | `1` |
| 2 | `2` | `true` | `{1, 2}` | `-1` | `3` |
| 3 | `2` | `false` | `{1, 2}` | `2` | `5` |
| 4 | `4` | `true` | `{1, 2, 4}` | `2` | `9` |

After the loop terminates, `missing = 10 - (9 - 2) = 3`, producing `[2, 3]`:

```kotlin
val seen = mutableSetOf<Int>()
var duplicate = -1
var actualSum = 0

for (num in nums) {
    if (!seen.add(num)) duplicate = num
    actualSum += num
}

val expectedSum = n * (n + 1) / 2
val missing = expectedSum - (actualSum - duplicate)

return intArrayOf(duplicate, missing)
```

**Why the arithmetic holds.** Subtracting `duplicate` from `actualSum` yields the sum of the *distinct* elements present in `nums`, which equals `expectedSum - missing`. A single subtraction therefore recovers `missing`, combining the duplicate-tracking set from [3.18](../ch03-arrays/remove-duplicates-from-sorted-array.md) with the sum identity used in [10.8](subarray-sum-equals-k.md).

## Approach 1: Count Array ($O(n)$ Space)

Build a frequency table over $1 \dots n$, then scan it to locate the value with count $2$ (the duplicate) and the value with count $0$ (the missing integer). This method is straightforward and runs in linear time, but requires a second pass over the frequency array.

## Approach 2: Set and Sum Arithmetic (Optimal)

```kotlin
class SetMismatch {
    /**
     * @param nums array with one duplicate
     * @return     [duplicate, missing]
     */
    fun findErrorNums(nums: IntArray): IntArray {
        val seen = mutableSetOf<Int>()
        var duplicate = -1
        var actualSum = 0
        val n = nums.size

        for (num in nums) {
            if (!seen.add(num)) {
                duplicate = num
            }
            actualSum += num
        }

        val expectedSum = n * (n + 1) / 2
        val missing = expectedSum - (actualSum - duplicate)

        return intArrayOf(duplicate, missing)
    }
}
```

```java
public class SetMismatch {
    /**
     * @param nums array with one duplicate
     * @return     [duplicate, missing]
     */
    public int[] findErrorNums(int[] nums) {
        int n = nums.length;
        boolean[] seen = new boolean[n + 1];
        int duplicate = 0;
        long actual = 0;

        for (int num : nums) {
            if (seen[num]) duplicate = num;
            seen[num] = true;
            actual += num;
        }

        long expected = (long) n * (n + 1) / 2;
        int missing = (int) (expected - (actual - duplicate));
        return new int[]{duplicate, missing};
    }
}
```

```cpp
#include <vector>

class SetMismatch {
public:
    /**
     * @param nums array with one duplicate
     * @return     [duplicate, missing]
     */
    std::vector<int> findErrorNums(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<bool> seen(n + 1, false);
        int duplicate = 0;
        long long actual = 0;

        for (int num : nums) {
            if (seen[num]) duplicate = num;
            seen[num] = true;
            actual += num;
        }

        long long expected = (long long)n * (n + 1) / 2;
        return {duplicate, (int)(expected - (actual - duplicate))};
    }
};
```

```python
def find_error_nums(nums: list[int]) -> list[int]:
    """
    @param nums: array with one duplicate
    @return:     [duplicate, missing]
    """
    seen = set()
    duplicate = -1
    actual_sum = 0

    for num in nums:
        if num in seen:
            duplicate = num
        seen.add(num)
        actual_sum += num

    expected = len(nums) * (len(nums) + 1) // 2
    missing = expected - (actual_sum - duplicate)

    return [duplicate, missing]
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param nums array with one duplicate
    /// @return     [duplicate, missing]
    pub fn find_error_nums(nums: Vec<i32>) -> Vec<i32> {
        let n = nums.len() as i64;
        let mut seen = HashSet::with_capacity(nums.len());
        let mut duplicate = -1;
        let mut actual_sum = 0_i64;

        for &num in &nums {
            if !seen.insert(num) {
                duplicate = num;
            }
            actual_sum += num as i64;
        }

        let expected = n * (n + 1) / 2;
        let missing = expected - (actual_sum - duplicate as i64);
        vec![duplicate, missing as i32]
    }
}
```

## Dry Run

**Input:** `nums = [1,2,2,4]`.

```
seen: 1, 2 (dup at the second 2), 4.  actualSum = 9.
expected = 10.  missing = 10 - (9 - 2) = 3.
Output: [2,3] ✓
```

## Complexity

**Time.** One pass over the input array:

$$
T(n) = O(n)
$$

**Space.** The hash set (or boolean lookup table) of seen elements:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Find The Duplicate Number** ([4.5](../ch04-linked-lists/find-the-duplicate-number.md)): detects the duplicate in $O(1)$ space via cycle detection.
- **First Missing Positive** ([10.10](first-missing-positive.md)): belongs to the in-place index-marking family.
- **Interview follow-up:** "Why does `expected - (actual - duplicate)` recover the missing value?" The actual sum contains the duplicate twice and the missing value zero times. Subtracting the duplicate restores the sum of distinct elements present in the array, whose deficit relative to `expected` is equal to the missing integer.
