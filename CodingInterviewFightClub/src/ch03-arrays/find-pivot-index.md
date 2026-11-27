# 3.15 Find Pivot Index

> **Source:** [`src/main/kotlin/array/prefixsum/FindPivotIndex.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/FindPivotIndex.kt)
> **Pattern:** running prefix vs total · **Core page**

## The Problem

Given an integer array `nums`, return the **leftmost index** $i$ such that the sum of all elements strictly to the left of $i$ equals the sum of all elements strictly to the right of $i$, or return `-1` if no such index exists.

- Constraints: $1 \le n \le 10^4$; element sums fit in 32-bit signed `Int`.

## Examples

```
Example 1
Input:  nums = [1, 7, 3, 6, 5, 6]
Output: 3
Explanation: At index 3 (value 6), the sum strictly to the left is 1 + 7 + 3 = 11
  and the sum strictly to the right is 5 + 6 = 11. Earlier indices 0, 1, and 2 have
  (left, right) sums (0, 27), (1, 20), and (8, 17), so 3 is the leftmost pivot.

Example 2
Input:  nums = [1, 2, 3]
Output: -1
Explanation: The (left, right) sums at indices 0, 1, and 2 are (0, 5), (1, 3),
  and (3, 0). No index equalizes both sides, so the result is -1.

Example 3
Input:  nums = [2, 1, -1]
Output: 0
Explanation: At index 0, there are no elements to the left (left sum = 0), and the
  elements to the right sum to 1 + (-1) = 0, making index 0 a valid pivot.
```

<figure>
<img src="../figures/ch03_find_pivot_index.svg" alt="Find Pivot Index diagram"/>
</figure>

## Intuition: Deriving the Right Sum from Total and Running Prefix

Consider the example `nums = [1, 7, 3, 6, 5, 6]`, whose elements sum to `28`. Standing at index `3` (where `nums[3] = 6`), the elements strictly to the left add up to `1 + 7 + 3 = 11`. Rather than scanning rightward to sum `5 + 6`, subtracting the left sum `11` and the pivot candidate `6` from the known total `28` immediately gives the right sum `28 - 11 - 6 = 11`. Because both sides balance at `11`, index `3` is a pivot.

For an array of length $n$, a brute-force baseline tests every candidate index $i \in \{0, \dots, n - 1\}$ by summing `nums[0..i-1]` and `nums[i+1..n-1]` from scratch, requiring $O(n^2)$ time. Precomputing an explicit prefix-sum array and suffix-sum array lowers the time complexity to $O(n)$ at the cost of $O(n)$ auxiliary memory.

Both auxiliary arrays are redundant because the total sum of the array is an algebraic invariant across all candidate indices. Using summation index $k$, let $T = \sum_{k=0}^{n-1} \text{nums}[k]$ denote the total sum, let $L_i = \sum_{k=0}^{i-1} \text{nums}[k]$ denote the strict left prefix sum before index $i$ (with $L_0 = 0$), and let $R_i = \sum_{k=i+1}^{n-1} \text{nums}[k]$ denote the strict right suffix sum after index $i$ (with $R_{n-1} = 0$). Because the array partitions into three disjoint parts around index $i$ (the strict left prefix, the element `nums[i]`, and the strict right suffix), these three quantities satisfy the exact conservation identity:

$$L_i + \text{nums}[i] + R_i = T \quad \Longrightarrow \quad R_i = T - L_i - \text{nums}[i]$$

Physically, this identity lets the algorithm replace an entire suffix array with a single subtraction: it maintains one scalar accumulator `prefix` equal to $L_i$, checks the equilibrium condition $L_i = R_i$ via `prefix == total - prefix - nums[i]` in $O(1)$ time, and then adds `nums[i]` into `prefix` to obtain $L_{i+1}$ for the next index. Scanning $i$ in ascending order from `0` to $n - 1$ and returning immediately on the first match guarantees that the leftmost valid pivot index is returned (or `-1` if no index satisfies equality) in $O(n)$ time and $O(1)$ auxiliary space.

<div class="callout keyidea">
<span class="label">Key idea</span> The strict right suffix sum at any index $i$ is determined algebraically by $R_i = T - L_i - \text{nums}[i]$. Maintaining a single running prefix accumulator $L_i$ against the precomputed total $T$ eliminates both prefix and suffix arrays, achieving $O(n)$ time and $O(1)$ space.
</div>

```
total = sum(nums); prefix = 0
for i in indices:
    if prefix == total - prefix - nums[i]: return i    # left sum == right sum
    prefix += nums[i]
return -1
```

<div class="callout warn">
<span class="label">Boundary Condition</span> The equilibrium test must execute <em>before</em> adding <code>nums[i]</code> into <code>prefix</code> so that the pivot element itself is excluded from both sides. At index <code>i = 0</code>, the empty left prefix has sum <code>0</code>, so <code>nums = [2, 1, -1]</code> correctly returns <code>0</code> because <code>0 == 2 - 0 - 2</code>. Similarly, at index <code>i = n - 1</code>, the empty right suffix has sum <code>0</code>. Negative values are permitted, which means prefix sums are not monotonic and binary search cannot be applied.
</div>

Tracing `nums = [1, 7, 3, 6, 5, 6]` with `total = 28` illustrates how `prefix` and the derived right sum evolve at each index:

| Index `i` | `nums[i]` | Left Sum (`prefix`) | Right Sum (`total - prefix - nums[i]`) | Equal? | Next `prefix` |
|---|---|---|---|---|---|
| `0` | `1` | `0` | `28 - 0 - 1 = 27` | No | `1` |
| `1` | `7` | `1` | `28 - 1 - 7 = 20` | No | `8` |
| `2` | `3` | `8` | `28 - 8 - 3 = 17` | No | `11` |
| `3` | `6` | `11` | `28 - 11 - 6 = 11` | Yes (`return 3`) | |

## Approach 1: Explicit Prefix and Suffix Arrays ($O(n)$ Auxiliary Space)

Precomputing an array of left prefix sums and a corresponding array of right suffix sums allows checking each index $i$ by comparing `left[i] == right[i]`. Although this runs in $O(n)$ time, it allocates $O(n)$ auxiliary memory that can be eliminated by tracking a single running prefix scalar.

## Approach 2: Running Prefix Against Total Sum (Reference Implementation, Optimal)

```kotlin
class FindPivotIndex {
    /**
     * @param nums input array
     * @return     leftmost pivot index, or -1
     */
    fun pivotIndex(nums: IntArray): Int {
        val totalSum = nums.sum()
        var prefixSum = 0

        for (i in nums.indices) {
            if (prefixSum == totalSum - prefixSum - nums[i]) return i
            prefixSum += nums[i]
        }
        return -1
    }
}
```

```java
public class FindPivotIndex {
    /**
     * @param nums input array
     * @return     leftmost pivot index, or -1
     */
    public int pivotIndex(int[] nums) {
        int total = 0;

        for (int v : nums) total += v;

        int prefix = 0;

        for (int i = 0; i < nums.length; i++) {
            if (prefix == total - prefix - nums[i]) return i;
            prefix += nums[i];
        }

        return -1;
    }
}
```

```cpp
#include <numeric>
#include <vector>

class FindPivotIndex {
public:
    /**
     * @param nums input array
     * @return     leftmost pivot index, or -1
     */
    int pivotIndex(std::vector<int>& nums) {
        int total = std::accumulate(nums.begin(), nums.end(), 0);

        int prefix = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (prefix == total - prefix - nums[i]) return i;
            prefix += nums[i];
        }

        return -1;
    }
};
```

```python
def pivot_index(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     leftmost pivot index, or -1
    """
    total = sum(nums)
    prefix = 0

    for i, num in enumerate(nums):
        if prefix == total - prefix - num:
            return i
        prefix += num

    return -1
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     leftmost pivot index, or -1
    pub fn pivot_index(nums: Vec<i32>) -> i32 {
        let total: i32 = nums.iter().sum();
        let mut prefix = 0;

        for (i, &num) in nums.iter().enumerate() {
            if prefix == total - prefix - num { return i as i32; }
            prefix += num;
        }
        -1
    }
}
```

## Dry Run

**Input:** `nums = [1,7,3,6,5,6]`.

```
total = 28, prefix = 0
i=0 (1):  0 == 28 - 0 - 1 = 27? no.   prefix = 1
i=1 (7):  1 == 28 - 1 - 7 = 20? no.   prefix = 8
i=2 (3):  8 == 28 - 8 - 3 = 17? no.   prefix = 11
i=3 (6):  11 == 28 - 11 - 6 = 11? yes -> return 3
```

At index `3`, the left prefix sum ($1 + 7 + 3 = 11$) matches the right suffix sum ($5 + 6 = 11$), with the pivot element `6` excluded by the subtraction. For `nums = [1,2,3]` with `total = 6`, the left-versus-right comparisons yield `(0, 5)` at `i = 0`, `(1, 3)` at `i = 1`, and `(3, 0)` at `i = 2`; none satisfy equality, so the function returns `-1`.

## Complexity

**Time.** Computing the total sum and performing the left-to-right scan require two linear passes:

$$
T(n) = O(n)
$$

**Space.** Only two scalar integer accumulators (`totalSum` and `prefixSum`) are maintained:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Find The Highest Altitude** (`array/prefixsum/FIndTheHighestAltitute.kt`): applies the same single-pass running prefix accumulation to track a global maximum.
- **Contiguous Array / Subarray Sum Equals K** ([10.8](../ch10-hash-tables/subarray-sum-equals-k.md)): extends prefix-sum reasoning with hash tables to count or locate subarrays matching a target sum.
- **Interview follow-up:** "Why is an auxiliary right-sum array unnecessary?" Because the array total is invariant during the scan, the suffix sum at any index $i$ is given algebraically by `total - prefix - nums[i]`, replacing an $O(n)$ suffix table with a single constant-time subtraction.
