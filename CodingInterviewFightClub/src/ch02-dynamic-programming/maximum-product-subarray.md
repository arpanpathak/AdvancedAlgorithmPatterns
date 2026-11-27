# 2.7 Maximum Product Subarray

> **Source:** [`src/main/kotlin/dynamic_programming/MaximumProductSubarray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/MaximumProductSubarray.kt)
> **Pattern:** two-track DP (max and min) · **Core page**

## The Problem

Given an integer array `nums`, find the non-empty **contiguous subarray** with the largest **product** and return that product. Array elements may be positive, negative, or zero.

- Constraints: $1 \le n \le 2 \times 10^4$, $-10 \le \text{nums}[i] \le 10$.

## Examples

```
Example 1
Input:  nums = [2, 3, -2, 4]
Output: 6
Explanation:
  The contiguous subarray [2, 3] has product 2 * 3 = 6. Extending through -2
  makes the product negative (-12, then -48), and [4] alone gives 4 < 6.

Example 2
Input:  nums = [-2, 0, -1]
Output: 0
Explanation:
  Non-zero subarrays [-2] and [-1] have negative products, whereas [0]
  yields product 0, which is strictly larger than -1.

Example 3
Input:  nums = [-2, 3, -4]
Output: 24
Explanation:
  Taking the full subarray [-2, 3, -4] multiplies two negative values together,
  producing (-2) * 3 * (-4) = 24.
```

<figure>
<img src="../figures/ch02_maximum_product_subarray.svg" alt="Maximum Product Subarray diagram"/>
</figure>

## Intuition: Why Tracking Only the Maximum Fails

Walk left to right across `nums = [-2, 3, -4]`. At index `1` (`nums[1] = 3`), the subarray `[3]` achieves the largest product ending there (`3`), while `[-2, 3]` yields a deeply negative `-6`. One step later at index `2` (`nums[2] = -4`), multiplying that negative `-6` by `-4` flips its sign into `+24`, beating every positive prefix (`-4` and `3 * (-4) = -12`). Because a negative multiplier reverses sign and magnitude order, the most negative product ending at index `i - 1` is a latent candidate for the largest positive product at index `i`.

**Why exhaustive and single-track baselines fail.** Testing every contiguous subarray $[i, j]$ in an array of length $n$ examines $n(n + 1) / 2 = \Theta(n^2)$ windows; for $n = 2 \times 10^4$, this performs up to $2 \times 10^8$ multiplications. Attempting to compress the search with a single-track recurrence modeled directly after Kadane's algorithm, $\text{maxEnd}\sb{i} = \max(\text{nums}[i], \text{maxEnd}\sb{i-1} \cdot \text{nums}[i])$, fails whenever negative elements appear. On `nums = [-2, 3, -4]`:

- At index 1 (`x = 3`), the single-track recurrence computes $\max(3, -2 \cdot 3) = 3$.
- At index 2 (`x = -4`), it computes $\max(-4, 3 \cdot (-4)) = -4$, returning a global maximum of 3, whereas the true maximum product is **24** from `[-2, 3, -4]`.

**Optimal substructure and two-track invariant.** The omitted state is the *minimum* product of any subarray ending at index $i - 1$. Let $n$ be the length of `nums`, let $i$ be the current array index ($1 \le i < n$) with element $\text{nums}[i]$, let $\text{maxEnd}\sb{i}$ denote the maximum product of any contiguous subarray ending at index $i$, and let $\text{minEnd}\sb{i}$ denote the minimum product of any contiguous subarray ending at index $i$ (initialized with $\text{maxEnd}\sb{0} = \text{minEnd}\sb{0} = \text{nums}[0]$). Because multiplying two negative numbers yields a positive number, maintaining both extremes simultaneously restores optimal substructure:

$$
\begin{aligned}
\text{maxEnd}\sb{i} &= \max\big(nums[i],\; \text{maxEnd}\sb{i-1} \cdot nums[i],\; \text{minEnd}\sb{i-1} \cdot nums[i]\big) \\\\
\text{minEnd}\sb{i} &= \min\big(nums[i],\; \text{maxEnd}\sb{i-1} \cdot nums[i],\; \text{minEnd}\sb{i-1} \cdot nums[i]\big)
\end{aligned}
$$

At each iteration $i$, the algorithm evaluates these three candidate products from the previous step's two scalars and updates both `maxEnd` and `minEnd` simultaneously before advancing the index pointer.

<div class="callout keyidea">
<span class="label">Key idea</span>

For any fixed multiplier $x = \text{nums}[i]$ and any prior subarray product $p$ in the interval $[\text{minEnd}\sb{i-1}, \text{maxEnd}\sb{i-1}]$, the linear map $p \mapsto p \cdot x$ is monotonic (non-decreasing when $x \ge 0$, non-increasing when $x < 0$). Consequently, the extreme products attainable by extending a subarray ending at $i - 1$ are guaranteed to arise from the two interval endpoints $\text{maxEnd}\sb{i-1} \cdot x$ and $\text{minEnd}\sb{i-1} \cdot x$, together with the fresh-start candidate $x$.

</div>

At each index $i$, the three candidates correspond to three exhaustive transitions:

1. **Start a fresh subarray:** `nums[i]` alone, which resets the running streak after a zero or when prior products reduce the magnitude.
2. **Extend the maximum streak:** `maxEnd * nums[i]`, which is optimal when `nums[i]` is positive and `maxEnd > 1` (or when signs align favorably).
3. **Flip the minimum streak:** `minEnd * nums[i]`, which converts a large negative product into a large positive product when `nums[i] < 0`.

Because the optimal subarray may terminate at any index, the algorithm maintains a global running maximum `result = max(result, maxEnd)` across all positions.

**Step-by-step state progression.** On `nums = [-2, 3, -4]`, both tracks start at `nums[0] = -2`, and each iteration evaluates all three candidates before updating `maxEnd`, `minEnd`, and `result`:

| Index $i$ | `x = nums[i]` | Candidates `{x, maxEnd * x, minEnd * x}` | `maxEnd` | `minEnd` | `result` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0` | `-2` | init | `-2` | `-2` | `-2` |
| `1` | `3` | `{3, -6, -6}` | `3` | `-6` | `3` |
| `2` | `-4` | `{-4, -12, 24}` | `24` | `-12` | `24` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Both <code>newMax</code> and <code>newMin</code> must be evaluated from the <em>previous</em> <code>maxEnd</code> and <code>minEnd</code> before either variable is overwritten; updating <code>maxEnd</code> in place before computing <code>minEnd</code> corrupts the minimum track with the newly computed maximum. In addition, initializing <code>result = nums[0]</code> rather than <code>0</code> or <code>1</code> ensures that single-element negative inputs such as <code>[-2]</code> return <code>-2</code>, while zero elements reset both tracks to <code>0</code> without extra branching.

</div>

## Approach 1: Brute-Force Enumeration ($O(n^2)$)

Evaluating every contiguous subarray $[i, j]$ by updating the running product incrementally as $j$ advances takes $O(1)$ per pair and $O(n^2)$ time overall. For $n = 2 \times 10^4$, this performs up to $2 \times 10^8$ multiplications, exceeding typical time limits.

## Approach 2: Two-Track Dynamic Programming (Optimal)

```kotlin
/**
 * @param nums the integer array (may contain negatives and zeros)
 * @return     the maximum product of any contiguous non-empty subarray
 */
fun maxProduct(nums: IntArray): Int {
    if (nums.isEmpty()) return 0

    var maxEnd = nums[0]   // max product of a subarray ENDING at the current position
    var minEnd = nums[0]   // min product of a subarray ENDING at the current position
    var result = maxEnd    // global best so far

    for (i in 1 until nums.size) {
        val x = nums[i]

        // Case 1: start fresh with x. Case 2: extend the previous max. Case 3: flip the previous min.
        val newMax = maxOf(x, maxEnd * x, minEnd * x)
        val newMin = minOf(x, maxEnd * x, minEnd * x)

        maxEnd = newMax
        minEnd = newMin
        result = maxOf(result, maxEnd)
    }
    return result
}
```

```java
public class MaximumProductSubarray {
    /**
     * @param nums the integer array (may contain negatives and zeros)
     * @return     the maximum product of any contiguous non-empty subarray
     */
    public int maxProduct(int[] nums) {
        int maxEnd = nums[0], minEnd = nums[0], result = nums[0];

        for (int i = 1; i < nums.length; i++) {
            int x = nums[i];
            int newMax = Math.max(x, Math.max(maxEnd * x, minEnd * x));
            int newMin = Math.min(x, Math.min(maxEnd * x, minEnd * x));
            maxEnd = newMax;
            minEnd = newMin;
            result = Math.max(result, maxEnd);
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MaximumProductSubarray {
public:
    /**
     * @param nums the integer array (may contain negatives and zeros)
     * @return     the maximum product of any contiguous non-empty subarray
     */
    int maxProduct(const std::vector<int>& nums) {
        int maxEnd = nums[0], minEnd = nums[0], result = nums[0];

        for (int i = 1; i < (int)nums.size(); i++) {
            int x = nums[i];
            int newMax = std::max({x, maxEnd * x, minEnd * x});
            int newMin = std::min({x, maxEnd * x, minEnd * x});
            maxEnd = newMax;
            minEnd = newMin;
            result = std::max(result, maxEnd);
        }

        return result;
    }
};
```

```python
def max_product(nums: list[int]) -> int:
    """
    @param nums: the integer array (may contain negatives and zeros)
    @return:     the maximum product of any contiguous non-empty subarray
    """
    max_end = min_end = result = nums[0]

    for x in nums[1:]:
        new_max = max(x, max_end * x, min_end * x)   # start fresh / extend max / flip min
        new_min = min(x, max_end * x, min_end * x)
        max_end, min_end = new_max, new_min
        result = max(result, max_end)

    return result
```

```rust
impl Solution {
    /// @param nums the integer array (may contain negatives and zeros)
    /// @return     the maximum product of any contiguous non-empty subarray
    pub fn max_product(nums: Vec<i32>) -> i32 {
        let (mut max_end, mut min_end, mut result) = (nums[0], nums[0], nums[0]);

        for &x in &nums[1..] {
            let new_max = x.max(max_end * x).max(min_end * x);
            let new_min = x.min(max_end * x).min(min_end * x);
            max_end = new_max;
            min_end = new_min;
            result = result.max(max_end);
        }

        result
    }
}
```

> **Note on the repository file:** `MaximumProductSubarray.kt` in the source repository includes an unused scratch line (`val m = mapOf(1 to 2, 2 to 4, 5 to 6)`) left over from local experimentation. The listing above omits that dead variable while preserving the exact algorithmic logic.

## Dry Run

**Input:** `nums = [-2, 3, -4]`

```
i=0: maxEnd = -2, minEnd = -2, result = -2
i=1 (x = 3):
  newMax = max(3, -2 * 3, -2 * 3) = 3
  newMin = min(3, -6, -6) = -6
  maxEnd = 3, minEnd = -6, result = max(-2, 3) = 3
i=2 (x = -4):
  newMax = max(-4, 3 * -4, -6 * -4) = max(-4, -12, 24) = 24   (sign flip: minEnd * x)
  newMin = min(-4, -12, 24) = -12
  maxEnd = 24, minEnd = -12, result = max(3, 24) = 24
Output: 24
```

The decisive transition occurs at `i = 2`: `minEnd = -6` (the smallest product ending at index 1) multiplies with `-4` to yield `24`. A single-track recurrence retaining only `maxEnd = 3` would return `3`, missing the optimal subarray by a factor of eight.

**Input containing zero:** `nums = [-2, 0, -1]`

```
i=0: maxEnd = -2, minEnd = -2, result = -2
i=1 (x = 0):
  newMax = max(0, -2 * 0, -2 * 0) = 0   (zero resets both tracks)
  newMin = min(0, 0, 0) = 0
  maxEnd = 0, minEnd = 0, result = 0
i=2 (x = -1):
  newMax = max(-1, 0 * -1, 0 * -1) = 0  (subarray [0] beats [-1] and [0, -1])
  newMin = min(-1, 0, 0) = -1
  result remains 0
Output: 0
```

Zero handling emerges naturally from the recurrence without branching: when `x = 0`, both `maxEnd` and `minEnd` reset to 0, and subsequent elements may start fresh via the `x` term.

## Complexity

**Time.** Let $n$ be the length of `nums` and $T(n)$ be the total runtime. The algorithm makes a single linear pass with constant work per element:

$$
T(n) = O(n)
$$

Each array index $i$ is visited once, executing two three-way comparisons and two multiplications in $O(1)$ time.

**Space.** Letting $S(n)$ denote auxiliary space, only three scalar state variables (`maxEnd`, `minEnd`, `result`) plus two temporaries (`newMax`, `newMin`) are maintained:

$$
S(n) = O(1)
$$

Because step $i$ depends strictly on step $i - 1$, both running tracks are overwritten in place without allocating a DP array.

## Variants and Follow-Ups

- **Maximum Sum Subarray / Kadane's Algorithm ([`src/main/kotlin/array/dp/KadensAlgorithm.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/KadensAlgorithm.kt), `MaximumSumSubArray.kt`):** Addition is order-preserving under any additive constant $x$ ($a \le b \implies a + x \le b + x$), so only a single running maximum is needed. Multiplication by a negative number reverses inequality order ($a \le b \implies a \cdot x \ge b \cdot x$), necessitating both maximum and minimum tracks.
- **All-negative arrays:** Consider `nums = [-1, -2, -3]`. At `i = 0`, `maxEnd = minEnd = -1`. At `i = 1` (`x = -2`), the candidates are `-2` and `(-1)(-2) = 2`, giving `maxEnd = 2` (subarray `[-1, -2]`) and `minEnd = -2` (subarray `[-2]`). At `i = 2` (`x = -3`), the candidates are `-3`, `2 * (-3) = -6`, and `(-2) * (-3) = 6`, yielding `newMax = 6` (subarray `[-2, -3]`) and `result = 6`. Because `minEnd` preserves the single-element suffix `[-2]`, all-negative inputs require no special cases.
- **Proof that tracking only `maxEnd` and `minEnd` is sufficient:** Let $P_{i-1}$ be the set of all products of contiguous subarrays ending at index $i - 1$. By definition, every $p \in P_{i-1}$ satisfies $\text{minEnd}\sb{i-1} \le p \le \text{maxEnd}\sb{i-1}$. Every subarray ending at index $i$ has product either $x = \text{nums}[i]$ or $p \cdot x$ for some $p \in P_{i-1}$. Because the linear map $p \mapsto p \cdot x$ is monotonic on $[\text{minEnd}\sb{i-1}, \text{maxEnd}\sb{i-1}]$ (non-decreasing if $x \ge 0$, non-increasing if $x < 0$), its extreme values over $P_{i-1}$ are guaranteed to be achieved at the endpoints $\text{minEnd}\sb{i-1} \cdot x$ and $\text{maxEnd}\sb{i-1} \cdot x$. Consequently, no intermediate product in $P_{i-1}$ can ever produce a strictly larger maximum or strictly smaller minimum at index $i$.
