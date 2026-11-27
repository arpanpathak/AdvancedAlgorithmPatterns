# 13.1 Implement Trie (Prefix Tree)

> **Source:** [`src/main/kotlin/trie/AbstractTrie.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/trie/AbstractTrie.kt) (the minimal repository version; the full `Trie` class appears in `SearchSuggestionSystem.kt`)
> **Pattern:** insert / search / startsWith · **Core page**

## The Problem

Design and implement a **trie** (prefix tree) data structure to store and query strings over lowercase English letters. The class must support a constructor `Trie()` that initializes an empty trie, along with three operations:

- `insert(word)`: Inserts the string `word` into the trie. Inserting a word that is already present leaves the stored word set unchanged.
- `search(word)`: Returns `true` if `word` was previously inserted as a complete word, and `false` otherwise. A string that appears solely as a proper prefix of a longer stored word does not count as an exact match.
- `startsWith(prefix)`: Returns `true` if there is at least one previously inserted word whose leading characters match `prefix` (including when `prefix` equals the entire stored word), and `false` otherwise.

- Constraints: up to $3 \times 10^4$ total calls across `insert`, `search`, and `startsWith`; every `word` and `prefix` is a non-empty string of lowercase English letters (`'a'` through `'z'`) with length $\le 10$.

## Examples

**Example 1**

```
Input:
  Trie trie = new Trie();
  trie.insert("apple");
  trie.search("apple");
  trie.search("app");
  trie.startsWith("app");
  trie.insert("app");
  trie.search("app");

Output:
  [null, true, false, true, null, true]
```

Explanation:
1. `insert("apple")` adds `"apple"` to the stored set (`{"apple"}`).
2. `search("apple")` returns `true` because `"apple"` is an exact stored word.
3. `search("app")` returns `false` because `"app"` is a proper prefix of `"apple"` without being marked as a complete word.
4. `startsWith("app")` returns `true` because `"apple"` begins with `"app"`.
5. `insert("app")` marks `"app"` as a complete word (`{"apple", "app"}`).
6. `search("app")` now returns `true` because `"app"` is explicitly stored.

**Example 2**

```
Input:
  Trie trie = new Trie();
  trie.startsWith("a");
  trie.insert("bat");
  trie.insert("bat");
  trie.search("bath");
  trie.startsWith("bat");
  trie.startsWith("bath");
  trie.search("bat");

Output:
  [false, null, null, false, true, false, true]
```

Explanation:
1. `startsWith("a")` returns `false` on an empty trie because no word has been inserted.
2. Calling `insert("bat")` twice stores `"bat"` once without error (`{"bat"}`).
3. `search("bath")` returns `false` because `"bath"` extends beyond the stored path `"bat"`.
4. `startsWith("bat")` returns `true` because every word is a prefix of itself.
5. `startsWith("bath")` returns `false` because no stored word has length at least 4 starting with `"bath"`.
6. `search("bat")` returns `true` because `"bat"` is in the trie.

<figure>
<img src="../figures/ch13_implement_trie.svg" alt="Implement Trie (Prefix Tree) diagram"/>
</figure>

## Intuition: A Tree Whose Edges Are Characters

Consider the example sequence starting with `insert("apple")`. Imagine laying down a chain of five labeled edges from a shared root: `root -> a -> p -> p -> l -> e`, and flipping a boolean terminator flag (`isWord = true`) on the final `'e'` node. When `search("app")` runs next, the pointer walks three edges (`root -> a -> p -> p`) and arrives at the second `'p'` node. That node exists because `"app"` is a prefix of `"apple"` (so `startsWith("app")` returns `true`), yet its `isWord` flag is still `false` (so `search("app")` returns `false`). Calling `insert("app")` reuses those exact three edges without allocating a single new node and flips `isWord = true` on that `'p'` node in place.

To see why this structure beats hash-based indexing, let $n$ be the number of stored words and $L$ be the length of a queried or inserted string. A hash set evaluates exact membership in $O(L)$ expected time by hashing the full string, yet it cannot answer prefix queries (`startsWith`) without scanning all $n$ stored words in $O(n \cdot L)$ time. Materializing a second hash set containing every prefix of every inserted word restores $O(L)$ prefix lookup, but inflates insertion cost to $O(L^2)$ time and $O(n \cdot L^2)$ space because each word of length $L$ must copy and hash $L$ distinct prefix strings.

A **trie** (prefix tree) eliminates both bottlenecks by factoring common prefixes into a single rooted tree. Each directed edge carries one character from the alphabet, and each node represents the exact prefix spelled along the unique path from the root to that node. Every node stores two fields: a `children` transition table and a boolean `isWord` terminator flag.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every root-to-node path encodes a prefix once regardless of how many stored words share it. Exact lookup (`search`) and prefix lookup (`startsWith`) execute the identical $O(L)$ edge traversal; the boolean flag `isWord` at the terminal node is the sole distinction between exact word membership (`node != null && node.isWord`) and prefix membership (`node != null`).

</div>

<figure>
<img src="../figures/ch13_implement_trie_trace.svg" alt="Implement Trie Prefix Sharing and Terminator Invariant"/>
</figure>

The state progression below traces the example sequence, showing how node allocation and the `isWord` flag evolve step by step:

| Step | Operation | Path Traversed | Nodes Allocated | Terminal `isWord` | Return Value |
|------|-----------|----------------|-----------------|-------------------|--------------|
| `1` | `insert("apple")` | `root -> a -> p -> p -> l -> e` | `5` (`a, p, p, l, e`) | `e.isWord = true` | `void` |
| `2` | `search("apple")` | `root -> a -> p -> p -> l -> e` | `0` | `true` | `true` |
| `3` | `search("app")` | `root -> a -> p -> p` | `0` | `false` | `false` |
| `4` | `startsWith("app")` | `root -> a -> p -> p` | `0` | (not checked) | `true` |
| `5` | `insert("app")` | `root -> a -> p -> p` | `0` (path reused) | `p.isWord = true` | `void` |
| `6` | `search("app")` | `root -> a -> p -> p` | `0` | `true` | `true` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Conflating node existence with word membership causes `search("app")` to return `true` immediately after `insert("apple")`. Similarly, inserting `"app"` after `"apple"` must preserve the existing outgoing `'l'` edge on the second `'p'` node; overwriting the node instead of setting `isWord = true` in place severs `"apple"` from the trie.

</div>

**Why use a `Map` for children?** The repository defines `children = mutableMapOf<Char, TrieNode>()` (or `TreeMap` when sorted iteration is needed), which avoids allocating unused slots for sparse alphabets. A fixed 26-element array is the denser alternative for lowercase English strings (see the [pattern primer](pattern-primer.md)).

**The fold formulation:** In `AbstractTrie`, `insert` is written as `word.fold(root) { curr, char -> curr.children.getOrPut(char) { TrieNode() } }.isWord = true`, which traverses and allocates nodes in a single expression and returns the final node. The explicit loop below implements the identical traversal.

## Approach 1: Hash Set of Words and Hash Set of Prefixes

Inserting every word into a word set and every prefix of every word into a prefix set yields $O(1)$ `startsWith` queries, but raises insertion time to $O(L^2)$ and substantially increases memory consumption. A trie achieves $O(L)$ insertion and lookup while storing shared prefixes once.

## Approach 2: Prefix Tree (Repository Version, Optimal)

```kotlin
class Trie {
    data class TrieNode(
        var ch: Char = '*',
        var isWord: Boolean = false,
        var children: TreeMap<Char, TrieNode> = TreeMap()   // sorted children (repo style)
    )

    val root = TrieNode()

    /**
     * @param word word to insert
     */
    fun insert(word: String) {
        var currentNode = root
        word.forEach { ch ->
            currentNode = currentNode.children.getOrPut(ch) { TrieNode(ch) }  // walk or create
        }
        currentNode.isWord = true                            // mark the path as a word
    }

    /**
     * @param word word to look up
     * @return     true iff word was inserted exactly
     */
    fun search(word: String): Boolean {
        var currentNode = root
        word.forEach { ch ->
            currentNode = currentNode.children[ch] ?: return false    // missing char
        }
        return currentNode.isWord                            // exists as a WORD, not just a prefix
    }

    /**
     * @param prefix prefix to test
     * @return      true iff some inserted word starts with prefix
     */
    fun startsWith(prefix: String): Boolean {
        var currentNode = root
        prefix.forEach { ch ->
            currentNode = currentNode.children[ch] ?: return false
        }
        return true                                          // path exists; no isWord needed
    }
}
```

```java
public class Trie {
    private static class TrieNode {
        TrieNode[] children = new TrieNode[26];
        boolean isWord;
    }

    private final TrieNode root = new TrieNode();

    /** @param word word to insert */
    public void insert(String word) {
        TrieNode node = root;

        for (char c : word.toCharArray()) {
            if (node.children[c - 'a'] == null) node.children[c - 'a'] = new TrieNode();
            node = node.children[c - 'a'];
        }
        node.isWord = true;                                  // mark the path as a word
    }

    /**
     * @param word word to look up
     * @return     true iff word was inserted exactly
     */
    public boolean search(String word) {
        TrieNode node = walk(word);
        return node != null && node.isWord;                  // exists as a word
    }

    /**
     * @param prefix prefix to test
     * @return      true iff some inserted word starts with prefix
     */
    public boolean startsWith(String prefix) {
        return walk(prefix) != null;                         // path exists; no isWord needed
    }

    private TrieNode walk(String s) {
        TrieNode node = root;

        for (char c : s.toCharArray()) {
            if (node.children[c - 'a'] == null) return null;
            node = node.children[c - 'a'];
        }

        return node;
    }
}
```

```cpp
#include <string>
#include <unordered_map>

class Trie {
    struct Node {
        std::unordered_map<char, Node*> children;
        bool isWord = false;
        ~Node() { for (auto& [c, n] : children) delete n; }
    };

    Node* root = new Node();

    Node* walk(const std::string& s) {
        Node* node = root;

        for (char c : s) {
            if (!node->children.count(c)) return nullptr;
            node = node->children[c];
        }

        return node;
    }

public:
    /** @param word word to insert */
    void insert(std::string word) {
        Node* node = root;

        for (char c : word) {
            if (!node->children.count(c)) node->children[c] = new Node();
            node = node->children[c];
        }
        node->isWord = true;                                 // mark the path as a word
    }

    /**
     * @param word word to look up
     * @return     true iff word was inserted exactly
     */
    bool search(std::string word) {
        Node* node = walk(word);
        return node && node->isWord;                         // exists as a word
    }

    /**
     * @param prefix prefix to test
     * @return      true iff some inserted word starts with prefix
     */
    bool startsWith(std::string prefix) {
        return walk(prefix) != nullptr;                      // path exists; no isWord needed
    }
};
```

```python
class Trie:
    """@param word: word to insert"""

    class _Node:
        def __init__(self):
            self.children = {}
            self.is_word = False

    def __init__(self):
        self.root = self._Node()

    def insert(self, word: str) -> None:
        node = self.root

        for c in word:
            if c not in node.children:
                node.children[c] = self._Node()
            node = node.children[c]
        node.is_word = True                      # mark the path as a word

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.is_word    # exists as a word

    def starts_with(self, prefix: str) -> bool:
        return self._walk(prefix) is not None       # path exists; no is_word needed

    def _walk(self, s: str):
        node = self.root

        for c in s:
            if c not in node.children:
                return None
            node = node.children[c]

        return node
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    is_word: bool,
}

pub struct Trie {
    nodes: Vec<Node>,
}

impl Trie {
    pub fn new() -> Self {
        Self { nodes: vec![Node::default()] }
    }

    pub fn insert(&mut self, word: &str) {
        let mut current: NodeIndex = 0;

        for b in word.bytes() {
            let slot = (b - b'a') as usize;
            current = match self.nodes[current].children[slot] {
                Some(next) => next,
                None => {
                    let next = self.nodes.len();
                    self.nodes.push(Node::default());
                    self.nodes[current].children[slot] = Some(next);
                    next
                }
            };
        }
        self.nodes[current].is_word = true;
    }

    pub fn search(&self, word: &str) -> bool {
        self.walk(word).is_some_and(|index| self.nodes[index].is_word)
    }

    pub fn starts_with(&self, prefix: &str) -> bool {
        self.walk(prefix).is_some()
    }

    fn walk(&self, s: &str) -> Option<NodeIndex> {
        let mut current: NodeIndex = 0;

        for b in s.bytes() {
            let slot = (b - b'a') as usize;
            current = self.nodes[current].children[slot]?;
        }
        Some(current)
    }
}
```

```rust
// LeetCode Rust Signature
struct Trie {
    nodes: Vec<([Option<usize>; 26], bool)>,
}

impl Trie {
    fn new() -> Self {
        Self { nodes: vec![([None; 26], false)] }
    }

    fn insert(&mut self, word: String) {
        let mut curr = 0;

        for b in word.bytes() {
            let i = (b - b'a') as usize;
            if let Some(next) = self.nodes[curr].0[i] {
                curr = next;
            } else {
                let next = self.nodes.len();
                self.nodes.push(([None; 26], false));
                self.nodes[curr].0[i] = Some(next);
                curr = next;
            }
        }
        self.nodes[curr].1 = true;
    }

    fn search(&self, word: String) -> bool {
        self.walk(&word).is_some_and(|i| self.nodes[i].1)
    }

    fn starts_with(&self, prefix: String) -> bool {
        self.walk(&prefix).is_some()
    }

    fn walk(&self, s: &str) -> Option<usize> {
        let mut curr = 0;

        for b in s.bytes() {
            curr = self.nodes[curr].0[(b - b'a') as usize]?;
        }
        Some(curr)
    }
}
```

## Dry Run

**Input:** The example operation sequence.

```
insert("apple"): create a-p-p-l-e path, mark 'e' node isWord.

search("apple"):  walk a-p-p-l-e -> node exists, isWord=true -> true ✓
search("app"):    walk a-p-p -> node EXISTS (it's a prefix of apple) but isWord=false -> false ✓
startsWith("app"): walk a-p-p -> node exists -> true ✓   (no isWord check)

insert("app"):    walk a-p-p (already exists), mark 'p' node isWord=true.
search("app"):    walk a-p-p -> isWord=true now -> true ✓
```

The `search("app")` trace illustrates the core invariant: before `insert("app")`, the node exists as a prefix without `isWord` set; after `insert("app")`, the flag becomes `true`. Thus `isWord`, rather than node existence, determines exact word membership.

## Complexity

**Time.** Let $L$ be the length of the input word or prefix. Each operation traverses at most $L$ edges from the root:

$$
T_{\text{insert/search/startsWith}}(L) = O(L)
$$

In the algorithm, each character in the loop advances `currentNode` across a single child edge, so lookup work depends only on query length and ignores every unrelated branch in the trie.

**Space.** Each distinct prefix character across all stored words allocates one node, while shared prefixes are stored once:

$$
S = O(\text{total characters})
$$

Physically, inserting `"app"` after `"apple"` allocates zero additional nodes because the path `a -> p -> p` already exists; only previously unseen suffixes grow the tree.

## Variants and Follow-Ups

- **Design Add And Search Words** ([13.3](design-add-and-search-words.md)): Extends this trie with a `.` wildcard so that `search` becomes a branching depth-first search.
- **Count Words With A Given Prefix** ([13.4](count-words-with-a-given-prefix.md)): Augments insertion with a per-node counter so prefix-count queries run in $O(L)$ time.
- **Word Break** ([13.2](word-break.md)): Uses the trie as a dictionary index queried repeatedly inside a dynamic programming formulation.
- **Follow-up question:** *Why does `search` execute in $O(L)$ time regardless of how many words are stored?* A trie traversal follows only the edges matching the query's characters, touching at most one node per character and never inspecting unrelated branches. A hash set cannot support prefix queries with the same bound because it stores whole-word digests rather than character-by-character paths.
