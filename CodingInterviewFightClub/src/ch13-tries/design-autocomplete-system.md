# 13.7 Design Auto Complete System

> **Source:** [`src/main/kotlin/trie/AutoCompleteSystem.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/trie/AutoCompleteSystem.kt)
> **Pattern:** hotness-ranked suggestions · **Core page**

## The Problem

Design a stateful search autocomplete system initialized via `AutocompleteSystem(sentences, times)`, where `sentences[i]` is a historical sentence (consisting of lowercase English letters `'a'` through `'z'` and spaces `' '`) that was previously typed `times[i]` times.

Each call to `input(c)` processes the next typed character `c`:

- If `c != '#'`: Append `c` to the active prefix buffer and return up to **three sentences with the highest hotness** (total historical usage count) that begin with the current prefix. Break hotness ties in ascending **ASCII lexicographical order** (where space `' '`, ASCII 32, precedes `'a'`, ASCII 97). If fewer than three sentences match, return all matching sentences in ranked order (or `[]` if none match).
- If `c == '#'`: Commit the accumulated prefix string to the system history (incrementing its hotness by `1`, or inserting it with hotness `1` if new), clear the active prefix buffer, and return an empty list `[]`.

- Constraints: at most $100$ initial sentences; input streams of up to $10^4$ characters; sentences contain lowercase English letters and spaces `' '`.

## Examples

**Example 1**

```
Input:
  AutocompleteSystem(["i love you", "island", "ironman", "i love leetcode"], [5, 3, 2, 2]);
  input('i');
  input(' ');
  input('a');
  input('#');

Output:
  [
    ["i love you", "island", "i love leetcode"],
    ["i love you", "i love leetcode"],
    [],
    []
  ]
```

Explanation:
1. `input('i')` sets the active prefix to `"i"`. All four sentences match: `"i love you"` (5), `"island"` (3), `"i love leetcode"` (2), and `"ironman"` (2). Sorting by descending hotness places `"i love you"` first and `"island"` second. Between the two sentences tied at hotness `2`, `"i love leetcode"` precedes `"ironman"` because `' '` (ASCII 32) is smaller than `'r'` (ASCII 114) at index `1`. The top three are returned.
2. `input(' ')` extends the prefix to `"i "`. Only `"i love you"` (5) and `"i love leetcode"` (2) match, so both are returned in hotness order.
3. `input('a')` extends the prefix to `"i a"`. No stored sentence begins with `"i a"`, so `[]` is returned.
4. `input('#')` commits `"i a"` into the history with hotness `1`, resets the active prefix to `""`, and returns `[]`.

**Example 2**

```
Input:
  AutocompleteSystem(["abc", "abbc", "a"], [3, 3, 3]);
  input('b');
  input('c');
  input('#');
  input('b');
  input('#');
  input('a');

Output:
  [
    [],
    [],
    [],
    ["bc"],
    [],
    ["a", "abbc", "abc"]
  ]
```

Explanation:
1. `input('b')` and `input('c')` match no initial sentence, returning `[]` for each.
2. The first `input('#')` commits `"bc"` with hotness `1` and resets the buffer, returning `[]`.
3. Calling `input('b')` on the next query now finds the newly committed `"bc"` (hotness `1`) and returns `["bc"]`.
4. The second `input('#')` commits `"b"` with hotness `1` and resets the buffer, returning `[]`.
5. `input('a')` matches `"abc"`, `"abbc"`, and `"a"`, all tied at hotness `3`. ASCII lexicographical order ranks `"a"` first (shortest prefix), followed by `"abbc"` before `"abc"` because `'b' < 'c'` at index `2`, yielding `["a", "abbc", "abc"]`.

<figure>
<img src="../figures/ch13_design_autocomplete_system.svg" alt="Design Auto Complete System diagram"/>
</figure>

## Intuition: Augmenting the Suggestion Trie with Usage Scores

Trace the example session initialized with `"i love you"` (hotness `5`), `"island"` (`3`), `"ironman"` (`2`), and `"i love leetcode"` (`2`). When the user types `'i'`, walking one edge to the `'i'` node isolates all four sentences; sorting by descending hotness places `"i love you"` (`5`) first, `"island"` (`3`) second, and breaks the tie at `2` alphabetically so `"i love leetcode"` beats `"ironman"` (because `' '` precedes `'r'`). Typing `' '` advances one edge deeper to `"i "`, immediately pruning `"island"` and `"ironman"` to leave only two sentences. Typing `'a'` looks for an `'a'` child under `"i "`, finds none, and returns `[]`. Finally, typing `'#'` commits the buffered `"i a"` into the trie with `hotness = 1` and resets the buffer to empty.

To evaluate alternatives, let $n$ be the number of stored sentences and $L$ be the sentence or prefix length. A direct baseline stores a hash map from every prefix string to a sorted list of `(sentence, hotness)` pairs. Because a sentence of length $L$ belongs to $L$ distinct prefix buckets, every commit duplicates the sentence across $L$ lists, consuming $O(n \cdot L^2)$ space and re-sorting up to $L$ buckets on every `'#'` event. Conversely, scanning a flat map of all $n$ sentences on every keystroke costs $O(n \cdot L)$ character comparisons per character typed.

Extending the prefix-trie architecture from [13.5](search-suggestion-system.md) resolves both limitations with two structural additions:

1. **Per-sentence usage scores at terminal nodes.** Each terminal node stores an integer `hotness` counter alongside `isSentence` that accumulates usage counts whenever a sentence is inserted or committed (`hotness += addedHotness` in `append`). Walking the current prefix to its node isolates matching candidates, and subtree traversal collects `(sentence, hotness)` pairs directly.
2. **Score-first ranking with lexicographic tie-breaking.** Candidates collected from the prefix subtree are sorted in descending order of `hotness` and truncated to the top three. Storing children in a `TreeMap` (or `BTreeMap` in Rust) visits candidates in lexicographic order, so a stable sort on `hotness` preserves lexicographic tie-breaking automatically (or an explicit secondary comparator `a.0.cmp(&b.0)` enforces it).

<div class="callout keyidea">
<span class="label">Key idea</span>

The terminal trie node serves as the single canonical record `(isSentence, hotness)` for each sentence, unifying initialization and online commits through one `append(sentence, hotness)` operation. Maintaining a stateful `prefix` buffer (and optional cursor node) separates per-keystroke prefix lookup from sentence commitment on `'#'`.

</div>

<figure>
<img src="../figures/ch13_design_autocomplete_system_trace.svg" alt="Design Autocomplete System Incremental Cursor Ranking and Commit Trace"/>
</figure>

The state progression below traces the example session across four keystrokes:

| Call | `prefix` Buffer | Subtree Candidates `(sentence, hotness)` | Ranked Output (Top 3) | Trie Mutation |
|------|-----------------|------------------------------------------|-----------------------|---------------|
| `input('i')` | `"i"` | `("i love leetcode", 2)`, `("i love you", 5)`, `("ironman", 2)`, `("island", 3)` | `["i love you", "island", "i love leetcode"]` | none |
| `input(' ')` | `"i "` | `("i love leetcode", 2)`, `("i love you", 5)` | `["i love you", "i love leetcode"]` | none |
| `input('a')` | `"i a"` | none (missing `'a'` child) | `[]` | none |
| `input('#')` | `""` (reset) | commit `"i a"` | `[]` | `append("i a", +1)` |

<div class="callout warn">
<span class="label">Alphabet and state-reset trap</span>

Input sentences contain lowercase letters and **space characters** (`' '`), so a fixed 26-element `[Option<NodeIndex>; 26]` array will index out of bounds on `' '` unless extended to 27 slots (mapping `' '` to slot `26`). Using `TreeMap<Char, TrieNode>` or `BTreeMap<char, NodeIndex>` handles spaces and ASCII ordering cleanly, because `' '` (ASCII 32) sorts before `'a'` (ASCII 97). Additionally, `'#'` must reset both the `prefix` buffer and any cached cursor pointer back to the root.

</div>

**Incremental learning on commit:** Passing `hotness = 1` as the default parameter in `append` unifies initialization and online updates. During construction, each historical sentence is inserted with its initial `times[i]` count. Upon receiving `'#'`, `append(sentence)` walks the trie, allocates nodes for previously unseen sentences, and increments `hotness` by one for both new and existing entries.

## Approach 1: Prefix Hash Map with Per-Prefix Sorted Lists

Maintaining a `Map<prefix, List<(sentence, hotness)>>` and updating or re-sorting affected prefix buckets on every commit produces correct results, but duplicating each sentence under every prefix consumes $O(L^2)$ space per sentence and incurs repeated re-sorting overhead.

## Approach 2: Hotness-Augmented Trie with Subtree Ranking (Repository Version, Optimal)

```kotlin
import java.util.*

class AutoCompleteTrie {
    data class TrieNode(
        var ch: Char = '*',
        var hotness: Int = 0,                       // total usage of the sentence ending here
        var isSentence: Boolean = false,
        var children: TreeMap<Char, TrieNode> = TreeMap()
    )
    data class SearchResultItem(var data: String, val hotness: Int)

    val root = TrieNode()

    /**
     * @param word    sentence to record
     * @param hotness additional usage count (default 1 per commit)
     */
    fun append(word: String, hotness: Int = 1) {
        var currentNode = root
        word.forEach { ch ->
            currentNode = currentNode.children.getOrPut(ch) { TrieNode(ch) }
        }
        currentNode.isSentence = true
        currentNode.hotness += hotness             // accumulate usage
    }

    /**
     * @param word  current prefix
     * @param limit how many suggestions to return
     * @return      top suggestions ranked by hotness (ties: lexicographic)
     */
    fun rank(word: String, limit: Int = 3): List<String> {
        val results = mutableListOf<SearchResultItem>()
        var currentNode = root

        word.forEach { ch -> currentNode = currentNode.children[ch] ?: return results.map { it.data } }
        collectWords(currentNode, word, results)   // gather (sentence, hotness) from the subtree

        return results
            .sortedByDescending { it.hotness }     // rank by hotness
            .take(limit)                           // top 3
            .map { it.data }
    }

    fun collectWords(node: TrieNode?, prefix: String, results: MutableList<SearchResultItem>) {
        if (node == null) return
        if (node.isSentence) results.add(SearchResultItem(data = prefix, hotness = node.hotness))

        for ((ch, childNode) in node.children) {   // TreeMap: lexicographic tie-break for free
            collectWords(childNode, prefix + ch, results)
        }
    }
}

class AutocompleteSystem(sentences: Array<String>, times: IntArray) {
    var prefix = StringBuilder()
    var trie = AutoCompleteTrie()

    init {
        sentences.forEachIndexed { index, word -> trie.append(word, times[index]) }
    }

    /**
     * @param c next typed character ('#' commits and resets)
     * @return  top-3 suggestions for the prefix built so far
     */
    fun input(c: Char): List<String> {
        if (c == '#') {                            // commit the sentence and reset
            val sentence = prefix.toString()
            trie.append(sentence)                  // hotness +1
            prefix = StringBuilder()
            return emptyList()
        }

        prefix.append(c)
        return trie.rank(prefix.toString())        // suggest for the growing prefix
    }
}
```

```java
import java.util.*;

public class AutocompleteSystem {
    private static class TrieNode {
        Map<Character, TrieNode> children = new TreeMap<>();   // sorted: lexicographic tie-break
        int hotness;
        boolean isSentence;
    }

    private final TrieNode root = new TrieNode();
    private final StringBuilder prefix = new StringBuilder();

    /** @param sentences history sentences @param times usage counts */
    public AutocompleteSystem(String[] sentences, int[] times) {
        for (int i = 0; i < sentences.length; i++) append(sentences[i], times[i]);
    }

    private void append(String word, int hotness) {
        TrieNode node = root;

        for (char c : word.toCharArray()) node = node.children.computeIfAbsent(c, k -> new TrieNode());
        node.isSentence = true;
        node.hotness += hotness;                             // accumulate usage
    }

    /**
     * @param c next typed character ('#' commits and resets)
     * @return  top-3 suggestions for the prefix built so far
     */
    public List<String> input(char c) {
        if (c == '#') {                                      // commit the sentence and reset
            append(prefix.toString(), 1);
            prefix.setLength(0);
            return List.of();
        }

        prefix.append(c);
        List<Map.Entry<String, Integer>> candidates = new ArrayList<>();

        TrieNode node = root;

        for (char ch : prefix.toString().toCharArray()) {
            node = node.children.get(ch);
            if (node == null) return List.of();              // no sentences with this prefix
        }
        collect(node, prefix.toString(), candidates);        // gather (sentence, hotness)

        candidates.sort((a, b) -> b.getValue() != a.getValue()
                ? b.getValue() - a.getValue()                // hotness descending
                : a.getKey().compareTo(b.getKey()));         // lexicographic tie-break
        return candidates.stream().limit(3).map(Map.Entry::getKey).toList();
    }

    private void collect(TrieNode node, String sentence, List<Map.Entry<String, Integer>> out) {
        if (node.isSentence) out.add(Map.entry(sentence, node.hotness));
        for (Map.Entry<Character, TrieNode> e : node.children.entrySet()) {
            collect(e.getValue(), sentence + e.getKey(), out);
        }
    }
}
```

```cpp
#include <map>
#include <string>
#include <vector>

class AutocompleteSystem {
    struct Node {
        std::map<char, Node*> children;                    // sorted: lexicographic tie-break
        int hotness = 0;
        bool isSentence = false;
    };

    Node* root = new Node();
    std::string prefix;

    void append(const std::string& word, int hotness) {
        Node* node = root;

        for (char c : word) {
            if (!node->children.count(c)) node->children[c] = new Node();
            node = node->children[c];
        }
        node->isSentence = true;
        node->hotness += hotness;                          // accumulate usage
    }

    void collect(Node* node, const std::string& sentence,
                 std::vector<std::pair<std::string, int>>& out) {
        if (node->isSentence) out.push_back({sentence, node->hotness});
        for (auto& [ch, child] : node->children) {
            collect(child, sentence + ch, out);
        }
    }

public:
    /** @param sentences history sentences @param times usage counts */
    AutocompleteSystem(std::vector<std::string>& sentences, std::vector<int>& times) {
        for (int i = 0; i < (int)sentences.size(); i++) append(sentences[i], times[i]);
    }

    /**
     * @param c next typed character ('#' commits and resets)
     * @return  top-3 suggestions for the prefix built so far
     */
    std::vector<std::string> input(char c) {
        if (c == '#') {                                    // commit the sentence and reset
            append(prefix, 1);
            prefix.clear();
            return {};
        }

        prefix += c;
        Node* node = root;

        for (char ch : prefix) {
            if (!node->children.count(ch)) return {};      // no sentences with this prefix
            node = node->children[ch];
        }

        std::vector<std::pair<std::string, int>> candidates;
        collect(node, prefix, candidates);

        std::sort(candidates.begin(), candidates.end(),
                  [](const auto& a, const auto& b) {
                      if (a.second != b.second) return a.second > b.second;  // hotness desc
                      return a.first < b.first;            // lexicographic tie-break
                  });

        std::vector<std::string> result;

        for (int i = 0; i < 3 && i < (int)candidates.size(); i++) result.push_back(candidates[i].first);
        return result;
    }
};
```

```python
class AutocompleteSystem:
    """@param sentences: history sentences  @param times: usage counts"""

    def __init__(self, sentences: list[str], times: list[int]):
        self.trie = {}
        self.prefix = ""

        for sentence, t in zip(sentences, times):
            self._append(sentence, t)

    def _append(self, sentence: str, hotness: int) -> None:
        node = self.trie

        for c in sentence:
            node = node.setdefault(c, {})
        node.setdefault("count", 0)
        node["count"] += hotness               # accumulate usage
        node["is_sentence"] = True

    def _collect(self, node: dict, sentence: str) -> list[tuple[str, int]]:
        out = []
        if node.get("is_sentence"):
            out.append((sentence, node["count"]))
        for c, child in node.items():
            if c not in ("count", "is_sentence"):
                out.extend(self._collect(child, sentence + c))

        return out

    def input(self, c: str) -> list[str]:
        """@param c: next typed character ('#' commits and resets)"""
        if c == "#":                           # commit the sentence and reset
            self._append(self.prefix, 1)
            self.prefix = ""
            return []

        self.prefix += c
        node = self.trie

        for ch in self.prefix:
            if ch not in node:
                return []                      # no sentences with this prefix
            node = node[ch]

        candidates = self._collect(node, self.prefix)
        candidates.sort(key=lambda x: (-x[1], x[0]))   # hotness desc, lexicographic tie-break
        return [s for s, _ in candidates[:3]]
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::BTreeMap;

type NodeIndex = usize;

#[derive(Default)]
struct TrieNode {
    children: BTreeMap<char, NodeIndex>,
    hotness: i32,
    is_sentence: bool,
}

pub struct AutocompleteArena {
    nodes: Vec<TrieNode>,
    prefix: String,
    cursor: Option<NodeIndex>,
}

impl AutocompleteArena {
    pub fn new(sentences: &[&str], times: &[i32]) -> Self {
        let mut sys = Self {
            nodes: vec![TrieNode::default()],
            prefix: String::new(),
            cursor: Some(0),
        };

        for (&sentence, &hotness) in sentences.iter().zip(times.iter()) {
            sys.append(sentence, hotness);
        }

        sys
    }

    fn append(&mut self, word: &str, hotness: i32) {
        let mut current: NodeIndex = 0;

        for ch in word.chars() {
            current = match self.nodes[current].children.get(&ch).map(|&v| v) {
                Some(next) => next,
                None => {
                    let next = self.nodes.len();
                    self.nodes.push(TrieNode::default());
                    self.nodes[current].children.insert(ch, next);
                    next
                }
            };
        }
        self.nodes[current].hotness += hotness;
        self.nodes[current].is_sentence = true;
    }

    fn collect(&self, node: NodeIndex, buf: &mut String, out: &mut Vec<(String, i32)>) {
        if self.nodes[node].is_sentence {
            out.push((buf.clone(), self.nodes[node].hotness));
        }

        for (&ch, &child) in &self.nodes[node].children {
            buf.push(ch);
            self.collect(child, buf, out);
            buf.pop();
        }
    }

    pub fn input(&mut self, c: char) -> Vec<String> {
        if c == '#' {
            let committed = std::mem::take(&mut self.prefix);
            self.append(&committed, 1);
            self.cursor = Some(0);
            return Vec::new();
        }

        self.prefix.push(c);
        self.cursor = self.cursor.and_then(|node| self.nodes[node].children.get(&c).map(|&v| v));

        let Some(node) = self.cursor else {
            return Vec::new();
        };

        let mut candidates = Vec::new();
        let mut buf = self.prefix.clone();
        self.collect(node, &mut buf, &mut candidates);
        candidates.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
        candidates.into_iter().take(3).map(|(s, _)| s).collect()
    }
}
```

```rust
// LeetCode Rust Signature
use std::collections::BTreeMap;

struct AutocompleteSystem {
    nodes: Vec<BTreeMap<char, usize>>,
    ends: Vec<(i32, bool)>,
    prefix: String,
}

impl AutocompleteSystem {
    fn new(sentences: Vec<String>, times: Vec<i32>) -> Self {
        let mut sys = AutocompleteSystem {
            nodes: vec![BTreeMap::new()],
            ends: vec![(0, false)],
            prefix: String::new(),
        };

        for (s, t) in sentences.into_iter().zip(times) {
            sys.append(&s, t);
        }

        sys
    }

    fn append(&mut self, word: &str, hotness: i32) {
        let mut id = 0usize;

        for c in word.chars() {
            if !self.nodes[id].contains_key(&c) {
                let next = self.nodes.len();
                self.nodes[id].insert(c, next);
                self.nodes.push(BTreeMap::new());
                self.ends.push((0, false));
            }
            id = self.nodes[id][&c];
        }
        self.ends[id].0 += hotness;
        self.ends[id].1 = true;
    }

    fn collect(&self, id: usize, buf: &mut String, out: &mut Vec<(String, i32)>) {
        let (h, is_sentence) = self.ends[id];
        if is_sentence {
            out.push((buf.clone(), h));
        }

        for (&c, &child) in &self.nodes[id] {
            buf.push(c);
            self.collect(child, buf, out);
            buf.pop();
        }
    }

    fn input(&mut self, c: char) -> Vec<String> {
        if c == '#' {
            let s = std::mem::take(&mut self.prefix);
            self.append(&s, 1);
            return Vec::new();
        }

        self.prefix.push(c);
        let mut id = 0usize;

        for ch in self.prefix.chars() {
            match self.nodes[id].get(&ch) {
                Some(&next) => id = next,
                None => return Vec::new(),
            }
        }

        let mut candidates = Vec::new();
        let mut buf = self.prefix.clone();
        self.collect(id, &mut buf, &mut candidates);
        candidates.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
        candidates.into_iter().take(3).map(|(s, _)| s).collect()
    }
}
```

## Dry Run

**Input:** the example session.

```
build: append("i love you", 5), append("island", 3), append("ironman", 2), append("i love leetcode", 2)

input('i'):
  walk i-node; collect subtree:
    "i love you"(5), "i love leetcode"(2), "island"(3), "ironman"(2)
  rank: hotness desc -> ["i love you"(5), "island"(3), "i love leetcode"(2)]  ✓

input(' '):  prefix "i ":
  walk i -> ' '; collect: "i love you"(5), "i love leetcode"(2)
  -> ["i love you", "i love leetcode"]  ✓

input('a'):  prefix "i a": walk i -> ' ' -> 'a'? no child -> []  ✓

input('#'):  commit "i a": append("i a", 1) -> new nodes created, hotness 1.  prefix reset.
  -> []  ✓
```

The commit operation performs online learning: `"i a"` was absent from the initial history, yet after `'#'` is processed it acquires a trie path with a hotness score of $1$. Consequently, a subsequent query stream of `'i'`, `' '`, and `'a'` will surface `"i a"` among the ranked candidates. All persistent state resides inside the trie.

## Complexity

**Time.** Let $L$ be the length of the current typed prefix and $k$ be the number of matching sentences in the subtree under that prefix node. Each `input` call walks $L$ edges to the prefix node, traverses its subtree to gather the $k$ candidate sentences, and sorts those candidates in $O(k \log k)$ time:

$$
T_{\text{input}}(L, k) = O(L + k \log k), \quad k \le \text{sentence count}
$$

In the algorithm, the $O(L)$ walk narrows the search to the active prefix subtree so sorting touches only the $k$ matching sentences rather than the entire history; a `'#'` commit walks $L$ edges once in $O(L)$ time to increment `hotness` in place.

**Space.** Memory is proportional to the total number of distinct prefix characters stored across all trie paths:

$$
S = O(\text{total characters})
$$

Each sentence stores its `hotness` score once at its terminal node instead of duplicating the sentence across $L$ prefix buckets.

## Variants and Follow-Ups

- **Search Suggestion System** ([13.5](search-suggestion-system.md)): The unweighted counterpart without hotness scores, where pure lexicographic ranking allows the `TreeMap` traversal alone to determine the top three matches.
- **AutoCompleteSystemWithHeap** ([`src/main/kotlin/trie/AutoCompleteSystemWithHeap.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/trie/AutoCompleteSystemWithHeap.kt)): An alternative repository implementation that maintains a bounded priority queue per prefix node to serve top-$k$ queries without full subtree collection.
- **Count Words With A Given Prefix** ([13.4](count-words-with-a-given-prefix.md)): Stores aggregate counts rather than sentence collections at trie nodes, belonging to the same per-node metadata family.
- **Follow-up question:** *Why increment the node's hotness in place instead of maintaining a separate frequency hash map?* Storing `hotness` directly at the terminal node alongside `isSentence` enables $O(1)$ retrieval during subtree collection without hashing the full sentence string or performing a secondary map lookup during ranking. The terminal node serves as the canonical record for its sentence.
