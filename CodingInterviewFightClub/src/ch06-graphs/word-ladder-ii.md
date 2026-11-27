# 6.13 Word Ladder II

> **Source:** [`src/main/kotlin/graph/WordLadder_II_clean.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/WordLadder_II_clean.kt) (+ `WordLadder_II.kt`, `WordLadder_II_FinalCutPro.kt`)
> **Pattern:** BFS distances + DFS reconstruction · **Core page**

## The Problem

Given `beginWord`, `endWord`, and a dictionary `wordList` of unique equal-length lowercase strings, return all shortest transformation sequences from `beginWord` to `endWord` (in any order) such that every adjacent pair of words differs in exactly one character position and every transformed word (including `endWord`) belongs to `wordList`. The starting word `beginWord` does not need to belong to `wordList`. Return an empty list `[]` if no valid transformation sequence exists.

- Constraints: $1 \le \lvert \text{wordList} \rvert \le 500$; all words share the same length $1 \le L \le 5$ and consist of lowercase English letters; `beginWord != endWord`.

## Examples

```
Input:  beginWord = "hit", endWord = "cog",
        wordList = ["hot","dot","dog","lot","log","cog"]
Output: [["hit","hot","dot","dog","cog"],
         ["hit","hot","lot","log","cog"]]
Explanation: Both sequences achieve the minimum length of 5 words (4 single-letter edits):
             hit -> hot -> dot -> dog -> cog and hit -> hot -> lot -> log -> cog.
             No shorter chain connects "hit" to "cog" using words in wordList.

Input:  beginWord = "hit", endWord = "cog",
        wordList = ["hot","dot","dog","lot","log"]
Output: []
Explanation: The target word "cog" does not appear in wordList, so no valid
             transformation sequence exists and an empty list is returned.
```

<figure>
<img src="../figures/ch06_word_ladder_ii.svg" alt="Word Ladder II diagram"/>
</figure>

## Intuition: Shortest-Path DAG Construction via BFS Followed by DFS Enumeration

In the example with `beginWord = "hit"`, `endWord = "cog"`, and `wordList = ["hot","dot","dog","lot","log","cog"]`, the shortest ladder splits at `"hot"` into two parallel branches (`"dot" -> "dog"` and `"lot" -> "log"`) that reconverge at `"cog"` at depth `4`. Storing full path lists inside the BFS queue copies the entire prefix at every split, which blows up memory when multiple diamond branches chain together. Instead, use BFS to assign each word its layer depth (`"hit"` at `0`, `"hot"` at `1`, `"dot"` and `"lot"` at `2`, `"dog"` and `"log"` at `3`, `"cog"` at `4`) and record only one-way edges between consecutive layers. Once those layer-advancing edges form a compact adjacency map, a DFS walks directly from start to target along those edges and enumerates both `["hit","hot","dot","dog","cog"]` and `["hit","hot","lot","log","cog"]` without exploring any detour.

Extending single-path BFS by storing full partial transformation sequences `List<String>` directly inside the BFS queue fails on branching dictionaries. When a shortest-path graph contains $k$ consecutive layers with two valid successors per word, $2^k$ overlapping shortest paths share the same intermediate vertices; cloning a path list at every frontier expansion causes exponential memory growth inside the queue and forces repeated neighbor generation for shared words.

Let $n = \lvert \text{wordList} \rvert$ be the dictionary size, $L$ the common length of every word, and $\text{dist}(w)$ the shortest-path hop distance of a word $w$ from the BFS origin. Every shortest transformation sequence of length $D$ edges from `beginWord` to `endWord` traverses exclusively edges $(u, v)$ between words $u$ and $v$ whose endpoints satisfy strict distance monotonicity: $\text{dist}(v) = \text{dist}(u) + 1$ in forward BFS from `beginWord`, or $\text{dist}(u) = \text{dist}(v) + 1$ in backward BFS from `endWord`. Physically, checking this equality during BFS inserts an edge into the pruned adjacency map (`graph` or `adj`) only when it advances strictly by one layer, discarding same-level and backward edges so that the subsequent DFS visits only shortest-path transitions. Restricting the implicit word graph of [6.1](word-ladder.md) to these strictly distance-monotone edges induces a compact shortest-path directed acyclic graph (DAG) $G_{\text{SP}}$ with at most $O(n)$ vertices. Every directed path from `beginWord` to `endWord` in $G_{\text{SP}}$ has exact length $D$, and every optimal transformation sequence in the dictionary is represented in $G_{\text{SP}}$.

Separating BFS from DFS exploits this invariant in two phases:

1. **Phase 1 (BFS Shortest-Path DAG Construction):** Expand level by level using $O(26 \cdot L)$ implicit single-character mutations against a hash set, recording shortest distances and retaining only edges that move strictly closer to the target.
2. **Phase 2 (DFS Backtracking Enumeration):** Traverse the pruned DAG from source to target, collecting every completed path. Because every edge reduces remaining distance by $1$, no non-optimal branch is ever explored.

<div class="callout keyidea">
<span class="label">Key idea</span>

Decoupling BFS (to compute shortest distances and build a distance-monotone DAG) from DFS (to enumerate paths over that DAG) eliminates exponential path cloning in the BFS queue while guaranteeing that every completed DFS path has minimum length.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Standard first-visit-only BFS marking discards tied shortest paths. Whenever two distinct words at depth $d$ transition to the same word `next` at depth $d + 1$, the second discovery must still record the DAG edge without re-enqueueing `next` (the same-level admission condition `distance[next] == currDist + 1` in the forward-BFS variant). In addition, `beginWord` is not required to appear in `wordList`, so backward-BFS implementations must ensure `beginWord` is recognized as a valid neighbor when expanding from `endWord`.

</div>

Tracing `beginWord = "hit"`, `endWord = "cog"`, `wordList = ["hot","dot","dog","lot","log","cog"]` under forward BFS with same-level predecessor admission shows how both tied branches are preserved in the DAG:

| BFS Level | Frontier Words | Admitted Predecessor Edges (`next -> curr`) | Distance Map Additions |
|---|---|---|---|
| `0` | `hit` | None | `hit: 0` |
| `1` | `hot` | `hot -> [hit]` | `hot: 1` |
| `2` | `dot`, `lot` | `dot -> [hot]`, `lot -> [hot]` | `dot: 2, lot: 2` |
| `3` | `dog`, `log` | `dog -> [dot]`, `log -> [lot]` | `dog: 3, log: 3` |
| `4` | `cog` | `cog -> [dog, log]` (both admitted at `dist = 4`) | `cog: 4`, `found = true` |

Backtracking from `cog` to `hit` over the resulting predecessor DAG enumerates both shortest sequences (`["hit","hot","dot","dog","cog"]` and `["hit","hot","lot","log","cog"]`) without visiting any dead-end or non-optimal vertex. Tracking a `foundEnd` flag during BFS allows immediate termination with an empty list whenever the target is unreachable.

## Approach 1: Full-Path BFS Queue (Memory-Intensive Baseline)

Storing entire partial paths `List<String>` directly inside the BFS queue produces every shortest path in one pass, but cloning a path list at every edge expansion causes exponential memory growth on graphs with many overlapping shortest paths.

## Approach 2: BFS Shortest-Path DAG with DFS Reconstruction (Optimal)

```kotlin
class WordLadder_II_clean {

    private data class GraphData(
        val graph: Map<String, Set<String>>,
        val distMap: Map<String, Int>,
        val foundEnd: Boolean
    )

    /**
     * @param beginWord start word
     * @param endWord   target word
     * @param wordList  intermediate words
     * @return          all shortest transformation sequences
     */
    fun findLadders(beginWord: String, endWord: String, wordList: List<String>): List<List<String>> {
        val wordSet = wordList.toSet()
        if (endWord !in wordSet) return emptyList()

        val graphData = buildPrunedGraph(beginWord, endWord, wordSet)
        if (!graphData.foundEnd) return emptyList()

        val result = mutableListOf<List<String>>()
        reconstructPaths(
            current = beginWord, endWord = endWord,
            graph = graphData.graph, path = mutableListOf(), result = result
        )
        return result
    }

    private fun getNeighbors(word: String, wordSet: Set<String>, endWord: String): List<String> = buildList {
        val chars = word.toCharArray()
        for (i in word.indices) {
            val originalChar = chars[i]
            for (c in 'a'..'z') {
                if (c == originalChar) continue
                chars[i] = c
                val newWord = String(chars)
                chars[i] = originalChar
                if (newWord == endWord || newWord in wordSet) add(newWord)
            }
        }
    }

    // BFS from the END: distMap[w] = distance from w to endWord
    private fun buildPrunedGraph(beginWord: String, endWord: String, wordSet: Set<String>): GraphData {
        val distMap = mutableMapOf<String, Int>()
        val graph = mutableMapOf<String, MutableSet<String>>()
        val queue = ArrayDeque<String>()
        var foundEnd = false

        distMap[endWord] = 0
        queue.addLast(endWord)

        while (queue.isNotEmpty()) {
            val word = queue.removeFirst()
            for (neighbor in getNeighbors(word, wordSet, endWord)) {
                if (neighbor !in distMap) {            // BFS: first visit = shortest
                    distMap[neighbor] = distMap[word]!! + 1
                    graph.getOrPut(neighbor) { mutableSetOf() }.add(word)   // edge toward end
                    queue.addLast(neighbor)
                    if (neighbor == beginWord) foundEnd = true
                }
            }
        }
        return GraphData(graph, distMap, foundEnd)
    }

    // DFS walking strictly closer to the end: every completed path is shortest
    private fun reconstructPaths(
        current: String, endWord: String, graph: Map<String, Set<String>>,
        path: MutableList<String>, result: MutableList<List<String>>
    ) {
        path.add(current)
        if (current == endWord) {
            result.add(ArrayList(path))
        } else {
            graph[current]?.forEach { next ->          // edges built toward endWord
                reconstructPaths(next, endWord, graph, path, result)
            }
        }
        path.removeLast()                              // undo (the [12.0] contract)
    }
}
```

```python
from collections import deque

def find_ladders(begin_word: str, end_word: str, word_list: list[str]) -> list[list[str]]:
    """
    @param begin_word: start word
    @param end_word:   target word
    @param word_list:  intermediate words
    @return:           all shortest transformation sequences
    """
    word_set = set(word_list)
    if end_word not in word_set:
        return []

    def neighbors(word: str) -> list[str]:
        result = []

        for i in range(len(word)):
            for c in "abcdefghijklmnopqrstuvwxyz":
                if c == word[i]:
                    continue
                nxt = word[:i] + c + word[i+1:]
                if nxt in word_set:
                    result.append(nxt)

        return result

    # BFS from the end: dist[w] = distance from w to endWord; graph keeps edges toward the end
    dist = {end_word: 0}
    graph = {}
    queue = deque([end_word])
    found = False

    while queue:
        word = queue.popleft()

        for nxt in neighbors(word):
            if nxt not in dist:                 # BFS: first visit = shortest
                dist[nxt] = dist[word] + 1
                graph.setdefault(nxt, []).append(word)
                queue.append(nxt)
                if nxt == begin_word:
                    found = True

    if not found:
        return []

    result = []

    def dfs(word: str, path: list[str]) -> None:
        if word == end_word:
            result.append(path[:])
            return
        for nxt in graph.get(word, []):         # edges built toward endWord
            path.append(nxt)
            dfs(nxt, path)
            path.pop()                          # undo

    dfs(begin_word, [begin_word])
    return result
```

```rust
use std::collections::{HashMap, HashSet, VecDeque};

impl Solution {
    /// @param begin_word start word
    /// @param end_word   target word
    /// @param word_list  intermediate words
    /// @return           all shortest transformation sequences
    pub fn find_ladders(begin_word: String, end_word: String, word_list: Vec<String>) -> Vec<Vec<String>> {
        let words: HashSet<String> = word_list.into_iter().collect();
        if !words.contains(&end_word) { return vec![]; }

        let neighbors = |w: &String| -> Vec<String> {
            let mut out = Vec::new();
            let bytes = w.as_bytes();

            for i in 0..bytes.len() {
                for c in b'a'..=b'z' {
                    if c == bytes[i] { continue; }
                    let mut nb = bytes.to_vec();
                    nb[i] = c;
                    let s = String::from_utf8(nb).unwrap();
                    if words.contains(&s) { out.push(s); }
                }
            }

            out
        };

        let mut dist: HashMap<String, i32> = HashMap::new();
        let mut graph: HashMap<String, Vec<String>> = HashMap::new();
        let mut queue = VecDeque::new();
        dist.insert(end_word.clone(), 0);
        queue.push_back(end_word.clone());
        let mut found = false;

        while let Some(word) = queue.pop_front() {
            for nxt in neighbors(&word) {
                if !dist.contains_key(&nxt) {            // BFS: first visit = shortest
                    dist.insert(nxt.clone(), dist[&word] + 1);
                    graph.entry(nxt.clone()).or_default().push(word.clone());
                    queue.push_back(nxt.clone());
                    if nxt == begin_word { found = true; }
                }
            }
        }

        if !found { return vec![]; }

        let mut result = Vec::new();
        let mut path = vec![begin_word.clone()];
        fn dfs(word: String, end: &String, graph: &HashMap<String, Vec<String>>,
               path: &mut Vec<String>, result: &mut Vec<Vec<String>>) {
            if &word == end { result.push(path.clone()); return; }
            if let Some(nexts) = graph.get(&word) {
                for nxt in nexts {
                    path.push(nxt.clone());
                    dfs(nxt.clone(), end, graph, path, result);
                    path.pop();                          // undo
                }
            }
        }
        dfs(begin_word, &end_word, &graph, &mut path, &mut result);
        result
    }
}
```

> **Sources:** [`src/main/kotlin/graph/WordLadder_II_FinalCutPro.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/WordLadder_II_FinalCutPro.kt) · `WordLadder_II.kt` · `WordLadder_II_clean.kt`
> **Pattern:** Variant comparison (forward versus backward BFS)

### Comparison of Implementation Variants

| File | BFS Direction | Path Reconstruction |
|---|---|---|
| `WordLadder_II_clean.kt` | Backward from `endWord` (distances to `endWord`) | Forward DFS over edges directed toward `endWord` |
| `WordLadder_II_FinalCutPro.kt` | Forward from `beginWord` (distances from `beginWord`) | Backward DFS over predecessor edges built during BFS |
| `WordLadder_II.kt` | Forward full-path BFS | Partial paths cloned and stored directly in the queue |

### Forward BFS with Same-Level Predecessor Admission (`WordLadder_II_FinalCutPro.kt`)

The forward-BFS variant constructs a predecessor DAG during level-order traversal from `beginWord`. Its key relaxation rule records the predecessor edge `next -> curr` whenever `next` is unvisited or was previously discovered at the exact same depth `currDist + 1`, preserving all tied shortest paths rather than a single arbitrary branch:

```kotlin
class WordLadder_II_FinalCutPro {
    fun findLadders(beginWord: String, endWord: String, wordList: List<String>): List<List<String>> {
        val wordSet = wordList.toSet()
        if (endWord !in wordSet) return emptyList()

        val adj = mutableMapOf<String, MutableList<String>>()
        val distance = mutableMapOf<String, Int>().apply { put(beginWord, 0) }
        val queue = ArrayDeque<String>().apply { add(beginWord) }
        var found = false

        fun getNeighbors(curr: String): List<String> {
            val neighbors = mutableListOf<String>()
            for (i in curr.indices) {
                for (char in 'a'..'z') {
                    if (char == curr[i]) continue
                    val next = curr.substring(0, i) + char + curr.substring(i + 1)
                    if (next in wordSet) neighbors.add(next)
                }
            }
            return neighbors
        }

        // Phase 1: BFS
        while (queue.isNotEmpty() && !found) {
            repeat(queue.size) {
                val curr = queue.removeFirst()
                val currDist = distance[curr]!!

                for (next in getNeighbors(curr)) {
                    if (distance[next] == null || distance[next] == currDist + 1) {
                        adj.getOrPut(next) { mutableListOf() }.add(curr)

                        if (distance[next] == null) {
                            distance[next] = currDist + 1
                            queue.add(next)
                        }
                        if (next == endWord) found = true
                    }
                }
            }
        }

        // Phase 2: DFS reconstruction over the adjacency (paths toward beginWord)
        val result = mutableListOf<List<String>>()
        fun dfs(node: String, path: MutableList<String>) {
            if (node == beginWord) {
                result.add(path.reversed())
                return
            }
            adj[node]?.forEach { prev ->
                path.add(prev)
                dfs(prev, path)
                path.removeLast()
            }
        }

        if (found) {
            dfs(endWord, mutableListOf(endWord))
        }
        return result
    }
}
```

Four structural invariants ensure correctness in this forward-BFS implementation:

- **Same-Level Admission (`distance[next] == null || distance[next] == currDist + 1`):** The second disjunct permits recording a predecessor edge even when another BFS branch has already discovered `next` at the same depth. This preserves both `hit -> hot -> dot -> dog -> cog` and `hit -> hot -> lot -> log -> cog`, whereas a strict first-visit-only check would discard the second branch.
- **Predecessor Edge Orientation (`next -> curr`):** Recording edges from each word back to its shortest-path predecessors allows DFS to begin at `endWord` and walk strictly backward to `beginWord`, avoiding dead-end branches that never reach `endWord`. Reversing each completed path restores the forward transformation order.
- **Reachability Guard (`found`):** Backtracking executes only when `endWord` was reached during BFS, avoiding unnecessary traversal on disconnected inputs.
- **Level-Boundary Termination (`repeat(queue.size)` with `!found`):** Processing one complete BFS frontier per iteration guarantees that all predecessors at the shortest depth of `endWord` are collected before the outer loop halts.

### Contrast with Queue-of-Paths BFS (`WordLadder_II.kt`)

The baseline variant stores complete partial paths inside the BFS queue, duplicating path lists at every branching step:

```kotlin
// sketch of the memory-heavy shape (WordLadder_II.kt)
// queue of List<String> paths; each expansion clones the path and appends the neighbor.
// Correct, and fine for small word lists — but a dense graph copies O(paths × words)
// per level, which is why the adjacency versions above exist.
```

Together, the three implementations illustrate a standard algorithmic refinement: replacing path-cloning BFS with a two-phase architecture in which BFS constructs the shortest-path DAG and DFS enumerates paths over that compact representation.

### Dry Run (Forward BFS Variant)

**Input:** `beginWord = "hit"`, `endWord = "cog"`, `wordList = [hot,dot,dog,lot,log,cog]`.

```
BFS from "hit": distance hit=0.
  level 1: neighbors of hit: hot.  dist[hot]=1.  adj[hot] += hit.
  level 2: neighbors of hot: dot, lot.  dist=2.  adj[dot] += hot; adj[lot] += hot.
  level 3: dot -> dog (dist 3, adj[dog]+=dot); lot -> log (dist 3, adj[log]+=lot).
           dog -> cog? dog's neighbors: dot(seen), log(seen), cog -> dist 4.  adj[cog]+=dog.
           log -> cog: dist 4 already -> `== currDist+1` admits: adj[cog]+=log.  found=true.

adj: hot:[hit], dot:[hot], lot:[hot], dog:[dot], log:[lot], cog:[dog, log]

DFS from cog: cog -> dog -> dot -> hot -> hit  = [hit,hot,dot,dog,cog] ✓
             cog -> log -> lot -> hot -> hit  = [hit,hot,lot,log,cog] ✓
```

The same-level admission condition `distance[next] == currDist + 1` is decisive at `cog`: `dog` reaches `cog` first and adds `dog` to `adj[cog]`, and `log` subsequently reaches `cog` at the identical distance `4` and adds `log` to `adj[cog]`. Without that second clause, the second shortest path would be omitted.

## Dry Run

Tracing the optimal backward-BFS and DFS-reconstruction algorithm on Example 1 (`beginWord = "hit"`, `endWord = "cog"`, `wordList = ["hot","dot","dog","lot","log","cog"]`):

```
Phase 1: Backward BFS from "cog" (distMap[w] = distance from w to endWord)
  Depth 0 | pop "cog" | discover "dog" (dist 1), "log" (dist 1)
          | edges: dog -> {cog}, log -> {cog}
  Depth 1 | pop "dog" | discover "dot" (dist 2) -> edge: dot -> {dog}
          | pop "log" | discover "lot" (dist 2) -> edge: lot -> {log}
  Depth 2 | pop "dot" | discover "hot" (dist 3) -> edge: hot -> {dot}
          | pop "lot" | "hot" already at dist 3 -> admit tied edge: hot -> {dot, lot}
  Depth 3 | pop "hot" | discover "hit" (dist 4) -> edge: hit -> {hot}, foundEnd = true

Pruned DAG (edges strictly decrease distance to "cog"):
  hit -> {hot}
  hot -> {dot, lot}
  dot -> {dog}        lot -> {log}
  dog -> {cog}        log -> {cog}

Phase 2: DFS reconstruction from "hit" to "cog"
  hit -> hot -> dot -> dog -> cog  =>  ["hit","hot","dot","dog","cog"]
  hit -> hot -> lot -> log -> cog  =>  ["hit","hot","lot","log","cog"]

Output: [["hit","hot","dot","dog","cog"], ["hit","hot","lot","log","cog"]]
```

Strict distance monotonicity guarantees optimality: every edge in the pruned DAG transitions from distance `d` to `d - 1` toward `cog`, ensuring that every completed DFS path has exact edge length 4. Because `hot` has shortest-path edges to both `dot` and `lot` (each at distance 2 from `cog`), the DFS branches cleanly into both optimal sequences.

## Complexity

**Time Complexity.** Let $n$ be the number of words in `wordList`, $L$ the shared word length, and $\text{paths}$ the number of shortest transformation sequences returned. BFS expands each word once in $O(26 \cdot L)$ time per word, and DFS visits each output path of length at most $n$:

$$
T(n, L) = O(26 \cdot L \cdot n + \text{paths} \cdot L)
$$

The first term accounts for trying $26$ character substitutions across $L$ positions for each dequeued word during BFS, while the second term accounts for DFS materializing and copying each completed shortest ladder into `result`.

**Space Complexity.** Storing the distance map, pruned adjacency structure, recursion stack, and output paths requires:

$$
S(n, L) = O(n \cdot L + \text{paths} \cdot L)
$$

The `distMap` and pruned `graph` map store at most $n$ words of length $L$, while `result` holds the characters of all enumerated shortest sequences.

## Variants and Follow-Ups

- **Word Ladder ([6.1](word-ladder.md)):** Computes only the length of the shortest transformation sequence using a single BFS pass without constructing a predecessor DAG or running DFS reconstruction.
- **Minimum Genetic Mutations (`graph/MinimumGeneticMutations.kt`):** Applies the identical single-character-mutation BFS over a 4-character alphabet (`A`, `C`, `G`, `T`).
- **Direction of BFS:** Running BFS backward from `endWord` builds directed edges pointing toward `endWord`, allowing forward DFS from `beginWord` without reversing completed paths. Running BFS forward from `beginWord` builds predecessor edges pointing back toward `beginWord`, allowing backward DFS from `endWord` that never explores dead-end branches unreachable from the target. In either direction, admitting same-distance edges during BFS is required to capture all tied shortest paths.
