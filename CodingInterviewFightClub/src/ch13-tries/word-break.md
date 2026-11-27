# 13.2 Word Break

> **Source:** [`src/main/kotlin/trie/WordBreak_I.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/trie/WordBreak_I.kt)
> **Pattern:** trie + memoized DFS · **Core page**

## The Problem

Given a non-empty string `s` of length $n$ and a dictionary of non-empty unique strings `wordDict`, determine whether `s` can be **segmented** into a contiguous sequence of one or more dictionary words covering every character from index `0` to `n - 1` with no gaps or overlaps. Return `true` if at least one valid segmentation exists, and `false` otherwise.

Each word in `wordDict` may be reused any number of times in the segmentation, and dictionary words need not all be used.

- Constraints: $1 \le n \le 300$; $1 \le |\text{wordDict}| \le 1000$; all strings consist of lowercase English letters (`'a'` through `'z'`).

## Examples

**Example 1**

```
Input:  s = "leetcode", wordDict = ["leet", "code"]
Output: true
```

Explanation: The string `"leetcode"` splits cleanly at index `4` into `"leet"` (`s[0..3]`) followed by `"code"` (`s[4..7]`). Both substrings belong to `wordDict`, covering all 8 characters with no remainder.

**Example 2**

```
Input:  s = "applepenapple", wordDict = ["apple", "pen"]
Output: true
```

Explanation: The string `"applepenapple"` segments into `"apple"` (`s[0..4]`), `"pen"` (`s[5..7]`), and `"apple"` (`s[8..12]`). Reusing `"apple"` twice is permitted, so the entire string is covered.

**Example 3**

```
Input:  s = "catsandog", wordDict = ["cats", "dog", "sand", "and", "cat"]
Output: false
```

Explanation: Starting from index `0`, two dictionary prefixes match:
- Choosing `"cat"` (`s[0..2]`) leaves `"sandog"`, which matches `"sand"` (`s[3..6]`) and leaves `"og"` (`s[7..8]`).
- Choosing `"cats"` (`s[0..3]`) leaves `"andog"`, which matches `"and"` (`s[4..6]`) and also leaves `"og"` (`s[7..8]`).

No dictionary word starts with `'o'`, so `"og"` cannot be segmented and the result is `false`.

<figure>
<img src="../figures/ch13_word_break.svg" alt="Word Break diagram"/>
</figure>

## Intuition: Suffix Segmentation as a Recursive Subproblem

Trace the third example, `s = "catsandog"` with `wordDict = ["cats", "dog", "sand", "and", "cat"]`. Starting at index `0`, walking `s` character by character down a trie of `wordDict` hits a word boundary after three letters (`"cat"`, leaving suffix `"sandog"` at index `3`) and hits a second word boundary one edge deeper (`"cats"`, leaving suffix `"andog"` at index `4`). Following `"cat"` matches `"sand"` and lands on `"og"` at index `7`; following `"cats"` matches `"and"` and lands on the exact same suffix `"og"` at index `7`. At index `7`, the trie root has no `'o'` edge, so the inner walk halts immediately and caches `dp[7] = false`. When the second branch arrives at index `7`, it reuses that cached verdict in $O(1)$ time instead of scanning again.

To quantify the speedup, let $n = |s|$ be the length of the input string, $d = |\text{wordDict}|$ be the number of dictionary words, and $L_{\max}$ be the length of the longest dictionary word. Testing every possible split of a string of length $n$ explores up to $2^{n - 1}$ partitions. Even with a hash set over `wordDict`, checking all $d$ dictionary words at every index `i` requires $O(n \cdot d \cdot L_{\max})$ time, while slicing every substring `s[i..j]` hashes $O(n^2)$ substrings of length up to $n$ for $O(n^3)$ character work.

Define `canSegment(i)` as the boolean predicate indicating whether the suffix `s[i..]` (starting at index $i$, for $0 \le i \le n$) can be segmented into dictionary words. The recurrence is:

- Base case: `canSegment(n) = true` (the empty suffix at index $n$ is segmented by zero words).
- Inductive step: `canSegment(i) = true` if and only if there exists a split index $j$ ($i \le j < n$) such that `s[i..j]` is a dictionary word and `canSegment(j + 1)` is `true`.

Operationally, evaluating `canSegment(i)` resets a trie pointer to `root`, advances $j$ from $i$ rightward in lockstep with trie child edges, and only recurses to `canSegment(j + 1)` when `node.endOfWord` is `true`.

Two structural mechanisms combine to reduce this search to $O(n^2)$ worst-case time:

1. **Trie-guided prefix scanning:** Walking `s[j]` character by character from the trie root tests all dictionary prefixes in lockstep. Whenever `node.endOfWord` holds at index `j`, the recursion queries `canSegment(j + 1)`. As soon as `s[j]` has no outgoing child edge, the inner loop executes `break`, pruning every longer substring `s[i..k]` ($k \ge j$) in $O(1)$ time without allocating or hashing substrings.
2. **Suffix memoization (`dp[i]`):** Distinct prefix choices (such as `"cat"` followed by `"sand"` versus `"cats"` followed by `"and"`) converge on the identical tail index `i`. Caching `dp[i]` guarantees that each suffix start index is expanded at most once.

<div class="callout keyidea">
<span class="label">Key idea</span>

The trie converts inner dictionary matching from an $O(d \cdot L)$ scan or $O(n^2)$ substring-hashing loop into a single character-by-character walk that halts on the first absent edge. Combined with memoization on the suffix index `i`, the algorithm evaluates at most $n$ states and performs at most $L_{\max}$ trie transitions per state.

</div>

<figure>
<img src="../figures/ch13_word_break_trace.svg" alt="Word Break Trie-Guided Suffix DAG and Memoized Pruning"/>
</figure>

For `s = "catsandog"` and `wordDict = ["cats", "dog", "sand", "and", "cat"]`, the state table below tracks how two prefix splits converge on index `7` and reuse its cached verdict:

| Call | Suffix `s[i..]` | Matched Prefix(es) | Next Subproblem | Trie / Memo Action | Stored `dp[i]` |
|------|-----------------|--------------------|-----------------|--------------------|----------------|
| `canSegment(0)` | `"catsandog"` | `"cat"` (`j = 2`), `"cats"` (`j = 3`) | `canSegment(3)`, `canSegment(4)` | Walk `c -> a -> t -> s` | pending |
| `canSegment(3)` | `"sandog"` | `"sand"` (`j = 6`) | `canSegment(7)` | Walk `s -> a -> n -> d` | pending |
| `canSegment(7)` | `"og"` | none | none | Root lacks `'o'` edge -> `break` | `dp[7] = false` |
| `canSegment(3)` | `"sandog"` | (no longer edge after `'d'`) | none | Missing `'o'` edge -> `break` | `dp[3] = false` |
| `canSegment(4)` | `"andog"` | `"and"` (`j = 6`) | `canSegment(7)` | **Cache hit:** `dp[7] == false` | `dp[4] = false` |
| `canSegment(0)` | `"catsandog"` | (no longer edge after `'s'`) | none | Missing `'a'` edge -> `break` | `dp[0] = false` |

<div class="callout warn">
<span class="label">Traversal trap</span>

When `node.endOfWord` is `true` at index `j` and `canSegment(j + 1)` returns `false`, the loop must continue advancing `j` along the trie rather than breaking early. For example, `"cat"` ends at `j = 2` and fails on `"sandog"`, yet `"cats"` continues one edge deeper to `j = 3` and must still be tested.

</div>

## Approach 1: Dynamic Programming with a Hash Set

Computing `dp[i]` by testing every word `w` in the dictionary (`s.startsWith(w, i) && dp[i + w.length]`) runs in $O(n \cdot d \cdot L)$ time. The trie-indexed approach below optimizes the inner prefix test.

## Approach 2: Trie with Memoized Depth-First Search (Repository Version, Optimal)

```kotlin
class WordBreak_I {
    data class TrieNode(
        val children: MutableMap<Char, TrieNode> = mutableMapOf(),
        var endOfWord: Boolean = false
    )

    /**
     * @param s       string to segment
     * @param wordDict dictionary of allowed words
     * @return        true iff s can be split into dictionary words
     */
    fun wordBreak(s: String, wordDict: List<String>): Boolean {
        val root = TrieNode()

        // Build the Trie from the word dictionary
        wordDict.forEach { word ->
            var node = root
            word.forEach { char ->
                node = node.children.getOrPut(char) { TrieNode() }
            }
            node.endOfWord = true
        }

        // dp[i] = can s[i..] be segmented? (memo)
        val dp = mutableMapOf<Int, Boolean>().apply { this[s.length] = true }  // empty suffix: yes

        fun canSegment(i: Int): Boolean {
            dp[i]?.let { return it }                     // memoized

            var node = root
            for (j in i until s.length) {
                node = node.children[s[j]] ?: break      // no word can start here through this char

                if (node.endOfWord && canSegment(j + 1)) {   // found a word; is the rest segmentable?
                    return true.also { dp[i] = it }
                }
            }
            return false.also { dp[i] = it }
        }

        return canSegment(0)
    }
}
```

```java
import java.util.*;

public class WordBreak {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        boolean endOfWord;
    }

    /**
     * @param s       string to segment
     * @param wordDict dictionary of allowed words
     * @return        true iff s can be split into dictionary words
     */
    public boolean wordBreak(String s, List<String> wordDict) {
        TrieNode root = new TrieNode();

        for (String w : wordDict) {                        // build the trie
            TrieNode node = root;

            for (char c : w.toCharArray()) {
                node.children.computeIfAbsent(c, k -> new TrieNode());
                node = node.children.get(c);
            }
            node.endOfWord = true;
        }

        Map<Integer, Boolean> dp = new HashMap<>();
        dp.put(s.length(), true);                          // empty suffix: yes

        return canSegment(0, s, root, dp);
    }

    private boolean canSegment(int i, String s, TrieNode root, Map<Integer, Boolean> dp) {
        if (dp.containsKey(i)) return dp.get(i);           // memoized

        TrieNode node = root;

        for (int j = i; j < s.length(); j++) {
            node = node.children.get(s.charAt(j));
            if (node == null) break;                       // no word can start here
            if (node.endOfWord && canSegment(j + 1, s, root, dp)) {
                dp.put(i, true);
                return true;
            }
        }
        dp.put(i, false);
        return false;
    }
}
```

```cpp
#include <string>
#include <unordered_map>
#include <vector>

class WordBreak {
    struct Node {
        std::unordered_map<char, Node*> children;
        bool endOfWord = false;
    };

    bool canSegment(int i, const std::string& s, Node* root,
                    std::vector<int>& dp) {
        if (dp[i] != -1) return dp[i];                     // memoized

        Node* node = root;

        for (int j = i; j < (int)s.size(); j++) {
            if (!node->children.count(s[j])) break;        // no word can start here
            node = node->children[s[j]];
            if (node->endOfWord && canSegment(j + 1, s, root, dp)) {
                dp[i] = 1;
                return true;
            }
        }
        dp[i] = 0;
        return false;
    }

public:
    /**
     * @param s       string to segment
     * @param wordDict dictionary of allowed words
     * @return        true iff s can be split into dictionary words
     */
    bool wordBreak(std::string s, std::vector<std::string>& wordDict) {
        Node* root = new Node();

        for (auto& w : wordDict) {                         // build the trie
            Node* node = root;

            for (char c : w) {
                if (!node->children.count(c)) node->children[c] = new Node();
                node = node->children[c];
            }
            node->endOfWord = true;
        }

        std::vector<int> dp(s.size() + 1, -1);
        dp[s.size()] = 1;                                  // empty suffix: yes
        return canSegment(0, s, root, dp);
    }
};
```

```python
def word_break(s: str, word_dict: list[str]) -> bool:
    """
    @param s:        string to segment
    @param word_dict: dictionary of allowed words
    @return:         true iff s can be split into dictionary words
    """
    trie = {}

    for word in word_dict:                       # build the trie
        node = trie

        for c in word:
            node = node.setdefault(c, {})
        node["#"] = True                         # word-end marker

    from functools import lru_cache

    @lru_cache(None)
    def can_segment(i: int) -> bool:
        if i == len(s):
            return True                          # empty suffix: yes
        node = trie

        for j in range(i, len(s)):
            if s[j] not in node:
                break                            # no word can start here
            node = node[s[j]]
            if "#" in node and can_segment(j + 1):
                return True

        return False

    return can_segment(0)
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    end_of_word: bool,
}

struct Trie {
    nodes: Vec<Node>,
}

impl Trie {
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
        self.nodes[current].end_of_word = true;
    }

    fn can_segment(&self, start: usize, bytes: &[u8], memo: &mut [Option<bool>]) -> bool {
        if start == bytes.len() {
            return true;
        }
        if let Some(cached) = memo[start] {
            return cached;
        }

        let mut current: NodeIndex = 0;

        for j in start..bytes.len() {
            let slot = (bytes[j] - b'a') as usize;
            let Some(next) = self.nodes[current].children[slot] else {
                break;
            };
            current = next;

            if self.nodes[current].end_of_word && self.can_segment(j + 1, bytes, memo) {
                memo[start] = Some(true);
                return true;
            }
        }

        memo[start] = Some(false);
        false
    }
}

pub fn word_break(s: &str, word_dict: &[&str]) -> bool {
    let mut trie = Trie::new();

    for word in word_dict {
        trie.insert(word);
    }

    let mut memo = vec![None; s.len() + 1];
    trie.can_segment(0, s.as_bytes(), &mut memo)
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    pub fn word_break(s: String, word_dict: Vec<String>) -> bool {
        let mut nodes = vec![([None::<usize>; 26], false)];

        for word in &word_dict {
            let mut curr = 0;

            for b in word.bytes() {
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

        fn dfs(
            start: usize,
            bytes: &[u8],
            nodes: &[([Option<usize>; 26], bool)],
            memo: &mut [Option<bool>],
        ) -> bool {
            if start == bytes.len() {
                return true;
            }
            if let Some(cached) = memo[start] {
                return cached;
            }

            let mut curr = 0;

            for j in start..bytes.len() {
                let Some(next) = nodes[curr].0[(bytes[j] - b'a') as usize] else {
                    break;
                };
                curr = next;
                if nodes[curr].1 && dfs(j + 1, bytes, nodes, memo) {
                    memo[start] = Some(true);
                    return true;
                }
            }
            memo[start] = Some(false);
            false
        }

        let mut memo = vec![None; s.len() + 1];
        dfs(0, s.as_bytes(), &nodes, &mut memo)
    }
}
```

## Dry Run

**Input:** `s = "catsandog"`, `wordDict = ["cats","dog","sand","and","cat"]`.

```
canSegment(0) "catsandog":
  walk trie: c -> a -> t -> s (endOfWord: "cats"!) -> canSegment(4) "andog":
    walk: a -> n -> d (endOfWord: "and"!) -> canSegment(7) "og":
      walk: o (no child 'o' after... 'o' at root? no) -> break -> false
    walk: d (from 4): 'd' child of root? no -> break -> false
    -> false
  continue walk from 0: c -> a -> t (endOfWord: "cat"!) -> canSegment(3) "sandog":
    walk: s -> a -> n -> d (endOfWord: "sand"!) -> canSegment(7) "og": false (as before)
    walk: d (from 3): no -> break -> false
    -> false
  -> false

Result: false ✓   (no segmentation covers "og" — the dictionary lacks any word for it)
```

Both `canSegment(4)` and `canSegment(7)` are reached along multiple paths (through `"cats"`/`"cat"` and `"sand"`/`"and"`). Memoization resolves repeated visits to the same suffix in $O(1)$ time instead of re-traversing the trie.

## Complexity

**Time.** Let $n = |s|$ be the string length and $L$ be the maximum dictionary word length. Memoization caps the number of distinct suffix states at $n$, and each state advances the trie pointer at most $\min(n, L) \le n$ steps before reaching the end of `s` or a missing child edge:

$$
T(n, L) = O(n \cdot \min(n, L)) = O(n^2)
$$

(plus $O(\text{dict chars})$ to construct the trie). Physically, each suffix `s[i..]` is scanned at most once, and every mismatching character breaks out of the inner trie walk immediately.

**Space.** Memory holds the trie nodes and the memoization table of size $n + 1$:

$$
S = O(\text{dict chars} + n)
$$

In the implementation, `dp` stores at most one boolean per string index while the recursion stack reaches depth at most $n$.

## Variants and Follow-Ups

- **Word Break II** ([13.8](word-break-ii.md)): Enumerates all valid segmentations rather than returning a boolean, using backtracking over the same split positions.
- **Word Squares** ([13.6](word-squares.md)): Employs a trie as a prefix index driving backtracking over rows of a square matrix.
- **Partition Equal Subset Sum and related DP problems:** Share the same top-down memoized search structure over index positions, without the dictionary-specific trie index.
- **Follow-up question:** *Why does a trie outperform scanning the dictionary at each position?* A dictionary scan tests up to $d$ candidate words against `s[i..]` at every index. A trie tests each character of `s[i..]` once: a mismatch at offset `k` prunes all dictionary words sharing that prefix simultaneously.
