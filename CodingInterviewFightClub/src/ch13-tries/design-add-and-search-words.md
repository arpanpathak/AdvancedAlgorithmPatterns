# 13.3 Design Add And Search Words

> **Source:** [`src/main/kotlin/trie/DesignAddAndSearchWordDataStructure.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/trie/DesignAddAndSearchWordDataStructure.kt)
> **Pattern:** wildcard `.` search · **Core page**

## The Problem

Design a `WordDictionary` data structure that stores words and supports wildcard pattern queries through three operations:

- `WordDictionary()`: Initializes an empty dictionary.
- `addWord(word)`: Adds the lowercase string `word` to the dictionary (duplicate additions are allowed).
- `search(word)`: Returns `true` if there is at least one previously added word of the **exact same length** that matches `word` character by character, and `false` otherwise. In `search`, each literal lowercase letter (`'a'` through `'z'`) matches only itself, while each **`.` wildcard** matches any single lowercase letter (`'a'` through `'z'`). A `.` wildcard never matches zero characters or multiple characters, and matching a proper prefix of a longer stored word returns `false`.

- Constraints: up to $10^4$ total calls; $1 \le |\text{word}| \le 25$; `addWord` receives lowercase English letters (`'a'` through `'z'`), and `search` receives lowercase English letters plus `.` wildcards.

## Examples

**Example 1**

```
Input:
  WordDictionary wd = new WordDictionary();
  wd.addWord("bad");
  wd.addWord("dad");
  wd.addWord("mad");
  wd.search("pad");
  wd.search("bad");
  wd.search(".ad");
  wd.search("b..");

Output:
  [null, null, null, false, true, true, true]
```

Explanation: After adding `"bad"`, `"dad"`, and `"mad"`:
1. `search("pad")` returns `false` because no stored word begins with `'p'`.
2. `search("bad")` returns `true` via an exact match on `"bad"`.
3. `search(".ad")` returns `true` because `.` matches `'b'`, `'d'`, or `'m'`, matching `"bad"`, `"dad"`, and `"mad"`.
4. `search("b..")` returns `true` because `'b'` matches the first letter of `"bad"` and the two `.` wildcards match `'a'` and `'d'`.

**Example 2**

```
Input:
  WordDictionary wd = new WordDictionary();
  wd.addWord("at");
  wd.addWord("and");
  wd.addWord("an");
  wd.search("a");
  wd.search(".");
  wd.search("..");
  wd.search("a.d");
  wd.search("....");

Output:
  [null, null, null, false, false, true, true, false]
```

Explanation: After adding `"at"`, `"and"`, and `"an"`:
1. `search("a")` returns `false` because `"a"` is a proper prefix of stored words rather than a complete stored word.
2. `search(".")` returns `false` because no stored word has length `1`.
3. `search("..")` returns `true` because two wildcards match any stored word of length `2` (`"at"` and `"an"`).
4. `search("a.d")` returns `true` because `.` matches `'n'` in `"and"`.
5. `search("....")` returns `false` because the longest stored word has length `3`.

<figure>
<img src="../figures/ch13_design_add_and_search_words.svg" alt="Design Add And Search Words diagram"/>
</figure>

## Intuition: Wildcards Turn a Linear Walk into a Branching Search

Picture the trie after inserting `"bad"`, `"dad"`, and `"mad"`: the root has exactly three outgoing edges (`'b'`, `'d'`, `'m'`), each leading to its own `'a' -> 'd'` chain. When `search(".ad")` arrives at index `0`, the wildcard `.` does not try all 26 letters of the alphabet; it fans out only across those three populated root children. Entering `'b'` first, the remaining characters `'a'` and `'d'` are literal letters, so the search walks straight down `'b' -> 'a' -> 'd'`, observes `isEnd == true` at index `3`, and immediately returns `true` without ever visiting `'d'` or `'m'`. Likewise, `search("b..")` steps deterministically to `'b'` and then sees only one populated child at each wildcard (`'a'`, then `'d'`).

By contrast, let $n$ be the number of stored words, $L$ be the query length, and $w$ be the number of `.` wildcards in the query. Storing words in a hash set or a length-partitioned list fails to scale under wildcard queries: a query containing $w$ wildcards would require either expanding up to $26^w$ concrete candidate strings for hash lookups or scanning all $n$ stored words of length $L$ character by character in $O(n \cdot L)$ time per query.

In [13.1](implement-trie.md), `search` is a deterministic walk because every literal character specifies at most one outgoing edge. Introducing the `.` wildcard relaxes that single-edge transition: *any* populated child edge of the current node satisfies the character at `word[index]`. Consequently, `search` becomes a **depth-first search that branches only across populated children when `word[index] == '.'`**:

```
dfs(index, node):
    if index == len: return node.isWord
    if word[index] == '.':
        return any(dfs(index + 1, child) for child in node.children.values)   # branch
    else:
        child = node.children[word[index]] ?: return false
        return dfs(index + 1, child)                                          # walk
```

Physically, the `else` branch advances a single node pointer along one exact edge (and prunes instantly when that edge is absent), while the `'.'` branch iterates over `node.children.values` and short-circuits the search the moment any child subtree returns `true`.

<div class="callout keyidea">
<span class="label">Key idea</span>

The literal branch remains an $O(1)$ deterministic transition, while the `.` branch restricts fan-out strictly to populated child edges present in the trie and short-circuits on the first `true` return. Passing `(index, node)` by value avoids substring slicing, keeping call-stack overhead at $O(L)$.

</div>

<figure>
<img src="../figures/ch13_design_add_and_search_words_trace.svg" alt="Add and Search Words Literal Walk vs Wildcard Branching DFS"/>
</figure>

With dictionary `{"bad", "dad", "mad"}`, the table below traces `search(".ad")` and `search("b..")` frame by frame:

| Query | Frame `(index, node)` | Pattern Char | Transition Mode | Populated Candidates | Outcome |
|-------|-----------------------|--------------|-----------------|----------------------|---------|
| `".ad"` | `(0, root)` | `'.'` | Wildcard branch | `{'b', 'd', 'm'}` | Descend into `'b'` first |
| `".ad"` | `(1, 'b')` | `'a'` | Literal walk | `'a'` exists | Descend to `'a'` |
| `".ad"` | `(2, 'a')` | `'d'` | Literal walk | `'d'` exists | Descend to `'d'` |
| `".ad"` | `(3, 'd')` | end | Base case | `isEnd == true` | Return `true` (short-circuits `'d'`, `'m'`) |
| `"b.."` | `(0, root)` | `'b'` | Literal walk | `'b'` exists | Descend to `'b'` |
| `"b.."` | `(1, 'b')` | `'.'` | Wildcard branch | `{'a'}` (only 1 edge) | Descend to `'a'` |
| `"b.."` | `(2, 'a')` | `'.'` | Wildcard branch | `{'d'}` (only 1 edge) | Descend to `'d'` |
| `"b.."` | `(3, 'd')` | end | Base case | `isEnd == true` | Return `true` |

<div class="callout warn">
<span class="label">Base-case trap</span>

Checking `index == word.length` must return `node.isEnd` rather than `true` unconditionally. If `"bad"` is stored and `search("b.")` is queried, the recursion reaches the `'a'` node at `index == 2`, where `isEnd == false`. Returning `true` on node existence would falsely match a proper prefix of `"bad"`.

</div>

**Why exponential worst-case time remains practical:** A pattern with $w$ wildcards can branch up to 26 ways at each wildcard, yielding $26^w$ leaves in the worst case. Under the problem constraints, words are short ($\le 25$), wildcards are sparse, and the trie prunes nonexistent transitions immediately (a `.` at a leaf node has zero children to explore).

## Approach 1: Length-Partitioned Hash Map with Wildcard Expansion

Grouping stored words in `Map<Int, List<String>>` and generating all $26^w$ concrete expansions per query incurs exponential overhead on every wildcard query. A trie amortizes shared prefixes across queries and explores only branches that actually exist in the dictionary.

## Approach 2: Trie with Branching Wildcard Search (Repository Version, Optimal)

```kotlin
class DesignAddAndSearchWordDataStructure {
    class WordDictionary {
        private data class TrieNode(
            val children: MutableMap<Char, TrieNode> = mutableMapOf(),
            var isEnd: Boolean = false
        )

        private val root = TrieNode()

        /**
         * @param word word to add (lowercase)
         */
        fun addWord(word: String) {
            var current = root
            for (ch in word) {
                current = current.children.getOrPut(ch) { TrieNode() }
            }
            current.isEnd = true
        }

        /**
         * @param word pattern to match ('.' matches any letter)
         * @return    true iff some added word matches the pattern
         */
        fun search(word: String): Boolean {
            fun dfs(index: Int, node: TrieNode): Boolean {
                when {
                    index == word.length -> return node.isEnd       // whole pattern consumed
                    word[index] == '.' -> {                          // wildcard: branch!
                        return node.children.values.any { child ->
                            dfs(index + 1, child)
                        }
                    }
                    else -> {
                        val nextNode = node.children[word[index]] ?: return false
                        return dfs(index + 1, nextNode)              // normal character: walk
                    }
                }
            }
            return dfs(0, root)
        }
    }
}
```

```java
import java.util.*;

public class WordDictionary {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        boolean isEnd;
    }

    private final TrieNode root = new TrieNode();

    /** @param word word to add (lowercase) */
    public void addWord(String word) {
        TrieNode node = root;

        for (char c : word.toCharArray()) {
            node = node.children.computeIfAbsent(c, k -> new TrieNode());
        }
        node.isEnd = true;
    }

    /**
     * @param word pattern to match ('.' matches any letter)
     * @return     true iff some added word matches the pattern
     */
    public boolean search(String word) {
        return dfs(0, root, word);
    }

    private boolean dfs(int index, TrieNode node, String word) {
        if (index == word.length()) return node.isEnd;      // whole pattern consumed

        char c = word.charAt(index);
        if (c == '.') {                                     // wildcard: branch
            for (TrieNode child : node.children.values()) {
                if (dfs(index + 1, child, word)) return true;
            }

            return false;
        }
        TrieNode next = node.children.get(c);
        return next != null && dfs(index + 1, next, word);  // normal character: walk
    }
}
```

```cpp
#include <string>
#include <unordered_map>

class WordDictionary {
    struct Node {
        std::unordered_map<char, Node*> children;
        bool isEnd = false;
    };

    Node* root = new Node();

    bool dfs(int index, const std::string& word, Node* node) {
        if (index == (int)word.size()) return node->isEnd;  // whole pattern consumed

        char c = word[index];
        if (c == '.') {                                     // wildcard: branch
            for (auto& [ch, child] : node->children) {
                if (dfs(index + 1, word, child)) return true;
            }

            return false;
        }
        if (!node->children.count(c)) return false;
        return dfs(index + 1, word, node->children[c]);     // normal character: walk
    }

public:
    /** @param word word to add (lowercase) */
    void addWord(std::string word) {
        Node* node = root;

        for (char c : word) {
            if (!node->children.count(c)) node->children[c] = new Node();
            node = node->children[c];
        }
        node->isEnd = true;
    }

    /**
     * @param word pattern to match ('.' matches any letter)
     * @return     true iff some added word matches the pattern
     */
    bool search(std::string word) {
        return dfs(0, word, root);
    }
};
```

```python
class WordDictionary:
    """@param word: word to add (lowercase)"""

    class _Node:
        def __init__(self):
            self.children = {}
            self.is_end = False

    def __init__(self):
        self.root = self._Node()

    def add_word(self, word: str) -> None:
        node = self.root

        for c in word:
            if c not in node.children:
                node.children[c] = self._Node()
            node = node.children[c]
        node.is_end = True

    def search(self, word: str) -> bool:
        """@param word: pattern to match ('.' matches any letter)"""

        def dfs(i: int, node: "WordDictionary._Node") -> bool:
            if i == len(word):
                return node.is_end              # whole pattern consumed
            c = word[i]
            if c == ".":                        # wildcard: branch
                return any(dfs(i + 1, child) for child in node.children.values())
            child = node.children.get(c)
            return child is not None and dfs(i + 1, child)   # normal character: walk

        return dfs(0, self.root)
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    is_end: bool,
}

pub struct WordDictionary {
    nodes: Vec<Node>,
}

impl WordDictionary {
    pub fn new() -> Self {
        Self { nodes: vec![Node::default()] }
    }

    pub fn add_word(&mut self, word: &str) {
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
        self.nodes[current].is_end = true;
    }

    pub fn search(&self, pattern: &str) -> bool {
        self.dfs(pattern.as_bytes(), 0)
    }

    fn dfs(&self, pattern: &[u8], node: NodeIndex) -> bool {
        let Some((&first, rest)) = pattern.split_first() else {
            return self.nodes[node].is_end;
        };

        if first == b'.' {
            return self.nodes[node]
                .children
                .iter()
                .flatten()
                .any(|&child| self.dfs(rest, child));
        }

        let slot = (first - b'a') as usize;
        self.nodes[node].children[slot].is_some_and(|child| self.dfs(rest, child))
    }
}
```

```rust
// LeetCode Rust Signature
struct WordDictionary {
    nodes: Vec<([Option<usize>; 26], bool)>,
}

impl WordDictionary {
    fn new() -> Self {
        Self { nodes: vec![([None; 26], false)] }
    }

    fn add_word(&mut self, word: String) {
        let mut curr = 0;

        for b in word.bytes() {
            let slot = (b - b'a') as usize;
            if let Some(next) = self.nodes[curr].0[slot] {
                curr = next;
            } else {
                let next = self.nodes.len();
                self.nodes.push(([None; 26], false));
                self.nodes[curr].0[slot] = Some(next);
                curr = next;
            }
        }
        self.nodes[curr].1 = true;
    }

    fn search(&self, word: String) -> bool {
        fn dfs(pattern: &[u8], node: usize, nodes: &[([Option<usize>; 26], bool)]) -> bool {
            let Some((&first, rest)) = pattern.split_first() else {
                return nodes[node].1;
            };
            if first == b'.' {
                return nodes[node].0.iter().flatten().any(|&c| dfs(rest, c, nodes));
            }
            nodes[node].0[(first - b'a') as usize].is_some_and(|c| dfs(rest, c, nodes))
        }
        dfs(word.as_bytes(), 0, &self.nodes)
    }
}
```

## Dry Run

**Input:** `addWord("bad")`, `addWord("dad")`, `addWord("mad")`, followed by the queries below.

```
search("bad"):  walk b -> a -> d; index == 3 == len -> d-node.isEnd = true ✓
search(".ad"):  index 0 = '.': branch over root children {b, d, m}:
                  dfs(1, b-node): 'a' -> dfs(2, a-node): 'd' -> dfs(3, d-node): isEnd(true) -> true ✓
search("b.."):  index 0 = 'b': walk to b-node.
                  index 1 = '.': branch over b-node children {a}:
                    dfs(2, a-node): index 2 = '.': branch over a-node children {d}:
                      dfs(3, d-node): index == 3 == len -> isEnd(true) -> true ✓
search("pad"):  index 0 = 'p': walk to p-node? root has no 'p' child -> false ✓
```

The `.ad` trace demonstrates single-wildcard branching across all root children, while `"b.."` demonstrates nested consecutive wildcards. Because branching is restricted to populated child edges, a `.` evaluated at a leaf node has zero children and terminates immediately.

## Complexity

**Time.** Let $L$ be the length of the word or query pattern, and let $w$ be the number of `.` wildcards in the query ($0 \le w \le L$). Insertion walks $L$ edges in $O(L)$ time, while search branches across at most 26 children at each wildcard:

$$
T_{\text{add}} = O(L), \qquad T_{\text{search}} = O(L \cdot 26^w) \text{ worst (} O(26^w) \text{ for all-wildcard patterns, small in practice)}
$$

In the algorithm, each literal character moves one pointer down a single edge, while each `.` multiplies the active recursive frontier only by the number of actually populated child edges at that node.

**Space.** Memory is proportional to the total number of trie nodes across all inserted words, plus $O(L)$ recursion stack depth during `search`:

$$
S = O(\text{total characters})
$$

Shared prefixes reuse existing nodes, so space grows only with distinct prefix characters.

## Variants and Follow-Ups

- **Implement Trie** ([13.1](implement-trie.md)): The non-wildcard special case in which `search` is a deterministic linear walk.
- **Word Search II:** Combines board depth-first search with a trie that prunes paths no longer matching any dictionary prefix.
- **Search Suggestion System** ([13.5](search-suggestion-system.md)): Replaces wildcard branching with prefix-guided subtree collection and ranking.
- **Follow-up question:** *Why express the `.` branch with `any(...)` rather than an explicit loop with a `found` flag?* The search terminates as soon as any child subtree yields a complete match (`true` short-circuits immediately) and returns `false` if all children fail. The base case (`index == length -> isEnd`) ensures that a trailing `.` matches exactly one remaining character rather than an arbitrary suffix.
