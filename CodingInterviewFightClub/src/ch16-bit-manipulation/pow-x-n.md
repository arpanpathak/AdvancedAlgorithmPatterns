# 16.8 Pow(x, n)

> **Source:** [`src/main/kotlin/math/pow.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/pow.kt)
> **Pattern:** binary exponentiation · **Core page**

## The Problem

Implement `pow(x, n)` to compute $x^n$ (the base `x` raised to the integer power `n`) in **$O(\log |n|)$ time**. By definition, $x^0 = 1.0$, and for negative exponents $n < 0$, $x^n = (1 / x)^{|n|}$. The implementation must handle all 32-bit signed integer boundary cases, including `n = -2147483648` (`Int.MIN_VALUE`), where negating `n` directly overflows a 32-bit signed integer.

- Constraints: $-100.0 < x < 100.0$; $-2^{31} \le n \le 2^{31} - 1$; either $x \ne 0$ or $n > 0$; $-10^4 \le x^n \le 10^4$.

## Examples

**Example 1:**
- `Input:` `x = 2.0, n = 10`
- `Output:` `1024.0`
- `Explanation:` Writing the exponent `10` in binary as `1010_2 = 8 + 2` decomposes the product into $2^{10} = 2^8 \times 2^2 = 256.0 \times 4.0 = 1024.0$.

**Example 2:**
- `Input:` `x = 2.1, n = 3`
- `Output:` `9.26100`
- `Explanation:` Because $3 = 11_2 = 2 + 1$, raising `2.1` to the third power evaluates $2.1^2 \times 2.1^1 = 4.41 \times 2.1 = 9.261$.

**Example 3:**
- `Input:` `x = 2.0, n = -2`
- `Output:` `0.25`
- `Explanation:` A negative exponent inverts the base and negates the exponent: $2.0^{-2} = (1 / 2.0)^2 = 0.5^2 = 0.25$.

<figure>
<img src="../figures/ch16_pow_x_n.svg" alt="Pow(x, n) diagram"/>
</figure>

## Intuition: Binary Exponentiation

Consider `x = 2.0` and `n = 10`. Writing the exponent `10` in binary as `1010_2 = 8 + 2` splits the product into two powers of two: $2^{10} = 2^8 \cdot 2^2 = 256 \cdot 4 = 1024$. Rather than multiplying by `2` ten times, repeatedly squaring `base` produces `2^1 = 2`, `2^2 = 4`, `2^4 = 16`, and `2^8 = 256` in four steps, and multiplying into `result` only at the set bit positions of `10` (`4` and `256`) reaches `1024` in logarithmic work.

### Why the Baseline Fails

Multiplying `result` by `x` in a linear loop $|n|$ times requires $\Theta(|n|)$ floating-point multiplications. When $n = 2^{31} - 1$ (over two billion), the linear baseline performs billions of sequential multiplications and times out.

### The Mathematical Invariant

For a non-negative integer exponent $n$, let $m = \lfloor \log_2 n \rfloor$ be the index of its highest set bit and let $b_k \in \{0, 1\}$ denote bit $k$ of $n$ so that $n = \sum_{k=0}^{m} b_k 2^k$. This binary expansion decomposes $x^n$ into a product of at most $m + 1$ repeated squares of $x$:

$$
x^n \;=\; \prod_{k : b_k = 1} x^{2^k}, \qquad x^n = \begin{cases} (x^{n/2})^2 & n \text{ even} \\\\ x \cdot (x^{n/2})^2 & n \text{ odd} \end{cases}
$$

In the iterative loop, this decomposition means each iteration inspects the lowest remaining bit of `exp` (multiplying `result` by `base` when `exp` is odd), then squares `base` to $x^{2^{k+1}}$ and halves `exp` to expose bit $k + 1$, preserving the loop invariant $\text{result} \cdot \text{base}^{\text{exp}} = x^{|n|}$ until `exp` reaches 0 and `result` equals $x^{|n|}$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Each iteration halves the exponent and squares the base, preserving the invariant $\text{result} \cdot \text{base}^{\text{exp}} = x^n$. Because a 32-bit exponent has at most 31 magnitude bits, the loop completes in at most 32 iterations regardless of how large $|n|$ is.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

When `n == Int.MIN_VALUE` ($-2^{31}$), negating `n` in 32-bit signed arithmetic overflows back to $-2^{31}$ because $+2^{31}$ exceeds `Int.MAX_VALUE` ($2^{31} - 1$). Widening `n` to a 64-bit signed integer (`Long` / `i64` / `long long`) *before* testing `exponent < 0` and negating prevents infinite recursion or silent wraparound.

</div>

### Intermediate State Progression (`x = 2.0`, `n = 10`, binary `1010`)

| Bit (`k`) | `exp` (binary) | `exp % 2` | `base` ($x^{2^k}$) | Action | Updated `result` | Invariant ($\text{result} \cdot \text{base}^{\text{exp}}$) |
|-----------|----------------|-----------|--------------------|--------|------------------|------------------------------------------------------------|
| 0 | `10` (`1010`) | `0` (even) | `2.0` ($2^1$) | Square `base`, halve `exp` | `1.0` | $1 \cdot 4^5 = 1024$ |
| 1 | `5` (`101`) | `1` (odd) | `4.0` ($2^2$) | `result *= 4.0`, square `base`, halve `exp` | `4.0` | $4 \cdot 16^2 = 1024$ |
| 2 | `2` (`10`) | `0` (even) | `16.0` ($2^4$) | Square `base`, halve `exp` | `4.0` | $4 \cdot 256^1 = 1024$ |
| 3 | `1` (`1`) | `1` (odd) | `256.0` ($2^8$) | `result *= 256.0`, square `base`, halve `exp` | `1024.0` | $1024 \cdot 65536^0 = 1024$ |

<figure>
<img src="../figures/ch16_pow_x_n_trace.svg" alt="Pow(x, n) bit-driven exponentiation by squaring trace"/>
</figure>

The reference implementation provides both recursive and iterative formulations:

```kotlin
class pow {
    fun myPow(x: Double, n: Int): Double {
        fun pow(x: Double, n: Long): Double {
            if (n == 0L) return 1.0
            val half = pow(x, n / 2)
            return when (n % 2) {
                0L -> half * half          // even: square the half
                else -> x * half * half    // odd: one extra factor
            }
        }
        return if (n >= 0) pow(x, n.toLong()) else 1 / pow(x, n.toLong())
    }

    fun myPowIterative(x: Double, n: Int): Double {
        var base = x
        var exponent = n.toLong()
        var result = 1.0

        if (exponent < 0) { base = 1 / base; exponent = -exponent }

        while (exponent > 0) {
            if (exponent % 2 == 1L) result *= base   // this bit is set: multiply in base
            base *= base                             // square the base for the next bit
            exponent /= 2
        }
        return result
    }
}
```

**Preventing 32-bit overflow with `Long`:** When `n == Int.MIN_VALUE` ($-2^{31}$), negating `n` in 32-bit signed arithmetic overflows back to `Int.MIN_VALUE`, causing incorrect termination or infinite recursion. Widening `n` to 64-bit `Long` before negation avoids overflow, following the same boundary hygiene discussed in [Chapter 1](../ch01-binary-search/pattern-primer.md).

**Handling negative exponents:** By the identity $x^{-n} = (1/x)^n$, inverting the base and negating the exponent once reduces negative exponents to the non-negative case.

## Approach 1: Linear Multiplication ($O(|n|)$)

Multiplying `result` by `x` in a loop $|n|$ times is correct, but it is too slow when $|n|$ approaches $2^{31}$.

## Approach 2: Iterative Binary Exponentiation (Optimal)

```kotlin
fun myPow(x: Double, n: Int): Double {
    var base = x
    var exponent = n.toLong()          // Long: Int.MIN_VALUE safe
    var result = 1.0

    if (exponent < 0) { base = 1 / base; exponent = -exponent }

    while (exponent > 0) {
        if (exponent % 2 == 1L) result *= base
        base *= base
        exponent /= 2
    }
    return result
}
```

```java
public class Pow {
    /**
     * @param x base
     * @param n exponent (may be negative)
     * @return  x raised to n
     */
    public double myPow(double x, int n) {
        long exp = n;                              // Long: Int.MIN_VALUE safe
        if (exp < 0) { x = 1 / x; exp = -exp; }

        double result = 1.0;

        while (exp > 0) {
            if (exp % 2 == 1) result *= x;         // this bit is set
            x *= x;                                // square for the next bit
            exp /= 2;
        }

        return result;
    }
}
```

```cpp
class Pow {
public:
    /**
     * @param x base
     * @param n exponent (may be negative)
     * @return  x raised to n
     */
    double myPow(double x, int n) {
        long long exp = n;                         // Long: INT_MIN safe
        if (exp < 0) { x = 1 / x; exp = -exp; }

        double result = 1.0;

        while (exp > 0) {
            if (exp % 2 == 1) result *= x;         // this bit is set
            x *= x;                                // square for the next bit
            exp /= 2;
        }

        return result;
    }
};
```

```python
def my_pow(x: float, n: int) -> float:
    """
    @param x: base
    @param n: exponent (may be negative)
    @return:  x raised to n
    """
    if n < 0:
        x = 1 / x
        n = -n

    result = 1.0

    while n > 0:
        if n % 2 == 1:
            result *= x          # this bit is set
        x *= x                   # square for the next bit
        n //= 2

    return result
```

```rust
impl Solution {
    /// @param x base
    /// @param n exponent (may be negative)
    /// @return  x raised to n
    pub fn my_pow(x: f64, n: i32) -> f64 {
        let mut base = x;
        let mut exp = n as i64;                // i64: i32::MIN safe
        if exp < 0 {
            base = 1.0 / base;
            exp = -exp;
        }

        let mut result = 1.0;

        while exp > 0 {
            if exp % 2 == 1 {
                result *= base;                // this bit is set
            }
            base *= base;                      // square for the next bit
            exp /= 2;
        }

        result
    }
}
```

## Dry Run

**Input:** `x = 2.0`, `n = 10` (binary `1010`).

```
exp = 10, base = 2.0, result = 1.0

exp=10 (even): base = 4.0.   exp = 5
exp=5  (odd):  result = 1 * 4 = 4.  base = 16.   exp = 2
exp=2  (even): base = 256.  exp = 1
exp=1  (odd):  result = 4 * 256 = 1024.  base = 65536.  exp = 0

Output: 1024.0 ✓
```

The bit decomposition is directly visible: $10 = 8 + 2$, and `result` incorporates `base` at the set bit positions ($4 = 2^2$ and $256 = 2^8$), yielding $4 \times 256 = 1024$. For the negative case $x = 2.0, n = -2$, inverting the base gives $0.5$ and $\text{exp} = 2$, producing $0.5^2 = 0.25$.

## Complexity

**Time.** Halving the exponent on each iteration yields logarithmic time:

$$
T(n) = O(\log |n|)
$$

**Space.** Constant scalar state for the iterative version:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Reverse Bits** ([16.2](reverse-bits.md)): Processes an integer bit by bit using the same shift-and-inspect loop structure.
- **Matrix Exponentiation:** Applies identical exponentiation by squaring to square matrices, computing $n$-th terms of linear recurrences (such as Fibonacci numbers) in $O(\log n)$ matrix multiplications.
- **Interview follow-up:** "Why must the iterative algorithm check `exp % 2 == 1` before squaring `base`?" Each iteration corresponds to a specific bit $k$ of the exponent, where `base` holds $x^{2^k}$. Testing the parity first multiplies `result` by $x^{2^k}$ if bit $k$ is set, and squaring afterward prepares $x^{2^{k+1}}$ for the next bit. Reversing those two statements would multiply by $x^{2^{k+1}}$ instead of $x^{2^k}$, computing $x^{2n}$ rather than $x^n$.
