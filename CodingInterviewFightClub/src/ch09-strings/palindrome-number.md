# 9.29 Palindrome Number

> **Source**: [`src/main/kotlin/numbers/PalindromeNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/numbers/PalindromeNumber.kt)
> **Pattern**: reverse-half comparison · **Core page**

## The Problem

Given a 32-bit signed integer `x`, return `true` if `x` is a **palindrome** and `false` otherwise. An integer is a palindrome when its base-10 decimal representation (including any leading `'-'` sign for negative numbers) reads identically from left to right and from right to left. In particular, all negative integers fail because the leading `'-'` sign cannot match a trailing digit.

- Constraints: $-2^{31} \le x \le 2^{31} - 1$ (32-bit signed integer).

## Examples

```
Input:  x = 121
Output: true
Explanation: Reading 121 from left to right gives "121" and from right to left also gives "121".
```

```
Input:  x = -121
Output: false
Explanation: From left to right it reads "-121"; from right to left it reads "121-".
             Negative integers are never palindromes.
```

```
Input:  x = 10
Output: false
Explanation: From right to left 10 reads "01", which differs from "10".
             Any positive integer ending in 0 cannot be a palindrome because no non-zero integer starts with 0.
```

<figure>
<img src="../figures/ch09_palindrome_number.svg" alt="Palindrome Number diagram"/>
</figure>

## Intuition: Reconstruct the Reverse and Compare

Instead of converting `x` to a string or reversing all of its digits, peel digits off the right end of `num` and append them onto `revertedNumber` until `revertedNumber` catches up to `num`. For `x = 1221`, peeling `'1'` then `'2'` leaves `num = 12` and `revertedNumber = 12`, which match directly. For `x = 121`, peeling `'1'` then `'2'` leaves `num = 1` and `revertedNumber = 12`; dropping the shared middle digit `'2'` via `revertedNumber / 10` leaves `1 == 1`, confirming a palindrome. Negative numbers like `-121` and nonzero multiples of `10` like `10` are rejected immediately because a leading minus sign or a missing leading zero breaks symmetry.

### Why String Conversion and Full Reversal Fall Short

Converting `x` into a decimal string and checking symmetry with two pointers allocates $O(\log_{10} x)$ auxiliary buffer memory, failing the $O(1)$ space target. An arithmetic baseline avoids string allocation by extracting digits from least significant to most significant and reconstructing the full reversed integer:

```kotlin
var (reduced, sum) = listOf(x, 0, 1)

while (reduced > 0) {
    sum = sum * 10 + reduced % 10
    reduced /= 10
}
return sum == x
```

However, full digit reversal risks 32-bit signed integer overflow. For $x = 2{,}147{,}483{,}647$, the full decimal reversal is $7{,}463{,}847{,}412 > 2^{31} - 1$, which overflows a 32-bit signed integer (causing wraparound in Java and Kotlin and undefined behavior in C++).

### Half-Reversal Midpoint Invariant

Let $x \ge 0$ have $k$ decimal digits and no trailing zero (with $x = 0$ handled separately). Then $x$ is a palindrome if and only if its $\lfloor k/2 \rfloor$ most-significant digits match the reversal of its $\lfloor k/2 \rfloor$ least-significant digits. In the loop, each iteration transfers the rightmost digit `num % 10` into `revertedNumber` via `revertedNumber = revertedNumber * 10 + num % 10` and shrinks `num` via `num /= 10`, preserving the invariant that `num` followed by the reverse of `revertedNumber` reconstructs $x$. Because `num` loses a digit while `revertedNumber` gains a digit on every step, the loop condition `num > revertedNumber` terminates at the midpoint after $\lceil k/2 \rceil$ iterations. For any 32-bit integer ($k \le 10$), `revertedNumber` accumulates at most $5$ digits (bounded by $99{,}999 \ll 2^{31} - 1$), eliminating overflow.

<div class="callout keyidea">
<span class="label">Key idea</span>

Reversing only the lower half of the digits until `num <= revertedNumber` tests palindromicity in $O(\log_{10} x)$ time and $O(1)$ space without 32-bit overflow: even-length palindromes satisfy `num == revertedNumber`, and odd-length palindromes satisfy `num == revertedNumber / 10`.

</div>

<div class="callout warn">
<span class="label">Pitfall</span>

Nonzero multiples of $10$ (such as `10`, `120`, or `1000`) violate the midpoint check if they enter the loop. For `x = 10`, two iterations yield `num = 0` and `revertedNumber = 1`, causing `num == revertedNumber / 10` (`0 == 0`) to return a false positive. Rejecting `x < 0 || (x % 10 == 0 && x != 0)` upfront prevents this defect while keeping `x = 0` valid.

</div>

### Step-by-Step State Progression

Tracing `x = 12321` (odd digit count) under the half-reversal loop:

| Step | `num` (before) | Extracted Digit (`num % 10`) | `revertedNumber` (after) | `num` (after) | `num > revertedNumber` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `12321` | `-` | `0` | `12321` | `true` |
| 1 | `12321` | `1` | `1` | `1232` | `true` |
| 2 | `1232` | `2` | `12` | `123` | `true` |
| 3 | `123` | `3` | `123` | `12` | `false` (stop) |

At termination, `num == revertedNumber` (`12 == 123`) is `false`, while `num == revertedNumber / 10` (`12 == 12`) is `true`, confirming that `12321` is a palindrome.

## Approach 1: Full Reverse (Reference Baseline)

Reversing all digits of `x` into a second integer checks palindromicity directly, but reversing a valid 32-bit integer (such as `2147483647`, whose reverse is `7463847412`) can overflow a 32-bit signed type.

## Approach 2: Half Reverse (Optimal, Overflow-Free)

Reverse only the lower half of the digits until `reversed >= x`, then compare `x == reversed || x == reversed / 10`.

```kotlin
class PalindromeNumber {
    /**
     * @param x input integer
     * @return  true iff palindrome
     */
    fun isPalindrome(x: Int): Boolean {
        if (x < 0 || (x % 10 == 0 && x != 0)) return false

        var revertedNumber = 0
        var num = x

        while (num > revertedNumber) {
            revertedNumber = revertedNumber * 10 + num % 10
            num /= 10
        }
        return num == revertedNumber || num == revertedNumber / 10
    }
}
```

```java
public class PalindromeNumber {
    /**
     * @param x input integer
     * @return  true iff palindrome
     */
    public boolean isPalindrome(int x) {
        if (x < 0 || (x % 10 == 0 && x != 0)) return false;

        int reversed = 0;

        while (x > reversed) {
            reversed = reversed * 10 + x % 10;
            x /= 10;
        }

        return x == reversed || x == reversed / 10;
    }
}
```

```cpp
class PalindromeNumber {
public:
    /**
     * @param x input integer
     * @return  true iff palindrome
     */
    bool isPalindrome(int x) {
        if (x < 0 || (x % 10 == 0 && x != 0)) return false;

        int reversed = 0;

        while (x > reversed) {
            reversed = reversed * 10 + x % 10;
            x /= 10;
        }

        return x == reversed || x == reversed / 10;
    }
};
```

```python
def is_palindrome(x: int) -> bool:
    """
    @param x: input integer
    @return:  true iff palindrome
    """
    if x < 0 or (x % 10 == 0 and x != 0):
        return False

    reversed_num = 0

    while x > reversed_num:
        reversed_num = reversed_num * 10 + x % 10
        x //= 10

    return x == reversed_num or x == reversed_num // 10
```

```rust
impl Solution {
    /// @param x input integer
    /// @return  true iff palindrome
    pub fn is_palindrome(x: i32) -> bool {
        if x < 0 || (x % 10 == 0 && x != 0) {
            return false;
        }

        let mut reversed = 0;
        let mut num = x;

        while num > reversed {
            reversed = reversed * 10 + num % 10;
            num /= 10;
        }
        num == reversed || num == reversed / 10
    }
}
```

## Code Walkthrough

```kotlin
if (x < 0 || (x % 10 == 0 && x != 0)) return false
var revertedNumber = 0
var num = x
while (num > revertedNumber) {
    revertedNumber = revertedNumber * 10 + num % 10
    num /= 10
}
return num == revertedNumber || num == revertedNumber / 10
```

The algorithm transfers digits from the right end of `x` into `revertedNumber`, stopping once half of the digits have been processed. If `x` is a palindrome, the reversed right half matches the remaining left half.

- **Boundary guards.** Any negative integer (`x < 0`) cannot be a palindrome because the leading minus sign has no symmetric counterpart. Any nonzero integer ending in zero (`x % 10 == 0 && x != 0`, such as `10` or `100`) also fails, because a matching leading zero does not occur in canonical decimal notation.
- **Midpoint termination.** The loop condition `num > revertedNumber` detects the midpoint. Each iteration shifts `revertedNumber` left by one decimal place and appends `num % 10`, while `num /= 10` removes that digit from `num`. Once `revertedNumber >= num`, at least half of the digits have been reversed.
- **Even and odd digit counts.** For an even-length palindrome such as `x = 1221`, the loop terminates with `num = 12` and `revertedNumber = 12`, satisfying `num == revertedNumber`. For an odd-length palindrome such as `x = 121`, the middle digit `1` enters `revertedNumber` (`num = 1`, `revertedNumber = 12`); integer division `revertedNumber / 10` discards this central digit, and `num == revertedNumber / 10` evaluates to `true`.
- **Overflow avoidance.** Reversing the entire number can exceed the 32-bit signed limit (`x = 2147483647` reverses to `7463847412`). Stopping at the midpoint keeps `revertedNumber` bounded within 32-bit range.

Trace for `x = 121`: `num = 121, rev = 0` -> `121 > 0`: `rev = 1, num = 12` -> `12 > 1`: `rev = 12, num = 1` -> `1 > 12` is false -> `num == rev / 10` (`1 == 1`) -> `true`.

## Dry Run

**Input:** `x = 121`.

```
reversed=0, num=121.  num > rev: rev=1, num=12.  12 > 1: rev=12, num=1.  1 > 12? no.
num == reversed / 10? 1 == 1 -> true ✓
Input: x = 10: x % 10 == 0 && x != 0 -> false ✓
```

## Complexity

Let $k = \lfloor \log_{10} x \rfloor + 1$ be the number of decimal digits in $x > 0$.

**Time.** The loop divides `num` by $10$ on each step and stops at the midpoint after $\lceil k / 2 \rceil$ iterations:

$$
T = O(\log x)
$$

**Space.** Only a fixed number of scalar integer variables (`num`, `revertedNumber`) are allocated:

$$
S = O(1)
$$

## Variants and Follow-Ups

- **Reverse Integer** ([3.26](../ch03-arrays/reverse-integer.md)): full digit reversal with explicit overflow checks.
- **Interview follow-up:** *Why reverse only half of the digits?* Reversing the full integer risks 32-bit signed overflow. Stopping at the midpoint eliminates overflow, while the `num == reversed / 10` branch handles odd-length inputs.
