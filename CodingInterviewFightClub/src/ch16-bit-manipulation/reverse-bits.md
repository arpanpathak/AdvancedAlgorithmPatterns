# 16.2 Reverse Bits

> **Source:** [`src/main/kotlin/bitset/ReverseBits.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/bitset/ReverseBits.kt)
> **Pattern:** bit-by-bit rebuild · **Core page**

## The Problem

Given a 32-bit unsigned integer `n`, reverse all 32 bits of its binary representation and return the resulting 32-bit unsigned integer. Specifically, for every bit index $i \in \{0, 1, \dots, 31\}$ (where bit 0 is the least significant bit and bit 31 is the most significant bit), the bit at position $i$ in the input moves to position $31 - i$ in the output, including all leading zeros.

- Constraints: `n` is a 32-bit unsigned integer ($0 \le n \le 2^{32} - 1$). In languages without native unsigned integers (such as Java and Kotlin), `n` is passed and returned as a signed 32-bit `int` whose raw 32-bit pattern represents the unsigned value.

## Examples

**Example 1:**
- `Input:` `n = 43261596` (`00000010100101000001111010011100_2`)
- `Output:` `964176192` (`00111001011110000010100101000000_2`)
- `Explanation:` Reading all 32 bits of `43261596` from bit 0 (rightmost) to bit 31 (leftmost) and placing them from bit 31 down to bit 0 produces `00111001011110000010100101000000_2`, whose unsigned decimal value is `964176192`.

**Example 2:**
- `Input:` `n = 4` (`00000000000000000000000000000100_2`)
- `Output:` `536870912` (`00100000000000000000000000000000_2`)
- `Explanation:` In 32-bit binary, `4 = 2^2` has a single `1` at bit 2 and `0` everywhere else. Reversing all 32 bits moves that single set bit to position $31 - 2 = 29$, producing $2^{29} = 536870912$.

<figure>
<img src="../figures/ch16_reverse_bits.svg" alt="Reverse Bits diagram"/>
</figure>

## Intuition: Bit-by-Bit Extraction and Shift Rebuilding

Imagine reversing a 4-bit pattern `1011` by pulling bits off its right end one at a time and pushing them onto the right end of a new register `result`. Pulling the rightmost bits in order (`1`, then `1`, then `0`, then `1`) and shifting `result` left before each insertion builds `0001 -> 0011 -> 0110 -> 1101`. On a 32-bit word such as `n = 4` (`...000100`), bit 2 enters `result` at step 2 and is then pushed left 29 times, landing at bit 29 (`31 - 2`).

### Why the Baseline Fails

Converting a 32-bit integer into a 32-character binary string, reversing the character array, and parsing the string back into an integer allocates heap buffers and performs base-conversion arithmetic on every call. Operating directly on the 32-bit register avoids heap allocation and completes the permutation in native bit-shift instructions.

### The Structural Invariant

Let $k$ ($0 \le k \le 32$) denote the number of completed iterations. Treating the input `n` as a 32-bit source queue drained from the least significant bit (LSB) and `result` as a destination shift register filled from the LSB maintains a mirror invariant: after $k$ iterations, the lowest $k$ bits of `result` hold the exact reverse of the lowest $k$ bits of the original input, while `n` holds the remaining $32 - k$ unprocessed bits. In the loop below, each iteration pops one bit from `n` with `n and 1`, shifts `result` left to open bit 0 for that bit, and discards the consumed bit with `n ushr 1`.

```
result = 0
for i in 0..31:
    bit = n and 1                      # extract the lowest bit
    result = (result shl 1) or bit     # shift left and append the bit
    n = n ushr 1                       # discard the consumed bit
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Each iteration shifts `result` left by 1 before inserting `n & 1`. Over 32 iterations, original bit $i$ is inserted on iteration $i$ and subsequently shifted left $31 - i$ times, landing at exact destination position $31 - i$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

In languages with signed `int` types (Java and Kotlin), arithmetic right shift (`>>` / `shr`) copies the sign bit (bit 31) into the vacated high bit. When bit 31 is 1, arithmetic shifting fills the word with leading 1s. Logical unsigned right shift (`>>>` / `ushr`) always shifts in 0s and is mandatory when treating a signed integer as a raw 32-bit vector. Similarly, shifting `result` left must precede the bitwise OR; reversing the order would shift out bit 31 on the final iteration.

</div>

### Intermediate State Progression (`n = 4`, binary `...000100` in 32 bits)

| Iteration (`i`) | Extracted `bit = n & 1` | `result` After `(result << 1) \| bit` | Remaining `n >>>= 1` | Position of Original Bit 2 in `result` |
|-----------------|-------------------------|---------------------------------------|----------------------|----------------------------------------|
| 0 | `0` | `0` (`...0000`) | `2` (`...0010`) | Not yet inserted |
| 1 | `0` | `0` (`...0000`) | `1` (`...0001`) | Not yet inserted |
| 2 | `1` | `1` (`...0001`) | `0` (`...0000`) | bit 0 |
| 3 | `0` | `2` (`...0010`) | `0` | bit 1 |
| 4 | `0` | `4` (`...0100`) | `0` | bit 2 |
| 31 | `0` | `536870912` ($2^{29}$) | `0` | bit 29 ($31 - 2$) |

## Approach 1: String Conversion and Reversal

Formatting the integer as a 32-character binary string, reversing the string, and parsing it back is correct, but it allocates heap memory and avoids native bitwise shifts.

## Approach 2: Bit-by-Bit Rebuild (Optimal)

```kotlin
class ReverseBits {
    /**
     * @param n unsigned 32-bit integer
     * @return  its bits reversed
     */
    fun reverseBits(n: Int): Int {
        var num = n
        var result = 0

        for (i in 0 until 32) {
            val bit = num and 1                 // extract the last bit
            result = (result shl 1) or bit      // shift left and add the bit
            num = num ushr 1                    // unsigned right shift
        }
        return result
    }
}
```

```java
public class ReverseBits {
    /**
     * @param n unsigned 32-bit integer
     * @return  its bits reversed
     */
    public int reverseBits(int n) {
        int result = 0;

        for (int i = 0; i < 32; i++) {
            result = (result << 1) | (n & 1);   // shift left and add the lowest bit
            n >>>= 1;                           // unsigned right shift
        }

        return result;
    }
}
```

```cpp
class ReverseBits {
public:
    /**
     * @param n unsigned 32-bit integer
     * @return  its bits reversed
     */
    uint32_t reverseBits(uint32_t n) {
        uint32_t result = 0;

        for (int i = 0; i < 32; i++) {
            result = (result << 1) | (n & 1);   // shift left and add the lowest bit
            n >>= 1;
        }

        return result;
    }
};
```

```python
def reverse_bits(n: int) -> int:
    """
    @param n: unsigned 32-bit integer
    @return:  its bits reversed
    """
    result = 0

    for _ in range(32):
        result = (result << 1) | (n & 1)   # shift left and add the lowest bit
        n >>= 1                            # unsigned shift (Python ints are infinite)

    return result
```

```rust
impl Solution {
    /// @param n unsigned 32-bit integer
    /// @return  its bits reversed
    pub fn reverse_bits(mut n: u32) -> u32 {
        let mut result: u32 = 0;

        for _ in 0..32 {
            result = (result << 1) | (n & 1);   // shift left and add the lowest bit
            n >>= 1;
        }

        result
    }
}
```

## Step-by-Step Analysis

```kotlin
var num = n
var result = 0
for (i in 0 until 32) {
    val bit = num and 1
    result = (result shl 1) or bit
    num = num ushr 1
}
return result
```

Consider `num` as an input register drained from its least significant bit and `result` as an output register filled from its least significant bit. Each of the 32 iterations executes three steps:

1. **Extract the lowest bit (`num and 1`):** Masking with 1 isolates bit 0 of `num`, yielding either 0 or 1.
2. **Shift and insert (`result = (result shl 1) or bit`):** Shifting `result` left by one position vacates bit 0 (filling it with 0), and bitwise OR places `bit` into that slot. Performing the shift before the OR ensures previously placed bits are preserved.
3. **Advance the input (`num = num ushr 1`):** The logical right shift discards bit 0 and brings the next bit into position 0 for the subsequent iteration.

After 32 iterations, the original bit 0 has been shifted left 31 times to bit 31, while the original bit 31 is placed last into bit 0, completing the bit-level reversal.

## Dry Run

**Input:** `n = 4` (binary `...000100` in 32 bits).

```
result = 0
i=0: bit = 0 -> result = 0.        n = 2 (10)
i=1: bit = 0 -> result = 0.        n = 1 (1)
i=2: bit = 1 -> result = (0<<1)|1 = 1.   n = 0
i=3..31: bit = 0 -> result = result << 1 each time (1 -> 2 -> 4 -> ... -> 2^29 at i=31)

result = 2^29 = 536870912 ✓   (100 in 32-bit reversed has bit 29 set)
```

At iteration `i = 2`, the single set bit of `4` enters position 0 of `result`, and the remaining 29 iterations (`i = 3` through `i = 31`) shift it left into bit 29 (`31 - 2`), which is the exact mirror of bit 2 in a 32-bit word.

## Complexity

**Time.** Fixed 32 iterations:

$$
T(n) = O(32) = O(1)
$$

**Space.** Two scalar variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Number Of 1 Bits** ([16.1](number-of-1-bits.md)): Reads and counts bits without reconstructing a new word.
- **Byte-wise lookup table:** When reversing bits across a large stream of integers, precomputing a 256-entry lookup table allows reversing four 8-bit chunks in $O(1)$ table lookups per 32-bit integer.
- **Interview follow-up:** "Why must the right shift be unsigned?" In Java and Kotlin, `int` is signed: `>>` copies the sign bit into the upper positions, filling negative bit patterns with leading 1s. Logical right shift (`>>>` or `ushr`) always inserts 0s, which is required whenever an integer is manipulated as a fixed-width bit vector.
