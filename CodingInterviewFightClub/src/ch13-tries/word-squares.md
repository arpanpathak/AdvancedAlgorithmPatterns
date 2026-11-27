# 13.6 Word Squares

> **Source:** [`src/main/kotlin/trie/WordSquare.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/trie/WordSquare.kt)
> **Pattern:** trie-indexed backtracking · **Core page**

## The Problem

Given an array `words` of unique strings that all share the same length $n$, return all valid **word squares** that can be constructed from `words`. A word square is an ordered list of $n$ strings forming an $n \times n$ character grid in which the $i$-th row reads the exact same string as the $i$-th column for every $0 \le i < n$; equivalently, `square[i][j] == square[j][i]` for all $0 \le i, j < n$.

The same word from `words` may be reused multiple times within a single word square. The returned list of word squares may be in any order; if no valid word square exists, return an empty list `[]`.

- Constraints: $1 \le |\text{words}| \le 1000$; $1 \le n \le 5$; all words are unique, have equal length $n$, and consist of lowercase English letters (`'a'` through `'z'`).

## Examples

**Example 1**

```
Input:  words = ["area", "lead", "wall", "lady", "ball"]
Output: [
  ["ball", "area", "lead", "lady"],
  ["wall", "area", "lead", "lady"]
]
```

Explanation: Each word has length $n = 4$, so every valid word square is a $4 \times 4$ grid:

```
b a l l        w a l l
a r e a        a r e a
l e a d        l e a d
l a d y        l a d y
```

In the first grid, row 0 and column 0 both spell `"ball"`, row 1 and column 1 spell `"area"`, row 2 and column 2 spell `"lead"`, and row 3 and column 3 spell `"lady"`. Replacing row 0 with `"wall"` yields the second valid grid because column 0 still matches row 0 (`"wall"`) while rows 1 through 3 remain unchanged. Choosing `"area"` as row 0 fails immediately because column 1 begins with `'r'`, and no word starts with `'r'`.

**Example 2**

```
Input:  words = ["abat", "baba", "atan", "atal"]
Output: [
  ["baba", "abat", "baba", "atal"],
  ["baba", "abat", "baba", "atan"]
]
```

Explanation: Placing `"baba"` as row 0 forces row 1 to start with `'a'`. Selecting `"abat"` for row 1 makes column 2 read `"ba"`, which forces row 2 to reuse `"baba"`. Column 3 then reads `"ata"`, which matches both `"atal"` and `"atan"` for row 3:

```
b a b a        b a b a
a b a t        a b a t
b a b a        b a b a
a t a l        a t a n
```

In both grids, row $i$ equals column $i$ for $i \in \{0, 1, 2, 3\}$, demonstrating that reusing `"baba"` across multiple rows is valid. No other choice of row 0 completes a $4 \times 4$ symmetric grid.

<figure>
<img src="../figures/ch13_word_squares.svg" alt="Word Squares diagram"/>
</figure>

## Intuition: Row-by-Row Backtracking Constrained by Columns

Trace the $4 \times 4$ example with `words = ["area", "lead", "wall", "lady", "ball"]`. Placing `"ball"` as row `0` immediately locks column `0` to `b, a, l, l`, which means row `1` must start with `'a'`. Only `"area"` starts with `'a'`, so row `1` is forced to be `"area"`. Now column `2` of the first two rows reads `'l'` (from `"ball"`) followed by `'e'` (from `"area"`), forcing row `2` to start with `"le"` (`"lead"`). Finally, column `3` of the first three rows reads `'l'`, `'a'`, `'d'`, forcing row `3` to start with `"lad"` (`"lady"`) and completing the square. By contrast, placing `"area"` as row `0` forces row `1` to start with `'r'`; because no word starts with `'r'`, that entire branch dies at depth `1`.

To see why column constraints are essential, let $n$ be the shared word length (so the grid is $n \times n$) and let $k$ ($1 \le k < n$) be the index of the next row to place. Enumerating all $n$-tuples of dictionary words and verifying symmetry afterward explores $|\text{words}|^n$ grids (up to $1000^5 = 10^{15}$ combinations at maximum constraints), making post-filtering infeasible. Even scanning `words` linearly at depth $k$ to find candidates matching the required column prefix incurs an $O(|\text{words}| \cdot k)$ scan at every recursive node.

A word square is symmetric across its main diagonal (`square[i][j] == square[j][i]`). Once rows $0 \ldots k - 1$ have been chosen, the symmetry invariant completely determines the first $k$ characters of row $k$: its prefix of length $k$ must equal column $k$ of the already-chosen rows:

$$
\text{prefix}(k) = \text{square}[0][k] \cdot \text{square}[1][k] \cdots \text{square}[k-1][k]
$$

In the algorithm, the loop collects `currentSquare[i][k]` for `i = 0..k - 1`, walks $k$ edges down the trie, and returns immediately to prune the branch if any character edge is missing. Augmenting each trie node with **`wordIndices`** (the list of indices of all input words passing through that node) converts candidate retrieval into that $O(k)$ trie walk followed by direct slice iteration, with zero subtree traversal.

<div class="callout keyidea">
<span class="label">Key idea</span>

Diagonal symmetry turns row $k$'s placement constraint into a prefix query of length $k$ formed by column $k$ of rows `0..k - 1`. Storing `wordIndices` at every trie node retrieves the exact set of symmetry-preserving candidates in $O(k)$ time and prunes infeasible branches immediately when any column prefix is absent from the trie.

</div>

<figure>
<img src="../figures/ch13_word_squares_trace.svg" alt="Word Squares Diagonal Symmetry and Column-to-Prefix Trie Lookup"/>
</figure>

For `words = ["area", "lead", "wall", "lady", "ball"]`, the state table below traces how column prefixes narrow the search from row `0` to a complete $4 \times 4$ square:

| Depth `k` | Placed Rows `square[0..k-1]` | Column `k` Prefix | `trieNode(prefix).wordIndices` | Candidate Action |
|-----------|------------------------------|-------------------|--------------------------------|------------------|
| `1` | `["ball"]` | `"a"` (`ball[1]`) | `[0]` (`"area"`) | Append `"area"`, recurse |
| `2` | `["ball", "area"]` | `"le"` (`ball[2] + area[2]`) | `[1]` (`"lead"`) | Append `"lead"`, recurse |
| `3` | `["ball", "area", "lead"]` | `"lad"` (`l + a + d`) | `[3]` (`"lady"`) | Append `"lady"`, recurse |
| `4` | `["ball", "area", "lead", "lady"]` | base case (`k == n`) | - | Record valid square |
| `1` | `["area"]` | `"r"` (`area[1]`) | `null` (no `'r'` edge) | Prune immediately |

```
backtrack(square):
    if square.size == n: record (square complete: rows 0..n-1 chosen)
    prefix = column square.size of the chosen rows     # from the symmetry
    node = trieNode(prefix); if missing, return        # no word fits: prune
    for idx in node.wordIndices:                       # every word with this prefix
        square.add(words[idx])
        backtrack(square)
        square.removeLast()
```

<div class="callout warn">
<span class="label">Reuse and copy trap</span>

The problem statement permits the same word to appear multiple times in a word square (for example, `["aa", "aa"]` from `["aa"]`), so backtracking must not maintain a `visited` set that excludes already-placed words. Additionally, when `square.size == n`, the algorithm must snapshot a copy (`ArrayList(currentSquare)`) into `result` rather than storing a reference to the mutated working list.

</div>

**Invariant-preserving base case:** When `square.size == n`, all $n$ rows have been placed, and because every row matched all preceding columns upon insertion, the matrix is guaranteed symmetric without an additional validation pass.

## Approach 1: Backtracking with Linear Prefix Scan ($O(nL)$ per Step)

Scanning the full word array at each backtracking step to find words matching the column prefix is correct but slow. Replacing the scan with an $O(L)$ trie index removes the linear factor per recursive call.

## Approach 2: Trie-Indexed Backtracking (Repository Version, Optimal)

```kotlin
class WordSquare {      // repo file name: WorkSquare
    class TrieNode {
        val children = mutableMapOf<Char, TrieNode>()
        val wordIndices = mutableListOf<Int>()       // words passing through this node
    }

    /**
     * @param words unique words of equal length
     * @return      all word squares
     */
    fun wordSquares(words: Array<String>): List<List<String>> {
        val root = TrieNode()
        words.forEachIndexed { index, word ->
            var curr = root
            for (char in word) {
                curr = curr.children.getOrPut(char) { TrieNode() }
                curr.wordIndices.add(index)          // every prefix-node remembers this word
            }
        }

        val result = mutableListOf<List<String>>()
        val n = words[0].length

        fun backtrack(currentSquare: MutableList<String>) {
            if (currentSquare.size == n) {           // all rows chosen: a valid square
                result.add(ArrayList(currentSquare))
                return
            }

            // The required prefix for the next row = the current column of chosen rows
            val prefix = StringBuilder()
            for (i in 0 until currentSquare.size) {
                prefix.append(currentSquare[i][currentSquare.size])
            }

            // Candidates = words starting with that prefix
            val prefixString = prefix.toString()
            var node = root
            for (char in prefixString) {
                node = node.children[char] ?: return   // no word fits: prune
            }

            for (candidateIdx in node.wordIndices) {
                currentSquare.add(words[candidateIdx])
                backtrack(currentSquare)
                currentSquare.removeLast()             // undo
            }
        }

        for (word in words) {
            backtrack(mutableListOf(word))             // every word is a candidate first row
        }
        return result
    }
}
```

```java
import java.util.*;

public class WordSquares {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        List<Integer> wordIndices = new ArrayList<>();   // words passing through this node
    }

    private String[] words;

    /**
     * @param words unique words of equal length
     * @return      all word squares
     */
    public List<List<String>> wordSquares(String[] words) {
        this.words = words;
        TrieNode root = new TrieNode();

        for (int i = 0; i < words.length; i++) {          // build the index trie
            TrieNode node = root;

            for (char c : words[i].toCharArray()) {
                node = node.children.computeIfAbsent(c, k -> new TrieNode());
                node.wordIndices.add(i);                 // every prefix-node remembers this word
            }
        }

        List<List<String>> result = new ArrayList<>();

        for (String word : words) {
            backtrack(new ArrayList<>(List.of(word)), root, result);
        }

        return result;
    }

    private void backtrack(List<String> square, TrieNode root, List<List<String>> result) {
        int size = square.size();
        if (size == words[0].length()) {                 // all rows chosen: a valid square
            result.add(new ArrayList<>(square));
            return;
        }

        StringBuilder prefix = new StringBuilder();      // the column of chosen rows

        for (int i = 0; i < size; i++) prefix.append(square.get(i).charAt(size));

        TrieNode node = root;

        for (char c : prefix.toString().toCharArray()) {
            node = node.children.get(c);
            if (node == null) return;                    // no word fits: prune
        }

        for (int idx : node.wordIndices) {
            square.add(words[idx]);
            backtrack(square, root, result);
            square.remove(square.size() - 1);            // undo
        }
    }
}
```

```cpp
#include <string>
#include <unordered_map>
#include <vector>

class WordSquares {
    struct Node {
        std::unordered_map<char, Node*> children;
        std::vector<int> wordIndices;                    // words passing through this node
    };

    std::vector<std::string> words;

    void backtrack(std::vector<std::string>& square, Node* root,
                   std::vector<std::vector<std::string>>& result) {
        int size = square.size();
        if (size == (int)words[0].size()) {              // all rows chosen: a valid square
            result.push_back(square);
            return;
        }

        std::string prefix;                              // the column of chosen rows

        for (int i = 0; i < size; i++) prefix += square[i][size];

        Node* node = root;

        for (char c : prefix) {
            if (!node->children.count(c)) return;        // no word fits: prune
            node = node->children[c];
        }

        for (int idx : node->wordIndices) {
            square.push_back(words[idx]);
            backtrack(square, root, result);
            square.pop_back();                           // undo
        }
    }

public:
    /**
     * @param words unique words of equal length
     * @return      all word squares
     */
    std::vector<std::vector<std::string>> wordSquares(std::vector<std::string>& words) {
        this->words = words;
        Node* root = new Node();

        for (int i = 0; i < (int)words.size(); i++) {    // build the index trie
            Node* node = root;

            for (char c : words[i]) {
                if (!node->children.count(c)) node->children[c] = new Node();
                node = node->children[c];
                node->wordIndices.push_back(i);          // every prefix-node remembers this word
            }
        }

        std::vector<std::vector<std::string>> result;

        for (auto& word : words) {
            std::vector<std::string> square{word};
            backtrack(square, root, result);
        }

        return result;
    }
};
```

```python
def word_squares(words: list[str]) -> list[list[str]]:
    """
    @param words: unique words of equal length
    @return:      all word squares
    """
    trie = {}

    for idx, word in enumerate(words):
        node = trie

        for c in word:
            node = node.setdefault(c, {})
            node.setdefault("indices", []).append(idx)   # every prefix-node remembers this word

    n = len(words[0])
    result = []

    def backtrack(square: list[str]) -> None:
        if len(square) == n:                 # all rows chosen: a valid square
            result.append(square[:])
            return

        prefix = "".join(row[len(square)] for row in square)   # the column of chosen rows

        node = trie

        for c in prefix:
            if c not in node:
                return                       # no word fits: prune
            node = node[c]

        for idx in node.get("indices", []):
            square.append(words[idx])
            backtrack(square)
            square.pop()                     # undo

    for word in words:
        backtrack([word])

    return result
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct Node {
    children: [Option<NodeIndex>; 26],
    word_indices: Vec<usize>,
}

struct WordSquareTrie {
    nodes: Vec<Node>,
}

impl WordSquareTrie {
    fn new() -> Self {
        Self { nodes: vec![Node::default()] }
    }

    fn insert(&mut self, word: &str, word_idx: usize) {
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
            self.nodes[current].word_indices.push(word_idx);
        }
    }

    fn candidates(&self, square: &[usize], words: &[&str]) -> Option<&[usize]> {
        let col = square.len();
        let mut current: NodeIndex = 0;

        for &row_idx in square {
            let slot = (words[row_idx].as_bytes()[col] - b'a') as usize;
            current = self.nodes[current].children[slot]?;
        }
        Some(&self.nodes[current].word_indices)
    }
}

pub fn word_squares(words: &[&str]) -> Vec<Vec<String>> {
    if words.is_empty() {
        return Vec::new();
    }

    let n = words[0].len();
    let mut trie = WordSquareTrie::new();

    for (idx, word) in words.iter().enumerate() {
        trie.insert(word, idx);
    }

    fn backtrack(
        square: &mut Vec<usize>,
        words: &[&str],
        n: usize,
        trie: &WordSquareTrie,
        result: &mut Vec<Vec<String>>,
    ) {
        if square.len() == n {
            result.push(square.iter().map(|&i| words[i].to_string()).collect());
            return;
        }

        let Some(candidates) = trie.candidates(square, words) else {
            return;
        };

        for &idx in candidates {
            square.push(idx);
            backtrack(square, words, n, trie, result);
            square.pop();
        }
    }

    let mut result = Vec::new();
    let mut square = Vec::with_capacity(n);

    for idx in 0..words.len() {
        square.push(idx);
        backtrack(&mut square, words, n, &trie, &mut result);
        square.pop();
    }

    result
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    pub fn word_squares(words: Vec<String>) -> Vec<Vec<String>> {
        let n = words[0].len();
        let mut nodes = vec![([None::<usize>; 26], Vec::<usize>::new())];

        for (idx, word) in words.iter().enumerate() {
            let mut curr = 0;

            for b in word.bytes() {
                let slot = (b - b'a') as usize;
                if let Some(next) = nodes[curr].0[slot] {
                    curr = next;
                } else {
                    let next = nodes.len();
                    nodes.push(([None; 26], Vec::new()));
                    nodes[curr].0[slot] = Some(next);
                    curr = next;
                }
                nodes[curr].1.push(idx);
            }
        }

        fn backtrack(
            square: &mut Vec<usize>,
            words: &[String],
            n: usize,
            nodes: &[([Option<usize>; 26], Vec<usize>)],
            result: &mut Vec<Vec<String>>,
        ) {
            if square.len() == n {
                result.push(square.iter().map(|&i| words[i].clone()).collect());
                return;
            }
            let col = square.len();
            let mut curr = 0;

            for &row_idx in square.iter() {
                let Some(next) = nodes[curr].0[(words[row_idx].as_bytes()[col] - b'a') as usize] else {
                    return;
                };
                curr = next;
            }

            for &idx in &nodes[curr].1 {
                square.push(idx);
                backtrack(square, words, n, nodes, result);
                square.pop();
            }
        }

        let mut result = Vec::new();
        let mut square = Vec::with_capacity(n);

        for i in 0..words.len() {
            square.push(i);
            backtrack(&mut square, &words, n, &nodes, &mut result);
            square.pop();
        }

        result
    }
}
```

### Compact Variant: `WordSquaresShorter.kt`

The repository also includes `WordSquaresShorter.kt`, which implements the same trie-indexed backtracking algorithm in roughly 30 lines by folding the trie structure directly into the solver class:

```kotlin
// sketch of the shorter shape (WordSquaresShorter.kt)
// Trie with prefixes-to-words maps; backtrack(row): for each word with the column prefix,
// place it, recurse, undo. The shorter file merges the trie class into the solution.
```

Comparing `WordSquare.kt` and `WordSquaresShorter.kt` separates the reusable trie scaffolding from the core backtracking recurrence.

## Dry Run

**Input:** `words = ["ball","area","lead","lady"]`, `n = 4`.

```
backtrack(["ball"]):  size 1 != 4.
  prefix = column 1 of chosen rows = "ball"[1] = "a".
  trieNode("a") exists -> wordIndices = [1] ("area" — the only word starting with 'a').
  add "area" -> ["ball","area"].  backtrack:
    prefix = square[0][2] + square[1][2] = 'l' + 'e' = "le".
    trieNode("le") -> wordIndices = [2] ("lead").
    add "lead" -> ["ball","area","lead"].  backtrack:
      prefix = square[0][3] + square[1][3] + square[2][3] = 'l' + 'a' + 'd' = "lad".
      trieNode("lad") -> wordIndices = [3] ("lady").
      add "lady" -> ["ball","area","lead","lady"].  size == 4 -> record ✓
      undo -> ["ball","area","lead"].
    undo -> ["ball","area"].
  undo -> ["ball"].
  (no other words start with "a" -> branch exhausted)
backtrack(["area"]): prefix = "r" — no word starts with 'r' -> prune immediately.
... etc.

result: [["ball","area","lead","lady"]] ✓  (plus the "wall" variant if "wall" is in the list)
```

Once `"ball"` is fixed as row 0, column 1 forces row 1 to begin with `"a"`, leaving only `"area"`; each subsequent column similarly narrows the candidate set. Storing `wordIndices` at each trie node turns candidate retrieval into an $O(L)$ walk followed by a direct slice read.

## Complexity

**Time.** Let $n = |\text{words}|$ be the number of dictionary words and $L$ be the shared length of each word (the grid dimension). Constructing the trie inserts all $n$ words of length $L$ in $O(n \cdot L)$ time; backtracking is exponential in $L$ in the worst case, pruned to valid column-prefix extensions:

$$
T = O(n \cdot L + \text{backtracking tree size})
$$

Physically, every recursive frame performs an $O(L)$ column-prefix walk and immediately abandons the subtree whenever the trie lacks a matching edge.

**Space.** Memory holds the trie nodes, the `wordIndices` lists (each word index appears in $L$ prefix nodes), and the recursion stack of depth $L$:

$$
S = O(n \cdot L)
$$

Because each of the $n$ words appends its integer index to exactly $L$ trie nodes during construction, total index storage across the entire trie is exactly $n \cdot L$ integers.

## Variants and Follow-Ups

- **Word Break** ([13.2](word-break.md)): Uses a trie as an index for one-dimensional string segmentation; Word Squares applies the same indexing principle in two dimensions.
- **Word Search II / Boggle:** Runs depth-first search over a character board while using a trie to prune dictionary membership.
- **Search Suggestion System** ([13.5](search-suggestion-system.md)): Collects completions via subtree traversal rather than precomputing `wordIndices` per node.
- **Follow-up question:** *Why store integer indices in `wordIndices` rather than full `String` copies?* The candidate list is accessed inside a tight backtracking loop. Storing integer indices avoids allocating duplicate `String` references across prefix nodes while permitting $O(1)$ indexed access into `words`.
