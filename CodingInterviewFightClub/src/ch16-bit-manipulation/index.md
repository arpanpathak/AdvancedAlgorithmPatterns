# Chapter 16: Bit Manipulation

<img class="plate" src="../art/ch16-plate.svg" alt="Chapter 16 cover plate">

> **Source:** `src/main/kotlin/bitset/`
>
> **Core principle:** Bit-level identities replace auxiliary data structures with constant-time word operations: **XOR** cancels paired elements (single-number problems), **`n & (n - 1)`** clears the lowest set bit (population count), a **binary trie** answers maximum-XOR queries in $O(1)$ time per bit, and bit shifts encode multiplication by powers of two (subset-sum formulas).
>
> **Prerequisites:** Binary representation, the trie structure from [Chapter 13](../ch13-tries/index.md) (reused with two children per node in 16.5), and basic recursion.

## Core Problems

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 16.1 | Number Of 1 Bits | `n & (n-1)` popcount | $O(\text{set bits})$ | [→](number-of-1-bits.md) |
| 16.2 | Reverse Bits | bit-by-bit rebuild | $O(32)$ | [→](reverse-bits.md) |
| 16.3 | Single Number | XOR cancellation | $O(n)$ | [→](single-number.md) |
| 16.4 | Single Number III | XOR + lowbit split | $O(n)$ | [→](single-number-iii.md) |
| 16.5 | Maximum XOR Of Two Numbers | binary trie | $O(32n)$ | [→](maximum-xor-of-two-numbers.md) |
| 16.6 | Sum Of All Subset XOR Totals | bit-count formula | $O(n)$ | [→](sum-of-all-subset-xor-totals.md) |
| 16.7 | Smallest Number With All Set Bits | msb → all-ones | $O(\log n)$ | [→](smallest-number-with-all-set-bits.md) |
| 16.8 | Pow(x, n) | binary exponentiation | $O(\log n)$ | [→](pow-x-n.md) |
| 16.9 | Divide Two Integers | binary long division | $O(\log^2 n)$ | [→](divide-two-integers.md) |
| 16.10 | Steps To Reduce Binary Number | carry-aware bit scan | $O(L)$ | [→](number-of-steps-to-reduce-a-number-in-binary.md) |
| 16.13 | Power Of Two | single-bit test | $O(1)$ | [→](power-of-two.md) |
| 16.14 | Longest Nice Subarray | sliding OR window | $O(n)$ | [→](longest-nice-subarray.md) |

## Additional Files in `bitset/`

The directory [`src/main/kotlin/bitset/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/bitset/) also contains solutions for First Letter To Appear Twice, Longest Nice Subarray, and Number Of Steps To Reduce A Number In Binary Representation To One, while binary-string variants reside in the `string/` directory. XOR-based techniques also recur in the `hash-table/` and `string/` directories.

Additional pages are appended to the table above as they are completed.
