# Chapter 10: Hash Tables and Sets

<img class="plate" src="../art/ch10-plate.svg" alt="Chapter 10 cover plate">

> **Source:** `src/main/kotlin/hashtable/` and `src/main/kotlin/array/hashtable/`
>
> **Core principle:** A hash table trades element ordering for lookup speed. It supports membership queries and key-to-value retrieval in **amortized $O(1)$** time at the cost of discarding sorted order. Most algorithms in this chapter apply one of three techniques: *complement lookup*, *value-to-state mapping*, or *membership testing with canonicalization*.
>
> **Prerequisites:** Arrays, together with the frequency-counting and grouping methods introduced in [Chapter 9](../ch09-strings/index.md), where many string algorithms operate on character-keyed hash tables.

## Problems at a Glance

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 10.1 | Two Sum | complement lookup | $O(n)$ | [→](two-sum.md) |
| 10.2 | Contains Duplicate II | value -> last index | $O(n)$ | [→](contains-duplicate-ii.md) |
| 10.3 | Longest Consecutive Sequence | set + run-start detection | $O(n)$ | [→](longest-consecutive-sequence.md) |
| 10.4 | Valid Sudoku | per-row/col/box sets | $O(81)$ | [→](valid-sudoku.md) |
| 10.5 | First Unique Character | frequency map | $O(n)$ | [→](first-unique-character.md) |
| 10.6 | Design HashMap | open addressing | $O(1)$ amortized | [→](design-hash-map.md) |
| 10.7 | Roman To Integer | right-to-left accumulation | $O(n)$ | [→](roman-to-integer.md) |
| 10.8 | Subarray Sum Equals K | prefix sums + frequency map | $O(n)$ | [→](subarray-sum-equals-k.md) |
| 10.9 | Count Rectangles Formed By Points | diagonal pairing + set lookup | $O(n^2)$ | [→](count-rectangles-formed-by-points.md) |
| 10.10 | First Missing Positive | index-as-memo marking | $O(n)$ | [→](first-missing-positive.md) |
| 10.11 | Subarray Sums Divisible By K | remainder map (floorMod) | $O(n)$ | [→](subarray-sums-divisible-by-k.md) |
| 10.12 | Rank Transform Of An Array | sort + first-occurrence map | $O(n \log n)$ | [→](rank-transform-of-an-array.md) |
| 10.13 | Unique Number Of Occurrences | frequency map + set-size | $O(n)$ | [→](unique-number-of-occurrences.md) |
| 10.14 | Integer To English Words | 1000-block tables + dfs | $O(1)$ | [→](integer-to-english-words.md) |
| 10.15 | Max Points On A Line | slope frequency map | $O(n^2)$ | [→](max-points-on-a-line.md) |
| 10.16 | Design HashMap | open addressing | $O(1)$ | [→](design-hashmap.md) |
| 10.17 | Group Shifted Strings | gap-sequence keys | $O(nL)$ | [→](group-shifted-strings.md) |
| 10.18 | Equal Row And Column Pairs | sequence-vector keys | $O(n^2)$ | [→](equal-row-and-column-pairs.md) |
| 10.19 | Determine If Two Strings Are Close | char-set + freq-multiset | $O(n)$ | [→](determine-if-two-strings-are-close.md) |
| 10.20 | Unique Length-3 Palindromes | first/last + middle sets | $O(n)$ | [→](unique-length-3-palindromic-subsequences.md) |
| 10.21 | Max Number Of K-Sum Pairs | complement count map | $O(n)$ | [→](max-number-of-k-sum-pairs.md) |
| 10.22 | Find Winner TicTacToe | line-check per move | $O(1)$ | [→](find-winner-on-a-tic-tac-toe-game.md) |
| 10.24 | Contiguous Array | prefix-sum first-occurrence | $O(n)$ | [→](contiguous-array.md) |
| 10.25 | Set Mismatch | sum-arithmetic | $O(n)$ | [→](set-mismatch.md) |
| 10.26 | Detect Squares | diagonal completion | $O(n)$ | [→](detect-squares.md) |
| 10.27 | Snapshot Array | per-index history logs | $O(\log C)$ | [→](snapshot-array.md) |
| 10.28 | Find Unique Binary String | Cantor diagonal | $O(n)$ | [→](find-unique-binary-string.md) |
| 10.29 | Intersection Of Two Arrays | set intersection | $O(n+m)$ | [→](intersection-of-two-arrays.md) |
| 10.30 | First Letter To Appear Twice | bitmask detect | $O(n)$ | [→](first-letter-to-appear-twice.md) |
| 10.31 | Design Number Container System | dual maps | $O(\log n)$ | [→](design-number-container-system.md) |
| 10.32 | Design File System | path map | $O(L)$ | [→](design-file-system.md) |
| 10.33 | Count Number of Bad Pairs | algebraic rearrangement and hash-table frequency counting | $O(1)$ | [→](count-number-of-bad-pairs.md) |

## Additional Repository Implementations

The directory [`src/main/kotlin/hashtable/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/hashtable/) also contains implementations of Integer To Roman, H-Index, Intersection Of Two Arrays, Maximum Frequency Stack, Design A Number Container System, Design File System, Count Number Of Bad Pairs, and Word Break variants. The directory [`src/main/kotlin/array/hashtable/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/array/hashtable/) contains First Missing Positive, Degree Of An Array, Valid Sudoku variants, Set Mismatch, Rank Transform Of An Array, Unique Number Of Occurrences, Integer To English Words, Equal Row And Column Pairs, and related exercises. The LRU and LFU cache implementations reside in [`src/main/kotlin/cache/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/cache/) and serve as composite map-plus-structure designs.

Additional problem analyses are appended to the table above as they are completed.
