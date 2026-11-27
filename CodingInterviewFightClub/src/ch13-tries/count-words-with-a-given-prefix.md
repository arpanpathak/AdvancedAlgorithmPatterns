# 13.4 Count Words With A Given Prefix

> **Source:** [`src/main/kotlin/trie/CountWordsWithAGivenPrefix_Trie.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/trie/CountWordsWithAGivenPrefix_Trie.kt)
> **Pattern:** prefix-count per node · **Core page**

## The Problem

Given an array of strings `words` of length $n$ and a target string `prefix` of length $L$, return the **count of strings** in `words` that begin with `prefix`. Formally, a string $w \in \text{words}$ has `prefix` as a prefix if and only if $|w| \ge L$ and $w[0..L-1] = \text{prefix}$.

An exact match ($w = \text{prefix}$) counts as a valid prefix match. A substring appearing strictly after index `0` (in the middle or at the end of $w$) does not qualify. If `words` contains duplicate entries, each matching index in `words` is counted separately.

- Constraints: $1 \le n \le 100$; $1 \le |w|, |prefix| \le 100$; all strings consist of lowercase English letters (`'a'` through `'z'`).

## Examples

**Example 1**

```
Input:  words = ["pay", "attention", "practice", "attend"], prefix = "at"
Output: 2
```

Explanation: Checking the first 2 characters of each word against `"at"`:
- `"pay"` starts with `"pa"` (no match).
- `"attention"` starts with `"at"` (match 1).
- `"practice"` starts with `"pr"` (no match).
- `"attend"` starts with `"at"` (match 2).

Exactly 2 words start with `"at"`.

**Example 2**

```
Input:  words = ["leetcode", "win", "loops", "success"], prefix = "code"
Output: 0
```

Explanation: None of the four words begins with `"code"`. Although `"leetcode"` contains `"code"` at indices `4..7`, that occurrence is a suffix rather than a leading prefix starting at index `0`, so the count is `0`.

**Example 3**

```
Input:  words = ["app", "apple", "app", "ap"], prefix = "app"
Output: 3
```

Explanation:
- Index `0` (`"app"`): exact match of length 3 (match 1).
- Index `1` (`"apple"`): starts with `"app"` (match 2).
- Index `2` (`"app"`): duplicate entry counted separately (match 3).
- Index `3` (`"ap"`): length is $2 < 3$, so it cannot have `"app"` as a prefix.

Total matching entries: `3`.

<figure>
<img src="../figures/ch13_count_words_with_a_given_prefix.svg" alt="Count Words With A Given Prefix diagram"/>
</figure>

## Intuition: Count Words Passing Through Each Node

Trace the first example with `words = ["pay", "attention", "practice", "attend"]` and `prefix = "at"`. Imagine attaching a small turnstile counter (`prefixCount`) to every node in the trie. Inserting `"attention"` walks `a -> t -> t -> e -> n -> t -> i -> o -> n` and clicks each node's counter from `0` to `1`. Later, inserting `"attend"` walks the exact same first five edges (`a -> t -> t -> e -> n`) and clicks each of their counters from `1` to `2` before branching to `'d'`. When the query `"at"` arrives, the algorithm walks just two edges (`root -> a -> t`) and reads `2` directly off the `'t'` node without inspecting any deeper nodes.

To compare this against direct approaches, let $n = |\text{words}|$ be the number of stored words and $L$ be the length of the query prefix (or word). Scanning every entry in `words` with `startsWith(prefix)` takes $O(n \cdot L)$ time per query. For a single query on a small list, a linear scan is acceptable, yet under repeated queries or dynamic insertions it rescans unrelated words on every lookup. Even a standard trie without augmentation would still require traversing the entire subtree below the prefix node to count terminal `isWord` flags, which degrades to $O(n \cdot L)$ when many words share the queried prefix.

Augmenting each trie node with an integer **`prefixCount`** eliminates subtree traversal completely. By definition, a stored word $w$ has query prefix $P$ if and only if the root-to-terminal path of $w$ passes through the unique node representing $P$. Therefore, **incrementing `prefixCount` on every node visited during insertion** (from the first character through the terminal character) maintains an exact running total at every prefix node. In the code, `current.prefixCount++` executes once per edge traversed in `buildTrie`, so `findPrefixNode(prefix)` answers any count query by reading one integer without visiting any descendant node.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every word contributes $+1$ to `prefixCount` along all and only its own prefixes during insertion. Answering a prefix-count query reduces to walking $L = |\text{prefix}|$ edges and reading a single integer in $O(L)$ time, independent of dictionary size $n$ and subtree cardinality.

</div>

The state table below traces `buildTrie` on `words = ["pay", "attention", "practice", "attend"]` and subsequent queries:

| Step | Operation | Nodes Touched (with updated `prefixCount`) | Query Result |
|------|-----------|--------------------------------------------|--------------|
| `1` | Insert `"pay"` | `p(1) -> a(1) -> y(1)` | - |
| `2` | Insert `"attention"` | `a(1) -> t(1) -> t(1) -> e(1) -> n(1) -> t(1) -> i(1) -> o(1) -> n(1)` | - |
| `3` | Insert `"practice"` | `p(2) -> r(1) -> a(1) -> c(1) -> t(1) -> i(1) -> c(1) -> e(1)` | - |
| `4` | Insert `"attend"` | `a(2) -> t(2) -> t(2) -> e(2) -> n(2) -> d(1)` | - |
| `5` | Query `"at"` | Walk `root -> a(2) -> t(2)` | `2` |
| `6` | Query `"code"` | Walk `root -> 'c'` (edge absent) | `0` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Incrementing `prefixCount` only on internal nodes (or skipping the terminal character) undercounts exact-match prefixes: querying `"pay"` when `"pay"` is stored must return `1`, because every word is a prefix of itself. Incrementing `current.prefixCount++` immediately after stepping into each character node covers both proper prefixes and exact matches uniformly.

</div>

**Comparison with a precomputed prefix-count map:** Tallying every prefix into a `Map<String, Int>` requires $O(n \cdot L^2)$ character-copying time to allocate all prefix substrings and consumes $O(n \cdot L^2)$ memory. A trie shares prefix paths in $O(\text{total characters})$ space and supports incremental word insertions in $O(L)$ time without re-hashing prefixes.

## Approach 1: Linear Scan with `startsWith` ($O(nL)$ per Query)

Evaluating `words.count { it.startsWith(prefix) }` is concise and sufficient for a single query at small input sizes. The trie formulation amortizes build cost across repeated queries.

## Approach 2: Trie with Per-Node Prefix Counts (Repository Version, Optimal)

```kotlin
class CountWordsWithAGivenPrefix_Trie {
    data class TrieNode(
        val ch: Char = '_',
        val children: MutableMap<Char, TrieNode> = mutableMapOf(),
        var prefixCount: Int = 0                        // words passing through this node
    )

    var root = TrieNode()

    /**
     * @param words  word list
     * @param prefix prefix to count
     * @return       number of words with the given prefix
     */
    fun prefixCount(words: Array<String>, prefix: String): Int {
        buildTrie(words, root)
        return findPrefixNode(prefix)?.prefixCount ?: 0
    }

    private fun buildTrie(words: Array<String>, root: TrieNode) {
        for (word in words) {
            var current = root
            for (ch in word) {
                current = current.children.getOrPut(ch) { TrieNode(ch) }
                current.prefixCount++                   // this word passes through here
            }
        }
    }

    private fun findPrefixNode(prefix: String): TrieNode? {
        var current = root
        for (ch in prefix) {
            current = current.children[ch] ?: return null   // prefix absent
        }
        return current
    }
}
```

```java
import java.util.*;

public class CountWordsWithAGivenPrefix {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        int prefixCount = 0;                            // words passing through this node
    }

    /**
     * @param words  word list
     * @param prefix prefix to count
     * @return       number of words with the given prefix
     */
    public int prefixCount(String[] words, String prefix) {
        TrieNode root = new TrieNode();

        for (String word : words) {
            TrieNode node = root;

            for (char c : word.toCharArray()) {
                node = node.children.computeIfAbsent(c, k -> new TrieNode());
                node.prefixCount++;                     // this word passes through here
            }
        }

        TrieNode node = root;

        for (char c : prefix.toCharArray()) {
            node = node.children.get(c);
            if (node == null) return 0;                 // prefix absent
        }

        return node.prefixCount;
    }
}
```

```cpp
#include <string>
#include <unordered_map>
#include <vector>

class CountWordsWithAGivenPrefix {
    struct Node {
        std::unordered_map<char, Node*> children;
        int prefixCount = 0;                            // words passing through this node
    };

public:
    /**
     * @param words  word list
     * @param prefix prefix to count
     * @return       number of words with the given prefix
     */
    int prefixCount(std::vector<std::string>& words, std::string prefix) {
        Node* root = new Node();

        for (auto& word : words) {
            Node* node = root;

            for (char c : word) {
                if (!node->children.count(c)) node->children[c] = new Node();
                node = node->children[c];
                node->prefixCount++;                    // this word passes through here
            }
        }

        Node* node = root;

        for (char c : prefix) {
            if (!node->children.count(c)) return 0;     // prefix absent
            node = node->children[c];
        }

        return node->prefixCount;
    }
};
```

```python
def prefix_count(words: list[str], prefix: str) -> int:
    """
    @param words:  word list
    @param prefix: prefix to count
    @return:       number of words with the given prefix
    """
    trie = {}

    for word in words:                       # build the trie with per-node counts
        node = trie

        for c in word:
            if c not in node:
                node[c] = {}
            node = node[c]
            node["count"] = node.get("count", 0) + 1   # this word passes through here

    node = trie

    for c in prefix:
        if c not in node:
            return 0                         # prefix absent
        node = node[c]

    return node.get("count", 0)
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    prefix_count: i32,
}

struct PrefixTrie {
    nodes: Vec<Node>,
}

impl PrefixTrie {
    fn new() -> Self {
        Self { nodes: vec![Node::default()] }
    }

    fn insert(&mut self, word: &str) {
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
            self.nodes[current].prefix_count += 1;
        }
    }

    fn count_prefix(&self, prefix: &str) -> i32 {
        let mut current: NodeIndex = 0;

        for b in prefix.bytes() {
            let slot = (b - b'a') as usize;
            let Some(next) = self.nodes[current].children[slot] else {
                return 0;
            };
            current = next;
        }
        self.nodes[current].prefix_count
    }
}

pub fn prefix_count(words: &[&str], prefix: &str) -> i32 {
    let mut trie = PrefixTrie::new();

    for word in words {
        trie.insert(word);
    }

    trie.count_prefix(prefix)
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    pub fn prefix_count(words: Vec<String>, prefix: String) -> i32 {
        let mut nodes = vec![([None::<usize>; 26], 0i32)];

        for word in &words {
            let mut curr = 0;

            for b in word.bytes() {
                let slot = (b - b'a') as usize;
                if let Some(next) = nodes[curr].0[slot] {
                    curr = next;
                } else {
                    let next = nodes.len();
                    nodes.push(([None; 26], 0));
                    nodes[curr].0[slot] = Some(next);
                    curr = next;
                }
                nodes[curr].1 += 1;
            }
        }

        let mut curr = 0;

        for b in prefix.bytes() {
            let Some(next) = nodes[curr].0[(b - b'a') as usize] else {
                return 0;
            };
            curr = next;
        }
        nodes[curr].1
    }
}
```

### Functional Variant: `CountWordsWithAGivenPrefix_Trie_FP.kt`

The repository also includes a functional formulation of the same trie using `fold` and `getOrPut`, expressing each traversal as a single expression chain:

```kotlin
// sketch of the FP trie (CountWordsWithAGivenPrefix_Trie_FP.kt)
// class TrieNode(val children: MutableMap<Char, TrieNode> = mutableMapOf(), var count: Int = 0)
// insert(word): word.fold(root) { node, c -> node.children.getOrPut(c) { TrieNode() } }
//     .also { it.count++ }            — the whole insertion is a fold + also
// countPrefix(prefix): prefix.fold(root) { node, c -> node.children[c] ?: return 0 }
//     .let { it.count }
```

In this variant, `fold` over the characters of a string represents the root-to-node descent: `getOrPut` allocates missing nodes on insertion, and the Elvis operator (`?: return 0`) exits early when a prefix edge is absent. Both the imperative and functional versions execute the same node transitions.

## Dry Run

**Input:** `words = ["pay","attention","practice","attend"]`, `prefix = "at"`.

```
buildTrie (prefixCount incremented on every node visited):
  "pay":     p(1) -> a(1) -> y(1)
  "attention": a(1) -> t(1) -> t(1) -> e(1) -> n(1) -> t(1) -> i(1) -> o(1) -> n(1)
  "practice": p(2) -> r(1) -> a(2) -> c(1) -> t(2) -> i(2) -> c(1) -> e(1)
  "attend":  a(2) -> t(2) -> t(2) -> e(2) -> n(2) -> d(1)

query "at": walk a(2) -> t(2).  prefixCount = 2 ✓  (attention, attend)

query "code": walk c? root has p,a only -> null -> 0 ✓
```

Because `"attention"` and `"attend"` share the `a -> t -> t` prefix path, the node representing `"at"` accumulates both insertions. Answering the query requires only a two-step walk and a single integer read.

## Complexity

**Time.** Let $L = |\text{prefix}|$ be the length of the queried prefix. Construction processes every character of every word once, while each query traverses at most $L$ edges from the root:

$$
T_{\text{build}} = O(\text{total chars}), \qquad T_{\text{query}}(L) = O(L)
$$

In the algorithm, `buildTrie` increments `prefixCount` along each inserted character in one pass, and `findPrefixNode` steps through at most $L$ child pointers before returning either `0` (on a missing edge) or `current.prefixCount`.

**Space.** Memory is proportional to the total number of distinct prefix characters stored across all trie nodes:

$$
S = O(\text{total chars})
$$

Each node adds only a single integer counter to the base trie footprint, while shared prefixes such as `"atten"` reuse the same nodes.

## Variants and Follow-Ups

- **Search Suggestion System** ([13.5](search-suggestion-system.md)): Replaces the integer counter with subtree collection to enumerate matching words under a prefix node.
- **Design Autocomplete System** ([13.7](design-autocomplete-system.md)): Stores a hotness score per sentence node to rank candidate completions.
- **Longest Common Prefix** ([`src/main/kotlin/trie/LongestCommonPrefix.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/trie/LongestCommonPrefix.kt)): Solves [9.5](../ch09-strings/longest-common-prefix.md) by following the longest single-child path from the root.
- **Follow-up question:** *Why maintain counts during insertion instead of computing them at query time?* Incrementing during insertion charges each word's cost once, whereas a query-time count would rescan either all words ($O(nL)$) or the entire subtree under the prefix node. Precomputing counts at insertion time amortizes work across all subsequent queries.
