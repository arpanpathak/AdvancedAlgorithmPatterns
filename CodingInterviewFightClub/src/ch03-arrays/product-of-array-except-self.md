# 3.10 Product Of Array Except Self

> **Source:** [`src/main/kotlin/array/prefixsum/ProductOfArrayExceptSelf.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/ProductOfArrayExceptSelf.kt)
> **Pattern:** prefix and suffix products · **Core page**

## The Problem

Given an integer array `nums`, return an array `answer` such that `answer[i]` equals the product of all elements of `nums` except `nums[i]`, in $O(n)$ time and without using division.

- Constraints: $2 \le n \le 10^5$; every prefix, suffix, and final product fits in a 32-bit signed integer.

## Examples

```
Example 1
Input:  nums = [1, 2, 3, 4]
Output: [24, 12, 8, 6]
Explanation: Multiplying all elements except nums[i] at each index gives:
  i = 0: 2 * 3 * 4 = 24;
  i = 1: 1 * 3 * 4 = 12;
  i = 2: 1 * 2 * 4 = 8;
  i = 3: 1 * 2 * 3 = 6.

Example 2
Input:  nums = [-1, 1, 0, -3, 3]
Output: [0, 0, 9, 0, 0]
Explanation: Every index except i = 2 includes nums[2] = 0 in its product, yielding 0.
  At i = 2, excluding 0 leaves (-1) * 1 * (-3) * 3 = 9.
```

<figure>
<img src="../figures/ch03_product_of_array_except_self.svg" alt="Product of Array Except Self diagram"/>
</figure>

## Intuition: Decomposing into Prefix and Suffix Products

Take `nums = [1, 2, 3, 4]` from the first example and focus on index `i = 2` (whose value is `3`). Every other element lies either strictly to the left (`[1, 2]`, product `2`) or strictly to the right (`[4]`, product `4`), so `answer[2] = 2 * 4 = 8`. Sweeping once from left to right writes the running product of elements strictly to the left of each index into `answer`, yielding `[1, 1, 2, 6]`. Sweeping once from right to left then multiplies each slot by the running product of elements strictly to its right, transforming `[1, 1, 2, 6]` into `[24, 12, 8, 6]` without any division.

For an array `nums` of length $n$, a brute-force solution computes each `answer[i]` by multiplying all $n - 1$ other elements in a nested loop, taking $O(n^2)$ time and exceeding time limits for $n = 10^5$. An alternative $O(n)$ baseline computes the total product $P = \prod_{j=0}^{n-1} \text{nums}[j]$ across all indices $j$ from `0` to `n - 1` and outputs $P / \text{nums}[i]$, but that approach is barred by the no-division constraint and fails whenever any element is `0` unless separate zero-counting branches are introduced.

To eliminate both quadratic recomputation and division, observe that for every index `i` in `0..n - 1`, the product of every element except `nums[i]` factors cleanly into two disjoint contiguous products: the **prefix product** over all indices $j < i$ strictly to the left of `i`, and the **suffix product** over all indices $j > i$ strictly to the right of `i`:

$$
\text{answer}[i] = \left(\prod_{j < i} \text{nums}[j]\right) \times \left(\prod_{j > i} \text{nums}[j]\right)
$$

In the algorithm, a forward scan writes the first factor directly into `answer[i]` using a running scalar `prefix`, and a backward scan multiplies `answer[i]` in place by the second factor using a running scalar `suffix`.

By convention, the empty product (at `i = 0` for the prefix and `i = n - 1` for the suffix) equals the multiplicative identity `1`. A straightforward implementation stores two auxiliary arrays `prefix[0..n-1]` and `suffix[0..n-1]`, requiring $O(n)$ extra memory. However, `prefix[i]` depends only on `prefix[i - 1]` and `nums[i - 1]`, and `suffix[i]` depends only on `suffix[i + 1]` and `nums[i + 1]`. Because the output array `answer` is already allocated, the algorithm can collapse both auxiliary arrays into a single output buffer plus one scalar accumulator per pass:

1. **Left-to-right pass (prefix write):** Initialize scalar `prefix = 1`. For `i = 0, 1, ..., n - 1`, store `answer[i] = prefix`, then update `prefix *= nums[i]`. After this pass, `answer[i]` holds $\prod_{j < i} \text{nums}[j]$.
2. **Right-to-left pass (suffix multiply):** Initialize scalar `suffix = 1`. For `i = n - 1, ..., 0`, multiply `answer[i] *= suffix`, then update `suffix *= nums[i]`. After this pass, `answer[i]` holds $\left(\prod_{j < i} \text{nums}[j]\right) \times \left(\prod_{j > i} \text{nums}[j]\right)$.

<figure>
<img src="../figures/ch03_product_except_self_passes.svg" alt="Two-pass prefix and suffix product accumulation diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Storing exclusive prefix products directly in <code>answer</code> during the forward pass and folding exclusive suffix products in place via a single scalar during the backward pass computes every <code>answer[i]</code> in two $O(n)$ passes using $O(1)$ auxiliary space and zero divisions.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Zero elements require no special-case branching because multiplication by <code>0</code> propagates naturally. When <code>nums</code> contains a single zero at index <code>z</code>, every <code>answer[i]</code> for <code>i != z</code> receives a zero factor from either its prefix or its suffix, while <code>answer[z]</code> multiplies only the non-zero prefix and suffix around <code>z</code>. When two or more zeros exist, every index has at least one zero in either its prefix or its suffix, yielding an all-zero result automatically.

</div>

The table below traces `nums = [1, 2, 3, 4]` across both passes:

| Pass | Index `i` | `nums[i]` | Accumulator (before) | `answer[i]` Update | Accumulator (after) | `answer` Array State |
| :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| Left | `0` | `1` | `prefix = 1` | `answer[0] = 1` | `prefix = 1` | `[1, 0, 0, 0]` |
| Left | `1` | `2` | `prefix = 1` | `answer[1] = 1` | `prefix = 2` | `[1, 1, 0, 0]` |
| Left | `2` | `3` | `prefix = 2` | `answer[2] = 2` | `prefix = 6` | `[1, 1, 2, 0]` |
| Left | `3` | `4` | `prefix = 6` | `answer[3] = 6` | `prefix = 24` | `[1, 1, 2, 6]` |
| Right | `3` | `4` | `suffix = 1` | `answer[3] = 6 * 1 = 6` | `suffix = 4` | `[1, 1, 2, 6]` |
| Right | `2` | `3` | `suffix = 4` | `answer[2] = 2 * 4 = 8` | `suffix = 12` | `[1, 1, 8, 6]` |
| Right | `1` | `2` | `suffix = 12` | `answer[1] = 1 * 12 = 12` | `suffix = 24` | `[1, 12, 8, 6]` |
| Right | `0` | `1` | `suffix = 24` | `answer[0] = 1 * 24 = 24` | `suffix = 24` | `[24, 12, 8, 6]` |

**Handling zeros without special cases:** Because the algorithm never divides, inputs containing one or more zeros are handled automatically by multiplication. For example, `[0, 0]` yields `[0, 0]` without conditional zero-counting logic.

**Comparison with the division variant:** The repository also includes a division-based implementation that counts zeros: two or more zeros yield an all-zero array, one zero assigns the non-zero product exclusively to that index, and zero zeros divide the total product by each element. Although correct, it violates the problem's no-division constraint; the two-pass prefix-suffix formulation is the canonical solution.

## Approach 1: Division with Zero Counting

Compute `product` over all non-zero elements and count `zeroes`. For each index `i`, emit `0` if `zeroes > 1`, `product` if `nums[i] == 0`, and `product / nums[i]` otherwise. This runs in $O(n)$ time and $O(1)$ auxiliary space, but uses division, which the problem statement prohibits.

## Approach 2: Two-Pass Prefix and Suffix Products (Optimal)

```kotlin
class ProductOfArrayExceptSelf {
    /**
     * @param nums input array
     * @return     answer[i] = product of all elements except nums[i] (no division)
     */
    fun productExceptSelf(nums: IntArray): IntArray {
        val n = nums.size
        val answer = IntArray(n)

        // Left pass: answer[i] = product of everything left of i
        var prefix = 1
        for (i in 0 until n) {
            answer[i] = prefix
            prefix *= nums[i]
        }

        // Right pass: multiply in the product of everything right of i
        var suffix = 1
        for (i in n - 1 downTo 0) {
            answer[i] *= suffix
            suffix *= nums[i]
        }
        return answer
    }
}
```

```java
public class ProductOfArrayExceptSelf {
    /**
     * @param nums input array
     * @return     answer[i] = product of all elements except nums[i] (no division)
     */
    public int[] productExceptSelf(int[] nums) {
        int n = nums.length;
        int[] answer = new int[n];

        int prefix = 1;                              // left pass

        for (int i = 0; i < n; i++) {
            answer[i] = prefix;
            prefix *= nums[i];
        }

        int suffix = 1;                              // right pass

        for (int i = n - 1; i >= 0; i--) {
            answer[i] *= suffix;
            suffix *= nums[i];
        }

        return answer;
    }
}
```

```cpp
#include <vector>

class ProductOfArrayExceptSelf {
public:
    /**
     * @param nums input array
     * @return     answer[i] = product of all elements except nums[i] (no division)
     */
    std::vector<int> productExceptSelf(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<int> answer(n);

        int prefix = 1;                              // left pass

        for (int i = 0; i < n; i++) {
            answer[i] = prefix;
            prefix *= nums[i];
        }

        int suffix = 1;                              // right pass

        for (int i = n - 1; i >= 0; i--) {
            answer[i] *= suffix;
            suffix *= nums[i];
        }

        return answer;
    }
};
```

```python
def product_except_self(nums: list[int]) -> list[int]:
    """
    @param nums: input array
    @return:     answer[i] = product of all elements except nums[i] (no division)
    """
    n = len(nums)
    answer = [1] * n

    prefix = 1                                 # left pass

    for i in range(n):
        answer[i] = prefix
        prefix *= nums[i]

    suffix = 1                                 # right pass

    for i in range(n - 1, -1, -1):
        answer[i] *= suffix
        suffix *= nums[i]

    return answer
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     answer[i] = product of all elements except nums[i] (no division)
    pub fn product_except_self(nums: Vec<i32>) -> Vec<i32> {
        let n = nums.len();
        let mut answer = vec![1; n];

        let mut prefix = 1;

        for i in 0..n {
            answer[i] = prefix;
            prefix *= nums[i];
        }

        let mut suffix = 1;

        for i in (0..n).rev() {
            answer[i] *= suffix;
            suffix *= nums[i];
        }

        answer
    }
}
```

## Dry Run

**Input:** `nums = [1,2,3,4]`.

```
left pass (answer = prefix, then prefix *= nums[i]):
  i=0: answer[0]=1.    prefix=1*1=1
  i=1: answer[1]=1.    prefix=1*2=2
  i=2: answer[2]=2.    prefix=2*3=6
  i=3: answer[3]=6.    prefix=6*4=24
  answer = [1,1,2,6]

right pass (answer[i] *= suffix, then suffix *= nums[i]):
  i=3: answer[3]=6*1=6.    suffix=1*4=4
  i=2: answer[2]=2*4=8.    suffix=4*3=12
  i=1: answer[1]=1*12=12.  suffix=12*2=24
  i=0: answer[0]=1*24=24.  suffix=24*1=24
  answer = [24,12,8,6] ✓
```

At index 2, the left product of `[1, 2]` (which is `2`) multiplies the right product of `[4]` (which is `4`) to produce `8`. Zero elements require no separate branch because no division is performed.

## Complexity

**Time.** Two linear passes over the input array:

$$
T(n) = O(n)
$$

**Space.** Constant auxiliary space, excluding the returned output array:

$$
S(n) = O(1) \text{ extra}
$$

## Variants and Follow-Ups

- **Division with zero counting** (`ProductOfArrayExceptSelf.kt`): Computes `product / nums[i]` after counting zeros. It illustrates edge-case handling for division by zero, though it does not satisfy the no-division constraint.
- **2-D Prefix Sum** (`array/prefixsum/2DPrefixSumImmutable.kt`): Extends precomputed prefix aggregates to two-dimensional range queries.
- **Interview follow-up:** "Why is the no-division constraint significant?" Beyond eliminating zero-division edge cases (`[0, 1]` to `[1, 0]` and `[0, 0]` to `[0, 0]`), the prefix-suffix decomposition generalizes to any associative binary operation (such as matrix multiplication or modular arithmetic where multiplicative inverses may not exist) and avoids forming a total product that could overflow when individual outputs fit in range.
