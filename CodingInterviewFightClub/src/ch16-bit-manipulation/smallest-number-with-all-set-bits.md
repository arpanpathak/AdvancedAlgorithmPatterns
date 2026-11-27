# 16.7 Smallest Number With All Set Bits

> **Source:** [`src/main/kotlin/bitset/SmallestNumberWithAllSetBits.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/bitset/SmallestNumberWithAllSetBits.kt)
> **Pattern:** msb -> all-ones · **Core page**

## The Problem

Given a positive integer `n`, return the **smallest integer `x >= n` whose binary representation contains only set bits (`1`)** with no `0` bits after its leading `1`. Equivalently, `x` must be of the form $2^k - 1$ for some positive integer $k \ge 1$ (`1, 3, 7, 15, 31, ...`). If `n` already has all bits set, return `n` itself.

- Constraints: $1 \le n \le 10^9$.

## Examples

**Example 1:**
- `Input:` `n = 5`
- `Output:` `7`
- `Explanation:` In binary, `5` is `101_2` (3 bits wide), which has a `0` at bit 1. The sequence of all-ones numbers is `1` (`1_2`), `3` (`11_2`), `7` (`111_2`), `15` (`1111_2`), and so on. Because `3 < 5 <= 7`, the smallest all-ones integer at or above `5` is `7 = 2^3 - 1` (`111_2`).

**Example 2:**
- `Input:` `n = 10`
- `Output:` `15`
- `Explanation:` In binary, `10` is `1010_2` (4 bits wide). The 3-bit all-ones number `7` (`111_2`) is strictly less than `10`, whereas setting all 4 bits produces `1111_2 = 2^4 - 1 = 15 >= 10`.

**Example 3:**
- `Input:` `n = 7`
- `Output:` `7`
- `Explanation:` In binary, `7` is `111_2 = 2^3 - 1`, which already consists exclusively of `1` bits. Because the condition `x >= n` permits equality, `7` itself is the answer.

<figure>
<img src="../figures/ch16_smallest_number_with_all_set_bits.svg" alt="Smallest Number With All Set Bits diagram"/>
</figure>

## Intuition: Locating the Most Significant Bit and Filling Lower Positions

Consider `n = 5` (`101_2`) and `n = 10` (`1010_2`). Any all-ones number shorter than 3 bits is at most `11_2` (`3 < 5`), whereas filling all 3 bit positions with `1` yields `111_2` (`7 = 8 - 1 = (1 << 3) - 1`). Likewise, `10` (`1010_2`) spans 4 bits, so the smallest all-ones number at or above it fills all 4 bit positions to produce `1111_2` (`15 = 16 - 1 = (1 << 4) - 1`). The answer depends solely on the bit-length of `n`, not on which interior bits are zero.

### Why the Baseline Fails

Incrementing `n` by 1 until `(n & (n + 1)) == 0` tests every intermediate integer between `n` and the next Mersenne number $2^k - 1$. When $n = 2^{k-1}$ (for example, $n = 2^{29}$), the baseline performs $2^{29} - 1$ iterations, running in $O(n)$ time instead of logarithmic time.

### The Mathematical Invariant

Integers whose binary representations consist exclusively of set bits form the strict sequence $2^k - 1$ ($1, 3, 7, 15, 31, \dots$), where $k \ge 1$ is the number of bits. For any positive integer $n$, let $k = \lfloor \log_2 n \rfloor + 1$ denote its binary bit-length. Then $n$ is bracketed by two consecutive powers of two:

$$
2^{k-1} - 1 \;<\; 2^{k-1} \;\le\; n \;\le\; 2^k - 1
$$

Because $2^{k-1} - 1 < n \le 2^k - 1$, the smallest all-ones integer at or above $n$ equals $2^k - 1$. In the algorithm, the loop `while (1 shl msb <= n) msb++` advances `msb` until $2^{\text{msb}}$ first exceeds $n$ (setting `msb = k`), and `(1 shl msb) - 1` directly constructs $2^k - 1$ in one subtraction.

```
var msb = 0
while (1 shl msb <= n) msb++     # msb ends as the position above n's top bit
return (1 shl msb) - 1
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Scanning powers of two until $2^{\text{msb}} > n$ locates the exact binary bit-length `msb` of `n` in $O(\log n)$ shifts. Evaluating `(1 << msb) - 1` borrows across all `msb` trailing zeros to construct the exact all-ones mask $2^{\text{msb}} - 1$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

When $n$ approaches $2^{30}$ (within $1 \le n \le 10^9$), the final shift `1 << 30` still fits in a 32-bit signed integer, whereas `1 << 31` would overflow into `Int.MIN_VALUE`. For inputs up to $2^{31} - 1$, widening the shift operand to 64-bit (`1i64 << msb` in Rust or `1L << msb` in Java/Kotlin) prevents signed shift overflow.

</div>

### Intermediate State Progression (`n = 10`, binary `1010`)

| Iteration | `msb` | `1 << msb` | `1 << msb <= 10`? | Action |
|-----------|-------|------------|-------------------|--------|
| 0 | `0` | `1` (`00001`) | Yes | Increment `msb` to 1 |
| 1 | `1` | `2` (`00010`) | Yes | Increment `msb` to 2 |
| 2 | `2` | `4` (`00100`) | Yes | Increment `msb` to 3 |
| 3 | `3` | `8` (`01000`) | Yes | Increment `msb` to 4 |
| 4 | `4` | `16` (`10000`) | No | Exit loop; return `16 - 1 = 15` (`1111`) |

**Base case (`n <= 1`):** Returning `1` handles the trivial input explicitly (although the loop also produces `1` for `n = 1`).

**Bit-mask construction:** Using the shift identity from [16.0](pattern-primer.md), `(1 shl msb) - 1` produces a mask with the lowest `msb` bits set to 1. Explicit parentheses ensure clarity across languages with differing operator precedence between shifts and subtraction.

## Approach 1: Linear Increment ($O(\text{answer} - n)$)

Incrementing `n` until `(n and (n + 1)) == 0` is correct, but it may require up to $O(n)$ iterations in the worst case.

## Approach 2: Bit-Length Scan to All-Ones Mask (Optimal)

```kotlin
class SmallestNumberWithAllSetBits {
    /**
     * @param n positive integer
     * @return  smallest number >= n whose bits are all set
     */
    fun smallestNumber(n: Int): Int {
        if (n <= 1) return 1

        // Find the bit position of the most significant set bit
        var msb = 0
        while (1 shl msb <= n) {
            msb++
        }

        // All bits set up to msb position: (1 << msb) - 1
        return (1 shl msb) - 1
    }
}
```

```java
public class SmallestNumberWithAllSetBits {
    /**
     * @param n positive integer
     * @return  smallest number >= n whose bits are all set
     */
    public int smallestNumber(int n) {
        if (n <= 1) return 1;

        int msb = 0;

        while ((1 << msb) <= n) msb++;        // position above n's top bit

        return (1 << msb) - 1;                // all bits set up to that position
    }
}
```

```cpp
class SmallestNumberWithAllSetBits {
public:
    /**
     * @param n positive integer
     * @return  smallest number >= n whose bits are all set
     */
    int smallestNumber(int n) {
        if (n <= 1) return 1;

        int msb = 0;

        while ((1 << msb) <= n) msb++;        // position above n's top bit

        return (1 << msb) - 1;                // all bits set up to that position
    }
};
```

```python
def smallest_number(n: int) -> int:
    """
    @param n: positive integer
    @return:  smallest number >= n whose bits are all set
    """
    if n <= 1:
        return 1

    msb = 0

    while (1 << msb) <= n:
        msb += 1                        # position above n's top bit

    return (1 << msb) - 1               # all bits set up to that position
```

```rust
impl Solution {
    /// @param n positive integer
    /// @return  smallest number >= n whose bits are all set
    pub fn smallest_number(n: i32) -> i32 {
        if n <= 1 {
            return 1;
        }

        let mut msb = 0u32;

        while (1i64 << msb) <= n as i64 {
            msb += 1;                   // position above n's top bit
        }
        ((1i64 << msb) - 1) as i32      // all bits set up to that position
    }
}
```

## Step-by-Step Analysis

```kotlin
var msb = 0
while (1 shl msb <= n) {
    msb++
}
return (1 shl msb) - 1
```

- **Bit-position counter (`msb`):** Starting at 0, each iteration checks whether $2^{\text{msb}} \le n$, advancing until it exceeds `n`.
- **Loop termination:** For $n = 5 = 101_2$, the powers $1, 2, 4$ satisfy $\le 5$, while $2^3 = 8 > 5$. The loop exits with `msb = 3`, identifying the exact bit-length of `n`.
- **All-ones mask (`(1 shl msb) - 1`):** Shifting 1 left by 3 produces $1000_2 = 8$; subtracting 1 borrows through all three trailing zeros to yield $0111_2 = 7$. Because the previous all-ones number $2^2 - 1 = 3$ is strictly less than 5, 7 is the minimal valid answer.
- **Explicit base case (`n <= 1`):** Immediately returns 1 for trivial inputs.

## Dry Run

**Input:** `n = 5` (binary `101`).

```
msb = 0: 1 << 0 = 1 <= 5 -> msb=1
        1 << 1 = 2 <= 5 -> msb=2
        1 << 2 = 4 <= 5 -> msb=3
        1 << 3 = 8 <= 5? NO -> stop.  msb = 3
return (1 << 3) - 1 = 8 - 1 = 7 ✓   (111)
```

For $n = 7 = 111_2$, the loop checks $1, 2, 4 \le 7$ and stops at $8 > 7$, giving `msb = 3` and returning $8 - 1 = 7$ (unchanged because all bits are already set).

## Complexity

**Time.** One shift per bit of `n`:

$$
T(n) = O(\log n)
$$

**Space.** Constant scalar state:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Power Of Two** ([16.13](power-of-two.md)): Tests the complementary condition in which exactly one bit is set ($n > 0$ and $(n \mathbin{\&} (n - 1)) == 0$).
- **Number Of Steps To Reduce A Number In Binary Representation To One** ([16.10](number-of-steps-to-reduce-a-number-in-binary.md)): Applies carry-aware bit scanning to binary strings.
- **Interview follow-up:** "Why does the answer depend only on the bit-length of `n` rather than its individual zero bits?" Numbers with all bits set form the sequence $2^k - 1$ ($1, 3, 7, 15, \dots$). Every $k$-bit integer $n$ satisfies $2^{k-1} - 1 < n \le 2^k - 1$, so the smallest all-ones integer at or above $n$ is uniquely determined by $k = \lfloor \log_2 n \rfloor + 1$.
