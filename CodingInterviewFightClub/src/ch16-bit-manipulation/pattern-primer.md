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

$$
x \oplus x = 0, \qquad x \oplus 0 = x, \qquad x \oplus y = y \oplus x
$$

Paired values cancel, and unpaired values survive. Applying XOR across an entire array retains the elements with odd multiplicity, as seen in [16.3](single-number.md) and [16.4](single-number-iii.md). Because XOR performs addition modulo 2 without carries, it also serves as a lightweight parity checksum.

## Lowest-Set-Bit Identities

```
n & (n - 1)   clears the lowest set bit   (used for popcount, [16.1])
n & -n        isolates the lowest set bit  (used for the split in [16.4])
```

The expression `n & -n` (using two's complement negation) extracts the lowest set bit, often called the lowbit. This single operation isolates a bit position where two numbers differ, partitioning a dataset into two disjoint groups in one line of code.

## The Binary Trie

A trie with two children per node (representing bit 0 and bit 1) stores integers by their binary representation from most significant bit to least significant bit. Traversing the trie greedily, selecting the opposite child whenever it exists, maximizes the resulting XOR value bit by bit. This technique underlies [16.5](maximum-xor-of-two-numbers.md) and adapts the trie structure from [Chapter 13](../ch13-tries/index.md) to a two-symbol alphabet.

## Shift Arithmetic

- `x shl 1` computes `2x`, and `x ushr 1` performs unsigned floor division by 2.
- `(1 shl k) - 1` produces a mask with the lowest $k$ bits set to 1, as used in [16.7](smallest-number-with-all-set-bits.md).
- `x shl k` multiplies by $2^k$, which scales per-bit contributions by subset counts in [16.6](sum-of-all-subset-xor-totals.md).

## Per-Bit Contribution Counting

For problems that sum a bitwise function over all subsets of an $n$-element array, each bit position can be analyzed independently. If at least one element has a given bit set, that bit contributes to exactly $2^{n-1}$ subset XOR totals (fixing that element, the remaining $n-1$ elements vary freely). Consequently, the total sum equals `(OR of all elements) << (n - 1)`, computed in a single linear pass without enumerating subsets.

## Complexity Analysis

Bitwise operations execute in $O(1)$ time per machine word and $O(32)$ bit steps per 32-bit integer. These identities collapse problems with apparent $O(n \cdot 2^n)$ or $O(n^2)$ bounds into $O(n)$ algorithms. Problem statements referencing paired elements, XOR totals, or binary representations indicate that bitwise identities should be considered before general-purpose loops or hash tables.
