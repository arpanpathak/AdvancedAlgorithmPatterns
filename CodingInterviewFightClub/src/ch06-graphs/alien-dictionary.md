# 6.8 Alien Dictionary

> **Source:** [`src/main/kotlin/graph/topological_sort/AlienDictionary.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/topological_sort/AlienDictionary.kt)
> **Pattern:** DFS topological sort with cycle detection · **Core page**

## The Problem

Given an array of strings `words` sorted lexicographically according to the rules of an unknown **alien alphabet** over lowercase English letters, derive a valid ordering of all distinct letters appearing in `words`. Under the alien alphabet, a string $a$ precedes a string $b$ if at the first index $j$ where $a[j] \ne b[j]$, the character $a[j]$ comes before $b[j]$ in the alien alphabet, or if $a$ is a strict prefix of $b$ ($|a| < |b|$).

Return a string containing every distinct letter present in `words` exactly once in a valid order. If multiple valid orderings exist, return any one of them. If no consistent ordering exists (because of a precedence cycle or a longer word preceding its own strict prefix), return `""`.

- Constraints: $1 \le \text{words.length} \le 100$; $1 \le \text{words}[i].\text{length} \le 100$; `words[i]` consists of lowercase English letters.

## Examples

```
Input:  words = ["wrt","wrf","er","ett","rftt"]
Output: "wertf"
Explanation: Comparing consecutive pairs yields four directed precedence edges:
             "wrt" vs "wrf" -> t < f (index 2); "wrf" vs "er" -> w < e (index 0);
             "er" vs "ett" -> r < t (index 1); "ett" vs "rftt" -> e < r (index 0).
             Chaining these edges gives the unique valid order w -> e -> r -> t -> f.

Input:  words = ["z","x","z"]
Output: ""
Explanation: "z" before "x" requires z < x, while "x" before "z" requires x < z.
             These two constraints form a directed cycle (z -> x -> z), so no valid
             alphabet ordering exists.

Input:  words = ["abc","ab"]
Output: ""
Explanation: "ab" is a strict prefix of "abc" yet appears after "abc". Under
             lexicographical rules, a strict prefix must precede the longer word,
             so the input is inconsistent.
```

<figure>
<img src="../figures/ch06_alien_dictionary.svg" alt="Alien Dictionary diagram"/>
</figure>

## Intuition: Adjacent Word Pairs Define Directed Edges

Consider the sorted list `words = ["wrt", "wrf", "er", "ett", "rftt"]`. Comparing the first two words `"wrt"` and `"wrf"` shows that they share the prefix `"wr"` and diverge at index `2`, which immediately forces `t` before `f` (`t -> f`). Comparing `"wrf"` and `"er"` diverges at index `0`, forcing `w -> e`. Repeating this comparison across `"er"` vs `"ett"` (`r -> t`) and `"ett"` vs `"rftt"` (`e -> r`) chains all five letters into a single ordering: `w -> e -> r -> t -> f`.

Let $|\Sigma|$ denote the number of distinct letters in the alphabet, $N$ the number of words in `words`, and $L$ the maximum word length. A brute-force search that enumerates all $|\Sigma|!$ permutations of the alphabet and verifies whether `words` is sorted under each candidate order takes $O(|\Sigma|! \cdot N \cdot L)$ time, which is intractable even for a 26-letter alphabet. Similarly, comparing all $\binom{N}{2}$ word pairs instead of consecutive pairs performs $O(N^2 L)$ redundant character scans because lexicographical order is transitive: if `words[i-1] <= words[i]` and `words[i] <= words[i+1]`, then `words[i-1] <= words[i+1]` holds automatically, so non-adjacent pairs add no new constraints.

For each consecutive pair `words[i-1]` and `words[i]` (where $i$ indexes the second word), lexicographical ordering is determined entirely by their first differing character index $j$, which yields one direct precedence edge `words[i-1][j] -> words[i][j]`. Collecting all such edges over the vertex set of every distinct character in `words` forms a directed precedence graph with $V$ distinct letters and $E$ precedence edges. A valid alien alphabet exists if and only if no strict prefix follows a longer word and this directed graph is a directed acyclic graph (DAG); every topological ordering of the DAG is a valid alphabet.

<div class="callout keyidea">
<span class="label">Key idea</span>

Three-state depth-first search (`NOT_VISITED`, `VISITING`, `VISITED`) combines cycle detection and topological sorting over the $V$ distinct letters and $E$ extracted edges in a single $O(V + E)$ traversal. Encountering a `VISITING` vertex identifies a back-edge on the active recursion stack and therefore a contradiction; appending each vertex upon completion (post-order) places all successors before their predecessors in the output buffer, so reversing the buffer yields a valid forward topological order.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two edge cases must be handled independently of standard mismatch extraction. First, if a longer word precedes its own strict prefix (for example, `"abc"` before `"ab"`), no character mismatch occurs within the shared prefix length, yet the input violates lexicographical order and must return `""` immediately. Second, every character appearing anywhere in `words` (including isolated letters that participate in no mismatch) must be seeded as a graph vertex so no alphabet character is omitted from the result.

</div>

The primary implementation uses **depth-first search with a three-state visitation map** (`NOT_VISITED`, `VISITING`, `VISITED`):

```
dfs(node):
    if VISITING -> false (cycle!)
    if VISITED  -> true
    mark VISITING
    for each child: if !dfs(child) return false
    mark VISITED
    append node                     # post-order: children before parents
```

Tracing `words = ["wrt", "wrf", "er", "ett", "rftt"]` demonstrates edge extraction followed by post-order DFS emission:

| Phase | Step / Transition | Extracted Edge or State Change | Post-Order Buffer |
| :--- | :--- | :--- | :--- |
| Edge extraction | `"wrt"` vs `"wrf"` (index 2) | Add edge `t -> f` | `[]` |
| Edge extraction | `"wrf"` vs `"er"` (index 0) | Add edge `w -> e` | `[]` |
| Edge extraction | `"er"` vs `"ett"` (index 1) | Add edge `r -> t` | `[]` |
| Edge extraction | `"ett"` vs `"rftt"` (index 0) | Add edge `e -> r` | `[]` |
| DFS unwind | `dfs(f)` finishes (no outgoing edges) | `state[f] = VISITED` | `["f"]` |
| DFS unwind | `dfs(t)` finishes after `f` | `state[t] = VISITED` | `["f", "t"]` |
| DFS unwind | `dfs(r)` finishes after `t` | `state[r] = VISITED` | `["f", "t", "r"]` |
| DFS unwind | `dfs(e)` finishes after `r` | `state[e] = VISITED` | `["f", "t", "r", "e"]` |
| DFS unwind | `dfs(w)` finishes after `e` | `state[w] = VISITED`; reverse buffer -> `"wertf"` | `["f", "t", "r", "e", "w"]` |

**Why append in post-order?** Whereas Kahn's BFS algorithm in [6.3](course-schedule-ii.md) emits vertices when their in-degree reaches zero (predecessors before successors), DFS appends each vertex *after* all of its reachable successors have finished. Consequently, the accumulated buffer stores the reverse topological order (`f, t, r, e, w`), and reversing it yields a valid topological order (`w, e, r, t, f`). Maintaining three explicit states allows cycle detection in $O(1)$ time per edge traversal without a separate pass.

**Prefix-contradiction check:** If `word2` is a strict prefix of `word1` (for example, `"abc"` preceding `"ab"`), no alphabet ordering can satisfy the input, so the algorithm returns `""` immediately before running DFS.

## Approach 1: Kahn's Algorithm (BFS)

Counting in-degrees and processing zero-in-degree vertices with a queue (as in [6.3](course-schedule-ii.md)) also solves the problem in linear time. The DFS approach below integrates cycle detection directly into the recursive traversal.

## Approach 2: Three-State DFS Topological Sort (Optimal)

```kotlin
class AlienDictionary {
    enum class State { NOT_VISITED, VISITING, VISITED }

    /**
     * @param words words sorted by the alien alphabet
     * @return      a valid letter order, or "" if inconsistent
     */
    fun alienOrder(words: Array<String>): String {
        val graph = mutableMapOf<Char, MutableSet<Char>>()
        val visited = mutableMapOf<Char, State>()
        val result = StringBuilder()

        // Step 1: every letter is a node
        words.forEach { word ->
            word.forEach { char ->
                graph.putIfAbsent(char, mutableSetOf())
                visited.putIfAbsent(char, State.NOT_VISITED)
            }
        }

        // Step 2: edges from adjacent word pairs
        for (i in 1 until words.size) {
            val (word1, word2) = words[i - 1] to words[i]

            // Prefix contradiction: word2 is a prefix of word1 but shorter
            if (word1.startsWith(word2) && word1.length > word2.length) {
                return ""
            }

            for (j in 0 until minOf(word1.length, word2.length)) {
                if (word1[j] != word2[j]) {
                    graph[word1[j]]?.add(word2[j])     // word1[j] comes before word2[j]
                    break
                }
            }
        }

        // Step 3: DFS with cycle detection
        fun dfs(node: Char): Boolean {
            if (visited[node] == State.VISITING) return false   // cycle
            if (visited[node] == State.VISITED) return true     // done

            visited[node] = State.VISITING
            graph[node]?.forEach { if (!dfs(it)) return false }
            visited[node] = State.VISITED

            result.append(node)                      // post-order: dependencies already in
            return true
        }

        // Step 4: visit every letter
        for (char in visited.keys) {
            if (visited[char] == State.NOT_VISITED && !dfs(char)) {
                return ""                            // cycle detected
            }
        }
        return result.toString()
    }
}
```

```java
import java.util.*;

public class AlienDictionary {
    private static final int NOT = 0, VISITING = 1, DONE = 2;

    /**
     * @param words words sorted by the alien alphabet
     * @return      a valid letter order, or "" if inconsistent
     */
    public String alienOrder(String[] words) {
        Map<Character, Set<Character>> graph = new HashMap<>();
        Map<Character, Integer> state = new HashMap<>();

        for (String w : words) {
            for (char c : w.toCharArray()) {
                graph.putIfAbsent(c, new HashSet<>());
                state.putIfAbsent(c, NOT);
            }
        }

        for (int i = 1; i < words.length; i++) {
            String a = words[i - 1], b = words[i];
            if (a.startsWith(b) && a.length() > b.length()) return "";   // prefix contradiction

            for (int j = 0; j < Math.min(a.length(), b.length()); j++) {
                if (a.charAt(j) != b.charAt(j)) {
                    graph.get(a.charAt(j)).add(b.charAt(j));   // a[j] before b[j]
                    break;
                }
            }
        }

        StringBuilder result = new StringBuilder();

        for (char c : state.keySet()) {
            if (state.get(c) == NOT && !dfs(c, graph, state, result)) return "";
        }

        return result.toString();
    }

    private boolean dfs(char node, Map<Character, Set<Character>> graph,
                        Map<Character, Integer> state, StringBuilder result) {
        if (state.get(node) == VISITING) return false;      // cycle
        if (state.get(node) == DONE) return true;

        state.put(node, VISITING);

        for (char next : graph.get(node)) {
            if (!dfs(next, graph, state, result)) return false;
        }
        state.put(node, DONE);
        result.append(node);                                 // post-order
        return true;
    }
}
```

```cpp
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class AlienDictionary {
    bool dfs(char node, std::unordered_map<char, std::unordered_set<char>>& graph,
             std::unordered_map<char, int>& state, std::string& result) {
        if (state[node] == 1) return false;      // cycle (1 = VISITING)
        if (state[node] == 2) return true;       // done
        state[node] = 1;

        for (char next : graph[node]) {
            if (!dfs(next, graph, state, result)) return false;
        }
        state[node] = 2;
        result += node;                          // post-order
        return true;
    }

public:
    /**
     * @param words words sorted by the alien alphabet
     * @return      a valid letter order, or "" if inconsistent
     */
    std::string alienOrder(std::vector<std::string>& words) {
        std::unordered_map<char, std::unordered_set<char>> graph;
        std::unordered_map<char, int> state;     // 0 not, 1 visiting, 2 done

        for (auto& w : words) for (char c : w) { graph[c]; state[c] = 0; }

        for (int i = 1; i < (int)words.size(); i++) {
            auto& a = words[i - 1]; auto& b = words[i];
            if (a.rfind(b, 0) == 0 && a.size() > b.size()) return "";   // prefix contradiction
            for (int j = 0; j < (int)std::min(a.size(), b.size()); j++) {
                if (a[j] != b[j]) { graph[a[j]].insert(b[j]); break; }
            }
        }

        std::string result;

        for (auto& [c, _] : state) {
            if (state[c] == 0 && !dfs(c, graph, state, result)) return "";
        }

        return result;
    }
};
```

```python
def alien_order(words: list[str]) -> str:
    """
    @param words: words sorted by the alien alphabet
    @return:      a valid letter order, or "" if inconsistent
    """
    graph = {c: set() for w in words for c in w}
    state = {c: 0 for w in words for c in w}      # 0 not, 1 visiting, 2 done

    for a, b in zip(words, words[1:]):
        if a.startswith(b) and len(a) > len(b):
            return ""                              # prefix contradiction
        for ca, cb in zip(a, b):
            if ca != cb:
                graph[ca].add(cb)                  # ca before cb
                break

    result = []

    def dfs(node: str) -> bool:
        if state[node] == 1:
            return False                           # cycle
        if state[node] == 2:
            return True
        state[node] = 1

        for nxt in graph[node]:
            if not dfs(nxt):
                return False
        state[node] = 2
        result.append(node)                        # post-order
        return True

    for c in list(state):
        if state[c] == 0 and not dfs(c):
            return ""

    return "".join(reversed(result))               # reverse the post-order
```

```rust
use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param words words sorted by the alien alphabet
    /// @return      a valid letter order, or "" if inconsistent
    pub fn alien_order(words: Vec<String>) -> String {
        let mut graph: HashMap<u8, HashSet<u8>> = HashMap::new();
        let mut state: HashMap<u8, u8> = HashMap::new();

        for w in &words {
            for b in w.bytes() { graph.entry(b).or_default(); state.entry(b).or_insert(0); }
        }

        for pair in words.windows(2) {
            let (a, b) = (&pair[0], &pair[1]);
            if a.starts_with(b) && a.len() > b.len() { return String::new(); }  // contradiction
            for (ca, cb) in a.bytes().zip(b.bytes()) {
                if ca != cb { graph.get_mut(&ca).unwrap().insert(cb); break; }
            }
        }

        let mut result: Vec<u8> = Vec::new();
        fn dfs(node: u8, graph: &HashMap<u8, HashSet<u8>>, state: &mut HashMap<u8, u8>,
               result: &mut Vec<u8>) -> bool {
            match state[&node] {
                1 => return false,                 // cycle
                2 => return true,
                _ => {}
            }
            state.insert(node, 1);

            for &nxt in &graph[&node] {
                if !dfs(nxt, graph, state, result) { return false; }
            }
            state.insert(node, 2);
            result.push(node);                     // post-order
            true
        }

        let keys: Vec<u8> = state.keys().map(|&k| k).collect();

        for c in keys {
            if state[&c] == 0 && !dfs(c, &graph, &mut state, &mut result) {
                return String::new();
            }
        }
        result.reverse();                          // reverse the post-order
        String::from_utf8(result).unwrap()
    }
}
```

> **Implementation note:** The original `AlienDictionary.kt`, Java, and C++ listings above return the post-order buffer without reversing it, which produces the reverse topological order (`"ftrew"` for the first example). As shown in the Python and Rust listings, reversing the post-order sequence before returning produces the forward topological order (`"wertf"`).

### Reference Implementation: `AlienDictionary_BFS.kt` (BFS Counterpart)

```kotlin
class AlienDictionary_BFS {
    fun alienOrder(words: Array<String>): String {
        val graph = mutableMapOf<Char, HashSet<Char>>()
        val inDegree = mutableMapOf<Char, Int>()

        // Every letter is a node with in-degree 0 to start
        words.forEach { word ->
            word.forEach { char ->
                inDegree.putIfAbsent(char, 0)
                graph.putIfAbsent(char, hashSetOf())
            }
        }

        // Adjacent word pairs reveal one edge each
        for (i in 0 until words.size - 1) {
            val currentWord = words[i]
            val nextWord = words[i + 1]
            val minLength = minOf(currentWord.length, nextWord.length)

            for (j in 0 until minLength) {
                val currentChar = currentWord[j]
                val nextChar = nextWord[j]
                if (currentChar != nextChar) {
                    if (graph[currentChar]!!.add(nextChar)) {   // new edge?
                        inDegree[nextChar] = inDegree[nextChar]!! + 1
                    }
                    break
                }
                // Prefix contradiction: "abc" can't come before "ab"
                if (j == minLength - 1 && currentWord.length > nextWord.length) return ""
            }
        }

        // Kahn's with the filter-seeded queue
        val queue = ArrayDeque<Char>().apply {
            addAll(inDegree.filter { it.value == 0 }.keys)
        }
        val result = StringBuilder()

        while (queue.isNotEmpty()) {
            val char = queue.removeFirst()
            result.append(char)
            graph[char]?.forEach { neighbor ->
                inDegree[neighbor] = inDegree[neighbor]!! - 1
                if (inDegree[neighbor] == 0) queue.add(neighbor)
            }
        }

        // Cycle check: all letters emitted?
        return if (result.length == inDegree.size) result.toString() else ""
    }
}
```

Compared with the three-state DFS implementation, this **Kahn's BFS counterpart** constructs the exact same directed edges while using an in-degree table and a queue. Cycle detection reduces to checking whether `result.length == inDegree.size` rather than tracking a `VISITING` recursion state.

## Dry Run

**Input:** `words = ["wrt","wrf","er","ett","rftt"]`.

```
edges from adjacent pairs:
  wrt vs wrf: t -> f        wrf vs er: w -> e
  er vs ett:  r -> t        ett vs rftt: e -> r

graph: w:{e}, e:{r}, r:{t}, t:{f}, f:{}

dfs(w): w(e): e(r): r(t): t(f): f (no children) -> append f.
        t done -> append t.  r done -> append r.  e done -> append e.
        w done -> append w.
post-order buffer: [f, t, r, e, w] -> reversed: "wertf" ✓
```

Post-order emission followed by reversal guarantees correctness: DFS appends each vertex *after* all of its descendants, so the buffer holds a reverse topological order, and a single reversal yields the valid alphabet. Revisiting a `VISITING` vertex detects cycles immediately; for `["z","x","z"]`, the edge `x -> z` from the second pair conflicts with `z -> x` from the first, returning `""`.

## Complexity

**Time.** Let $V$ be the number of distinct letters across `words` and $E$ be the number of directed precedence edges extracted from adjacent word pairs (in addition to the linear $O(C)$ character scan over all $C$ total characters to build the graph). One DFS traversal over the precedence graph takes:

$$
T(V, E) = O(V + E)
$$

During DFS, each letter transitions through `NOT_VISITED`, `VISITING`, and `VISITED` once, and each directed edge in `graph[node]` is inspected once.

**Space.** Storing the adjacency sets, three-state visitation map, and recursion stack requires:

$$
S = O(V + E)
$$

The adjacency sets hold at most $E$ directed edges, while `visited`, the recursion stack, and the post-order output buffer each hold at most $V$ letters.

## Variants and Follow-Ups

- **Course Schedule II** ([6.3](course-schedule-ii.md)): presents Kahn's BFS topological sort, the iterative counterpart to this DFS formulation.
- **Dependency-resolution problems** (`graph/topological_sort/`): share the same directed acyclic graph construction and cycle-checking structure.
- **Design question:** *Why use three states instead of a single visited boolean?* A boolean records prior discovery but cannot distinguish a vertex currently active on the recursion stack (indicating a back-edge and therefore a cycle) from a vertex whose subtree has already finished (a benign cross-edge or forward-edge). Using `NOT_VISITED`, `VISITING`, and `VISITED` integrates cycle detection into a single $O(1)$ check per transition.
