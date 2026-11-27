# Chapter 13: Tries

<img class="plate" src="../art/ch13-plate.svg" alt="Chapter 13 cover plate">

> **Source:** `src/main/kotlin/trie/`
>
> **Core principle:** A trie (prefix tree) stores *shared prefixes once*: each edge corresponds to a character along a path, and a stored word corresponds to a path from the root to a node marked as a word terminator. Prefix membership queries ("does any stored word begin with this prefix?") execute as an $O(L)$ root-to-node traversal, where $L$ is the length of the queried prefix, making the trie the canonical data structure for prefix indexing, autocomplete, and dictionary-guided search.
>
> **Prerequisites:** Tree recursion from [Chapter 5](../ch05-trees/index.md), hash maps from [Chapter 10](../ch10-hash-tables/index.md) for child-node tables, and the [Backtracking](../ch12-backtracking/index.md) template for search-intensive problems.

## Problems at a Glance

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 13.1 | Implement Trie (Prefix Tree) | insert / search / startsWith | $O(L)$ / op | [→](implement-trie.md) |
| 13.2 | Word Break I | trie + memoized DFS | $O(n^2)$ | [→](word-break.md) |
| 13.3 | Design Add And Search Words | wildcard `.` search | $O(26^L)$ worst | [→](design-add-and-search-words.md) |
| 13.4 | Count Words With A Given Prefix | prefix-count per node | $O(L)$ query | [→](count-words-with-a-given-prefix.md) |
| 13.5 | Search Suggestion System | trie + subtree collection | $O(L + k)$ / prefix | [→](search-suggestion-system.md) |
| 13.6 | Word Squares | trie-indexed backtracking | exponential | [→](word-squares.md) |
| 13.7 | Design Auto Complete System | hotness-ranked suggestions | $O(L + k)$ / input | [→](design-autocomplete-system.md) |
| 13.8 | Word Break II | prefix backtracking | $O(\text{sentences})$ | [→](word-break-ii.md) |

## Additional Implementations in `trie/`

The directory [`src/main/kotlin/trie/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/trie/) also contains `AutoCompleteSystemWithHeap.kt` (a heap-ranked variant of 13.7), `CountWordsWithAGivenPrefix_Trie_FP.kt` (a functional implementation of 13.4), `LongestCommonPrefix.kt` (a trie formulation of [9.5](../ch09-strings/longest-common-prefix.md) that follows the longest single-child path from the root), `EqualRowAndColumnPairs.kt`, and `WordSquaresShorter.kt`. Additional trie-related implementations appear in [`src/main/kotlin/string/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/string/) (Count Words With A Given Prefix) and [`src/main/kotlin/design/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/design/).

Additional problem pages are appended to the summary table above as they are completed.
