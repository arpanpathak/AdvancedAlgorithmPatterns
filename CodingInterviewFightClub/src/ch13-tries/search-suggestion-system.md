# 13.5 Search Suggestion System

> **Source:** [`src/main/kotlin/trie/SearchSuggestionSystem.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/trie/SearchSuggestionSystem.kt)
> **Pattern:** trie + subtree collection · **Core page**

## The Problem

Given an array of unique product names `products` of length $n$ and a query string `searchWord` of length $L$, simulate an incremental search bar as each character of `searchWord` is typed one by one. Return a list of $L$ lists, where the $i$-th inner list ($0 \le i < L$) contains up to **three lexicographically smallest** product names from `products` that share the prefix `searchWord[0..i]`.

Lexicographical order follows standard alphabetical (ASCII) comparison from left to right. If fewer than three products share a given prefix, return all matching products in lexicographical order; if no product matches, return an empty list `[]` for that prefix and every longer prefix.

- Constraints: $1 \le n \le 1000$; all strings in `products` are unique with length $\le 30$; $1 \le L \le 1000$; all strings consist of lowercase English letters (`'a'` through `'z'`).

## Examples

**Example 1**

```
Input:  products = ["mobile", "mouse", "moneypot", "monitor", "mousepad"], searchWord = "mouse"
Output: [
  ["mobile", "moneypot", "monitor"],
  ["mobile", "moneypot", "monitor"],
  ["mouse", "mousepad"],
  ["mouse", "mousepad"],
  ["mouse", "mousepad"]
]
```

Explanation: In lexicographical order, the catalog is `["mobile", "moneypot", "monitor", "mouse", "mousepad"]`. Evaluating each typed prefix of `"mouse"`:
- `"m"`: all 5 products match; the 3 smallest are `["mobile", "moneypot", "monitor"]`.
- `"mo"`: all 5 products still match; the 3 smallest remain `["mobile", "moneypot", "monitor"]`.
- `"mou"`: only `"mouse"` and `"mousepad"` match, yielding `["mouse", "mousepad"]`.
- `"mous"` and `"mouse"`: both `"mouse"` and `"mousepad"` continue to match, yielding `["mouse", "mousepad"]` for each.

**Example 2**

```
Input:  products = ["bags", "baggage", "banner", "box"], searchWord = "bagz"
Output: [
  ["baggage", "bags", "banner"],
  ["baggage", "bags", "banner"],
  ["baggage", "bags"],
  []
]
```

Explanation: Sorted lexicographically, the catalog is `["baggage", "bags", "banner", "box"]` (because `'g' < 's'` at index 3 of `"baggage"` vs `"bags"`).
- `"b"`: all 4 products match; returning the first 3 gives `["baggage", "bags", "banner"]`.
- `"ba"`: 3 products match (`"box"` is excluded), giving `["baggage", "bags", "banner"]`.
- `"bag"`: 2 products match (`"banner"` is excluded), giving `["baggage", "bags"]`.
- `"bagz"`: no product begins with `"bagz"`, so the result is `[]`.

<figure>
<img src="../figures/ch13_search_suggestion_system.svg" alt="Search Suggestion System diagram"/>
</figure>

## Intuition: Walk to the Prefix Node and Collect Its Subtree

Trace the example with `products = ["mobile", "mouse", "moneypot", "monitor", "mousepad"]` and `searchWord = "mouse"`. After inserting all five products into a trie whose children are ordered alphabetically, typing `'m'` then `'o'` steps two edges to the `"mo"` node; every one of the five products lives beneath that node, and walking its subtree in `'a'..'z'` child order visits `"mobile"`, `"moneypot"`, and `"monitor"` first. Typing the third letter `'u'` steps one edge deeper to `"mou"`, immediately discarding `"mobile"`, `"moneypot"`, and `"monitor"` and isolating a tiny subtree containing only `"mouse"` and `"mousepad"`.

To see what this avoids, let $n = |\text{products}|$ be the catalog size, $L = |\text{searchWord}|$ be the number of typed characters, and $M$ be the maximum product length. Filtering the entire `products` array on every typed character of `searchWord` and sorting the matches costs $O(L \cdot n \cdot \log n \cdot M)$ time. Repeatedly scanning non-matching products discards the fact that successive prefixes (`"m"`, `"mo"`, `"mou"`, ...) form a strictly nested chain of subsets.

A trie indexed by sorted child edges (`TreeMap<Char, TrieNode>` or a fixed 26-slot array traversed from `'a'` to `'z'`) solves both prefix localization and lexicographic ordering simultaneously. For any prefix `P`, walking to the unique node representing `P` isolates the exact subtree of matching products; a depth-first preorder traversal of that subtree visits terminal nodes (`isWord == true`) in **exact lexicographic order** with zero post-sorting.

<div class="callout keyidea">
<span class="label">Key idea</span>

Ordered child iteration (`TreeMap` or ascending `'a'..'z'` array indices) makes preorder depth-first search over the prefix subtree emit completions in sorted lexicographic order automatically. Retaining only the first three matches (or halting the traversal as soon as `results.size == 3`) bounds collection work independently of total catalog size.

</div>

For `products = ["mobile", "mouse", "moneypot", "monitor", "mousepad"]` and `searchWord = "mouse"`, the table below traces each typed character and the resulting subtree slice:

| Step | Typed Char | Active Prefix | Prefix Node Reached | Sorted Subtree Words | Top-3 Returned |
|------|------------|---------------|---------------------|----------------------|----------------|
| `1` | `'m'` | `"m"` | `m` | `mobile, moneypot, monitor, mouse, mousepad` | `["mobile", "moneypot", "monitor"]` |
| `2` | `'o'` | `"mo"` | `m -> o` | `mobile, moneypot, monitor, mouse, mousepad` | `["mobile", "moneypot", "monitor"]` |
| `3` | `'u'` | `"mou"` | `m -> o -> u` | `mouse, mousepad` | `["mouse", "mousepad"]` |
| `4` | `'s'` | `"mous"` | `m -> o -> u -> s` | `mouse, mousepad` | `["mouse", "mousepad"]` |
| `5` | `'e'` | `"mouse"` | `m -> o -> u -> s -> e` | `mouse, mousepad` | `["mouse", "mousepad"]` |

<div class="callout warn">
<span class="label">Cursor-reset trap</span>

When advancing an incremental cursor node across characters of `searchWord`, once a transition is missing (`current == null`), every longer prefix is also absent and must emit an empty list `[]`. Re-initializing `current` back to `root` after a miss would erroneously match suffixes of `searchWord` instead of prefixes.

</div>

**Truncating to three results:** Collecting all matches in the subtree and slicing the first three (`take(3)`) is concise and tractable for $n \le 1000$. In production systems with large catalogs, the depth-first search should terminate early as soon as `results.size == 3`, as demonstrated in the Rust implementations below.

**Per-prefix walk cost:** Because `searchWord` has $L$ prefixes, restarting each lookup at the root incurs $O(L^2)$ total walk steps plus collection overhead. Maintaining a cursor node that advances by one character per step reduces the walk total to $O(L)$.

## Approach 1: Sort Once and Binary-Search per Prefix ($O(nL \log n)$)

Sorting `products` once and locating the first matching index per prefix via binary search, then inspecting at most the next three entries, avoids constructing a trie altogether. The trie architecture below provides a reusable index that generalizes directly to [13.6](word-squares.md) and [13.7](design-autocomplete-system.md).

## Approach 2: Trie Walk with Ordered Subtree Collection (Repository Version, Optimal)

```kotlin
import java.lang.StringBuilder
import java.util.*

class Trie {
    data class TrieNode(
        var ch: Char = '*',
        var isWord: Boolean = false,
        var children: TreeMap<Char, TrieNode> = TreeMap()   // sorted: lexicographic order for free
    )

    val root = TrieNode()

    fun insert(word: String) {
        var currentNode = root
        word.forEach { ch -> currentNode = currentNode.children.getOrPut(ch) { TrieNode(ch) } }
        currentNode.isWord = true
    }

    /**
     * @param word prefix to complete
     * @return     all stored words with this prefix (lexicographically sorted)
     */
    fun search(word: String): List<String> {
        val results = mutableListOf<String>()
        var currentNode = root

        word.forEach { ch -> currentNode = currentNode.children[ch] ?: return results }
        collectWords(currentNode, word, results)          // subtree DFS
        return results
    }

    fun collectWords(node: TrieNode?, prefix: String, results: MutableList<String>) {
        if (node == null) return
        if (node.isWord) results.add(prefix)              // this path is a word

        for ((ch, childNode) in node.children) {
            collectWords(childNode, prefix + ch, results)
        }
    }
}

class SearchSuggestionSystem {
    /**
     * @param products  product catalog
     * @param searchWord typed character by character
     * @return          top-3 lexicographic matches for each prefix of searchWord
     */
    fun suggestedProducts(products: Array<String>, searchWord: String): List<List<String>> {
        val trie = Trie()
        val result = mutableListOf<List<String>>()
        val prefixSearchString = StringBuilder()

        products.forEach { trie.insert(it) }

        searchWord.forEach { ch ->
            prefixSearchString.append(ch)
            result.add(trie.search(prefixSearchString.toString()).take(3))   // top 3
        }
        return result
    }
}
```

```java
import java.util.*;

public class SearchSuggestionSystem {
    private static class TrieNode {
        Map<Character, TrieNode> children = new TreeMap<>();   // sorted: lexicographic order
        boolean isWord;
    }

    private final TrieNode root = new TrieNode();

    private void insert(String word) {
        TrieNode node = root;

        for (char c : word.toCharArray()) node = node.children.computeIfAbsent(c, k -> new TrieNode());
        node.isWord = true;
    }

    private List<String> search(String prefix) {
        List<String> results = new ArrayList<>();
        TrieNode node = root;

        for (char c : prefix.toCharArray()) {
            node = node.children.get(c);
            if (node == null) return results;
        }
        collect(node, prefix, results);                      // subtree DFS
        return results;
    }

    private void collect(TrieNode node, String prefix, List<String> results) {
        if (node.isWord) results.add(prefix);                // this path is a word
        for (Map.Entry<Character, TrieNode> e : node.children.entrySet()) {
            collect(e.getValue(), prefix + e.getKey(), results);
        }
    }

    /**
     * @param products   product catalog
     * @param searchWord typed character by character
     * @return           top-3 lexicographic matches for each prefix of searchWord
     */
    public List<List<String>> suggestedProducts(String[] products, String searchWord) {
        for (String p : products) insert(p);

        List<List<String>> result = new ArrayList<>();
        StringBuilder prefix = new StringBuilder();

        for (char c : searchWord.toCharArray()) {
            prefix.append(c);
            result.add(search(prefix.toString()).stream().limit(3).toList());
        }

        return result;
    }
}
```

```cpp
#include <map>
#include <string>
#include <vector>

class SearchSuggestionSystem {
    struct Node {
        std::map<char, Node*> children;                    // sorted: lexicographic order
        bool isWord = false;
    };

    Node* root = new Node();

    void insert(const std::string& word) {
        Node* node = root;

        for (char c : word) {
            if (!node->children.count(c)) node->children[c] = new Node();
            node = node->children[c];
        }
        node->isWord = true;
    }

    void collect(Node* node, const std::string& prefix, std::vector<std::string>& out) {
        if (node->isWord) out.push_back(prefix);            // this path is a word
        for (auto& [ch, child] : node->children) {
            collect(child, prefix + ch, out);
        }
    }

    std::vector<std::string> search(const std::string& prefix) {
        Node* node = root;

        for (char c : prefix) {
            if (!node->children.count(c)) return {};
            node = node->children[c];
        }
        std::vector<std::string> out;
        collect(node, prefix, out);                         // subtree DFS
        return out;
    }

public:
    /**
     * @param products   product catalog
     * @param searchWord typed character by character
     * @return           top-3 lexicographic matches for each prefix of searchWord
     */
    std::vector<std::vector<std::string>> suggestedProducts(std::vector<std::string>& products,
                                                            std::string searchWord) {
        for (auto& p : products) insert(p);

        std::vector<std::vector<std::string>> result;
        std::string prefix;

        for (char c : searchWord) {
            prefix += c;
            auto all = search(prefix);
            if (all.size() > 3) all.resize(3);              // top 3
            result.push_back(all);
        }

        return result;
    }
};
```

```python
def suggested_products(products: list[str], search_word: str) -> list[list[str]]:
    """
    @param products:   product catalog
    @param search_word: typed character by character
    @return:           top-3 lexicographic matches for each prefix of search_word
    """
    trie = {}

    for word in products:                    # build the trie
        node = trie

        for c in word:
            node = node.setdefault(c, {})
        node["#"] = True                     # word-end marker

    def collect(node, prefix: str) -> list[str]:
        words = []
        if "#" in node:
            words.append(prefix)             # this path is a word
        for c in sorted(k for k in node if k != "#"):
            words.extend(collect(node[c], prefix + c))

        return words

    result = []
    prefix = ""
    node = trie

    for c in search_word:
        prefix += c
        node = node.get(c, {})               # if missing, node becomes empty -> no matches
        result.append(collect(node, prefix)[:3])    # top 3

    return result
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    is_word: bool,
}

struct SuggestionTrie {
    nodes: Vec<Node>,
}

impl SuggestionTrie {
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
        }
        self.nodes[current].is_word = true;
    }

    fn step(&self, node: NodeIndex, b: u8) -> Option<NodeIndex> {
        self.nodes[node].children[(b - b'a') as usize]
    }

    fn collect_top(&self, node: NodeIndex, buf: &mut String, limit: usize, out: &mut Vec<String>) {
        if out.len() == limit {
            return;
        }
        if self.nodes[node].is_word {
            out.push(buf.clone());
        }

        for (slot, &child) in self.nodes[node].children.iter().enumerate() {
            let Some(next) = child else { continue };
            buf.push((b'a' + slot as u8) as char);
            self.collect_top(next, buf, limit, out);
            buf.pop();
            if out.len() == limit {
                return;
            }
        }
    }
}

pub fn suggested_products(products: &[&str], search_word: &str) -> Vec<Vec<String>> {
    let mut trie = SuggestionTrie::new();

    for product in products {
        trie.insert(product);
    }

    let mut result = Vec::with_capacity(search_word.len());
    let mut current: Option<NodeIndex> = Some(0);
    let mut prefix = String::new();

    for b in search_word.bytes() {
        prefix.push(b as char);
        current = current.and_then(|node| trie.step(node, b));

        let Some(node) = current else {
            result.push(Vec::new());
            continue;
        };

        let mut matches = Vec::with_capacity(3);
        trie.collect_top(node, &mut prefix, 3, &mut matches);
        result.push(matches);
    }

    result
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    pub fn suggested_products(products: Vec<String>, search_word: String) -> Vec<Vec<String>> {
        let mut nodes = vec![([None::<usize>; 26], false)];

        for product in &products {
            let mut curr = 0;

            for b in product.bytes() {
                let slot = (b - b'a') as usize;
                if let Some(next) = nodes[curr].0[slot] {
                    curr = next;
                } else {
                    let next = nodes.len();
                    nodes.push(([None; 26], false));
                    nodes[curr].0[slot] = Some(next);
                    curr = next;
                }
            }
            nodes[curr].1 = true;
        }

        fn collect(
            node: usize,
            buf: &mut String,
            nodes: &[([Option<usize>; 26], bool)],
            out: &mut Vec<String>,
        ) {
            if out.len() == 3 {
                return;
            }
            if nodes[node].1 {
                out.push(buf.clone());
            }

            for (slot, &child) in nodes[node].0.iter().enumerate() {
                let Some(next) = child else { continue };
                buf.push((b'a' + slot as u8) as char);
                collect(next, buf, nodes, out);
                buf.pop();
                if out.len() == 3 {
                    return;
                }
            }
        }

        let mut result = Vec::with_capacity(search_word.len());
        let mut curr: Option<usize> = Some(0);
        let mut prefix = String::new();

        for b in search_word.bytes() {
            prefix.push(b as char);
            curr = curr.and_then(|n| nodes[n].0[(b - b'a') as usize]);
            let mut matches = Vec::new();
            if let Some(node) = curr {
                collect(node, &mut prefix, &nodes, &mut matches);
            }
            result.push(matches);
        }

        result
    }
}
```

## Dry Run

**Input:** `products = ["mobile","mouse","moneypot","monitor","mousepad"]`, `searchWord = "mouse"`.

```
trie built; TreeMap children keep each node's children sorted ('m' has children 'o' only...).

prefix "m": walk to m-node; collect subtree -> [mobile, moneypot, monitor] (sorted by TreeMap
            traversal) -> take 3 -> ["mobile","moneypot","monitor"] ✓
prefix "mo": walk m->o; collect -> [mobile, moneypot, monitor] -> same three ✓
prefix "mou": walk m->o->u; collect -> [mouse, mousepad] -> take 3 (only 2) ✓
prefix "mous": -> [mouse, mousepad] ✓
prefix "mouse": -> [mouse, mousepad] ✓
```

Because `TreeMap` iterates keys in sorted order, traversing the subtree under `"m"` emits `"mobile"`, `"moneypot"`, and `"monitor"` in lexicographic order without an explicit sorting pass.

## Complexity

**Time.** Let $L = |\text{searchWord}|$ be the number of queried prefixes and $k$ be the number of nodes visited in the matching subtree per query. For each prefix of length $1, 2, \dots, L$, walking from the root takes up to $O(L)$ time and collecting completions from that subtree takes $O(k)$ time:

$$
T(L, k) = O(L^2 + L \cdot k) \text{ over all prefixes}
$$

In the algorithm, the $O(L^2)$ term comes from restarting `trie.search` at `root` for each growing prefix (which drops to $O(L)$ when advancing a persistent cursor node as in the Rust variants), while the $O(L \cdot k)$ term reflects the preorder subtree traversal at each prefix step.

**Space.** Memory is proportional to the total number of distinct prefix characters stored across all products:

$$
S = O(\text{total characters})
$$

Each product character allocates at most one trie node, and shared prefixes such as `"mous"` in `"mouse"` and `"mousepad"` reuse the same path.

## Variants and Follow-Ups

- **Count Words With A Given Prefix** ([13.4](count-words-with-a-given-prefix.md)): Maintains an integer count per node instead of collecting full words from the subtree.
- **Design Autocomplete System** ([13.7](design-autocomplete-system.md)): Ranks collected sentences by a per-node hotness score rather than pure lexicographic order.
- **Word Squares** ([13.6](word-squares.md)): Precomputes candidate word indices at every prefix node to serve backtracking queries without subtree traversal.
- **Follow-up question:** *Why store children in a `TreeMap` instead of a `HashMap`?* The specification requires lexicographically smallest suggestions. A `TreeMap` (or a fixed 26-element array) yields sorted edge iteration automatically, allowing `.take(3)` (or early termination at 3 matches) without sorting the collected list afterward.
