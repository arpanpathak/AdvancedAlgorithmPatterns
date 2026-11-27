# 3.39 Sign Of The Product Of An Array

> **Source:** [`src/main/kotlin/array/SignOfTheProductOfAnArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/SignOfTheProductOfAnArray.kt)
> **Pattern:** sign counting · **Core page**

## The Problem

Given an integer array `nums`, return the sign of the product of all elements in `nums`: `1` if the product is positive, `-1` if it is negative, and `0` if it is zero, without computing the numerical product directly.

- Constraints: $1 \le n \le 1000$.

## Examples

```
Example 1
Input:  nums = [-1, -2, -3, -4, 3, 2, 1]
Output: 1
Explanation: No element is 0, and there are 4 negative elements (-1, -2, -3, -4).
  Because 4 is even, the product (144) is positive, so the sign is 1.

Example 2
Input:  nums = [1, 5, 0, 2, -3]
Output: 0
Explanation: Element nums[2] is 0, which forces the entire product to 0 regardless
  of the remaining elements.

Example 3
Input:  nums = [-1, 1, -1, 1, -1]
Output: -1
Explanation: No element is 0, and there are 3 negative elements (an odd count),
  so the product (-1) is negative and the sign is -1.
```

<figure>
<img src="../figures/ch03_sign_of_the_product_of_an_array.svg" alt="Sign Of The Product Of An Array diagram"/>
</figure>

## Intuition: Parity of Negative Factors and Zero Annihilation

Consider `nums = [-1, -2, -3, -4, 3, 2, 1]`. Determining the sign of the product requires no multiplication at all: the positive values (`3, 2, 1`) leave any running sign unchanged, while the four negative values (`-1, -2, -3, -4`) cancel in pairs to yield a positive sign (`1`). In the second example, `nums = [1, 5, 0, 2, -3]`, encountering `0` at index `2` immediately forces the entire product to `0`, regardless of what precedes or follows it.

A direct baseline that multiplies all $n$ elements into an integer accumulator and inspects the final product fails rapidly due to fixed-width arithmetic overflow: with $n \le 1000$ and element magnitudes up to $100$, the product can reach $100^{1000} = 10^{2000}$, exceeding both 32-bit signed integers ($\approx 2.1 \times 10^9$) and 64-bit signed integers ($\approx 9.2 \times 10^{18}$). Once overflow wraps the two's-complement bit pattern, the sign bit becomes arbitrary and produces wrong answers. Using arbitrary-precision `BigInteger` avoids overflow, but degrades time and memory complexity because intermediate products grow to thousands of digits.

Because the task asks for the sign of the product rather than its magnitude, let $x_i$ denote element `nums[i]` at index $i$ ($0 \le i < n$) and let $\operatorname{sgn}(x) \in \{-1, 0, 1\}$ denote the sign of an integer $x$. Over the integers, the sign function is a multiplicative homomorphism:

$$
\operatorname{sgn}\!\left(\prod_{i=0}^{n-1} x_i\right) = \prod_{i=0}^{n-1} \operatorname{sgn}(x_i)
$$

In the single-pass scan, this factorization replaces multiplication with two constant-time checks per element: returning `0` immediately upon encountering `0`, and incrementing `negativeCount` upon encountering a negative value while ignoring positive values.

Algebraically, `0` is an absorbing element (any factor equal to `0` forces the product to `0`), positive factors contribute the multiplicative identity $+1$, and each negative factor multiplies the sign by $-1$. Therefore, when no element is zero, the sign of the product is `+1` if the count of negative elements is even, and `-1` if that count is odd:

```kotlin
var negativeCount = 0
nums.forEach {
    if (it == 0) return 0
    if (it < 0) negativeCount++
}
return when {
    negativeCount % 2 == 0 -> 1
    else -> -1
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Because $\operatorname{sgn}(\prod x_i) = \prod \operatorname{sgn}(x_i)$, the product's sign depends exclusively on whether any element equals <code>0</code> and on the parity of the count of negative elements, eliminating multiplication and overflow altogether.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Checking for <code>0</code> before inspecting or returning a parity result is mandatory: an array containing both negative values and a <code>0</code> (such as <code>[-1, 0, -2]</code>) must return <code>0</code>, not <code>1</code>. Conversely, an array of all positive integers leaves <code>negativeCount == 0</code>, and because <code>0 % 2 == 0</code>, the parity rule returns <code>1</code>.

</div>

Tracing the counter on `nums = [-1, -2, -3, -4, 3, 2, 1]` illustrates how only negative elements mutate state while magnitudes are discarded:

| Index | `nums[i]` | Classification | Action | `negativeCount` after |
| :---: | :---: | :---: | :--- | :---: |
| `0` | `-1` | negative | increment counter | `1` |
| `1` | `-2` | negative | increment counter | `2` |
| `2` | `-3` | negative | increment counter | `3` |
| `3` | `-4` | negative | increment counter | `4` |
| `4` | `3` | positive | ignore | `4` |
| `5` | `2` | positive | ignore | `4` |
| `6` | `1` | positive | ignore | `4` |

After the scan finishes with no zero encountered, `negativeCount = 4` is even (`4 % 2 == 0`), so the function returns `1`.

## Approach 1: Sign Counting (Reference Implementation, Optimal)

```kotlin
class SignOfTheProductOfAnArray {
    /**
     * @param nums input array
     * @return     sign of the product (1, -1, 0)
     */
    fun arraySign(nums: IntArray): Int {
        var negativeCount = 0

        nums.forEach {
            if (it == 0) return 0
            if (it < 0) negativeCount++
        }

        return when {
            negativeCount % 2 == 0 -> 1
            else -> -1
        }
    }
}
```

```java
public class SignOfTheProductOfAnArray {
    /**
     * @param nums input array
     * @return     sign of the product (1, -1, 0)
     */
    public int arraySign(int[] nums) {
        int negatives = 0;

        for (int num : nums) {
            if (num == 0) return 0;
            if (num < 0) negatives++;
        }

        return negatives % 2 == 0 ? 1 : -1;
    }
}
```

```cpp
#include <vector>

class SignOfTheProductOfAnArray {
public:
    /**
     * @param nums input array
     * @return     sign of the product (1, -1, 0)
     */
    int arraySign(std::vector<int>& nums) {
        int negatives = 0;

        for (int num : nums) {
            if (num == 0) return 0;
            if (num < 0) negatives++;
        }

        return negatives % 2 == 0 ? 1 : -1;
    }
};
```

```python
def array_sign(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     sign of the product (1, -1, 0)
    """
    negatives = 0

    for num in nums:
        if num == 0:
            return 0
        if num < 0:
            negatives += 1

    return 1 if negatives % 2 == 0 else -1
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     sign of the product (1, -1, 0)
    pub fn array_sign(nums: Vec<i32>) -> i32 {
        let negatives = nums.iter().filter(|&&n| n < 0).count();
        if nums.contains(&0) { 0 } else if negatives % 2 == 0 { 1 } else { -1 }
    }
}
```

## Algorithmic Analysis

```kotlin
var negativeCount = 0
nums.forEach {
    if (it == 0) return 0
    if (it < 0) negativeCount++
}
return when {
    negativeCount % 2 == 0 -> 1
    else -> -1
}
```

Computing the sign without evaluating the product relies on two algebraic properties of integer multiplication: zero acts as an absorbing element (any factor equal to `0` forces the total product to `0`), and each negative factor multiplies the running sign by $-1$. Positive integers contribute a multiplicative identity of $+1$ to the sign and therefore have no effect on the result.

In the implementation above, the condition `if (it == 0) return 0` acts as an immediate early exit. As soon as a zero is encountered, no remaining element can alter the outcome, so traversal terminates immediately. (In Kotlin, because `forEach` is an inline higher-order function, a non-local `return 0` exits the enclosing `arraySign` function directly.) For non-zero elements, `if (it < 0) negativeCount++` counts sign inversions while ignoring positive values. After the scan completes without encountering zero, the parity test `negativeCount % 2 == 0` determines whether the negative factors cancel in pairs (yielding `1`) or leave an unpaired negative sign (yielding `-1`).

Avoiding direct multiplication is essential for numerical safety: even a small array of integers can exceed 32-bit and 64-bit signed integer limits when multiplied together, causing silent arithmetic overflow and an incorrect sign. Counting negative factors requires only a single integer counter bounded by $n \le 1000$, eliminating overflow entirely. For `nums = [-1, -2, -3, -4, 3, 2, 1]`, the scan counts four negative elements and zero zeroes, so `4 % 2 == 0` produces `1`, matching the positive product `144`.

## Dry Run

**Input:** `nums = [-1, -2, -3, -4, 3, 2, 1]`.

```
Initialize sign = 1

i   nums[i]   action                    sign
0      -1     negative -> flip sign      -1
1      -2     negative -> flip sign      +1
2      -3     negative -> flip sign      -1
3      -4     negative -> flip sign      +1
4       3     positive -> unchanged      +1
5       2     positive -> unchanged      +1
6       1     positive -> unchanged      +1

Loop ends with no zeros encountered. Return sign = 1.
```

## Complexity

**Time.** The algorithm inspects each element at most once, terminating early if a zero is found:

$$
T(n) = O(n)
$$

**Space.** Only a single integer counter is maintained:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why avoid multiplying the elements directly?" Multiplying up to 1000 integers rapidly overflows both 32-bit and 64-bit signed integer representations, corrupting the sign bit. Tracking zero presence and the parity of negative elements determines the exact sign in $O(n)$ time and $O(1)$ space without arbitrary-precision arithmetic.
