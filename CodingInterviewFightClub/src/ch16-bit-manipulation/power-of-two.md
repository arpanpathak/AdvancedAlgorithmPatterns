# 16.13 Power Of Two

> **Source**: [`src/main/kotlin/math/PowerOfTwo.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/PowerOfTwo.kt)
> **Pattern**: single-bit test · **Core page**

## The Problem

Given a 32-bit signed integer `n`, return `true` if `n` is a **power of two** and `false` otherwise. An integer `n` is a power of two if and only if there exists a non-negative integer $k \ge 0$ such that $n = 2^k$ (for example, $1 = 2^0$, $2 = 2^1$, $4 = 2^2$, $16 = 2^4$). Zero and all negative integers (including $-2^{31}$) are never powers of two and must return `false`.

- Constraints: $-2^{31} \le n \le 2^{31} - 1$.

## Examples

**Example 1:**
- `Input:` `n = 16`
- `Output:` `true`
- `Explanation:` Because $16 = 2^4$, its binary representation is `10000_2` (a single set bit at position 4). Evaluating `16 > 0` and `16 & 15 = 10000_2 & 01111_2 = 0` confirms that `16` is a power of two.

**Example 2:**
- `Input:` `n = 1`
- `Output:` `true`
- `Explanation:` Because $1 = 2^0$, its binary representation `1_2` contains a single set bit at position 0. Both `1 > 0` and `1 & 0 = 0` hold, so the output is `true`.

**Example 3:**
- `Input:` `n = 3`
- `Output:` `false`
- `Explanation:` The integer `3` lies strictly between $2^1 = 2$ and $2^2 = 4$, and its binary representation `11_2` has two set bits (`3 & 2 = 11_2 & 10_2 = 10_2 = 2 != 0`), so no integer $k$ satisfies $2^k = 3$.

<figure>
<img src="../figures/ch16_power_of_two.svg" alt="Power Of Two diagram"/>
</figure>

## Intuition: Testing for a Single Set Bit

Compare `n = 16` (`10000_2`) with `n = 12` (`1100_2`). Subtracting 1 from `16` borrows across all four trailing zeros to turn `10000_2` into `01111_2` (`15`), which shares no `1`-bits with `16`, so `16 & 15 = 0`. Subtracting 1 from `12` (`1100_2`) stops borrowing at bit 2 to produce `1011_2` (`11`), leaving bit 3 untouched, so `12 & 11 = 1000_2` (`8`, nonzero). Only a number with a single set bit collapses to zero after clearing its lowest `1`.

### Why the Baseline Fails

Repeatedly dividing `n` by 2 while `n > 1` and `n % 2 == 0` requires up to $\lfloor \log_2 n \rfloor$ loop iterations and modulo divisions. Because fixed-width binary integers already encode powers of two directly in their bit layout, an $O(\log n)$ loop is unnecessary when a single constant-time bitwise identity answers the predicate in one CPU cycle.

### The Mathematical Invariant

A positive integer $n$ equals $2^k$ for some non-negative integer bit index $k \ge 0$ if and only if its binary representation contains **exactly one set bit** (at position $k$). By Brian Kernighan's identity ([16.1](number-of-1-bits.md)), `n & (n - 1)` clears the lowest set bit of `n` while leaving all higher bits untouched. Consequently, `(n & (n - 1)) == 0` holds if and only if `n` has at most one set bit. In the one-line implementation, `n > 0` rules out zero and negative integers, and `(n & (n - 1)) == 0` verifies in one bitwise AND that no higher set bit survives.

<div class="callout keyidea">
<span class="label">Key idea</span>

For any strictly positive integer `n`, clearing the lowest set bit via `n & (n - 1)` yields `0` if and only if no other set bits exist, verifying $n = 2^k$ in $O(1)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Omitting the `n > 0` guard admits two false positives in 32-bit signed arithmetic. First, $n = 0$ evaluates to `0 & (-1) == 0`. Second, `Int.MIN_VALUE` ($-2^{31}$, binary `1000...0000`) has only its sign bit set; under two's complement wrapping arithmetic, `Int.MIN_VALUE - 1` equals `0111...1111`, so `(n & (n - 1)) == 0` evaluates to `true` even though $-2^{31}$ is negative. Guarding with `n > 0` excludes zero and all negative integers before evaluating `n - 1`.

</div>

### Intermediate State Progression (Representative Inputs)

| Input `n` | Binary (8-bit view) | `n > 0` | `n - 1` (binary) | `n & (n - 1)` | Result |
|-----------|---------------------|---------|------------------|---------------|--------|
| `16` | `00010000` | `true` | `00001111` (15) | `00000000` (0) | `true` |
| `1` | `00000001` | `true` | `00000000` (0) | `00000000` (0) | `true` |
| `12` | `00001100` | `true` | `00001011` (11) | `00001000` (8) | `false` |
| `0` | `00000000` | `false` | (short-circuited) | - | `false` |
| `-16` | `11110000` | `false` | (short-circuited) | - | `false` |

Combining the positivity guard with the single-bit identity yields a one-line predicate:

```kotlin
return n > 0 && (n and (n - 1)) == 0
```

**Necessity of the `n > 0` guard:** Without the positivity check, $n = 0$ would evaluate to `0 & -1 == 0`, and `Int.MIN_VALUE` ($-2^{31}$, whose two's complement representation has only the sign bit set) would also satisfy `(n & (n - 1)) == 0` under wrapping arithmetic. Requiring `n > 0` excludes zero and all negative integers. This predicate is the single-bit specialization of population counting ([16.1](number-of-1-bits.md)).

## Approach 1: Repeated Division ($O(\log n)$)

Dividing `n` by 2 while `n > 1` and `n % 2 == 0`, then checking `n == 1`, is correct but requires logarithmic iterations.

## Approach 2: Single-Bit Test (Optimal)

```kotlin
class PowerOfTwo {
    /**
     * @param n input integer
     * @return  true iff n is a power of two
     */
    fun isPowerOfTwo(n: Int): Boolean {
        return n > 0 && (n and (n - 1)) == 0
    }
}
```

```java
public class PowerOfTwo {
    /**
     * @param n input integer
     * @return  true iff n is a power of two
     */
    public boolean isPowerOfTwo(int n) {
        return n > 0 && (n & (n - 1)) == 0;
    }
}
```

```cpp
class PowerOfTwo {
public:
    /**
     * @param n input integer
     * @return  true iff n is a power of two
     */
    bool isPowerOfTwo(int n) {
        return n > 0 && (n & (n - 1)) == 0;
    }
};
```

```python
def is_power_of_two(n: int) -> bool:
    """
    @param n: input integer
    @return:  true iff n is a power of two
    """
    return n > 0 and (n & (n - 1)) == 0
```

```rust
impl Solution {
    /// @param n input integer
    /// @return  true iff n is a power of two
    pub fn is_power_of_two(n: i32) -> bool {
        n > 0 && (n & (n - 1)) == 0
    }
}
```

## Step-by-Step Analysis

```kotlin
return n > 0 && (n and (n - 1)) == 0
```

1. **Borrowing through trailing zeros (`n - 1`):** Subtracting 1 clears the lowest set bit and sets every trailing zero below it to 1. For $n = 16 = 10000_2$, subtracting 1 yields $01111_2$. For $n = 5 = 101_2$, bit 0 flips to 0, yielding $100_2$.
2. **Clearing the lowest set bit (`n and (n - 1)`):** Bitwise AND retains only positions that are 1 in both operands. All bits above the lowest set bit remain unchanged, while the lowest set bit and all bits below it become 0. For $16 \mathbin{\&} 15 = 10000_2 \mathbin{\&} 01111_2 = 0$, every bit clears because 16 has only one set bit.
3. **Zero test (`== 0`):** The bitwise AND evaluates to 0 if and only if `n` contained at most one set bit.
4. **Positivity guard (`n > 0`):** Because powers of two are strictly positive, this check rejects $n = 0$ (where $0 \mathbin{\&} -1 = 0$) and negative values such as `Int.MIN_VALUE`, ensuring the predicate is exact across all 32-bit signed inputs.

## Dry Run

**Input:** `n = 16` (alongside non-power-of-two and boundary checks `n = 3` and `n = 0`).

```
n = 16 (binary 10000):
  n > 0          -> true
  n - 1          =  15 (binary 01111)
  n & (n - 1)    =  10000 & 01111 = 00000 (0)
  (n & (n-1))==0 -> true  -> Output: true ✓

n = 3  (binary 00011):
  n > 0          -> true
  n - 1          =  2  (binary 00010)
  n & (n - 1)    =  00011 & 00010 = 00010 (2 != 0)
  (n & (n-1))==0 -> false -> Output: false ✓

n = 0  (binary 00000):
  n > 0          -> false (short-circuits before n - 1) -> Output: false ✓
```

## Complexity

**Time.** Constant number of bitwise and comparison operations:

$$
T = O(1)
$$

**Space.** Constant auxiliary space:

$$
S = O(1)
$$

## Variants and Follow-Ups

- **Number Of 1 Bits** ([16.1](number-of-1-bits.md)): Applies the same `n & (n - 1)` identity iteratively to count all set bits.
- **Interview follow-up:** "Why does `n & (n - 1) == 0` identify powers of two?" Subtracting 1 inverts the lowest set bit and all trailing zeros below it, so bitwise AND with `n` clears that lowest set bit while preserving all higher bits. A result of 0 therefore proves that no higher set bits exist, leaving exactly one set bit when $n > 0$.
