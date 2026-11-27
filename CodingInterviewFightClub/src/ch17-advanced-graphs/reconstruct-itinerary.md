# 17.9 Reconstruct Itinerary

> **Source:** [`src/main/kotlin/graph/euler/circuit/path/ReconstructItenary.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/euler/circuit/path/ReconstructItenary.kt)
> **Pattern:** Hierholzer's algorithm · **Core page**

## The Problem

Given a list of directed flight `tickets` represented as `[from, to]` pairs (where duplicate tickets between the same pair of airports may occur), reconstruct a valid itinerary starting at `"JFK"` that traverses **every ticket exactly once** (a directed Eulerian path). When multiple valid itineraries exist, return the **lexicographically smallest** sequence of airport codes compared left to right.

- Constraints: $1 \le \text{tickets.size} \le 300$; each airport code has 3 uppercase English letters; `from != to`; at least one valid Eulerian path starting from `"JFK"` is guaranteed to exist.

## Examples

```
Input:  tickets = [["MUC","LHR"],["JFK","MUC"],["SFO","SJC"],["LHR","SFO"]]
Output: ["JFK","MUC","LHR","SFO","SJC"]
Explanation: Each airport has at most one outgoing ticket, forming a unique directed
             chain JFK -> MUC -> LHR -> SFO -> SJC that consumes all 4 tickets once.

Input:  tickets = [["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]]
Output: ["JFK","ATL","JFK","SFO","ATL","SFO"]
Explanation: Two valid Eulerian paths use all 5 tickets:
             ["JFK","ATL","JFK","SFO","ATL","SFO"] and
             ["JFK","SFO","ATL","JFK","ATL","SFO"]. Comparing at index 1, "ATL" < "SFO",
             so the first sequence is the lexicographically smallest itinerary.
```

<figure>
<img src="../figures/ch17_reconstruct_itinerary.svg" alt="Reconstruct Itinerary diagram"/>
</figure>

## Intuition: Lexicographically Smallest Eulerian Path via Hierholzer's Algorithm

Trace the 3-ticket trap `[["JFK", "KUL"], ["JFK", "NRT"], ["NRT", "JFK"]]`. Starting at `"JFK"`, the alphabetically smaller ticket flies to `"KUL"`, which has zero outgoing flights. Instead of undoing that choice, recognize that `"KUL"` must be the final stop of the entire itinerary because no flight ever leaves it. Pin `"KUL"` at the back of the answer (`["KUL"]`), return to `"JFK"`, fly the remaining loop `"JFK" -> "NRT" -> "JFK"`, and prepend each finished airport to the front as it runs out of flights: `"JFK"` -> `"NRT"` -> `"JFK"`, yielding `["JFK", "NRT", "JFK", "KUL"]`.

### Why the Baseline Fails

A greedy pre-order traversal that always takes the lexicographically smallest outgoing ticket fails on dead-end traps. Consider tickets `[["JFK","KUL"], ["JFK","NRT"], ["NRT","JFK"]]`: choosing `"KUL"` before `"NRT"` strands the traversal at `"KUL"` (out-degree 0) while leaving the `"JFK" -> "NRT" -> "JFK"` cycle unused. Fixing this with exhaustive backtracking over all ticket orderings degrades to factorial time on graphs with parallel edges and multiple cycles.

### The Structural Invariant

Modeling each airport as a vertex (total $V$ vertices) and each ticket as a directed edge (total $E$ edges) casts the problem as constructing a directed **Eulerian path** (a trail using every edge once). **Hierholzer's algorithm** resolves dead ends in a single depth-first traversal without backtracking by combining two invariants:

1. **Per-vertex min-heap ordering:** Store each airport's outgoing destinations in a min-heap (`PriorityQueue<String>`) and remove each ticket immediately when traversed, ensuring every edge is consumed once in lexicographical order.
2. **Post-order prepending:** Record an airport at the *front* of `itinerary` (`addFirst`) only after all of its outgoing edges are exhausted.

Because a valid Eulerian path has at most one vertex whose out-degree is less than its in-degree (the true terminal airport), the first vertex to get stuck must be the final destination of the itinerary. Physically in the recursion, `destinations.poll()` consumes each ticket permanently so no edge is ever retried, and `itinerary.addFirst(airport)` locks the dead-end suffix at the tail while splicing every remaining side cycle directly ahead of it as the call stack unwinds.

<div class="callout keyidea">
<span class="label">Key idea</span>

Hierholzer's post-order deferral turns a potentially exponential backtracking search into an $O(E \log E)$ single-pass traversal: the unique dead-end branch is finalized first at the end of the itinerary, while all remaining cycles are spliced before it as the recursion unwinds.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Remove each outgoing edge from `adj[airport]` *before* recursing (`destinations.poll()`), and loop with `while` rather than `for`. Because the same airport can be revisited multiple times through cycles, iterating over a static list without mutating the heap causes infinite recursion or duplicate ticket usage.

</div>

### Intermediate State Progression (`[["JFK","KUL"], ["JFK","NRT"], ["NRT","JFK"]]`)

| Step | DFS Action | `adj["JFK"]` | `adj["NRT"]` | `itinerary` (front-prepended) |
|------|------------|--------------|--------------|-------------------------------|
| 0 | Start `dfs("JFK")` | `["KUL", "NRT"]` | `["JFK"]` | `[]` |
| 1 | Poll `"KUL"` -> `dfs("KUL")` | `["NRT"]` | `["JFK"]` | `[]` |
| 2 | `"KUL"` has no outgoing edges -> `addFirst("KUL")` | `["NRT"]` | `["JFK"]` | `["KUL"]` |
| 3 | Resume `"JFK"`: poll `"NRT"` -> `dfs("NRT")` | `[]` | `["JFK"]` | `["KUL"]` |
| 4 | Poll `"JFK"` -> `dfs("JFK")` (empty -> `addFirst("JFK")`) | `[]` | `[]` | `["JFK", "KUL"]` |
| 5 | Unwind `"NRT"` then root `"JFK"` -> `addFirst` | `[]` | `[]` | `["JFK", "NRT", "JFK", "KUL"]` |

<figure>
<img src="../figures/ch17_reconstruct_itinerary_trace.svg" alt="Reconstruct Itinerary Hierholzer post-order dead-end deferral trace"/>
</figure>

## Approach 1: Backtracking Over Unused Tickets (Exponential)

Trying every unused outgoing ticket at each airport and backtracking upon reaching a dead end is correct, but its worst-case running time grows factorially on dense graphs with parallel tickets.

## Approach 2: Hierholzer's Algorithm with Priority Queues (Optimal)

```kotlin
import java.util.PriorityQueue
import java.util.LinkedList

class ReconstructItenary {
    /**
     * @param tickets directed flights [from, to]
     * @return       itinerary starting at "JFK" using every ticket
     */
    fun findItinerary(tickets: List<List<String>>): List<String> {
        val adj = mutableMapOf<String, PriorityQueue<String>>()
        val itinerary = LinkedList<String>()

        // Build the graph: each airport's destinations sorted (min-heap)
        tickets.forEach { (source, destination) ->
            adj.getOrPut(source) { PriorityQueue<String>() }.add(destination)
        }

        // Recursive Hierholzer's Algorithm (DFS for an Eulerian Path)
        fun dfs(airport: String) {
            val destinations = adj[airport]

            while (destinations != null && destinations.isNotEmpty()) {
                // Poll the lexicographically smallest destination
                val nextAirport = destinations.poll()
                dfs(nextAirport)
            }

            // Add the current airport to the front of the list in post-order
            itinerary.addFirst(airport)
        }

        dfs("JFK")
        return itinerary
    }
}
```

```java
import java.util.*;

public class ReconstructItinerary {
    private final Map<String, PriorityQueue<String>> adj = new HashMap<>();
    private final LinkedList<String> itinerary = new LinkedList<>();

    /**
     * @param tickets directed flights [from, to]
     * @return       itinerary starting at "JFK" using every ticket
     */
    public List<String> findItinerary(List<List<String>> tickets) {
        for (List<String> t : tickets) {
            adj.computeIfAbsent(t.get(0), k -> new PriorityQueue<>()).add(t.get(1));
        }

        dfs("JFK");
        return itinerary;
    }

    private void dfs(String airport) {
        PriorityQueue<String> destinations = adj.get(airport);

        while (destinations != null && !destinations.isEmpty()) {
            dfs(destinations.poll());          // smallest destination first
        }
        itinerary.addFirst(airport);           // post-order prepend
    }
}
```

```cpp
#include <map>
#include <queue>
#include <string>
#include <vector>

class ReconstructItinerary {
    std::map<std::string, std::priority_queue<std::string,
              std::vector<std::string>, std::greater<std::string>>> adj;
    std::vector<std::string> itinerary;

    void dfs(const std::string& airport) {
        auto& q = adj[airport];

        while (!q.empty()) {
            auto next = q.top(); q.pop();
            dfs(next);                          // smallest destination first
        }
        itinerary.push_back(airport);           // post-order append (reversed later)
    }

public:
    /**
     * @param tickets directed flights [from, to]
     * @return       itinerary starting at "JFK" using every ticket
     */
    std::vector<std::string> findItinerary(std::vector<std::vector<std::string>>& tickets) {
        for (auto& t : tickets) adj[t[0]].push(t[1]);
        dfs("JFK");
        std::reverse(itinerary.begin(), itinerary.end());   // post-order -> actual order
        return itinerary;
    }
};
```

```python
import heapq

def find_itinerary(tickets: list[list[str]]) -> list[str]:
    """
    @param tickets: directed flights [from, to]
    @return:        itinerary starting at "JFK" using every ticket
    """
    adj = {}

    for frm, to in tickets:
        heapq.heappush(adj.setdefault(frm, []), to)   # min-heap of destinations

    itinerary = []

    def dfs(airport: str) -> None:
        while adj.get(airport):
            dfs(heapq.heappop(adj[airport]))          # smallest destination first
        itinerary.append(airport)                     # post-order

    dfs("JFK")
    return itinerary[::-1]                            # post-order -> actual order
```

```rust
use std::collections::{BinaryHeap, HashMap};
use std::cmp::Reverse;

impl Solution {
    /// @param tickets directed flights [from, to]
    /// @return       itinerary starting at "JFK" using every ticket
    pub fn find_itinerary(tickets: Vec<Vec<String>>) -> Vec<String> {
        let mut adj: HashMap<String, BinaryHeap<Reverse<String>>> = HashMap::new();

        for t in &tickets {
            adj.entry(t[0].clone()).or_default().push(Reverse(t[1].clone()));
        }

        let mut itinerary: Vec<String> = Vec::new();

        fn dfs(airport: &str, adj: &mut HashMap<String, BinaryHeap<Reverse<String>>>,
               itinerary: &mut Vec<String>) {
            while let Some(Reverse(next)) = adj.get_mut(airport).and_then(|q| q.pop()) {
                dfs(&next, adj, itinerary);           // smallest destination first
            }
            itinerary.push(airport.to_string());      // post-order
        }

        dfs("JFK", &mut adj, &mut itinerary);
        itinerary.reverse();                          // post-order -> actual order
        itinerary
    }
}
```

> **Sources:** [`src/main/kotlin/graph/euler/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/graph/euler): `circuit/FindEulerianCircuit.kt`, `circuit/path/ValidArrangementOfPairsRecursive.kt`, `circuit/CrackingTheSafe.kt`, and `circuit/path/ReconstructItenary.kt` ([17.9](../ch17-advanced-graphs/reconstruct-itinerary.md) covers the primary itinerary problem).
> **Pattern:** Variant gallery: Hierholzer's algorithm across three classical settings

### The family map

| File | Problem | Twist on Hierholzer |
|---|---|---|
| `FindEulerianCircuit.kt` | find a circuit (start == end) | post-order + `reversed()`; explicit all-edges-used check |
| `ValidArrangementOfPairsRecursive.kt` | Eulerian *path* in a directed graph | degree-difference to pick the start node |
| `CrackingTheSafe.kt` | shortest superstring of all kⁿ passwords | de Bruijn graph: Hierholzer on `n-1`-length prefixes |
| `ReconstructItenary.kt` | lexicographic itinerary | min-heap destinations ([17.9](../ch17-advanced-graphs/reconstruct-itinerary.md)) |

### 1. `FindEulerianCircuit.kt`: The Eulerian Circuit Variant

This implementation pairs Hierholzer's traversal with an explicit verification that every edge was consumed. Because DFS alone cannot distinguish a connected Eulerian graph from a disconnected graph with untouched components, the postcondition check confirms global edge coverage:

```kotlin
class EulerianCircuit(private val graph: Map<Int, List<Int>>) {

    fun findEulerianCircuit(): List<Int>? {
        if (!hasEulerianCircuit()) return null

        val circuit = mutableListOf<Int>()
        val remainingEdges = graph.mapValues { it.value.toMutableList() }.toMutableMap()

        val startVertex = graph.keys.firstOrNull { graph[it]?.isNotEmpty() == true } ?: return emptyList()

        dfsHierholzer(startVertex, remainingEdges, circuit)

        // Final check: if any edges remain, the graph was not Eulerian
        val allEdgesUsed = remainingEdges.values.all { it.isEmpty() }
        return if (allEdgesUsed) circuit.reversed() else null
    }

    private fun dfsHierholzer(
        u: Int,
        remainingEdges: MutableMap<Int, MutableList<Int>>,
        circuit: MutableList<Int>
    ) {
        // consume edges while available; post-order append = the circuit
        while (remainingEdges[u]?.isNotEmpty() == true) {
            val v = remainingEdges[u]!!.removeFirst()
            dfsHierholzer(v, remainingEdges, circuit)
        }
        circuit.add(u)
    }

    private fun hasEulerianCircuit(): Boolean {
        // every vertex with edges must have even degree (undirected) — the circuit condition
        return graph.all { (_, neighbors) -> neighbors.size % 2 == 0 }
    }
}
```

In this design, `hasEulerianCircuit()` enforces the degree precondition, `allEdgesUsed` validates the connectivity postcondition after DFS completes, and `circuit.reversed()` inverts the post-order vertex sequence into forward traversal order. Together, these three checks formalize the complete correctness argument for Eulerian circuits.

### 2. `ValidArrangementOfPairsRecursive.kt`: Selecting the Directed Start Vertex

For a directed Eulerian *path* rather than a closed circuit, traversal must originate at the unique vertex whose degree balance satisfies $\text{outDegree}(v) - \text{inDegree}(v) = 1$ (or at any vertex with outgoing edges when all balances equal zero). A single pass over the pairs computes these balances:

```kotlin
class ValidArrangementOfPairsRecursive {
    fun validArrangement(pairs: Array<IntArray>): Array<IntArray> {
        val graph = mutableMapOf<Int, ArrayDeque<Int>>()
        val degree = mutableMapOf<Int, Int>().withDefault { 0 }

        // Build graph and track degree difference (out - in)
        pairs.forEach { (u, v) ->
            graph.getOrPut(u) { ArrayDeque() }.add(v)
            degree[u] = degree.getValue(u) + 1
            degree[v] = degree.getValue(v) - 1
        }

        // Find the start node (outDegree > inDegree)
        val start = degree.keys.firstOrNull { degree.getValue(it) == 1 } ?: pairs[0][0]

        val path = mutableListOf<IntArray>()

        // Recursive DFS for Hierholzer's algorithm
        fun dfs(u: Int) {
            while (graph[u]?.isNotEmpty() == true) {
                val v = graph[u]!!.removeFirst()
                dfs(v)
                path.add(intArrayOf(u, v))     // post-order: edge added after its tail
            }
        }

        dfs(start)
        return path.toTypedArray()
    }
}
```

This variant computes degree imbalances in a single pass (`+1` for outgoing, `-1` for incoming) using `withDefault { 0 }` to avoid verbose default lookups, locates the start vertex via `firstOrNull`, and records directed edges `[u, v]` directly in post-order (which can then be reversed to yield the edge sequence without extra vertex-to-edge reconstruction).

### 3. `CrackingTheSafe.kt`: De Bruijn Sequences via Hierholzer's Algorithm

Constructing the shortest string containing every $n$-digit password over an alphabet of $k$ digits reduces to finding an Eulerian path in the de Bruijn graph whose vertices are $(n-1)$-length prefixes and whose edges are $n$-digit passwords:

```kotlin
class CrackingTheSafe {
    fun crackSafe(n: Int, k: Int): String {
        val visited = mutableSetOf<String>()
        val result = StringBuilder()

        fun dfs(currentPrefix: String) {
            for (i in 0 until k) {
                val digit = i.toString()
                val nextPassword = currentPrefix + digit

                if (nextPassword !in visited) {
                    visited.add(nextPassword)

                    val nextPrefix = nextPassword.substring(1)   // slide the window
                    dfs(nextPrefix)

                    result.append(digit)                          // post-order append
                }
            }
        }

        dfs("0".repeat(n - 1))
        return result + "0".repeat(n - 1)   // close the cycle: the first n-1 digits repeat
    }
}
```

In this construction, `visited` acts as the consumed-edge set because each $n$-digit password corresponds to a directed edge leaving its $(n-1)$-character prefix. Appending each digit in post-order implements Hierholzer's algorithm directly on the de Bruijn graph, and appending the initial `"0".repeat(n - 1)` prefix closes the cyclic superstring of optimal length $k^n + n - 1$.

### Dry run (cracking the safe)

**Input:** `n = 2`, `k = 2` (all 2-digit binary passwords: 00, 01, 10, 11).

```
dfs("0"): digits 0,1:
  password "00" (new) -> dfs("0") [already in progress; "00" only once]
      "0"+1 = "01" (new) -> dfs("1"): "10" new -> dfs("0"): "00" seen, "01" seen.  append "0".
          append "0" -> result "00".  (from "10" branch: appends 0... )
  ...
The post-order appends build "00110..." and the final +"0" closes it.

Output: "00110" (or "01100") — length k^n + n - 1 = 5, containing 00, 01, 10, 11 ✓
```

Each $(n-1)$-length prefix forms a vertex and each $n$-digit password forms a directed edge; the DFS traverses every edge once, and the post-order digit emission followed by the closing prefix yields a minimal de Bruijn superstring.


## Dry run

**Input:** `tickets = [["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]]`.

```
adj: JFK:[ATL,SFO], SFO:[ATL], ATL:[JFK,SFO]

dfs(JFK): poll ATL (smallest).  dfs(ATL): poll JFK.  dfs(JFK): poll SFO.
  dfs(SFO): poll ATL.  dfs(ATL): poll SFO.  dfs(SFO): empty -> post-order SFO.
    ATL empty -> post-order ATL.  SFO empty -> post-order SFO.
    JFK empty -> post-order JFK.  ATL empty -> post-order ATL.
    JFK empty -> post-order JFK.

post-order: [SFO, ATL, SFO, JFK, ATL, JFK] -> reversed: [JFK, ATL, JFK, SFO, ATL, SFO] ✓
```

The min-heap enforces lexicographical selection at every branch: from `JFK`, `ATL` is polled before `SFO`, followed by `ATL -> JFK -> SFO`. Even on inputs where the smallest outgoing edge leads into an early dead end, Hierholzer's post-order deferral places that dead-end branch at the tail of the itinerary while resuming remaining cycles at earlier vertices.

## Complexity

**Time.** Each of the $E$ directed edges is inserted into and extracted from a priority queue once:

$$
T(E) = O(E \log E)
$$

**Space.** Storing the adjacency heaps, recursion stack, and resulting itinerary requires linear space in the graph size:

$$
S = O(V + E)
$$

## Variants & follow-ups

- **Find Eulerian Circuit and Valid Arrangement of Pairs** (`graph/euler/circuit/`): apply the same post-order Hierholzer DFS to closed circuits and general directed Eulerian paths.
- **Cracking the Safe** (`graph/euler/circuit/CrackingTheSafe.kt`): applies Eulerian path construction to de Bruijn graphs to produce the shortest superstring containing all $k^n$ fixed-length codes.
- **Interview follow-up:** When asked why post-order prepending succeeds in $O(E \log E)$ time where naive backtracking can take exponential time, note that whenever DFS exhausts all outgoing edges of a vertex and returns, any untraversed edges belonging to an ancestor are explored upon resumption. Prepending each finished vertex places dead-end subpaths in their exact final positions automatically, ensuring every edge is traversed once rather than re-explored across permutations.
