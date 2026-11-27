# 16.1 Number Of 1 Bits

> **Source:** [`src/main/kotlin/bitset/NumberOfOneBits.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/bitset/NumberOfOneBits.kt)
> **Pattern:** `n & (n-1)` popcount · **Core page**

## The Problem

Given an unsigned 32-bit integer `n`, return the **number of set bits** (the number of `1` bits in its 32-bit binary representation, also known as the **Hamming weight** or **population count**). Each bit position $i \in \{0, 1, \dots, 31\}$ contributes `1` to the sum if bit $i$ is `1` and `0` otherwise.

- Constraints: `n` is a 32-bit unsigned integer ($0 \le n \le 2^{32} - 1$). In languages without native unsigned 32-bit integers (such as Java and Kotlin), `n` is passed as a signed 32-bit `int` whose raw 32-bit pattern represents the unsigned value.

## Examples

**Example 1:**
- `Input:` `n = 11`
- `Output:` `3`
- `Explanation:` In 32-bit binary, `11` is `00000000000000000000000000001011_2` ($8 + 2 + 1 = 11$). Bits 3, 1, and 0 are set to `1`, and the remaining 29 bits are `0`, so the Hamming weight is `3`.

**Example 2:**
- `Input:` `n = 128`
- `Output:` `1`
- `Explanation:` Because $128 = 2^7$, its 32-bit binary representation is `00000000000000000000000010000000_2`. Exactly one bit (bit 7) is set to `1`, yielding `1`.

**Example 3:**
- `Input:` `n = 2147483645`
- `Output:` `30`
- `Explanation:` Because $2147483645 = (2^{31} - 1) - 2$, its 32-bit binary representation is `01111111111111111111111111111101_2`. Bits 0 through 30 are all `1` except bit 1 (and bit 31 is `0`), leaving `31 - 1 = 30` set bits.

<figure>
<img src="../figures/ch16_number_of_1_bits.svg" alt="Number Of 1 Bits diagram"/>
</figure>

## Intuition: Clearing the Lowest Set Bit

Consider `n = 11` (`1011_2`), which has three set bits separated by a zero at bit 2. Subtracting 1 from `1011_2` gives `1010_2`, and taking their bitwise AND yields `1010_2` (bit 0 disappears). Repeating on `1010_2` gives `1010_2 & 1001_2 = 1000_2` (bit 1 disappears). One final step gives `1000_2 & 0111_2 = 0000_2` (bit 3 disappears). In three iterations, every set bit is extinguished in turn while the zero at bit 2 is skipped altogether.

### Why the Baseline Fails

A fixed 32-bit scan tests `(n ushr i) and 1` for every bit index $i \in [0, 31]$. Although 32 iterations represent constant work on a 32-bit word, this baseline inspects every zero position identically to every set bit. For sparse bitmasks (such as $n = 2^{30}$, which contains one set bit and thirty-one zero bits), 31 of the 32 iterations perform redundant work without advancing the count.

### The Structural Invariant

The central identity for counting set bits is:

> `n & (n - 1)` clears the **lowest set bit** of `n`, leaving all higher bits intact.

For any nonzero binary integer $n$, let $k$ be the 0-based index of its rightmost `1`-bit (so bit $k$ is 1 and bits $0 \dots k - 1$ are all 0). Subtracting 1 borrows across all trailing zeros until it reaches bit $k$: that borrow flips bit $k$ from 1 to 0 and flips every trailing zero at positions $0 \dots k - 1$ from 0 to 1, while all bits above position $k$ remain untouched. Taking the bitwise AND of `n` and `n - 1` preserves every bit above position $k$ and zeros out position $k$ together with all lower positions. Physically, each execution of `n = n & (n - 1)` jumps the loop directly to the next higher set bit and increments `count` by 1 until `n` reaches 0.

<div class="callout keyidea">
<span class="label">Key idea</span>

Repeatedly assigning `n = n & (n - 1)` eliminates exactly one set bit per iteration. The loop terminates in $\text{popcount}(n)$ iterations rather than a fixed 32 iterations, skipping every zero bit in constant hardware time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

In languages with signed 32-bit integers (such as Java and Kotlin), an unsigned 32-bit value with bit 31 set appears negative when stored in an `Int`. Using `n != 0` instead of `n > 0` ensures correct termination when the most significant bit is 1, because two's complement subtraction `n - 1` still clears the lowest set bit across the full 32-bit pattern.

</div>

### Intermediate State Progression (`n = 11`, binary `1011`)

| Iteration | `n` (binary) | `n - 1` (binary) | `n & (n - 1)` (binary) | Cleared Bit Position | `count` |
|-----------|--------------|------------------|------------------------|----------------------|---------|
| Start | `1011` (11) | - | - | - | 0 |
| 1 | `1011` (11) | `1010` (10) | `1010` (10) | bit 0 | 1 |
| 2 | `1010` (10) | `1001` (9) | `1000` (8) | bit 1 | 2 |
| 3 | `1000` (8) | `0111` (7) | `0000` (0) | bit 3 | 3 |

Notice that bit 2 (a zero bit) is never inspected; the loop executes 3 iterations for 3 set bits and halts immediately when `n` reaches 0.

## Approach 1: Fixed 32-Bit Scan ($O(32)$)

Iterate 32 times, executing `count += n and 1` and `n = n ushr 1`. This runs in constant time but always inspects every zero bit.

## Approach 2: Brian Kernighan's `n & (n - 1)` Identity (Optimal)

```kotlin
class NumberOfOneBits {
    /**
     * @param n unsigned 32-bit integer
     * @return  the number of set bits in n
     */
    fun hammingWeight(n: Int): Int {
        var number = n
        var count = 0

        while (number > 0) {
            number = number and (number - 1)   // clear the lowest set bit
            count++
        }
        return count
    }
}
```

```java
public class NumberOfOneBits {
    /**
     * @param n unsigned 32-bit integer
     * @return  the number of set bits in n
     */
    public int hammingWeight(int n) {
        int count = 0;

        while (n != 0) {
            n &= (n - 1);                      // clear the lowest set bit
            count++;
        }

        return count;
    }
}
```

```cpp
class NumberOfOneBits {
public:
    /**
     * @param n unsigned 32-bit integer
     * @return  the number of set bits in n
     */
    int hammingWeight(uint32_t n) {
        int count = 0;

        while (n) {
            n &= (n - 1);                      // clear the lowest set bit
            count++;
        }

        return count;
    }
};
```

```python
def hamming_weight(n: int) -> int:
    """
    @param n: unsigned 32-bit integer
    @return:  the number of set bits in n
    """
    count = 0

    while n:
        n &= n - 1                  # clear the lowest set bit
        count += 1

    return count
```

```rust
impl Solution {
    /// @param n unsigned 32-bit integer
    /// @return  the number of set bits in n
    pub fn hamming_weight(mut n: u32) -> i32 {
        let mut count = 0;

        while n != 0 {
            n &= n - 1;             // clear the lowest set bit
            count += 1;
        }

        count
    }
}
```

## Step-by-Step Analysis

```kotlin
var number = n
var count = 0
while (number > 0) {
    number = number and (number - 1)   // clear the lowest set bit
    count++
}
return count
```

- **Local working copy (`number`):** Mutating a local copy avoids modifying the parameter.
- **Termination condition (`number > 0`):** Each iteration removes one set bit, so the loop executes once per set bit rather than 32 times. For a sparse value such as $1000_2$, the loop executes once and terminates.
- **Bit clearing (`number and (number - 1)`):** Subtracting 1 clears the lowest set bit and sets all lower zeros to 1; applying bitwise AND with the original value preserves all higher bits and clears the flipped suffix. For example, $1011_2 \mathbin{\&} 1010_2 = 1010_2$, leaving the upper bits intact.
- **Counter update (`count++`):** Because each iteration removes one set bit, the final iteration count equals the Hamming weight.

Tracing $n = 11 = 1011_2$: clearing the lowest set bit yields $1010_2$ (`count = 1`), then $1000_2$ (`count = 2`), and finally $0000_2$ (`count = 3`), after which the loop terminates without inspecting the zero bits.

## Dry Run

**Input:** `n = 11` (binary `1011`).

```
n=1011 (11), count=0
  n and (n-1) = 1011 & 1010 = 1010 (10).  count=1
  n and (n-1) = 1010 & 1001 = 1000 (8).   count=2
  n and (n-1) = 1000 & 0111 = 0000 (0).   count=3
n=0 -> stop.  Output: 3 ✓
```

The loop executes 3 iterations for 3 set bits and skips all zero bits, achieving $O(\text{set bits})$ work rather than a fixed 32 iterations.

## Complexity

**Time.** Let $\text{popcount}(n)$ denote the number of set bits in the 32-bit integer $n$ (at most 32). The loop executes once per set bit:

$$
T(n) = O(\text{popcount}(n)) \subseteq O(1)
$$

This bound means sparse masks terminate after only a few iterations instead of scanning all 32 bit positions.

**Space.** Two scalar variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Counting Bits:** Computes the population count for all integers in $[0, n]$ using the dynamic programming recurrence `dp[i] = dp[i shr 1] + (i and 1)`.
- **Reverse Bits** ([16.2](reverse-bits.md)): Applies bitwise extraction and shifting to reconstruct a 32-bit word in reverse order.
- **Power Of Two** ([16.13](power-of-two.md)): Uses `n > 0 && (n and (n - 1)) == 0` to test whether the population count equals 1 in constant time.
- **Interview follow-up:** "Why prefer `n & (n - 1)` over a fixed 32-iteration loop?" Although both have an $O(32)$ worst-case bound, the `n & (n - 1)` loop runs strictly in proportion to the number of set bits, skipping all zero positions and demonstrating familiarity with standard bitwise identities.
