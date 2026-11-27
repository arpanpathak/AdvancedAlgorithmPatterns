# 2.40 Subarray Product Less Than K

> **Source**: [`src/main/kotlin/array/prefixsum/SubArrayProductLessThanK.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/SubArrayProductLessThanK.kt)
> **Pattern**: sliding product window · **Core page**

## The Problem

Given an array `nums` of strictly positive integers and an integer `k`, return the number of non-empty **contiguous** subarrays whose element product is **strictly less than `k`** (`product < k`). If `k <= 1`, no subarray of positive integers can have a product strictly below `k`, so return `0`.

- Constraints: $1 \le n \le 3 \times 10^4$; $1 \le \text{nums}[i] \le 1000$; $0 \le k \le 10^6$.

## Examples

```
Example 1
Input:  nums = [10, 5, 2, 6], k = 100
Output: 8
Explanation:
  The 8 contiguous subarrays with product strictly less than 100 are:
  [10] (10), [5] (5), [2] (2), [6] (6), [10, 5] (50), [5, 2] (10),
  [2, 6] (12), and [5, 2, 6] (60).
  The subarray [10, 5, 2] has product 100, which is excluded because 100 is
  not strictly less than k = 100.

Example 2
Input:  nums = [1, 2, 3], k = 0
Output: 0
Explanation:
  Every non-empty subarray of positive integers has product at least 1,
  so no subarray satisfies product < 0.
```

<figure>
<img src="../figures/ch02_subarray_product_less_than_k.svg" alt="Subarray Product Less Than K diagram"/>
</figure>

## Intuition: variable sliding window where each right index adds `right - left + 1` subarrays

**Concrete scan on the running example.** On `nums = [10, 5, 2, 6]` with threshold `k = 100`, expand a contiguous window `[left, right]` one element at a time. At `right = 0`, the window `[10]` has product `10 < 100` and yields `1` valid subarray ending at index `0` (`[10]`). At `right = 1`, multiplying by `5` gives `[10, 5]` with product `50 < 100`, yielding `2` valid subarrays ending at index `1` (`[5]` and `[10, 5]`). At `right = 2`, multiplying by `2` pushes the product to `100`, which violates the strict bound `< 100`; dividing out the leftmost element `10` advances `left` to `1` and shrinks the window to `[5, 2]` (product `10 < 100`), yielding `2` valid subarrays ending at index `2` (`[2]` and `[5, 2]`). Finally, at `right = 3`, multiplying by `6` gives `[5, 2, 6]` (product `60 < 100`), adding `3` more valid subarrays (`[6]`, `[2, 6]`, `[5, 2, 6]`) for a total of `1 + 2 + 2 + 3 = 8`.

**Why exhaustive enumeration fails and why positivity enables monotonicity.** Let $n$ denote the length of `nums`. Enumerating every contiguous pair $(l, r)$ with inclusive start index $l$ and end index $r$ ($0 \le l \le r < n$) requires checking $\Theta(n^2)$ windows (up to $4.5 \times 10^8$ multiplications for $n = 3 \times 10^4$) and risks rapid integer overflow on long subarrays. Because all array elements are strictly positive integers ($\text{nums}[i] \ge 1$ for every index $i$), extending a window to the right monotonically increases (or preserves) its product, and shrinking it from the left monotonically decreases (or preserves) its product.

**Minimal-left-boundary invariant.** For each right endpoint `right` (with $0 \le \text{right} < n$), let `left` denote the smallest starting index in $[0, \text{right} + 1]$ such that the window product over indices $t$ from `left` to `right` satisfies $\prod_{t=\text{left}}^{\text{right}} \text{nums}[t] < k$. Let $\text{left}\sb{r}$ denote this minimal valid left boundary at right endpoint $r$. Because every factor is at least $1$, advancing `right` from $r - 1$ to $r$ can only increase or maintain the product, so the minimal valid left boundary never moves leftward ($\text{left}\sb{r} \ge \text{left}\sb{r-1}$); in code, the `while (product >= k)` loop divides out `nums[left]` and increments `left` monotonically without ever resetting `left` backward. Once the inner loop restores `product < k`, *every* suffix `[i, right]` with starting index $i$ satisfying $\text{left} \le i \le \text{right}$ has product at most `product < k`, so adding `right - left + 1` tallies all valid subarrays ending at `right` in one step.

<div class="callout keyidea">
<span class="label">Key idea</span>

Partitioning all valid subarrays by their right endpoint turns the counting problem into a monotonic two-pointer scan. Each element is multiplied into <code>product</code> exactly once and divided out at most once, yielding $O(n)$ amortized time, while adding <code>right - left + 1</code> counts all valid suffixes terminating at <code>right</code> in $O(1)$ time.

</div>

**Step-by-step state progression.** On `nums = [10, 5, 2, 6]` with $k = 100$, `product` starts at `1`, `left` starts at `0`, and `count` starts at `0`:

| `right` | `nums[right]` | `product` after multiply | Shrink steps (`while product >= 100`) | Final `[left, right]` | Added `right - left + 1` | New subarrays ending at `right` | Cumulative `count` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0` | `10` | `10` | none | `[0, 0]` (`product = 10`) | `1` | `[10]` | `1` |
| `1` | `5` | `50` | none | `[0, 1]` (`product = 50`) | `2` | `[5]`, `[10, 5]` | `3` |
| `2` | `2` | `100` | divide by `nums[0] = 10`, `left -> 1` | `[1, 2]` (`product = 10`) | `2` | `[2]`, `[5, 2]` | `5` |
| `3` | `6` | `60` | none | `[1, 3]` (`product = 60`) | `3` | `[6]`, `[2, 6]`, `[5, 2, 6]` | `8` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

The early guard <code>if (k <= 1) return 0</code> is mandatory: because every element satisfies $\text{nums}[i] \ge 1$, no non-empty subarray can have a product strictly less than $1$. Without this guard, <code>while (product >= k)</code> would remain true even after the window empties (<code>product == 1 >= k</code>), advancing <code>left</code> past <code>right</code> and indexing out of bounds. When $k > 1$ and a single element satisfies <code>nums[right] >= k</code>, the loop shrinks until <code>left = right + 1</code> and <code>product = 1 < k</code>, so <code>right - left + 1</code> evaluates safely to <code>0</code>.

</div>

```kotlin
if (k <= 1) return 0

var (count, product, left) = listOf(0, 1, 0)

for (right in nums.indices) {
    product *= nums[right]

    while (product >= k) {
        product /= nums[left]
        left++
    }

    count += right - left + 1
}
return count
```

**Why guard against `k <= 1`?** Because every element is at least $1$, no non-empty subarray can have a product strictly less than $1$. Without this guard, the inner loop would advance `left` past `right`. This technique is an instance of the variable-length sliding window pattern ([Chapter 15](../ch15-sliding-window/pattern-primer.md)) maintaining a multiplicative invariant.

## Approach 1: Sliding product window (reference implementation, optimal)

```kotlin
class SubArrayProductLessThanK {
    /**
     * @param nums input array
     * @param k    bound (exclusive)
     * @return     count of subarrays with product < k
     */
    fun numSubarrayProductLessThanK(nums: IntArray, k: Int): Int {
        if (k <= 1) return 0

        var (count, product, left) = listOf(0, 1, 0)

        for (right in nums.indices) {
            product *= nums[right]

            while (product >= k) {
                product /= nums[left]
                left++
            }

            count += right - left + 1
        }
        return count
    }
}
```

```java
public class SubarrayProductLessThanK {
    /**
     * @param nums input array
     * @param k    bound (exclusive)
     * @return     count of subarrays with product < k
     */
    public int numSubarrayProductLessThanK(int[] nums, int k) {
        if (k <= 1) return 0;

        int count = 0, product = 1, left = 0;

        for (int right = 0; right < nums.length; right++) {
            product *= nums[right];

            while (product >= k) product /= nums[left++];

            count += right - left + 1;
        }

        return count;
    }
}
```

```cpp
#include <vector>

class SubarrayProductLessThanK {
public:
    /**
     * @param nums input array
     * @param k    bound (exclusive)
     * @return     count of subarrays with product < k
     */
    int numSubarrayProductLessThanK(std::vector<int>& nums, int k) {
        if (k <= 1) return 0;

        int count = 0, product = 1, left = 0;

        for (int right = 0; right < (int)nums.size(); right++) {
            product *= nums[right];

            while (product >= k) product /= nums[left++];

            count += right - left + 1;
        }

        return count;
    }
};
```

```python
def num_subarray_product_less_than_k(nums: list[int], k: int) -> int:
    """
    @param nums: input array
    @param k:    bound (exclusive)
    @return:     count of subarrays with product < k
    """
    if k <= 1:
        return 0

    count, product, left = 0, 1, 0

    for right, num in enumerate(nums):
        product *= num

        while product >= k:
            product //= nums[left]
            left += 1

        count += right - left + 1

    return count
```

```rust
impl Solution {
    /// @param nums input array
    /// @param k    bound (exclusive)
    /// @return     count of subarrays with product < k
    pub fn num_subarray_product_less_than_k(nums: Vec<i32>, k: i32) -> i32 {
        if k <= 1 {
            return 0;
        }

        let (mut count, mut product, mut left) = (0usize, 1, 0usize);

        for (right, &num) in nums.iter().enumerate() {
            product *= num;

            while product >= k {
                product /= nums[left];
                left += 1;
            }

            count += right - left + 1;
        }
        count as i32
    }
}
```

## Dry run

**Input:** `nums = [10,5,2,6], k = 100`.

```
r=0 (10): p=10 < 100.  count += 1 (1).
r=1 (5): p=50.  count += 2 (3): [5],[10,5].
r=2 (2): p=100 >= 100 -> p/=10, left=1: p=10.  count += 2 (5): [2],[5,2].
r=3 (6): p=60.  count += 3 (8): [6],[2,6],[5,2,6].
Output: 8 ✓
```

## Complexity

Let $n$ denote the length of `nums`.

**Time.** Both `left` and `right` advance monotonically at most $n$ times:

$$
T(n) = O(n)
$$

The outer loop multiplies each `nums[right]` into `product` once, and the inner `while` loop divides each `nums[left]` out of `product` at most once.

**Space.** Constant auxiliary state:

$$
S(n) = O(1)
$$

The scan maintains only the scalar counters `count`, `product`, `left`, and the loop index `right`.

## Variants and follow-ups

- **Follow-up question:** "Why does each `right` index add `right - left + 1` to the total count?" Every valid subarray ending at `right` with product less than `k` begins at some index $i \in [\text{left}, \text{right}]$, yielding exactly `right - left + 1` distinct starting positions.
