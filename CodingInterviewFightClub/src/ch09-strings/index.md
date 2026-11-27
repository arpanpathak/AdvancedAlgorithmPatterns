# Chapter 9: Strings

<img class="plate" src="../art/ch09-plate.svg" alt="Chapter 09 cover plate">

> **Source:** `src/main/kotlin/string/` (plus its `dynamic_programming/`, `sliding_window/`, `backtracking/`, `pattern_matching/` subfolders)
>
> **Core principle:** A string is an *immutable sequence of characters*. Most string problems reduce to one of three analytical lenses: **counts** (anagrams, where multiset equality determines the answer), **patterns** (isomorphism, where the structure of the character mapping governs equivalence), or **structure** (prefixes, palindromes, and word boundaries, where character positions dictate the algorithm).
>
> **Prerequisites:** Hash tables from [Chapter 6](../ch06-graphs/index.md), two-pointer traversals from [Chapter 3](../ch03-arrays/index.md), and dynamic programming from [Chapter 2](../ch02-dynamic-programming/index.md) for advanced variants.

## Core Problems

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 9.1 | Valid Anagram | counter array (+1 / -1) | $O(n)$ | [→](valid-anagram.md) |
| 9.2 | Group Anagrams | frequency-vector key | $O(n \cdot L)$ | [→](group-anagrams.md) |
| 9.3 | Isomorphic Strings | pattern encoding | $O(n)$ | [→](isomorphic-strings.md) |
| 9.4 | Longest Palindromic Substring | expand around center | $O(n^2)$ | [→](longest-palindromic-substring.md) |
| 9.5 | Longest Common Prefix | vertical scan | $O(n \cdot L)$ | [→](longest-common-prefix.md) |
| 9.6 | Reverse Words In A String | split + two pointers | $O(n)$ | [→](reverse-words-in-a-string.md) |
| 9.7 | Validate IP Address | segment validation | $O(n)$ | [→](validate-ip-address.md) |
| 9.8 | Find The Index Of The First Occurrence | Rabin-Karp rolling hash | $O(n+m)$ | [→](find-the-index-of-the-first-occurrence.md) |
| 9.9 | Number Of Matching Subsequences | 26 buckets of word-states | $O(n + W)$ | [→](number-of-matching-subsequences.md) |
| 9.10 | Find The Index Of The First Occurrence (KMP) | LPS array | $O(n+m)$ | [→](find-the-index-of-the-first-occurrence-kmp.md) |
| 9.11 | Valid Palindrome | two pointers with skip | $O(n)$ | [→](valid-palindrome.md) |
| 9.12 | Count And Say | run-length iteration | $O(\text{term})$ | [→](count-and-say.md) |
| 9.13 | Add Strings | digit-wise carry | $O(n)$ | [→](add-strings.md) |
| 9.14 | String To Integer (atoi) | phase scanner + overflow pre-check | $O(n)$ | [→](string-to-integer-atoi.md) |
| 9.15 | Text Justification | greedy pack + space split | $O(nw)$ | [→](text-justification.md) |
| 9.16 | Length Of Last Word | backward scan | $O(n)$ | [→](length-of-last-word.md) |
| 9.17 | Merge Strings Alternately | max-length loop | $O(n+m)$ | [→](merge-strings-alternately.md) |
| 9.18 | Goat Latin | word transform | $O(n)$ | [→](goat-latin.md) |
| 9.19 | Detect Capital | capital-count rules | $O(n)$ | [→](detect-capital.md) |
| 9.20 | Is Subsequence | two-pointer match | $O(|t|)$ | [→](is-subsequence.md) |
| 9.21 | String Compression | in-place run-length | $O(n)$ | [→](string-compression.md) |
| 9.22 | Custom Sort String | rank-map sort | $O(n log n)$ | [→](custom-sort-string.md) |
| 9.23 | Rank Teams By Votes | position-frequency sort | $O(vn)$ | [→](rank-teams-by-votes.md) |
| 9.24 | Valid Palindrome II | skip-one palindrome check | $O(n)$ | [→](valid-palindrome-ii.md) |
| 9.25 | String Compression III | 9-capped run-length | $O(n)$ | [→](string-compression-iii.md) |
| 9.26 | Happy Number | digit-square cycle | $O(log n)$ | [→](happy-number.md) |
| 9.27 | Multiply Strings | digit-by-digit | $O(nm)$ | [→](multiply-strings.md) |
| 9.28 | Add Binary | carry walk | $O(n)$ | [→](add-binary.md) |
| 9.29 | Palindrome Number | reverse-half compare | $O(log x)$ | [→](palindrome-number.md) |
| 9.30 | GCD Of Strings | string division | $O(n+m)$ | [→](greatest-common-divisor-of-strings.md) |
| 9.31 | Valid Number | state-machine scan | $O(n)$ | [→](valid-number.md) |
| 9.32 | Valid Word Abbreviation | two-pointer expansion | $O(n)$ | [→](valid-word-abbreviation.md) |
| 9.33 | Shortest Way To Form String | greedy scans | $O(mn)$ | [→](shortest-way-to-form-string.md) |
| 9.34 | Reverse Vowels | two-pointer swap | $O(n)$ | [→](reverse-vowels-of-a-string.md) |
| 9.35 | Excel Sheet Column Number | base-26 decode | $O(n)$ | [→](excel-sheet-column-number.md) |
| 9.36 | Maximum Value After Insertion | position scan | $O(n)$ | [→](maximum-value-after-insertion.md) |
| 9.37 | Nested List Weighted Sum | depth DFS | $O(n)$ | [→](nested-list-weighted-sum.md) |
| 9.38 | Unique Substring With Equal Digit Frequency | prefix-frequency | $O(n^3)$ | [→](unique-substring-with-equal-digit-frequency.md) |
| 9.39 | Maximum Number of Non-Overlapping Palindromic Substrings | greedy center expansion | $O(n^2)$ | [→](maximum-non-overlapping-palindromic-substrings.md) |
| 9.40 | Maximum Value of a String in an Array | linear scan with conditional base-10 parsing | $O(n)$ | [→](maximum-value-of-a-string-in-an-array.md) |
| 9.41 | Minimum Deletions to Make Character Frequencies Unique | frequency counting with greedy hash set | $O(n)$ | [→](minimum-deletions-to-make-character-frequencies-unique.md) |

## Additional Topics in the `string/` Directory

The [`src/main/kotlin/string/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/string/) directory contains further implementations across several categories: counting and pattern problems (Detect Capital, Isomorphic variants, IsSubsequence, Count Words With A Given Prefix), parsing and validation (Valid Number, Validate IP Address, Excel Sheet To Column Number, Count And Say, Goat Latin, String Compression), dynamic programming problems in `dynamic_programming/` (Edit Distance, Regular Expression Matching, Interleaving String, Palindrome Partitioning II, Longest Palindromic Subsequence), sliding-window problems in `sliding_window/` (including Longest Substring Without Repeating Characters), exact matching in `pattern_matching/`, and backtracking problems in `backtracking/` (Generate Parentheses, Word Break II, Word Square).

Additional problem pages are appended to the table above as they are completed.
