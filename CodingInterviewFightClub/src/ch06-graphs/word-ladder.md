# 6.1 Word Ladder

> **Source:** [`src/main/kotlin/graph/WordLadder.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/WordLadder.kt)
> **Pattern:** BFS on an implicit graph · **Core page**

## The Problem

Given `beginWord`, `endWord`, and a dictionary `wordList` of equal-length lowercase strings, return the number of words in the shortest transformation sequence from `beginWord` to `endWord` (counting both endpoints) such that each consecutive pair of words differs in exactly one character position and every transformed word (including `endWord`) belongs to `wordList`. The starting word `beginWord` does not need to belong to `wordList`. Return `0` if no valid transformation sequence exists.

- Constraints: $1 \le \lvert \text{wordList} \rvert \le 5000$; all words share the same length $1 \le L \le 10$ and consist of lowercase English letters; `beginWord != endWord`.

## Examples

```
Input:  beginWord = "hit", endWord = "cog",
        wordList = ["hot","dot","dog","lot","log","cog"]
Output: 5
Explanation: One shortest transformation sequence is
             hit -> hot -> dot -> dog -> cog, which contains 5 words (4 single-letter
             substitutions).

Input:  beginWord = "hit", endWord = "cog",
        wordList = ["hot","dot","dog","lot","log"]
Output: 0
Explanation: The target word "cog" is not present in wordList, so no valid
             transformation sequence can end at "cog".
```

<figure>
<img src="../figures/ch06_word_ladder.svg" alt="Word Ladder diagram"/>
</figure>

## Intuition: Breadth-First Search on an Implicit Graph

Starting from `beginWord = "hit"` (chain length `1`) in the example `wordList = ["hot","dot","dog","lot","log","cog"]`, changing one letter reaches `"hot"` at length `2`, then `"dot"` and `"lot"` at length `3`, then `"dog"` and `"log"` at length `4`, and finally `"cog"` at length `5`. To find neighbors of `"hot"`, comparing it against all $5000$ dictionary entries wastes work when `"hot"` has only $3$ letter slots: substituting each of the $26$ lowercase letters at each slot tests at most $3 \times 26 = 78$ candidate strings against a `HashSet`, immediately finding `"dot"` and `"lot"`. Expanding words layer by layer in a FIFO queue ensures that the first time `"cog"` is generated, its length `5` is minimal.

Let $n$ denote the number of words in `wordList` and $L$ denote the shared length of every word. Two straightforward baselines fail under the constraints $n \le 5000$ and $L \le 10$. First, constructing an explicit adjacency list by comparing every pair of dictionary words to test whether they differ in one character requires $\binom{n}{2} \cdot L = \Theta(n^2 \cdot L)$ time (over $1.25 \times 10^8$ character comparisons at the upper bound) and up to $\Theta(n^2)$ memory for dense clusters. Second, running depth-first search instead of breadth-first search finds an arbitrary path rather than a shortest path, forcing exhaustive backtracking across cyclic subgraphs to guarantee minimality.

The single-character edit rule defines an unweighted, undirected implicit graph $G = (V, E)$ in which the vertex set $V$ consists of the dictionary words (plus `beginWord`) and an edge $(u, v) \in E$ connects two words $u$ and $v$ if and only if their Hamming distance (the number of differing character positions) satisfies $d_H(u, v) = 1$. Instead of materializing $E$, the algorithm evaluates neighborhoods on demand (the implicit-graph formulation of [6.0](pattern-primer.md)) by substituting each of the $26$ lowercase letters at each of the $L$ positions and testing membership in a `HashSet`. Each word expansion performs $26 \cdot L$ lookups in $O(26 \cdot L^2)$ time, dominating $O(n \cdot L)$ explicit scanning whenever $26 \cdot L \ll n$. In the code, the nested loops over position `i` and character `ch` generate every candidate with $d_H(\text{currentWord}, \text{newWord}) = 1$, remove each valid hit from `wordSet` immediately to mark it visited, and push `(newWord, level + 1)` onto the queue. Because every edge has unit weight, breadth-first search explores vertices in strictly non-decreasing order of hop distance from `beginWord`, so the first generation of `endWord` is guaranteed to yield the minimum chain length `level + 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Generating neighbors lazily via $26 \cdot L$ single-character mutations against a `HashSet` replaces $O(n^2 \cdot L)$ explicit graph construction with $O(n \cdot L^2)$ implicit-graph BFS, while the level-order invariant of BFS guarantees that the first sighting of `endWord` achieves the shortest possible chain length.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Removing each discovered word from `wordSet` immediately upon enqueueing (rather than upon dequeueing) is required to maintain the single-visit invariant: deferring removal allows multiple words at the same depth to enqueue the same next-level word repeatedly. Checking `endWord !in wordList` before starting BFS is also mandatory, because otherwise generating `endWord` as a mutation of a reachable word would return a false positive even when `endWord` is absent from the dictionary.

</div>

Tracing `beginWord = "hit"`, `endWord = "cog"`, `wordList = ["hot","dot","dog","lot","log","cog"]` shows the frontier expansion and visited-set pruning at each dequeue:

| Step | Dequeued `(word, level)` | Valid Unvisited Neighbors | Queue After Expansion | Remaining `wordSet` |
|---|---|---|---|---|
| 0 | Init | `None` | `[(hit, 1)]` | `{hot, dot, dog, lot, log, cog}` |
| 1 | `(hit, 1)` | `hot` | `[(hot, 2)]` | `{dot, dog, lot, log, cog}` |
| 2 | `(hot, 2)` | `dot`, `lot` | `[(dot, 3), (lot, 3)]` | `{dog, log, cog}` |
| 3 | `(dot, 3)` | `dog` | `[(lot, 3), (dog, 4)]` | `{log, cog}` |
| 4 | `(lot, 3)` | `log` | `[(dog, 4), (log, 4)]` | `{cog}` |
| 5 | `(dog, 4)` | `cog == endWord` | Terminates | Return `4 + 1 = 5` |

<figure>
<img src="../figures/ch06_word_ladder_trace.svg" alt="Word Ladder BFS Level Expansion Trace"/>
</figure>

Each queue entry stores a `(word, level)` pair tracking the number of words in the chain reaching `word`. Removing each discovered word from `wordSet` upon enqueueing acts directly as the visited marker, eliminating a separate `visited` set and ensuring every dictionary word enters the queue at most once.

## Approach 1: Explicit Adjacency Graph with BFS

Precomputing `adj[w]` for all pairs of words differing by one character and then running BFS takes $O(n^2 \cdot L)$ time and $O(n^2)$ space. Although correct, the quadratic preprocessing cost makes it unsuitable for large dictionaries.

## Approach 2: Implicit Neighbor Generation with BFS (Optimal)

```kotlin
import java.util.*

class WordLadder {
    /**
     * @param beginWord starting word of the chain
     * @param endWord   target word
     * @param wordList  dictionary of allowed intermediate words
     * @return          shortest chain length (words in the sequence), 0 if impossible
     */
    fun ladderLength(beginWord: String, endWord: String, wordList: List<String>): Int {
        if (endWord !in wordList) return 0                     // unreachable end

        val wordSet = wordList.toHashSet()                     // O(1) membership
        val queue: Queue<Pair<String, Int>> = LinkedList()     // state = (word, level)
        queue.offer(beginWord to 1)

        while (queue.isNotEmpty()) {
            val (currentWord, level) = queue.poll()

            for (i in currentWord.indices) {
                val originalChar = currentWord[i]
                for (ch in 'a'..'z') {                         // generate neighbors lazily
                    val newWord = currentWord.substring(0, i) + ch + currentWord.substring(i + 1)

                    if (newWord == endWord) return level + 1   // first sighting = shortest

                    if (newWord in wordSet) {
                        wordSet.remove(newWord)                // visited == removed
                        queue.offer(newWord to level + 1)
                    }
                }
            }
        }
        return 0
    }
}
```

```java
import java.util.*;

public class WordLadder {
    /**
     * @param beginWord starting word of the chain
     * @param endWord   target word
     * @param wordList  dictionary of allowed intermediate words
     * @return          shortest chain length (words in the sequence), 0 if impossible
     */
    public int ladderLength(String beginWord, String endWord, List<String> wordList) {
        Set<String> wordSet = new HashSet<>(wordList);
        if (!wordSet.contains(endWord)) return 0;

        Queue<Map.Entry<String, Integer>> queue = new LinkedList<>();
        queue.offer(new AbstractMap.SimpleEntry<>(beginWord, 1));

        while (!queue.isEmpty()) {
            Map.Entry<String, Integer> state = queue.poll();
            String current = state.getKey();
            int level = state.getValue();

            char[] chars = current.toCharArray();

            for (int i = 0; i < chars.length; i++) {
                char original = chars[i];

                for (char c = 'a'; c <= 'z'; c++) {
                    chars[i] = c;
                    String next = new String(chars);

                    if (next.equals(endWord)) return level + 1;
                    if (wordSet.remove(next)) {
                        queue.offer(new AbstractMap.SimpleEntry<>(next, level + 1));
                    }
                }
                chars[i] = original;
            }
        }

        return 0;
    }
}
```

```cpp
#include <queue>
#include <string>
#include <unordered_set>
#include <vector>

class WordLadder {
public:
    /**
     * @param beginWord starting word of the chain
     * @param endWord   target word
     * @param wordList  dictionary of allowed intermediate words
     * @return          shortest chain length (words in the sequence), 0 if impossible
     */
    int ladderLength(std::string beginWord, std::string endWord, std::vector<std::string>& wordList) {
        std::unordered_set<std::string> wordSet(wordList.begin(), wordList.end());
        if (!wordSet.count(endWord)) return 0;

        std::queue<std::pair<std::string, int>> q;
        q.push({beginWord, 1});

        while (!q.empty()) {
            auto [word, level] = q.front();
            q.pop();

            for (int i = 0; i < (int)word.size(); i++) {
                char original = word[i];

                for (char c = 'a'; c <= 'z'; c++) {
                    word[i] = c;
                    if (word == endWord) return level + 1;
                    if (wordSet.erase(word)) {
                        q.push({word, level + 1});
                    }
                }
                word[i] = original;
            }
        }

        return 0;
    }
};
```

```python
from collections import deque

def ladder_length(begin_word: str, end_word: str, word_list: list[str]) -> int:
    """
    @param begin_word: starting word of the chain
    @param end_word:   target word
    @param word_list:  dictionary of allowed intermediate words
    @return:           shortest chain length (words in the sequence), 0 if impossible
    """
    word_set = set(word_list)
    if end_word not in word_set:
        return 0

    queue = deque([(begin_word, 1)])          # state = (word, level)

    while queue:
        word, level = queue.popleft()

        for i in range(len(word)):
            for c in "abcdefghijklmnopqrstuvwxyz":
                next_word = word[:i] + c + word[i + 1:]
                if next_word == end_word:
                    return level + 1
                if next_word in word_set:
                    word_set.remove(next_word)  # visited == removed
                    queue.append((next_word, level + 1))

    return 0
```

```rust
use std::collections::{HashSet, VecDeque};

impl Solution {
    /// @param begin_word starting word of the chain
    /// @param end_word   target word
    /// @param word_list  dictionary of allowed intermediate words
    /// @return           shortest chain length (words in the sequence), 0 if impossible
    pub fn ladder_length(begin_word: String, end_word: String, word_list: Vec<String>) -> i32 {
        let mut word_set: HashSet<String> = word_list.into_iter().collect();
        if !word_set.contains(&end_word) {
            return 0;
        }

        let mut queue = VecDeque::new();
        queue.push_back((begin_word, 1));

        while let Some((word, level)) = queue.pop_front() {
            let bytes = word.as_bytes();

            for i in 0..bytes.len() {
                for c in b'a'..=b'z' {
                    let mut next = word.clone();
                    unsafe { next.as_bytes_mut()[i] = c; }
                    if next == end_word {
                        return level + 1;
                    }
                    if word_set.remove(&next) {
                        queue.push_back((next, level + 1));
                    }
                }
            }
        }
        0
    }
}
```

> **Rust Safety Note:** Mutating a byte inside a `String` is sound here because both the original character and the replacement byte `c` are valid single-byte ASCII values (`'a'..'z'`), so the resulting byte slice always remains valid UTF-8.

## Dry Run

**Input:** `beginWord = "hit"`, `endWord = "cog"`, `wordList = ["hot","dot","dog","lot","log","cog"]`

```
queue: [(hit,1)]                     wordSet = {hot,dot,dog,lot,log,cog}
pop (hit,1):
  try 26 letters at each of 3 positions -> "hot" found in set
  remove "hot", push (hot,2)         wordSet = {dot,dog,lot,log,cog}
pop (hot,2):
  neighbors: "dot" (in set) -> push (dot,3); "lot" (in set) -> push (lot,3)
  also tries "hot" itself and others; "cog"? no (2-letter diff from hot)
  wordSet = {dog,log,cog}
pop (dot,3):
  neighbor "dog" -> push (dog,4)     wordSet = {log,cog}
pop (lot,3):
  neighbor "log" -> push (log,4)     wordSet = {cog}
pop (dog,4):
  neighbor "cog" == endWord -> return 4 + 1 = 5 ✓
```

Both valid shortest chains (`hit -> hot -> dot -> dog -> cog` and `hit -> hot -> lot -> log -> cog`) have length 5. BFS explores both branches level by level and returns `5` upon the first generation of `cog`. If `cog` were absent from `wordList`, the initial membership check would return `0` immediately; if `cog` were present but disconnected, the queue would empty and the function would return `0`.

## Complexity

Let $n$ denote the number of words in `wordList` and $L$ denote the shared length of every word.

**Time Complexity.** Each of the $n$ words is enqueued at most once and generates at most $26 \cdot L$ candidate strings, with each candidate taking $O(L)$ time to construct and hash:

$$
T(n, L) = O(n \cdot 26 \cdot L^2) = O(n \cdot L^2)
$$

Every word removed from `wordSet` is popped from `queue` once, mutates $L$ character positions across $26$ letters, and spends $O(L)$ time allocating and hashing each candidate string.

**Space Complexity.** The hash set and BFS queue together store at most $n$ words of length $L$:

$$
S(n, L) = O(n \cdot L)
$$

Removing each discovered word from `wordSet` as it enters `queue` avoids a separate visited set and bounds total string storage to the dictionary size.

## Variants and Follow-Ups

- **Word Ladder II ([6.13](word-ladder-ii.md)):** Extends the task to returning all shortest transformation sequences rather than only the length, combining a shortest-path BFS pass with DFS reconstruction over distance-decreasing edges.
- **Bidirectional BFS:** Expanding simultaneously from both `beginWord` and `endWord` (always advancing the smaller frontier) preserves the worst-case bound while dramatically reducing the number of explored states on high-branching dictionaries.
- **Minimum Genetic Mutations (`graph/MinimumGeneticMutations.kt`):** Applies the identical implicit-graph BFS with a 4-character DNA alphabet instead of 26 lowercase letters.
- **Bus Routes (`graph/BusRoutes.kt`):** Runs BFS over a bipartite implicit graph of routes and stops, demonstrating the importance of choosing the more compact state space for frontier expansion.
- **Optimality of BFS over DFS:** Depth-first search finds an arbitrary path rather than a shortest path and requires backtracking or exhaustive exploration to guarantee minimality in cyclic graphs. BFS visits vertices in strictly increasing order of hop count, ensuring that the first discovery of `endWord` is globally optimal.
