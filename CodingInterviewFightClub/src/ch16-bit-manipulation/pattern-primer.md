# 16.0 Pattern Primer: Bitwise Identities

Bit manipulation relies on a compact set of algebraic identities that replace explicit loops, hash maps, and auxiliary data structures with constant-time word operations.

<figure>
<img src="../figures/ch16_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Fixed-width integer operations process 32 or 64 bits in parallel. Algebraic identities on XOR, two's complement negation, and bit shifts reduce problems that appear to require $O(n^2)$ or $O(n \cdot 2^n)$ work to linear time and constant auxiliary space.

</div>

## XOR Cancellation

Consider the small array `[5, 3, 5]`. XORing `5` (`101_2`) with itself toggles every set bit twice and resets all bits to `0`, so `5 ^ 3 ^ 5` collapses directly to `3`. Formally, for any fixed-width integers $x$ and $y$, bitwise XOR ($\oplus$) satisfies self-cancellation, zero identity, and commutativity:

$$
x \oplus x = 0, \qquad x \oplus 0 = x, \qquad x \oplus y = y \oplus x
$$

In an algorithm, these three laws allow a single scalar accumulator to cancel every duplicated value in place without maintaining a hash set or sorting the input. Applying XOR across an entire array retains the elements with odd multiplicity, as seen in [16.3](single-number.md) and [16.4](single-number-iii.md). Because XOR performs addition modulo 2 without carries, it also serves as a lightweight parity checksum.

## Lowest-Set-Bit Identities

Take `n = 12` (`1100_2`), whose lowest set bit sits at position 2 (value 4). Subtracting 1 borrows across the two trailing zeros to produce `11` (`1011_2`), so `12 & 11 = 1000_2` (`8`) clears that lowest set bit. Meanwhile, two's complement negation yields `-12` (`...11110100_2`), so `12 & -12 = 0100_2` (`4`) isolates that exact bit. For any nonzero integer $n$:

```
n & (n - 1)   clears the lowest set bit   (used for popcount, [16.1])
n & -n        isolates the lowest set bit  (used for the split in [16.4])
```

The expression `n & -n` (using two's complement negation) extracts the lowest set bit, often called the lowbit. In practice, `n & (n - 1)` advances a popcount loop straight from one set bit to the next while skipping zeros, and `n & -n` produces a single-bit mask that partitions a dataset into two disjoint groups in one line of code.

## The Binary Trie

A trie with two children per node (representing bit 0 and bit 1) stores integers by their binary representation from most significant bit to least significant bit. Traversing the trie greedily, selecting the opposite child whenever it exists, maximizes the resulting XOR value bit by bit. This technique underlies [16.5](maximum-xor-of-two-numbers.md) and adapts the trie structure from [Chapter 13](../ch13-tries/index.md) to a two-symbol alphabet.

## Shift Arithmetic

For any integer $x$ and non-negative bit shift count $k$:

- `x shl 1` computes $2x$, and `x ushr 1` performs unsigned floor division by 2.
- `(1 shl k) - 1` produces a mask with the lowest $k$ bits set to 1 (for example, `(1 << 3) - 1 = 8 - 1 = 7 = 111_2`), as used in [16.7](smallest-number-with-all-set-bits.md).
- `x shl k` multiplies $x$ by $2^k$, which scales per-bit contributions by subset counts in [16.6](sum-of-all-subset-xor-totals.md).

## Per-Bit Contribution Counting

Consider `nums = [1, 3]` ($n = 2$ elements, $2^2 = 4$ subsets: `{}`, `{1}`, `{3}`, `{1, 3}`). Bit 0 is set in `{1}` and `{3}` (2 subsets, or $2^{2-1}$), and bit 1 is set in `{3}` and `{1, 3}` (also 2 subsets). In general, for problems that sum a bitwise function over all subsets of an $n$-element array, each bit position can be analyzed independently. If at least one element has a given bit set, that bit contributes to exactly $2^{n-1}$ subset XOR totals (fixing that element, the remaining $n-1$ elements vary freely). Consequently, a single bitwise OR pass collects all active bits and one left shift by $n - 1$ scales them all simultaneously, computing `(OR of all elements) << (n - 1)` in linear time without enumerating subsets.

## Complexity Analysis

Bitwise operations execute in $O(1)$ time per machine word and $O(32)$ bit steps per 32-bit integer. These identities collapse problems with apparent $O(n \cdot 2^n)$ or $O(n^2)$ bounds into $O(n)$ algorithms. Problem statements referencing paired elements, XOR totals, or binary representations indicate that bitwise identities should be considered before general-purpose loops or hash tables.
