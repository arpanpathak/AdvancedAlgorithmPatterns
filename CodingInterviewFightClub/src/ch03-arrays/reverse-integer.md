# 3.26 Reverse Integer

> **Source:** [`src/main/kotlin/math/ReverseInteger.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/ReverseInteger.kt)
> **Pattern:** digit extraction with overflow pre-check · **Core page**

## The Problem

Given a signed 32-bit integer `x`, return the integer formed by reversing its decimal digits. If the reversed value lies outside the signed 32-bit range $[-2^{31}, 2^{31} - 1]$, return `0`.

- Constraints: $-2^{31} \le x \le 2^{31} - 1$.

## Examples

```
Example 1
Input:  x = 123
Output: 321
Explanation: Reversing the decimal digits of 123 produces 321, which fits inside [-2^31, 2^31 - 1].

Example 2
Input:  x = -123
Output: -321
Explanation: Reversing the digits while preserving the negative sign yields -321.

Example 3
Input:  x = 120
Output: 21
Explanation: Reversing the digits produces 021, and dropping the leading zero gives 21.

Example 4
Input:  x = 1534236469
Output: 0
Explanation: Reversing the digits yields 9646324351, which exceeds 2^31 - 1 = 2147483647,
  so the function returns 0 on 32-bit signed overflow.
```

<figure>
<img src="../figures/ch03_reverse_integer.svg" alt="Reverse Integer diagram"/>
</figure>

## Intuition: Digit Extraction with Overflow Pre-Check

Take `x = 123`. Peeling off the trailing decimal digit via `123 % 10 = 3` and dropping it via `123 / 10 = 12` lets an accumulator build the reversal one place at a time: starting from `reversed = 0`, pushing `3` yields `3`; peeling `2` from `12` and shifting gives `3 * 10 + 2 = 32`; peeling `1` gives `32 * 10 + 1 = 321`. On `x = 120`, peeling the trailing `0` first leaves the accumulator at `0 * 10 + 0 = 0`, so leading zeroes disappear naturally and the final value is `21`. On `x = 1534236469`, the first nine digits assemble `964632435`; before appending the tenth digit `1`, multiplying `964632435` by `10` would exceed the signed 32-bit ceiling `2147483647`, so the loop exits early and returns `0`.

Converting the integer into a character string, reversing the characters, and parsing the result back into an integer allocates heap memory for string buffers and relies on exception handling or string-length heuristics to detect 32-bit range violations. Operating directly on base-10 place values eliminates heap allocation and exposes the exact arithmetic boundary at which overflow occurs.

Every non-negative remaining magnitude $m$ (initialized to $|x|$) decomposes into its least significant decimal digit $d = m \bmod 10$ and its remaining prefix $\lfloor m / 10 \rfloor$. On each step, popping $d$ from `num` and pushing it onto the accumulator via `reversed = reversed * 10 + d` shifts all previously collected digits one base-10 place to the left and truncates `num` by one digit, completing in $O(\log_{10} |x|)$ iterations.

The central algorithmic obstacle is signed 32-bit overflow. The valid signed 32-bit range is $[-2^{31}, 2^{31} - 1] = [-2147483648, 2147483647]$. Executing `reversed * 10 + d` directly in 32-bit arithmetic can wrap around before the result is tested. Rearranging the overflow condition for the next digit $d$ against the maximum value $\text{Int.MAX\_VALUE} = 2^{31} - 1$ yields the equivalent pre-check:

$$
\text{reversed} \cdot 10 + d > \text{Int.MAX\_VALUE} \iff \text{reversed} > \left\lfloor \frac{\text{Int.MAX\_VALUE} - d}{10} \right\rfloor
$$

Evaluating this guard before multiplying immediately terminates the loop and returns `0` whenever the next base-10 shift would cross `2147483647`, while keeping `Int.MAX_VALUE - d` and all intermediate values safely inside 32-bit bounds. This is the same overflow guard used in [9.14](../ch09-strings/string-to-integer-atoi.md).

```kotlin
var reversed: Long = 0
val sign = if (x < 0) -1 else 1
var num: Long = abs(x.toLong())

while (num != 0L) {
    if (reversed > (Int.MAX_VALUE - num % 10) / 10) {
        return 0
    }
    reversed = reversed * 10L + num % 10
    num = num / 10
}
return (sign * reversed.toInt())
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Rearranging the overflow condition into <code>reversed &gt; (Int.MAX_VALUE - digit) / 10</code> tests whether the next base-10 shift will breach $2^{31} - 1$ before executing the multiplication, ensuring every accepted update remains strictly within signed 32-bit bounds.

</div>

**Widening to 64-bit for magnitude extraction.** In two's-complement 32-bit arithmetic, `Int.MIN_VALUE` equals $-2^{31}$, whose mathematical absolute value $2^{31}$ exceeds `Int.MAX_VALUE` ($2^{31} - 1$) and overflows `abs(Int.MIN_VALUE)` back to $-2^{31}$. Casting `x` to `Long` prior to calling `abs` avoids that sign-conversion overflow, while the pre-check guarantees that the accumulated reversal remains within the signed 32-bit boundary.

<div class="callout warn">
<span class="label">Boundary Condition</span>

The negative extreme <code>x = -2147483648</code> has reversed magnitude <code>8463847412</code>, which exceeds $2^{31}$ and must return <code>0</code>. More generally, any 10-digit input whose reversed magnitude exceeds <code>2147483647</code> triggers the pre-check on its final digit. Notice that a 10-digit signed 32-bit integer begins with at most <code>2</code>, so its reversed value can end in at most <code>2</code> and can never equal <code>2147483648</code>; therefore, checking against <code>Int.MAX_VALUE</code> is exact for both positive and negative inputs.

</div>

Tracing the accumulator on `x = 1534236469` demonstrates how the pre-check intercepts overflow right before the tenth digit is appended:

| Iteration | `num` before | Extracted `digit` | `reversed` before | Limit `(2147483647 - digit) / 10` | `reversed` after |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `1` | `1534236469` | `9` | `0` | `214748363` | `9` |
| `2` | `153423646` | `6` | `9` | `214748364` | `96` |
| `3` | `15342364` | `4` | `96` | `214748364` | `964` |
| `4` | `1534236` | `6` | `964` | `214748364` | `9646` |
| `5` | `153423` | `3` | `9646` | `214748364` | `96463` |
| `6` | `15342` | `2` | `96463` | `214748364` | `964632` |
| `7` | `1534` | `4` | `964632` | `214748364` | `9646324` |
| `8` | `153` | `3` | `9646324` | `214748364` | `96463243` |
| `9` | `15` | `5` | `96463243` | `214748364` | `964632435` |
| `10` | `1` | `1` | `964632435` | `214748364` | `964632435 > 214748364` -> return `0` |

At iteration `10`, `reversed` (`964632435`) exceeds the pre-check threshold (`214748364`), so the algorithm terminates and returns `0` before any 32-bit overflow can occur.

## Approach 1: String Reversal and Parsing

Converting the integer to a string, reversing the characters, and parsing the result back into an integer allocates extra heap memory and fails on overflow unless wrapped in exception handling or 64-bit range checks.

## Approach 2: Pre-Checked Digit Accumulation (Reference Implementation, Optimal)

```kotlin
class ReverseInteger {
    /**
     * @param x input integer
     * @return  reversed digits, or 0 on overflow
     */
    fun reverse(x: Int): Int {
        var reversed: Long = 0
        val sign = if (x < 0) -1 else 1
        var num: Long = abs(x.toLong())

        while (num != 0L) {
            if (reversed > (Int.MAX_VALUE - num % 10) / 10) {
                return 0
            }
            reversed = reversed * 10L + num % 10
            num = num / 10
        }
        return (sign * reversed.toInt())
    }
}
```

```java
public class ReverseInteger {
    /**
     * @param x input integer
     * @return  reversed digits, or 0 on overflow
     */
    public int reverse(int x) {
        long reversed = 0;

        while (x != 0) {
            reversed = reversed * 10 + x % 10;
            x /= 10;

            if (reversed > Integer.MAX_VALUE || reversed < Integer.MIN_VALUE) return 0;
        }

        return (int) reversed;
    }
}
```

```cpp
#include <climits>

class ReverseInteger {
public:
    /**
     * @param x input integer
     * @return  reversed digits, or 0 on overflow
     */
    int reverse(int x) {
        long reversed = 0;

        while (x != 0) {
            reversed = reversed * 10 + x % 10;
            x /= 10;

            if (reversed > INT_MAX || reversed < INT_MIN) return 0;
        }

        return (int) reversed;
    }
};
```

```python
def reverse(x: int) -> int:
    """
    @param x: input integer
    @return:  reversed digits, or 0 on overflow
    """
    sign = -1 if x < 0 else 1
    num = abs(x)
    reversed_num = 0

    while num:
        reversed_num = reversed_num * 10 + num % 10
        num //= 10

    result = sign * reversed_num
    return result if -(2**31) <= result < 2**31 else 0
```

```rust
impl Solution {
    /// @param x input integer
    /// @return  reversed digits, or 0 on overflow
    pub fn reverse(x: i32) -> i32 {
        let sign = if x < 0 { -1 } else { 1 };
        let mut num = (x as i64).abs();
        let mut reversed: i64 = 0;

        while num != 0 {
            reversed = reversed * 10 + num % 10;
            num /= 10;
        }

        reversed *= sign;
        if reversed < i32::MIN as i64 || reversed > i32::MAX as i64 { 0 } else { reversed as i32 }
    }
}
```

## Dry Run

**Input:** `x = 1534236469`.

```
digits reversed: 9646324351 > Int.MAX (2147483647) -> the pre-check fires -> 0 ✓
Input: -123: num=123.  reversed: 3 -> 32 -> 321.  sign -1 -> -321 ✓
```

## Complexity

**Time.** For an input integer `x`, each loop iteration divides `num` by `10`, so the loop executes once per base-10 digit (at most 10 iterations for signed 32-bit integers):

$$
T = O(\log x)
$$

Each iteration performs one modulo, one division, one comparison, and one multiply-add update.

**Space.** Only constant scalar variables (`reversed`, `sign`, and `num`) are maintained:

$$
S = O(1)
$$

No string buffer or auxiliary array is allocated.

## Variants and Follow-Ups

- **String To Integer (atoi)** ([9.14](../ch09-strings/string-to-integer-atoi.md)): applies the same pre-multiplication overflow guard during decimal string parsing.
- **Interview follow-up:** "Why check for overflow before multiplying by 10?" Computing `reversed * 10 + digit` directly in 32-bit arithmetic wraps around or triggers undefined behavior before the result can be inspected. Comparing `reversed` against `(Int.MAX_VALUE - digit) / 10` beforehand detects every out-of-range state while all intermediate quantities remain strictly within bounds.
