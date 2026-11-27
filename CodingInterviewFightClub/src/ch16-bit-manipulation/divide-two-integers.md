# 16.9 Divide Two Integers

> **Source:** [`src/main/kotlin/math/DivideTwoIntegers.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/DivideTwoIntegers.kt)
> **Pattern:** binary long division · **Core page**

## The Problem

Implement `divide(dividend, divisor)` to compute the integer quotient of `dividend` divided by `divisor` **without using multiplication (`*`), division (`/`), or modulo (`%`) operators**. The quotient must be **truncated toward zero**, meaning any fractional part is discarded (for example, $8.345$ truncates to $8$ and $-2.7335$ truncates to $-2$).

- Constraints: $-2^{31} \le \text{dividend}, \text{divisor} \le 2^{31} - 1$; `divisor != 0`. If the exact truncated quotient falls outside the 32-bit signed integer range $[-2^{31}, 2^{31} - 1]$ (which occurs only when `dividend = -2147483648` and `divisor = -1`), clamp and return `2147483647` ($2^{31} - 1$).

## Examples

**Example 1:**
- `Input:` `dividend = 10, divisor = 3`
- `Output:` `3`
- `Explanation:` Exact real division gives $10 / 3 = 3.\overline{3}$. Truncating toward zero discards the fractional part $0.\overline{3}$ to produce `3` (equivalently, $10 = 3 \times 3 + 1$ with remainder $1 < 3$).

**Example 2:**
- `Input:` `dividend = 7, divisor = -3`
- `Output:` `-2`
- `Explanation:` Exact real division gives $7 / (-3) = -2.\overline{3}$. Because truncation moves toward zero rather than toward $-\infty$, the fractional part is dropped to produce `-2` rather than `-3`.

**Example 3:**
- `Input:` `dividend = -2147483648, divisor = -1`
- `Output:` `2147483647`
- `Explanation:` Exact division yields $(-2^{31}) / (-1) = 2^{31} = 2147483648$, which exceeds the maximum 32-bit signed integer $2^{31} - 1 = 2147483647$. Clamping to the upper bound returns `2147483647`.

<figure>
<img src="../figures/ch16_divide_two_integers.svg" alt="Divide Two Integers diagram"/>
</figure>

## Intuition: Subtracting Doubling Multiples

Consider `dividend = 43` and `divisor = 3`. Rather than subtracting `3` fourteen separate times, double `3` repeatedly (`3 -> 6 -> 12 -> 24`, stopping before `48 > 43`) to subtract `24` (8 copies of `3`) in one step, leaving `19`. From `19`, the largest doubled multiple is `12` (4 copies), leaving `7`; from `7`, the largest doubled multiple is `6` (2 copies), leaving remainder `1 < 3`. Summing the subtracted chunk sizes gives `8 + 4 + 2 = 14` in three outer rounds instead of fourteen.

### Why the Baseline Fails

Repeatedly subtracting `|divisor|` from `|dividend|` while incrementing a counter performs $\lfloor |\text{dividend}| / |\text{divisor}| \rfloor$ iterations. When `dividend = -2147483648` and `divisor = 1`, this linear baseline executes $2^{31}$ subtractions, exceeding time limits by orders of magnitude.

### The Mathematical Invariant

Let $D = |\text{dividend}|$ be the non-negative dividend, let $d = |\text{divisor}| > 0$ be the positive divisor, let $q = \lfloor D / d \rfloor$ be the integer quotient, and let $r = D - d \cdot q$ be the remainder ($0 \le r < d$). Writing $q$ in binary as $q = \sum_{k} b_k 2^k$ (where $b_k \in \{0, 1\}$ is bit $k$ of $q$) decomposes $D$ into a sum of power-of-two multiples of $d$:

$$
D \;=\; d \cdot q + r \;=\; \sum_{k : b_k = 1} (d \cdot 2^k) + r, \qquad 0 \le r < d
$$

In the algorithm, each outer iteration discovers the highest remaining active term $d \cdot 2^k$ by left-shifting `tempDivisor` and `multiple` in lockstep until the next doubling would exceed the remaining dividend (`dividendL`), then subtracts `tempDivisor` from `dividendL` and adds `multiple` ($2^k$) into `quotient`. Because subtracting $d \cdot 2^k$ removes more than half of the remaining dividend on every outer iteration, at most $\lfloor \log_2 q \rfloor + 1 \le 31$ outer iterations execute. This binary long division is the exact additive inverse of binary exponentiation ([16.8](pow-x-n.md)).

<div class="callout keyidea">
<span class="label">Key idea</span>

Doubling the divisor via left shifts (`tempDivisor << 1`) discovers the set bits of the quotient from most significant bit to least significant bit without using `*`, `/`, or `%`. Because each outer round removes more than half of the remaining dividend, total runtime drops from $O(q)$ to $O(\log^2 q)$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Signed 32-bit division has one unique overflow case: `Int.MIN_VALUE / -1 = +2^31`, which exceeds `Int.MAX_VALUE` ($2^{31} - 1$) and must be clamped before arithmetic begins. Additionally, calling `abs(Int.MIN_VALUE)` in 32-bit signed arithmetic overflows back to `Int.MIN_VALUE`; widening both operands to 64-bit signed integers (`Long` / `i64` / `long long`) before taking absolute values eliminates both magnitude overflow and shift overflow in `tempDivisor << 1`.

</div>

### Intermediate State Progression (`dividend = 43`, `divisor = 3`)

| Outer Round | Remaining `dvd` | Inner Doubling Sequence (`tempDivisor`) | Largest Fit ($3 \cdot 2^k$) | Added `multiple` ($2^k$) | New `dvd` | Accumulated `quotient` |
|-------------|-----------------|-----------------------------------------|-----------------------------|--------------------------|-----------|------------------------|
| 1 | `43` | `3 -> 6 -> 12 -> 24` (`48 > 43`) | `24` ($3 \cdot 8$) | `8` (`1000`) | `19` | `8` (`1000`) |
| 2 | `19` | `3 -> 6 -> 12` (`24 > 19`) | `12` ($3 \cdot 4$) | `4` (`0100`) | `7` | `12` (`1100`) |
| 3 | `7` | `3 -> 6` (`12 > 7`) | `6` ($3 \cdot 2$) | `2` (`0010`) | `1` | `14` (`1110`) |
| Stop | `1 < 3` | - | - | - | `1` | `14` |

<figure>
<img src="../figures/ch16_divide_two_integers_trace.svg" alt="Divide Two Integers doubling-multiples binary long division trace"/>
</figure>

The core doubling loop translates this decomposition directly into code:

```kotlin
if (dividend == Int.MIN_VALUE && divisor == -1) return Int.MAX_VALUE   // overflow

val sign = if ((dividend < 0) xor (divisor < 0)) -1 else 1

var dividendL = Math.abs(dividend.toLong())
val divisorL = Math.abs(divisor.toLong())

var quotient = 0L

while (dividendL >= divisorL) {
    var tempDivisor = divisorL
    var multiple = 1L

    while (tempDivisor shl 1 <= dividendL) {      // double while it fits
        tempDivisor = tempDivisor shl 1
        multiple = multiple shl 1
    }

    dividendL -= tempDivisor
    quotient += multiple
}

return (sign * quotient).toInt()
```

**Overflow handling with `Long` and the `MIN / -1` guard:** Taking the absolute value of `Int.MIN_VALUE` overflows a 32-bit signed integer. Widening to 64-bit `Long` prevents overflow during magnitude conversion, and the initial check handles the sole overflow case (`-2^{31} / -1 = 2^{31}`), clamping it to `Int.MAX_VALUE`.

**Role of the inner doubling loop:** Each outer iteration removes the largest term $\text{divisor} \cdot 2^k \le \text{remainder}$. The inner loop shifts the divisor left until the next doubling would exceed the remainder, while shifting `multiple` in lockstep to record the corresponding bit $2^k$ of the quotient.

## Approach 1: Repeated Subtraction ($O(\text{quotient})$)

Subtracting the divisor repeatedly until the remainder is smaller than the divisor is straightforward, but it runs in linear time relative to the quotient value, which is $O(2^{31})$ in the worst case.

## Approach 2: Doubling Multiples (Optimal)

```kotlin
class DivideTwoIntegers {
    /**
     * @param dividend numerator
     * @param divisor  denominator (nonzero)
     * @return         truncated quotient
     */
    fun divide(dividend: Int, divisor: Int): Int {
        if (dividend == Int.MIN_VALUE && divisor == -1) return Int.MAX_VALUE

        val sign = if ((dividend < 0) xor (divisor < 0)) -1 else 1

        var dividendL = Math.abs(dividend.toLong())
        val divisorL = Math.abs(divisor.toLong())

        var quotient = 0L

        while (dividendL >= divisorL) {
            var tempDivisor = divisorL
            var multiple = 1L

            while (tempDivisor shl 1 <= dividendL) {
                tempDivisor = tempDivisor shl 1
                multiple = multiple shl 1
            }

            dividendL -= tempDivisor
            quotient += multiple
        }
        return (sign * quotient).toInt()
    }
}
```

```java
public class DivideTwoIntegers {
    /**
     * @param dividend numerator
     * @param divisor  denominator (nonzero)
     * @return         truncated quotient
     */
    public int divide(int dividend, int divisor) {
        if (dividend == Integer.MIN_VALUE && divisor == -1) return Integer.MAX_VALUE;

        int sign = (dividend < 0) ^ (divisor < 0) ? -1 : 1;

        long dvd = Math.abs((long) dividend);
        long dvs = Math.abs((long) divisor);
        long quotient = 0;

        while (dvd >= dvs) {
            long temp = dvs, multiple = 1;

            while ((temp << 1) <= dvd) {
                temp <<= 1;
                multiple <<= 1;
            }
            dvd -= temp;
            quotient += multiple;
        }

        return (int) (sign * quotient);
    }
}
```

```cpp
#include <cstdlib>
#include <climits>

class DivideTwoIntegers {
public:
    /**
     * @param dividend numerator
     * @param divisor  denominator (nonzero)
     * @return         truncated quotient
     */
    int divide(int dividend, int divisor) {
        if (dividend == INT_MIN && divisor == -1) return INT_MAX;

        int sign = (dividend < 0) ^ (divisor < 0) ? -1 : 1;

        long long dvd = std::llabs((long long)dividend);
        long long dvs = std::llabs((long long)divisor);
        long long quotient = 0;

        while (dvd >= dvs) {
            long long temp = dvs, multiple = 1;

            while ((temp << 1) <= dvd) {
                temp <<= 1;
                multiple <<= 1;
            }
            dvd -= temp;
            quotient += multiple;
        }

        return (int)(sign * quotient);
    }
};
```

```python
def divide(dividend: int, divisor: int) -> int:
    """
    @param dividend: numerator
    @param divisor:  denominator (nonzero)
    @return:         truncated quotient
    """
    if dividend == -(2**31) and divisor == -1:
        return 2**31 - 1

    sign = -1 if (dividend < 0) ^ (divisor < 0) else 1

    dvd, dvs = abs(dividend), abs(divisor)
    quotient = 0

    while dvd >= dvs:
        temp, multiple = dvs, 1

        while (temp << 1) <= dvd:
            temp <<= 1
            multiple <<= 1
        dvd -= temp
        quotient += multiple

    return sign * quotient
```

```rust
impl Solution {
    /// @param dividend numerator
    /// @param divisor  denominator (nonzero)
    /// @return         truncated quotient
    pub fn divide(dividend: i32, divisor: i32) -> i32 {
        if dividend == i32::MIN && divisor == -1 {
            return i32::MAX;
        }

        let sign = if (dividend < 0) ^ (divisor < 0) { -1 } else { 1 };
        let mut dvd = (dividend as i64).abs();
        let dvs = (divisor as i64).abs();
        let mut quotient: i64 = 0;

        while dvd >= dvs {
            let mut temp = dvs;
            let mut multiple: i64 = 1;

            while (temp << 1) <= dvd {
                temp <<= 1;
                multiple <<= 1;
            }
            dvd -= temp;
            quotient += multiple;
        }
        (sign * quotient) as i32
    }
}
```

## Dry Run

**Input:** `dividend = 10, divisor = 3`.

```
sign = +1.  dvd=10, dvs=3, quotient=0
outer: 10 >= 3:
  inner: temp=3, mult=1.  3<<1=6 <= 10 -> temp=6, mult=2.  6<<1=12 <= 10? no.
  dvd = 10-6 = 4.  quotient = 2.
outer: 4 >= 3:
  inner: temp=3, mult=1.  6 <= 4? no.
  dvd = 4-3 = 1.  quotient = 3.
outer: 1 >= 3? no.

Output: 3 ✓   (10 / 3 truncated)
```

This decomposes the dividend into binary multiples of the divisor: $10 = 6 + 3 + 1$, yielding a quotient of $2 + 1 = 3$. For the signed case `7 / -3`, the sign is $-1$ and the same magnitude procedure yields $2$, producing $-2$. The edge case `INT_MIN / -1` clamps to `INT_MAX` before arithmetic begins.

## Complexity

**Time.** Up to $O(\log |\text{dividend}|)$ outer iterations, each performing up to $O(\log |\text{dividend}|)$ doublings:

$$
T = O(\log^2 \text{dividend})
$$

**Space.** Constant scalar variables:

$$
S = O(1)
$$

## Variants and Follow-Ups

- **Pow(x, n)** ([16.8](pow-x-n.md)): The multiplicative inverse using the same binary doubling structure.
- **Interview follow-up:** "Why must the inner loop double the *divisor*, rather than the quotient?" The binary digits of the quotient are discovered from most significant to least significant by locating the largest multiple of the divisor that fits within the remaining dividend. Doubling the divisor identifies that multiple, while the synchronized power of two records the corresponding bit of the quotient.
