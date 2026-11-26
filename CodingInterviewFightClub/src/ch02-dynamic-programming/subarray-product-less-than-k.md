# 2.40 Subarray Product Less Than K

> **Source**: [`src/main/kotlin/array/prefixsum/SubArrayProductLessThanK.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/SubArrayProductLessThanK.kt)
> **Pattern**: sliding product window · **Core page**

## The Problem

Given an array of positive integers `nums` and an integer `k`, count the number of contiguous subarrays whose element product is strictly less than `k`.

- Constraints: $n \le 3 \times 10^4$; $k \le 10^6$.

## Examples

```
Input:  nums = [10,5,2,6], k = 100   -> Output: 8
```

<figure>
<img src="../figures/ch02_subarray_product_less_than_k.svg" alt="Subarray Product Less Than K diagram"/>
</figure>

## Intuition: variable sliding window where each right index adds `right - left + 1` subarrays

**Why exhaustive enumeration fails and why positivity enables monotonicity.** Enumerating every contiguous pair $(l, r)$ with $0 \le l \le r < n$ requires checking $\Theta(n^2)$ windows (up to $4.5 \times 10^8$ multiplications for $n = 3 \times 10^4$) and risks rapid integer overflow on long subarrays. Because all array elements are strictly positive integers ($\text{nums}[i] \ge 1$), extending a window to the right monotonically increases (or preserves) its product, and shrinking it from the left monotonically decreases (or preserves) its product.

**Minimal-left-boundary invariant.** For each right endpoint `right`, let `left` denote the smallest index in $[0, \text{right} + 1]$ such that $\prod_{t=\text{left}}^{\text{right}} \text{nums}[t] < k$. Because every factor is at least $1$, advancing `right` can only increase or maintain the product; consequently, the minimal valid left boundary never moves leftward ($\text{left}_{r} \ge \text{left}_{r-1}$). Once the inner loop restores `product < k`, *every* suffix `[i, right]` with $\text{left} \le i \le \text{right}$ has product at most `product < k`, contributing exactly `right - left + 1` new valid subarrays ending at `right`.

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

**Time.** Both `left` and `right` advance monotonically at most $n$ times:

$$
T(n) = O(n)
$$

**Space.** Constant auxiliary state:

$$
S(n) = O(1)
$$

## Variants and follow-ups

- **Follow-up question:** "Why does each `right` index add `right - left + 1` to the total count?" Every valid subarray ending at `right` with product less than `k` begins at some index $i \in [\text{left}, \text{right}]$, yielding exactly `right - left + 1` distinct starting positions.
