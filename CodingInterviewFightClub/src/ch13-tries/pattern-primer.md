# 13.0 Pattern Primer: The Prefix Structure

A **trie** (prefix tree) is a rooted tree in which each *edge* represents a character and each *node* represents the prefix spelled by the path from the root to that node. Words that share a common prefix share the corresponding path: storing `"cat"`, `"car"`, and `"cart"` allocates the edges `c -> a` once and then splits at `'a'` into `'t'` (ending `"cat"`) and `'r'` (ending `"car"`, with one more edge `'t'` ending `"cart"`). This representation yields two fundamental properties:

- **insert**, **search**, and **startsWith** each execute in $O(L)$ time, where $L$ denotes the word or prefix length, *independent of the total number of stored words $n$*.
- Prefix queries ("which stored words begin with `ca`?") require no full-dictionary scan: the algorithm traverses two edges (`c -> a`) to the node representing `"ca"` and inspects only its subtree.

<figure>
<img src="../figures/ch13_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

By contrast, a hash set indexes *whole words* rather than prefixes; answering `startsWith` against a hash set of $n$ words of length up to $L$ requires a linear scan in $O(nL)$ time because each stored word must be inspected individually.

<div class="callout keyidea">
<span class="label">Key idea</span>

A trie trades per-character node storage for $O(L)$ prefix lookup independent of dictionary size $n$. The boolean terminator flag (`isWord`) distinguishes a stored word from a proper prefix of a longer word.

</div>

## Node Anatomy

```kotlin
class TrieNode {
    val children = mutableMapOf<Char, TrieNode>()   // or a fixed 26-slot array
    var isWord = false                               // is the path root->here a stored word?
    // optional per-problem cargo:
    var prefixCount = 0                              // [13.4] words passing through
    val wordIndices = mutableListOf<Int>()           // [13.6] words whose prefix this is
    var hotness = 0                                  // [13.7] ranking scores
}
```

**`isWord` separates a prefix from a stored word.** Storing `"car"` does not make `"ca"` a stored word: only nodes with `isWord == true` denote complete entries. Omitting this flag, or conflating node existence with word membership, is a common implementation defect, particularly when querying a prefix of a longer stored word (`insert("cart")` followed by `search("car")` must return `false`).

**Children as a `Map` versus a fixed array:** A `Map<Char, TrieNode>` is space-efficient for sparse or large alphabets (the convention used in the repository), whereas a fixed 26-slot array offers faster direct indexing for dense lowercase English alphabets at a higher memory footprint per node.

## Fundamental Operations and Patterns

**Insertion via iterative descent or fold.** Traverse the characters of the word, allocating missing child nodes with `getOrPut`, and set `isWord = true` on the terminal node. In `AbstractTrie`, this traversal is expressed as a single `fold`.

**Exact search versus prefix search.** Traverse the characters of the query; if any transition is absent, return `false`. Upon reaching the final node, `search` returns `isWord`, whereas `startsWith` returns `true` unconditionally. That single check constitutes the complete operational distinction between word membership and prefix membership.

**Wildcard branching** ([13.3](design-add-and-search-words.md)): A `.` character matches any child edge, transforming the deterministic walk into a depth-first search that branches across all existing children at that position. The worst-case time complexity is exponential in the number of wildcards, though trie sparsity prunes dead branches in practice.

**Subtree collection** ([13.5](search-suggestion-system.md), [13.7](design-autocomplete-system.md)): After traversing to the prefix node, perform a depth-first traversal over its subtree to collect every path ending at a marked word node. Results can be aggregated or ranked using per-node metadata: [13.4](count-words-with-a-given-prefix.md) increments prefix counts during insertion, and [13.7](design-autocomplete-system.md) accumulates hotness scores at sentence terminators.

**Trie as a prefix index** ([13.2](word-break.md), [13.6](word-squares.md)): The trie answers prefix queries in $O(L)$ time instead of scanning a dictionary, while an outer dynamic programming or backtracking routine queries the trie at each decision point. In these problems, the trie acts as an indexing accelerator for the surrounding search algorithm.

## Complexity Intuition

Let $n$ be the number of stored words, $L$ be the length of the inserted or queried string, and $k$ be the number of nodes in a queried prefix subtree. Each basic operation (`insert`, `search`, and `startsWith`) follows at most one outgoing edge per character, executing in $O(L)$ time *regardless of the dictionary size $n$*. Total memory is $O(\text{total characters})$, with shared prefixes stored once along a common root-to-node path. Queries that enumerate completions incur an additional $O(k)$ cost proportional to the size of the traversed subtree beneath the prefix node.
