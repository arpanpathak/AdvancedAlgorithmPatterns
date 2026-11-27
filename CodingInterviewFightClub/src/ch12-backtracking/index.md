# Chapter 12: Backtracking

<img class="plate" src="../art/ch12-plate.svg" alt="Chapter 12 cover plate">

> **Source:** `src/main/kotlin/backtracking/` and `src/main/kotlin/array/Combinatorics/` (plus `string/backtracking/`)
>
> **Core Principle:** Backtracking is depth-first search over partial constructions with state restoration: an algorithm applies a candidate choice, recurses to explore extensions, and reverses the choice before attempting the next alternative. This paradigm applies whenever a problem requires enumerating all valid combinatorial structures (subsets, permutations, partitions, or constrained placements).
>
> **Prerequisites:** Recursion, depth-first search from [Chapter 5](../ch05-trees/index.md) and [Chapter 6](../ch06-graphs/index.md), and validity-checking sets from [10.4](../ch10-hash-tables/valid-sudoku.md).

## Problems at a Glance

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 12.1 | Subsets | positional include/exclude | $O(2^n)$ | [→](subsets.md) |
| 12.2 | Permutations | swap-based | $O(n!)$ | [→](permutations.md) |
| 12.3 | Generate Parentheses | balance-constrained | $O(\binom{2n}{n})$ | [→](generate-parentheses.md) |
| 12.4 | N-Queens | row-by-row placement | $O(n!)$ | [→](n-queens.md) |
| 12.5 | Palindrome Partitioning | prefix pruning | $O(2^n)$ | [→](palindrome-partitioning.md) |
| 12.6 | Restore IP Addresses | segment-length pruning | $O(1)$ (fixed shape) | [→](restore-ip-addresses.md) |
| 12.7 | Sudoku Solver | cell-by-cell with validity | $O(9^{81})$ bound | [→](sudoku-solver.md) |
| 12.8 | Combination Sum | include/exclude with repetition | $O(2^t)$ | [→](combination-sum.md) |
| 12.9 | Partition To K Equal Sum Subsets | subset-building backtracking | $O(k 2^n)$ | [→](partition-to-k-equal-sum-subsets.md) |
| 12.10 | Next Permutation | Narayana-Pandita | $O(n)$ | [→](next-permutation.md) |
| 12.11 | Permutations II | per-frame seen-set deduplication | $O(n! n)$ | [→](permutations-ii.md) |
| 12.12 | Combinations | start-index backtracking | $O(C(n,k))$ | [→](combinations.md) |
| 12.13 | Combination Sum III | k + sum gates with pruning | $O(C(9,k))$ | [→](combination-sum-iii.md) |
| 12.12 | Subsets II | sorted skip-duplicates | $O(2^n)$ | [→](subsets-ii.md) |
| 12.13 | N-Queens II | count-only backtracking | $O(n!)$ | [→](n-queens-ii.md) |
| 12.14 | Word Search II | trie-pruned DFS | $O(mn4^L)$ | [→](word-search-ii.md) |
| 12.15 | Word Break II | memoized sentence enumeration | $O(2^n)$ | [→](word-break-ii.md) |
| 12.16 | Next Greater Element III | next-permutation digits | $O(\log n)$ | [→](next-greater-element-iii.md) |
| 12.17 | Strobogrammatic Number II | mirrored digit pairing | $O(5^{n/2})$ | [→](strobogrammatic-number-ii.md) |
| 12.19 | Closest Subsequence Sum | meet-in-the-middle | $O(2^{n/2}\log)$ | [→](closest-subsequence-sum.md) |
| 12.20 | Max Length Of Concatenated String | bitmask backtracking | $O(2^n)$ | [→](maximum-length-of-concatenated-string.md) |
| 12.21 | Path with Maximum Gold | in-place grid backtracking DFS | $O(n)$ | [→](path-with-maximum-gold.md) |

## Additional Implementations in the Repository

The [`src/main/kotlin/backtracking/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/backtracking/) directory also contains implementations for N-Queens II, an optimized N-Queens solver, a set-based Sudoku Solver variant, Partition To K Equal Sum Subsets, Path With Maximum Gold, Strobogrammatic Number II, and Expression Add Operators. The `array/Combinatorics/` directory includes Combinations, Subsets II, Permutations II (both backtracking and Narayana-Pandita variants), and Next Permutation with its follow-up problems. The `string/backtracking/` directory provides Word Break II and Word Square.

Additional pages are appended to the table above as they are completed.
