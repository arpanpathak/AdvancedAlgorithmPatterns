# 12.14 Word Search II

> **Source**: [`src/main/kotlin/grid/search/WordSearch_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/search/WordSearch_II.kt) (canonical Trie and DFS implementation below)
> **Pattern**: trie-pruned grid DFS · **Core page**

## The Problem

Given an $m \times n$ grid of lowercase English characters `board` and an array of distinct strings `words`, return **all** words from `words` that can be formed by sequentially adjacent (4-connected: up, down, left, or right) cells on the board, where the same cell may not be used more than once in a single word. Each matching word should appear at most once in the result, and words may be returned in any order.

- Constraints: $1 \le m, n \le 12$; $1 \le |\text{words}| \le 3 \times 10^4$; $1 \le |\text{words}[i]| \le 10$.

## Examples

```
Input:  board = [["o","a","a","n"],
                 ["e","t","a","e"],
                 ["i","h","k","r"],
                 ["i","f","l","v"]],
        words = ["oath", "pea", "eat", "rain"]
Output: ["eat", "oath"]
Explanation: "oath" traces the 4-connected path (0,0)'o' -> (0,1)'a' -> (1,1)'t' -> (2,1)'h',
             and "eat" traces (1,3)'e' -> (1,2)'a' -> (1,1)'t'. "pea" is absent because 'p'
             never appears on the board, and "rain" fails because the only 'r' at (2,3) has
             no adjacent 'a'.
```

```
Input:  board = [["a","b"],
                 ["c","d"]],
        words = ["abcb"]
Output: []
Explanation: Starting at (0,0)'a' -> (0,1)'b', cell (1,0)'c' is diagonal (not 4-adjacent
             to (0,1)), and revisiting (0,1)'b' is also forbidden because each cell may be
             used at most once per word.
```

<figure>
<img src="../figures/ch12_word_search_ii.svg" alt="Word Search II diagram"/>
</figure>

## Intuition: Simultaneous Prefix Pruning with a Trie

Trace the $4 \times 4$ example board with `words = ["oath", "pea", "eat", "rain"]`. First insert all four words into a single Trie so `root` has outgoing edges only for `'o'`, `'p'`, `'e'`, and `'r'`. Starting DFS at `(0, 0)` (`'o'`), the board cursor steps `(0,0) -> (0,1) -> (1,1) -> (2,1)` in lockstep with the Trie path `root -> o -> a -> t -> h`, recording `"oath"` and clearing `isWord = false` so `"oath"` is never added twice. Meanwhile, starting at `(2, 3)` (`'r'`) checks its neighbors `{'e', 'k', 'v'}` against `node.children['a']`, finds no match, and prunes `"rain"` at depth 2, while `"pea"` incurs zero DFS steps because `'p'` never appears on the board.

By contrast, on an $m \times n$ grid with $N$ dictionary words of maximum length $L$, running an independent single-word grid DFS from [12.0](../ch12-backtracking/pattern-primer.md) for each of the $N$ words scales as $O(N \cdot m \cdot n \cdot 4^L)$. With $N = 3 \times 10^4$ words, this baseline re-walks identical board prefixes thousands of times (for example, searching `"oat"`, `"oath"`, and `"oaths"` independently from every `'o'` cell) and exceeds time limits.

The structural invariant that collapses $N$ independent board searches into one unified pass is **lockstep Trie + Grid DFS**:
1. Insert all dictionary words into a prefix tree ([13.1](../ch13-tries/implement-trie.md)), merging shared prefixes into common root-to-node paths.
2. Start one DFS from each board cell `(r, c)` paired with the Trie `root`. At every step, consult `node.children[board[r][c]]`: if no outgoing edge exists, *no* dictionary word extends the current board path, so the branch terminates immediately in $O(1)$ time.
3. Mark the active cell in place with a sentinel `'#'` before recursing into its four neighbors, and restore `board[r][c] = ch` upon return.

In the algorithm, advancing `(r, c)` and `node = node.children[ch]` together prunes every dead prefix in $O(1)$ time, while the `'#'` sentinel prevents revisiting a cell along the same path without allocating a visited matrix.

<div class="callout keyidea">
<span class="label">Key idea</span>

Coupling the board cursor `(r, c)` with a Trie pointer `node` evaluates all $N$ dictionary words simultaneously along every board walk. Clearing `next.isWord = false` (or `next.word.take()` in Rust) immediately upon recording a match deduplicates words reachable along multiple board paths in $O(1)$ time without an auxiliary output hash set.

</div>

<figure>
<img src="../figures/ch12_word_search_ii_trace.svg" alt="Word Search II Lockstep Trie-Pruned Grid DFS"/>
</figure>

```kotlin
fun findWords(board: Array<CharArray>, words: Array<String>): List<String> {
    val root = TrieNode()
    for (word in words) insert(word, root)

    val result = mutableListOf<String>()

    fun dfs(r: Int, c: Int, node: TrieNode, path: String) {
        if (r < 0 || c < 0 || r >= m || c >= n) return

        val ch = board[r][c]
        if (ch == '#') return                       // visited
        val next = node.children[ch] ?: return       // trie prunes

        if (next.isWord) { result.add(path + ch); next.isWord = false }   // dedupe

        board[r][c] = '#'
        for ((dr, dc) in dirs) dfs(r + dr, c + dc, next, path + ch)
        board[r][c] = ch
    }

    for (r in 0 until m) for (c in 0 until n) dfs(r, c, root, "")
    return result
}
```

Tracing the example board with `words = ["oath", "pea", "eat", "rain"]` highlights how Trie edges drive both matches and immediate pruning:

| Start Cell | Board Path | Trie Transition | `isWord` Trigger | Board Mutation / Pruning |
|------------|------------|-----------------|------------------|--------------------------|
| `(0, 0)` `'o'` | `(0,0)->(0,1)->(1,1)->(2,1)` | `root->o->a->t->h` | `true` -> record `"oath"` | Set `isWord = false`; restore cells on unwind |
| `(1, 0)` `'e'` | `(1,0)->(0,1)`? no; `(1,2)->(1,1)` | `root->e->a->t` (from `(1,3)`) | `true` -> record `"eat"` | Set `isWord = false`; continue in case prefix extends |
| `(2, 3)` `'r'` | `(2,3)` neighbors `{'e','k','v'}` | `root->r`, no `'a'` neighbor | `false` | Pruned at depth 2 (never reaches `'i'`, `'n'`) |
| All cells | No `'p'` on board | `root.children['p']` never hit | `false` | Zero DFS steps spent on `"pea"` |

<div class="callout warn">
<span class="label">Early-return trap</span>

Do *not* `return` immediately after recording a match (`if (next.isWord)`). A matched word may itself be a prefix of a longer dictionary word (for example, `"oat"` and `"oath"`). After clearing `next.isWord = false`, the DFS must continue exploring neighbors of `(r, c)` from `next`.

</div>

## Approach 1: Per-Word Grid DFS

Executing single-word backtracking independently for every word in `words` is correct but incurs $O(N \cdot m \cdot n \cdot 4^L)$ time, which exceeds time limits when the dictionary contains tens of thousands of words.

## Approach 2: Trie-Pruned Grid DFS (Optimal)

```kotlin
class WordSearch_II {
    private class TrieNode {
        val children = mutableMapOf<Char, TrieNode>()
        var isWord = false
    }

    /**
     * @param board letter grid
     * @param words dictionary
     * @return      all words found on the board
     */
    fun findWords(board: Array<CharArray>, words: Array<String>): List<String> {
        val root = TrieNode()
        for (word in words) {
            var node = root
            for (ch in word) node = node.children.getOrPut(ch) { TrieNode() }
            node.isWord = true
        }

        val m = board.size
        val n = board[0].size
        val dirs = listOf(1 to 0, -1 to 0, 0 to 1, 0 to -1)
        val result = mutableListOf<String>()

        fun dfs(r: Int, c: Int, node: TrieNode, path: String) {
            if (r < 0 || c < 0 || r >= m || c >= n) return

            val ch = board[r][c]
            if (ch == '#') return

            val next = node.children[ch] ?: return

            if (next.isWord) {
                result.add(path + ch)
                next.isWord = false
            }

            board[r][c] = '#'
            for ((dr, dc) in dirs) dfs(r + dr, c + dc, next, path + ch)
            board[r][c] = ch
        }

        for (r in 0 until m) for (c in 0 until n) dfs(r, c, root, "")
        return result
    }
}
```

```java
import java.util.*;

public class WordSearchII {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        String word = null;
    }

    private int m, n;
    private int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private void dfs(char[][] board, int r, int c, TrieNode node, List<String> result) {
        if (r < 0 || c < 0 || r >= m || c >= n) return;

        char ch = board[r][c];
        if (ch == '#') return;

        TrieNode next = node.children.get(ch);
        if (next == null) return;

        if (next.word != null) {
            result.add(next.word);
            next.word = null;
        }

        board[r][c] = '#';

        for (int[] d : dirs) dfs(board, r + d[0], c + d[1], next, result);
        board[r][c] = ch;
    }

    /**
     * @param board letter grid
     * @param words dictionary
     * @return      all words found on the board
     */
    public List<String> findWords(char[][] board, String[] words) {
        TrieNode root = new TrieNode();

        for (String w : words) {
            TrieNode node = root;

            for (char c : w.toCharArray()) {
                node.children.putIfAbsent(c, new TrieNode());
                node = node.children.get(c);
            }
            node.word = w;
        }

        m = board.length;
        n = board[0].length;
        List<String> result = new ArrayList<>();

        for (int r = 0; r < m; r++)
            for (int c = 0; c < n; c++)
                dfs(board, r, c, root, result);
        return result;
    }
}
```

```cpp
#include <vector>
#include <string>
#include <unordered_map>

class WordSearchII {
    struct TrieNode {
        std::unordered_map<char, TrieNode*> children;
        std::string word;
    };

    int m, n;
    int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    void dfs(std::vector<std::vector<char>>& board, int r, int c,
             TrieNode* node, std::vector<std::string>& result) {
        if (r < 0 || c < 0 || r >= m || c >= n) return;

        char ch = board[r][c];
        if (ch == '#') return;

        if (!node->children.count(ch)) return;
        TrieNode* next = node->children[ch];

        if (!next->word.empty()) {
            result.push_back(next->word);
            next->word.clear();
        }

        board[r][c] = '#';

        for (auto& d : dirs) dfs(board, r + d[0], c + d[1], next, result);
        board[r][c] = ch;
    }

public:
    /**
     * @param board letter grid
     * @param words dictionary
     * @return      all words found on the board
     */
    std::vector<std::string> findWords(std::vector<std::vector<char>>& board, std::vector<std::string>& words) {
        TrieNode* root = new TrieNode();

        for (auto& w : words) {
            TrieNode* node = root;

            for (char c : w) {
                if (!node->children.count(c)) node->children[c] = new TrieNode();
                node = node->children[c];
            }
            node->word = w;
        }

        m = board.size();
        n = board[0].size();
        std::vector<std::string> result;

        for (int r = 0; r < m; r++)
            for (int c = 0; c < n; c++)
                dfs(board, r, c, root, result);
        return result;
    }
};
```

```python
class TrieNode:
    def __init__(self):
        self.children = {}
        self.word = None

def find_words(board: list[list[str]], words: list[str]) -> list[str]:
    """
    @param board: letter grid
    @param words: dictionary
    @return:      all words found on the board
    """
    root = TrieNode()

    for w in words:
        node = root

        for ch in w:
            node = node.children.setdefault(ch, TrieNode())
        node.word = w

    m, n = len(board), len(board[0])
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    result = []

    def dfs(r, c, node, path):
        if not (0 <= r < m and 0 <= c < n):
            return

        ch = board[r][c]
        if ch == "#":
            return

        nxt = node.children.get(ch)
        if nxt is None:
            return

        if nxt.word:
            result.append(path + ch)
            nxt.word = None

        board[r][c] = "#"

        for dr, dc in dirs:
            dfs(r + dr, c + dc, nxt, path + ch)
        board[r][c] = ch

    for r in range(m):
        for c in range(n):
            dfs(r, c, root, "")

    return result
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct TrieNode {
    children: [Option<NodeIndex>; 26],
    word: Option<String>,
}

struct TrieArena {
    nodes: Vec<TrieNode>,
}

impl TrieArena {
    fn new() -> Self {
        Self { nodes: vec![TrieNode::default()] }
    }

    fn insert(&mut self, word: &str) {
        let mut curr: NodeIndex = 0;

        for b in word.bytes() {
            let idx = (b - b'a') as usize;
            let next = match self.nodes[curr].children[idx] {
                Some(child) => child,
                None => {
                    let new_idx = self.nodes.len();
                    self.nodes.push(TrieNode::default());
                    self.nodes[curr].children[idx] = Some(new_idx);
                    new_idx
                }
            };
            curr = next;
        }
        self.nodes[curr].word = Some(word.to_string());
    }
}

pub fn find_words_arena(mut board: Vec<Vec<char>>, words: Vec<String>) -> Vec<String> {
    let mut arena = TrieArena::new();

    for w in &words {
        arena.insert(w);
    }

    let (m, n) = (board.len(), board[0].len());
    let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];
    let mut result = Vec::new();

    fn dfs(
        board: &mut Vec<Vec<char>>,
        r: isize,
        c: isize,
        node_idx: NodeIndex,
        arena: &mut TrieArena,
        dirs: &[(isize, isize)],
        result: &mut Vec<String>,
    ) {
        let (m, n) = (board.len() as isize, board[0].len() as isize);
        if r < 0 || c < 0 || r >= m || c >= n {
            return;
        }
        let ch = board[r as usize][c as usize];
        if ch == '#' {
            return;
        }

        let Some(next_idx) = arena.nodes[node_idx].children[(ch as u8 - b'a') as usize] else {
            return;
        };

        if let Some(word) = arena.nodes[next_idx].word.take() {
            result.push(word);
        }

        board[r as usize][c as usize] = '#';

        for &(dr, dc) in dirs {
            dfs(board, r + dr, c + dc, next_idx, arena, dirs, result);
        }
        board[r as usize][c as usize] = ch;
    }

    for r in 0..m {
        for c in 0..n {
            dfs(&mut board, r as isize, c as isize, 0, &mut arena, &dirs, &mut result);
        }
    }

    result
}
```

```rust
// LeetCode Rust Signature
use std::collections::HashMap;

struct TrieNode {
    children: HashMap<char, TrieNode>,
    word: Option<String>,
}

impl TrieNode {
    fn new() -> Self {
        Self { children: HashMap::new(), word: None }
    }
}

impl Solution {
    /// @param board letter grid
    /// @param words dictionary
    /// @return      all words found on the board
    pub fn find_words(mut board: Vec<Vec<char>>, words: Vec<String>) -> Vec<String> {
        let mut root = TrieNode::new();

        for w in &words {
            let mut node = &mut root;

            for ch in w.chars() {
                node = node.children.entry(ch).or_insert_with(TrieNode::new);
            }
            node.word = Some(w.clone());
        }

        let (m, n) = (board.len(), board[0].len());
        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];
        let mut result = Vec::new();

        fn dfs(
            board: &mut Vec<Vec<char>>,
            r: i32,
            c: i32,
            node: &mut TrieNode,
            m: i32,
            n: i32,
            dirs: &[(i32, i32)],
            result: &mut Vec<String>,
        ) {
            if r < 0 || c < 0 || r >= m || c >= n {
                return;
            }
            let ch = board[r as usize][c as usize];
            if ch == '#' {
                return;
            }

            let Some(next) = node.children.get_mut(&ch) else {
                return;
            };

            if let Some(word) = next.word.take() {
                result.push(word);
            }

            board[r as usize][c as usize] = '#';

            for (dr, dc) in dirs {
                dfs(board, r + dr, c + dc, next, m, n, dirs, result);
            }
            board[r as usize][c as usize] = ch;
        }

        for r in 0..m {
            for c in 0..n {
                dfs(&mut board, r as i32, c as i32, &mut root, m as i32, n as i32, &dirs, &mut result);
            }
        }

        result
    }
}
```

## Dry run

**Input:** the example board, `words = ["oath","pea","eat","rain"]`.

```
trie: oath, pea, eat, rain.
DFS from (0,0) 'o': children has 'o'? oath's o yes.  walk o-a-t-h -> "oath" found ✓.
DFS from (1,0) 'e': children has 'e'? eat's e yes.  e-a-t -> "eat" found ✓.
"pea": p not on any reachable path... p at (1,1)? board has no 'p' -> never explored ✓.
"rain": r at (2,1): r-a-i-n? (2,1) r -> (1,1) a? 't' no -> pruned ✓.

Output: ["oath","eat"] ✓
```

Prefix pruning eliminates unpromising branches immediately: any path beginning with `"r"` that fails to match `"a"` terminates at depth 2 instead of exploring up to $4^L$ cell combinations per word.

## Complexity

Let $m$ and $n$ denote the board dimensions, $L$ denote the maximum length of any word in `words`, and $\sum |w|$ denote the total number of characters across all words in `words`.

**Time.** Building the trie takes $O(\sum |w|)$ time. The grid DFS starts from $m \cdot n$ cells and explores at most 4 directions at the first step and 3 thereafter up to maximum word length $L$:

$$
T = O(m \cdot n \cdot 4 \cdot 3^{L-1})
$$

Physically, each of the $m \cdot n$ starting cells can move in up to 4 directions initially and at most 3 unvisited directions on each subsequent step (since the parent cell is marked `'#'`), stopping at depth at most $L$ or earlier whenever `node.children[ch]` is absent.

**Space.** Storing the trie requires space proportional to the total number of characters across all dictionary words:

$$
S = O(\text{total word length})
$$

Each unique character prefix occupies one Trie node, and the DFS recursion stack adds at most $O(L)$ auxiliary frames.

## Variants and Follow-Ups

This problem synthesizes two foundational chapters: **Word Search** (the single-word grid-DFS ancestor) and **Implement Trie** ([13.1](../ch13-tries/implement-trie.md), which supplies the prefix-tree data structure).

The trie is the optimal auxiliary structure for multi-word board search because it merges all shared dictionary prefixes into common paths, allowing a single DFS pass over the grid to match all words simultaneously. In-place marking with `'#'` enforces the single-use cell constraint without allocating a separate visited matrix, and restoring `board[r][c] = ch` upon return preserves the board for subsequent paths. A further optimization prunes empty leaf nodes from the trie after their words are found, progressively shrinking the remaining search space as matches are discovered.
