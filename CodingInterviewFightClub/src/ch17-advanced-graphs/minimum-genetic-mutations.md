# 17.13 Minimum Genetic Mutations

> **Source:** [`src/main/kotlin/graph/MinimumGeneticMutations.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/MinimumGeneticMutations.kt)
> **Pattern:** 4-neighbor BFS with a bank set · **Core page**

## The Problem

A gene string consists of 8 characters drawn from the four-letter alphabet `{'A', 'C', 'G', 'T'}`. Given `startGene`, `endGene`, and an array `bank` of valid gene strings, model an unweighted undirected graph in which an edge connects two strings differing at **exactly one** of the 8 positions. Every intermediate string and `endGene` must appear in `bank`, whereas `startGene` need not appear in `bank`. Return the **minimum number of single-character mutations** required to transform `startGene` into `endGene`, or `-1` if no valid transformation sequence exists (returning `0` when `startGene == endGene`).

- Constraints: $0 \le \text{bank.size} \le 10$; `startGene`, `endGene`, and every entry in `bank` have fixed length 8 over `{'A', 'C', 'G', 'T'}`.

## Examples

```
Input:  startGene = "AACCGGTT", endGene = "AAACGGTA", bank = ["AACCGGTA","AACCGCTA","AAACGGTA"]
Output: 2
Explanation: Mutating index 7 ('T' -> 'A') produces "AACCGGTA" (valid in bank, step 1),
             and mutating index 2 ('C' -> 'A') produces "AAACGGTA" (valid in bank, step 2).
             Because startGene and endGene differ at 2 positions, no shorter path exists,
             so the minimum mutation count is 2.

Input:  startGene = "AACCGGTT", endGene = "AACCGGTA", bank = ["AACCGCTA"]
Output: -1
Explanation: Although startGene and endGene differ by a single character at index 7,
             "AACCGGTA" is not present in bank. Because the target state is invalid,
             no legal transformation sequence exists and the result is -1.
```

<figure>
<img src="../figures/ch17_minimum_genetic_mutations.svg" alt="Minimum Genetic Mutations diagram"/>
</figure>

## Intuition: Unweighted Shortest Path Over a Four-Letter State Space

Trace the example from `start = "AACCGGTT"` to `end = "AAACGGTA"` with `bank = ["AACCGGTA", "AACCGCTA", "AAACGGTA"]`. Changing one letter of `"AACCGGTT"` at a time produces `24` one-letter variants, and only one of them (`"AACCGGTA"`, flipping the last `'T'` to `'A'`) exists in `bank` at distance `1`. From `"AACCGGTA"`, another `24` single-letter probes hit `"AACCGCTA"` and `"AAACGGTA"` at distance `2`; because `"AAACGGTA"` equals `endGene`, BFS stops immediately and returns `2` without ever exploring deeper mutations.

### Why the Baseline Fails

Running depth-first search over valid single-character mutations does not guarantee discovering the shortest transformation first; it must explore all simple paths and track the global minimum, degrading to exponential time on dense mutation graphs.

### The Structural Invariant

This problem is structurally identical to Word Ladder ([6.1](../ch06-graphs/word-ladder.md)) restricted to the four-letter alphabet `{'A', 'C', 'G', 'T'}`. Each gene string is a vertex in an unweighted graph where an edge connects two strings differing at one position. Level-order **breadth-first search (BFS)** from `startGene` visits genes in non-decreasing order of mutation count, so the first level that encounters `endGene` is guaranteed to be optimal. At each vertex of length `8`, mutating each of the `8` positions to any of the `3` other bases generates all $3 \times 8 = 24$ single-character substitutions; in the BFS loop, checking `next in geneBank` filters to valid neighbors and `geneBank.remove(next)` prunes each discovered gene permanently so it is never enqueued again:

```kotlin
val bases = listOf('A','C','G','T')
val geneBank = bank.toMutableSet()
if (endGene !in geneBank) return -1

val queue = ArrayDeque<String>().apply { add(startGene) }
var mutations = 0

fun getNeighbors(gene: String): List<String> {
    val neighbors = mutableListOf<String>()
    val arr = gene.toCharArray()
    for (i in arr.indices) {
        for (base in bases) {
            if (base != gene[i]) {
                arr[i] = base
                neighbors.add(String(arr))
            }
        }
        arr[i] = gene[i]                    // restore
    }
    return neighbors
}
// BFS: for each level, mutate every queued gene; check bank membership;
// remove used genes from the bank (dedupe by construction)
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Deleting each discovered gene from `geneBank` at the moment it is enqueued unifies the validity dictionary and the `visited` set into one hash set. Because BFS reaches every vertex along a shortest path first, no later path can improve upon the initial discovery (mirroring `wordSet` pruning in [6.1](../ch06-graphs/word-ladder.md)).

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Check `if (endGene !in geneBank) return -1` before starting BFS (assuming `startGene != endGene`), and always restore `arr[i] = gene[i]` after mutating position `i` in `getNeighbors`. Forgetting to restore the character causes subsequent iterations to generate multi-character mutations.

</div>

### Intermediate State Progression (`start = "AACCGGTT"`, `end = "AAACGGTA"`)

| BFS Level (`mutations`) | Popped Gene | Valid Bank Neighbors | Remaining `geneBank` | Action |
|-------------------------|-------------|----------------------|----------------------|--------|
| `0` | `"AACCGGTT"` | `"AACCGGTA"` | `{"AACCGCTA", "AAACGGTA"}` | enqueue `"AACCGGTA"` |
| `1` | `"AACCGGTA"` | `"AACCGCTA"`, `"AAACGGTA"` | `{}` | enqueue both |
| `2` | `"AACCGCTA"` | none | `{}` | continue |
| `2` | `"AAACGGTA"` | equals `endGene` | `{}` | return `2` |

## Approach 1: BFS with an Explicit Distance Map

Maintaining a separate `visited` set or distance map alongside an immutable bank set (following the recipe in [6.1](../ch06-graphs/word-ladder.md)) achieves the same asymptotic complexity while allocating an additional hash table.

## Approach 2: Level-Order BFS with Bank-as-Visited Pruning (Optimal)

```kotlin
class MinimumGeneticMutations {
    /**
     * @param startGene starting gene string
     * @param endGene   target gene string
     * @param bank      valid gene strings
     * @return          min mutations, or -1
     */
    fun minMutation(startGene: String, endGene: String, bank: Array<String>): Int {
        val bases = listOf('A', 'C', 'G', 'T')
        val geneBank = bank.toMutableSet()
        if (endGene !in geneBank) return -1

        val queue = ArrayDeque<String>().apply { add(startGene) }
        var mutations = 0

        fun getNeighbors(gene: String): List<String> {
            val neighbors = mutableListOf<String>()
            val arr = gene.toCharArray()

            for (i in arr.indices) {
                for (base in bases) {
                    if (base != gene[i]) {
                        arr[i] = base
                        neighbors.add(String(arr))
                    }
                }
                arr[i] = gene[i]                 // restore
            }
            return neighbors
        }

        while (queue.isNotEmpty()) {
            mutations++
            repeat(queue.size) {                 // one level = one mutation
                val gene = queue.removeFirst()

                for (next in getNeighbors(gene)) {
                    if (next in geneBank) {      // valid mutation, not yet used
                        if (next == endGene) return mutations
                        geneBank.remove(next)    // visited
                        queue.add(next)
                    }
                }
            }
        }
        return -1
    }
}
```

```java
import java.util.*;

public class MinimumGeneticMutations {
    /**
     * @param startGene starting gene string
     * @param endGene   target gene string
     * @param bank      valid gene strings
     * @return          min mutations, or -1
     */
    public int minMutation(String startGene, String endGene, String[] bank) {
        char[] bases = {'A', 'C', 'G', 'T'};
        Set<String> geneBank = new HashSet<>(Arrays.asList(bank));
        if (!geneBank.contains(endGene)) return -1;

        Queue<String> queue = new LinkedList<>();
        queue.offer(startGene);
        int mutations = 0;

        while (!queue.isEmpty()) {
            mutations++;
            int size = queue.size();             // one level = one mutation

            for (int s = 0; s < size; s++) {
                String gene = queue.poll();
                char[] arr = gene.toCharArray();

                for (int i = 0; i < 8; i++) {
                    for (char base : bases) {
                        if (base != arr[i]) {
                            char saved = arr[i];
                            arr[i] = base;
                            String next = new String(arr);
                            arr[i] = saved;      // restore

                            if (geneBank.remove(next)) {   // visited on removal
                                if (next.equals(endGene)) return mutations;
                                queue.offer(next);
                            }
                        }
                    }
                }
            }
        }

        return -1;
    }
}
```

```cpp
#include <queue>
#include <string>
#include <unordered_set>
#include <vector>

class MinimumGeneticMutations {
public:
    /**
     * @param startGene starting gene string
     * @param endGene   target gene string
     * @param bank      valid gene strings
     * @return          min mutations, or -1
     */
    int minMutation(std::string startGene, std::string endGene, std::vector<std::string>& bank) {
        const char bases[4] = {'A', 'C', 'G', 'T'};
        std::unordered_set<std::string> geneBank(bank.begin(), bank.end());
        if (!geneBank.count(endGene)) return -1;

        std::queue<std::string> queue;
        queue.push(startGene);
        int mutations = 0;

        while (!queue.empty()) {
            mutations++;
            int size = queue.size();             // one level = one mutation

            for (int s = 0; s < size; s++) {
                std::string gene = queue.front(); queue.pop();

                for (int i = 0; i < 8; i++) {
                    for (char base : bases) {
                        if (base != gene[i]) {
                            char saved = gene[i];
                            gene[i] = base;
                            std::string next = gene;
                            gene[i] = saved;     // restore

                            if (geneBank.erase(next)) {   // visited on removal
                                if (next == endGene) return mutations;
                                queue.push(next);
                            }
                        }
                    }
                }
            }
        }

        return -1;
    }
};
```

```python
from collections import deque

def min_mutation(start_gene: str, end_gene: str, bank: list[str]) -> int:
    """
    @param start_gene: starting gene string
    @param end_gene:   target gene string
    @param bank:       valid gene strings
    @return:           min mutations, or -1
    """
    bases = "ACGT"
    gene_bank = set(bank)
    if end_gene not in gene_bank:
        return -1

    queue = deque([start_gene])
    mutations = 0

    while queue:
        mutations += 1

        for _ in range(len(queue)):          # one level = one mutation
            gene = queue.popleft()

            for i in range(8):
                for base in bases:
                    if base != gene[i]:
                        nxt = gene[:i] + base + gene[i + 1:]
                        if nxt in gene_bank:   # valid mutation, not yet used
                            if nxt == end_gene:
                                return mutations
                            gene_bank.remove(nxt)   # visited on removal
                            queue.append(nxt)

    return -1
```

```rust
use std::collections::{HashSet, VecDeque};

impl Solution {
    /// @param start_gene starting gene string
    /// @param end_gene   target gene string
    /// @param bank       valid gene strings
    /// @return           min mutations, or -1
    pub fn min_mutation(start_gene: String, end_gene: String, bank: Vec<String>) -> i32 {
        let bases = ['A', 'C', 'G', 'T'];
        let mut gene_bank: HashSet<String> = bank.into_iter().collect();
        if !gene_bank.contains(&end_gene) { return -1; }

        let mut queue = VecDeque::new();
        queue.push_back(start_gene);
        let mut mutations = 0;

        while let Some(gene) = queue.pop_front() {
            mutations += 1;
            let size = queue.len();          // (level-fenced in the Kotlin version; same idea)

            let mut arr: Vec<char> = gene.chars().collect();

            for i in 0..8 {
                for &base in &bases {
                    if base != arr[i] {
                        let saved = arr[i];
                        arr[i] = base;
                        let nxt: String = arr.iter().collect();
                        arr[i] = saved;      // restore

                        if gene_bank.remove(&nxt) {   // visited on removal
                            if nxt == end_gene { return mutations; }
                            queue.push_back(nxt);
                        }
                    }
                }
            }
        }
        -1
    }
}
```

## Dry run

**Input:** `start = "AACCGGTT"`, `end = "AAACGGTA"`, `bank = ["AACCGGTA","AACCGCTA","AAACGGTA"]`.

```
geneBank = {AACCGGTA, AACCGCTA, AAACGGTA}.  end in bank ✓.  queue=[AACCGGTT]

level 1 (1 mutation): neighbors of AACCGGTT with one change:
   position 2: A->A? same.  C->A: "AAACGGTT" not in bank.  ...
   position 7: T->A: "AACCGGTA" IN bank.  not end.  remove.  enqueue.  queue=[AACCGGTA]

level 2 (2 mutations): neighbors of AACCGGTA:
   position 6: G->A: "AACCGGAA" no.  position 2: C->A: "AAACGGTA" IN bank == end -> return 2 ✓
```

The level-fenced BFS loop pairs each level increment with one mutation step while bank removal enforces single-visit discipline. During level 1, `AACCGGTA` is the unique bank entry at Hamming distance 1 from `startGene`; during level 2, `AAACGGTA` is reached and immediately returns 2. Even on larger banks with higher branching factors, removing each gene upon first discovery ensures that every vertex is expanded at its minimum distance.

## Complexity

**Time.** Generating at most $3 \times 8 = 24$ (bounded by 32) candidate mutations per visited bank string with $O(1)$ expected hash lookup yields linear time in the bank size $n$:

$$
T(n) = O(32 \cdot n) = O(n)
$$

**Space.** Storing the bank set and BFS queue requires linear space:

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **Word Ladder** ([6.1](../ch06-graphs/word-ladder.md)): the 26-letter generalization of this problem using the same implicit-graph BFS structure.
- **Bus Routes** ([17.12](bus-routes.md)): a two-layer BFS variant in which each level counts a transit-line transfer rather than a single-character edit.
- **Interview follow-up:** When asked why `geneBank` can act as both the dictionary and the visited set, explain that BFS explores vertices in non-decreasing order of distance from `startGene`. Consequently, the first time a mutation lands on a bank string, that discovery corresponds to its shortest path; removing the string from `geneBank` eliminates longer revisits without needing a separate visited structure.
