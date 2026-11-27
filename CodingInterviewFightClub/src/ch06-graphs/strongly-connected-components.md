# 6.7 Strongly Connected Components

> **Source:** [`src/main/kotlin/graph/scc/Kosaraju.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/scc/Kosaraju.kt)
> **Pattern:** Kosaraju (two DFS passes) · **Core page**

## The Problem

Given a **directed** graph $G = (V, E)$ with $n$ 0-indexed vertices labeled $0$ through $n - 1$ (or generic vertex keys) and directed edges $(u, v)$, partition $V$ into **strongly connected components (SCCs)**: maximal subsets of vertices in which every vertex is reachable from every other vertex *within the subset* along directed edges. Return the partition as a list of vertex lists; the order of components and the order of vertices within each component may be arbitrary. A vertex with no directed cycle back to itself forms a singleton SCC `[v]`.

- Constraints: $1 \le |V| \le 10^5$; $0 \le |E| \le 10^5$; self-loops and parallel edges may appear without altering reachability.

## Examples

```
Input:  n = 5, edges = [[0, 2], [2, 1], [1, 0], [2, 3], [3, 4]]
Output: [[0, 1, 2], [3], [4]]
Explanation: Vertices 0, 1, and 2 form the directed cycle 0 -> 2 -> 1 -> 0, so each can
             reach the other two. Edge 2 -> 3 exits into 3 and 4 with no return path, so
             3 and 4 each form a singleton SCC.

Input:  n = 3, edges = [[0, 1], [1, 2], [2, 0]]
Output: [[0, 1, 2]]
Explanation: Every vertex reaches every other vertex along the single directed cycle
             0 -> 1 -> 2 -> 0, so the entire graph constitutes one SCC.
```

<figure>
<img src="../figures/ch06_strongly_connected_components.svg" alt="Strongly Connected Components diagram"/>
</figure>

## Intuition: Two Passes and the Transposed Graph

Consider the example graph with directed edges `0->2, 2->1, 1->0, 2->3, 3->4`. Vertices `0`, `1`, and `2` form a closed cycle (`0 -> 2 -> 1 -> 0`) in which every vertex reaches every other, whereas the cross-component edge `2 -> 3` exits into `3` and `4` with no return path. Launching a single DFS from `0` crosses `2 -> 3` and merges all five vertices together. Reversing every edge turns `2 -> 3` into `3 -> 2` and `3 -> 4` into `4 -> 3`: now the cycle `{0, 1, 2}` has no outgoing escape edge, so a DFS started inside `{0, 1, 2}` stays trapped within `{0, 1, 2}` and isolates that component. The remaining problem is choosing starting vertices in an order that always enters a trapped component rather than starting at `4` and leaking backward along `4 -> 3 -> 2`.

Computing strongly connected components directly from the definition requires verifying mutual reachability between all pairs of vertices in a directed graph $G = (V, E)$ with $V$ vertices and $E$ directed edges: running a breadth-first or depth-first search from every vertex $u \in V$ builds an all-pairs reachability matrix $R[u][v]$ (where $R[u][v] = 1$ means $v$ is reachable from $u$) and groups vertices satisfying $R[u][v] = R[v][u] = 1$. That baseline requires $O(V(V + E))$ time and $O(V^2)$ space, which is infeasible when $V = 10^5$.

Contracting each strongly connected component $C_i$ of $G = (V, E)$ into a single super-vertex produces the *condensation graph* $G^{\text{SCC}}$. Because any directed cycle among super-vertices would merge them into a single larger component, $G^{\text{SCC}}$ is necessarily a directed acyclic graph (DAG). Let $f(u)$ denote the post-order finish timestamp of vertex $u$ during a depth-first search on $G$ (as covered in [5.0](../ch05-trees/pattern-primer.md)), and define the finish time of a component $C$ as the latest finish timestamp among its members: $f(C) = \max_{u \in C} f(u)$. By the parenthesis structure of DFS, if there is a directed edge $(u, v)$ from a vertex $u \in C_1$ to a vertex $v \in C_2$ in a distinct component, then $f(C_1) > f(C_2)$. In the algorithm, pushing each vertex onto `visitOrderStack` as its Pass 1 recursion returns places the last-finished vertex of an upstream source component $C_1$ above every vertex of any downstream component $C_2$, so popping from the stack top always selects a source component of $G$ first. Reversing every edge of $G$ produces the *transpose graph* $G^T$, which preserves the exact set of strongly connected components while reversing every cross-component edge in $G^{\text{SCC}}$: every source component of $G$ becomes a sink component of $G^T$. Physically, because `revAdj` flips outgoing cross-component edges into incoming edges, running `dfsOnReversed` from a popped source-component vertex cannot leave its component and collects exactly one SCC.

Kosaraju's algorithm exploits this structural invariant in two linear DFS passes:

1. **Pass 1 (Finish-Time Ordering on $G$):** Run DFS over all vertices in $G$ and push each vertex onto a stack upon completion. The vertex at the top of the stack (finished last) is guaranteed to belong to a source SCC of $G^{\text{SCC}}$.
2. **Pass 2 (Component Extraction on $G^T$):** Clear `visited`, pop vertices in strictly decreasing finish order, and launch DFS on $G^T$ from each unvisited vertex. Because each unvisited popped vertex lies in a sink SCC of the remaining transposed condensation graph, its traversal cannot escape across any cross-component edge and discovers exactly one SCC.

<div class="callout keyidea">
<span class="label">Key idea</span>

Ordering vertices by decreasing Pass 1 finish time traverses the condensation DAG in topological order, while reversing all edges to form $G^T$ converts each source component into a sink. Consequently, every Pass 2 DFS tree on $G^T$ is strictly confined to a single strongly connected component.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Neither edge reversal nor reverse finish-time ordering is sufficient on its own. Running DFS on $G^T$ in an arbitrary vertex order can start in a non-sink component of $G^T$ and leak across reversed edges into other SCCs; running DFS on $G$ in reverse finish order starts in a source component and spills outward into downstream components. In addition, `visited` must be cleared between Pass 1 and Pass 2.

</div>

Tracing the example graph with directed edges `0->2, 2->1, 1->0, 2->3, 3->4` (transpose edges `2->0, 1->2, 0->1, 3->2, 4->3`) illustrates both passes step by step:

| Pass | Step | Action | Finish Stack (Bottom -> Top) | Extracted SCCs |
|---|---|---|---|---|
| Pass 1 ($G$) | 1 | `fillOrder(0)` explores `0 -> 2 -> 1`; `1` has only visited neighbor `0`, finishes `1` | `[1]` | None |
| Pass 1 ($G$) | 2 | Back at `2`, explores `2 -> 3 -> 4`; `4` has no outgoing edges, finishes `4`, then `3` | `[1, 4, 3]` | None |
| Pass 1 ($G$) | 3 | All neighbors of `2` visited; finishes `2`, then finishes `0` | `[1, 4, 3, 2, 0]` | None |
| Pass 2 ($G^T$) | 4 | Pop `0` (unvisited): DFS on $G^T$ visits `0 -> 1 -> 2`; `rev[2] = [0]` is visited | `[1, 4, 3, 2]` | `[0, 1, 2]` |
| Pass 2 ($G^T$) | 5 | Pop `2` (already visited): skip | `[1, 4, 3]` | `[0, 1, 2]` |
| Pass 2 ($G^T$) | 6 | Pop `3` (unvisited): `rev[3] = [2]` is visited | `[1, 4]` | `[0, 1, 2], [3]` |
| Pass 2 ($G^T$) | 7 | Pop `4` (unvisited): `rev[4] = [3]` is visited; pop `1` (visited): skip | `[]` | `[0, 1, 2], [3], [4]` |

<figure>
<img src="../figures/ch06_strongly_connected_components_trace.svg" alt="Strongly Connected Components Kosaraju Two-Pass Trace"/>
</figure>

**Graph representation:** The reference implementation maintains two adjacency maps (`adj` and `revAdj`) constructed simultaneously in `addEdge`, avoiding a separate transpose construction pass.

## Approach 1: Kosaraju's Algorithm (Optimal)

```kotlin
import java.util.ArrayDeque

class Graph<T> {
    private val adj = mutableMapOf<T, MutableList<T>>()      // original graph
    private val revAdj = mutableMapOf<T, MutableList<T>>()   // transposed graph

    fun addEdge(u: T, v: T) {
        adj.getOrPut(u) { mutableListOf() }.add(v)
        revAdj.getOrPut(v) { mutableListOf() }.add(u)
    }

    /**
     * @return the strongly connected components, each as a list of vertices
     */
    fun getSCCs(): List<List<T>> {
        val visited = mutableSetOf<T>()
        val visitOrderStack = ArrayDeque<T>()

        // Pass 1: DFS on the original graph, recording finish order
        adj.keys.forEach { vertex ->
            if (vertex !in visited) fillOrder(vertex, visited, visitOrderStack)
        }

        visited.clear()
        // Pass 2: pop finish order; DFS on the transpose — each run is one SCC
        return buildList {
            while (visitOrderStack.isNotEmpty()) {
                val vertex = visitOrderStack.removeLast()
                if (vertex !in visited) {
                    add(buildList { dfsOnReversed(vertex, visited, this) })
                }
            }
        }
    }

    private fun fillOrder(vertex: T, visited: MutableSet<T>, stack: ArrayDeque<T>) {
        visited.add(vertex)
        adj[vertex]?.forEach { neighbor ->
            if (neighbor !in visited) fillOrder(neighbor, visited, stack)
        }
        stack.addLast(vertex)                               // finished -> push
    }

    private fun dfsOnReversed(vertex: T, visited: MutableSet<T>, component: MutableList<T>) {
        visited.add(vertex)
        component.add(vertex)
        revAdj[vertex]?.forEach { neighbor ->
            if (neighbor !in visited) dfsOnReversed(neighbor, visited, component)
        }
    }
}
```

```java
import java.util.*;

public class Kosaraju {
    private List<List<Integer>> adj, revAdj;

    /**
     * @param n     number of vertices (0..n-1)
     * @param edges directed edges [from, to]
     * @return      the strongly connected components
     */
    public List<List<Integer>> scc(int n, int[][] edges) {
        adj = new ArrayList<>();
        revAdj = new ArrayList<>();

        for (int i = 0; i < n; i++) { adj.add(new ArrayList<>()); revAdj.add(new ArrayList<>()); }
        for (int[] e : edges) {
            adj.get(e[0]).add(e[1]);
            revAdj.get(e[1]).add(e[0]);              // transpose, built up front
        }

        boolean[] visited = new boolean[n];
        Deque<Integer> finishOrder = new ArrayDeque<>();

        for (int i = 0; i < n; i++) {                // Pass 1: finish order
            if (!visited[i]) fillOrder(i, visited, finishOrder);
        }

        Arrays.fill(visited, false);
        List<List<Integer>> components = new ArrayList<>();

        while (!finishOrder.isEmpty()) {             // Pass 2: walk the transpose
            int v = finishOrder.pop();
            if (!visited[v]) {
                List<Integer> comp = new ArrayList<>();
                dfsTransposed(v, visited, comp);
                components.add(comp);
            }
        }

        return components;
    }

    private void fillOrder(int v, boolean[] visited, Deque<Integer> stack) {
        visited[v] = true;

        for (int n : adj.get(v)) if (!visited[n]) fillOrder(n, visited, stack);
        stack.push(v);                               // finished -> push
    }

    private void dfsTransposed(int v, boolean[] visited, List<Integer> comp) {
        visited[v] = true;
        comp.add(v);

        for (int n : revAdj.get(v)) if (!visited[n]) dfsTransposed(n, visited, comp);
    }
}
```

```cpp
#include <functional>
#include <vector>

class Kosaraju {
public:
    /**
     * @param n     number of vertices (0..n-1)
     * @param edges directed edges [from, to]
     * @return      the strongly connected components
     */
    std::vector<std::vector<int>> scc(int n, std::vector<std::pair<int,int>>& edges) {
        std::vector<std::vector<int>> adj(n), revAdj(n);

        for (auto& [u, v] : edges) {
            adj[u].push_back(v);
            revAdj[v].push_back(u);                  // transpose, built up front
        }

        std::vector<int> finishOrder;
        std::vector<bool> visited(n, false);

        std::function<void(int)> fillOrder = [&](int v) {
            visited[v] = true;

            for (int nxt : adj[v]) if (!visited[nxt]) fillOrder(nxt);
            finishOrder.push_back(v);                // finished -> record
        };

        for (int i = 0; i < n; i++) if (!visited[i]) fillOrder(i);

        std::fill(visited.begin(), visited.end(), false);
        std::vector<std::vector<int>> components;
        std::vector<int> comp;

        std::function<void(int)> dfsTransposed = [&](int v) {
            visited[v] = true;
            comp.push_back(v);

            for (int nxt : revAdj[v]) if (!visited[nxt]) dfsTransposed(nxt);
        };

        for (int i = (int)finishOrder.size() - 1; i >= 0; i--) {   // last finished first
            comp.clear();
            if (!visited[finishOrder[i]]) {
                dfsTransposed(finishOrder[i]);
                components.push_back(comp);
            }
        }

        return components;
    }
};
```

```python
def strongly_connected_components(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    """
    @param n:     number of vertices (0..n-1)
    @param edges: directed edges (from, to)
    @return:      the strongly connected components
    """
    adj = [[] for _ in range(n)]
    rev_adj = [[] for _ in range(n)]

    for u, v in edges:
        adj[u].append(v)
        rev_adj[v].append(u)            # transpose, built up front

    visited = [False] * n
    finish_order: list[int] = []

    def fill_order(v: int) -> None:     # Pass 1: finish order
        visited[v] = True

        for nxt in adj[v]:
            if not visited[nxt]:
                fill_order(nxt)
        finish_order.append(v)          # finished -> record

    for v in range(n):
        if not visited[v]:
            fill_order(v)

    visited = [False] * n
    components: list[list[int]] = []

    def dfs_transposed(v: int, comp: list[int]) -> None:
        visited[v] = True
        comp.append(v)

        for nxt in rev_adj[v]:
            if not visited[nxt]:
                dfs_transposed(nxt, comp)

    for v in reversed(finish_order):    # Pass 2: walk the transpose
        if not visited[v]:
            comp: list[int] = []
            dfs_transposed(v, comp)
            components.append(comp)

    return components
```

```rust
impl Solution {
    /// @param n     number of vertices (0..n-1)
    /// @param edges directed edges (from, to)
    /// @return      the strongly connected components
    pub fn strongly_connected_components(n: usize, edges: &[(usize, usize)]) -> Vec<Vec<usize>> {
        let mut adj = vec![Vec::new(); n];
        let mut rev_adj = vec![Vec::new(); n];

        for &(u, v) in edges {
            adj[u].push(v);
            rev_adj[v].push(u);             // transpose, built up front
        }

        let mut visited = vec![false; n];
        let mut finish_order = Vec::new();

        fn fill_order(
            v: usize, adj: &Vec<Vec<usize>>, visited: &mut Vec<bool>, order: &mut Vec<usize>,
        ) {
            visited[v] = true;

            for &nxt in &adj[v] {
                if !visited[nxt] {
                    fill_order(nxt, adj, visited, order);
                }
            }
            order.push(v);                  // finished -> record
        }

        for v in 0..n {
            if !visited[v] {
                fill_order(v, &adj, &mut visited, &mut finish_order);
            }
        }

        visited.fill(false);
        let mut components = Vec::new();

        fn dfs_transposed(
            v: usize, rev_adj: &Vec<Vec<usize>>, visited: &mut Vec<bool>, comp: &mut Vec<usize>,
        ) {
            visited[v] = true;
            comp.push(v);

            for &nxt in &rev_adj[v] {
                if !visited[nxt] {
                    dfs_transposed(nxt, rev_adj, visited, comp);
                }
            }
        }

        for &v in finish_order.iter().rev() {   // last finished first
            if !visited[v] {
                let mut comp = Vec::new();
                dfs_transposed(v, &rev_adj, &mut visited, &mut comp);
                components.push(comp);
            }
        }

        components
    }
}
```

### Approach 2: Tarjan's Strongly Connected Components (Single Pass, No Transpose)

Tarjan's algorithm identifies every strongly connected component in a single depth-first search pass without constructing the transposed graph. Each vertex receives a monotonically increasing discovery index `id` and a `lowLink` value representing the smallest discovery index reachable from its DFS subtree via tree edges and back edges to vertices currently on the active recursion stack. When the DFS call for a vertex completes and its `lowLink` equals its own `id`, that vertex is the root of a strongly connected component; popping vertices from the active stack up to and including this root extracts the entire component.

```kotlin
class Graph<T> {
    private val graph = mutableMapOf<T, MutableList<T>>()

    fun addEdge(from: T, to: T) {
        graph.getOrPut(from) { mutableListOf() }.add(to)
    }

    fun findSCC(): List<List<T>> {
        val sccs = mutableListOf<List<T>>()
        val ids = mutableMapOf<T, Int>()        // discovery time
        val lowLinks = mutableMapOf<T, Int>()   // lowest reachable id
        val stack = ArrayDeque<T>()             // DFS recursion stack
        val inStack = mutableSetOf<T>()
        var id = 0

        fun tarjanDfs(node: T) {
            ids[node] = id
            lowLinks[node] = id
            id++
            stack.addLast(node)
            inStack.add(node)

            graph[node]?.forEach { neighbor ->
                when {
                    neighbor !in ids -> {        // tree edge
                        tarjanDfs(neighbor)
                        lowLinks[node] = minOf(lowLinks[node]!!, lowLinks[neighbor]!!)
                    }
                    neighbor in inStack -> {     // back edge: forms a cycle
                        lowLinks[node] = minOf(lowLinks[node]!!, ids[neighbor]!!)
                    }
                }
            }

            if (lowLinks[node] == ids[node]) {   // root of an SCC: pop the stack
                val scc = mutableListOf<T>()
                var current: T
                do {
                    current = stack.removeLast()
                    inStack.remove(current)
                    scc.add(current)
                } while (current != node)
                sccs.add(scc)
            }
        }

        graph.keys.forEach { if (it !in ids) tarjanDfs(it) }
        return sccs
    }
}
```

The `lowLink` invariant parallels the bridge-finding recurrence in [17.10](../ch17-advanced-graphs/critical-connections-in-a-network.md). Whereas bridge detection compares a parent's discovery index against a child's `low` value on an undirected graph, Tarjan's SCC algorithm compares a vertex's `lowLink` against its own discovery `id` and pops an entire component from the active stack whenever they are equal. Kosaraju's algorithm ([Approach 1](#approach-1-kosarajus-algorithm-optimal)) requires two linear passes and a transposed adjacency list, whereas Tarjan's algorithm completes in a single traversal at the cost of maintaining an explicit stack and membership set.

### Implementation Note: Component Collection with `buildList`

The reference implementation in `graph/scc/Kosaraju.kt` expresses the second pass of [6.7](../ch06-graphs/strongly-connected-components.md) using nested `buildList` builders:

```kotlin
// Learnt new construct called build list...
return buildList {
    while (visitOrderStack.isNotEmpty()) {
        val vertex = visitOrderStack.removeLast()
        if (vertex !in visited) {
            add(buildList { dfsOnReversed(vertex, visited, this) })   // one component per add
        }
    }
}
```

In this idiom, the outer `buildList` accumulates the list of strongly connected components while the inner `buildList` supplies a mutable receiver (`this`) directly to `dfsOnReversed`, encapsulating mutation within the builder scope and exposing immutable `List` instances to callers.

## Dry Run

**Input:** directed edges `0->2, 2->1, 1->0, 2->3, 3->4`.

```
Transpose (rev) edges: 2->0, 1->2, 0->1, 3->2, 4->3
rev-neighbors: rev[0]=[1], rev[1]=[2], rev[2]=[0], rev[3]=[2], rev[4]=[3]

Pass 1 (original graph, push on finish):
  fillOrder(0): 0 -> 2 -> 1 (1's only neighbor 0 is visited -> finish 1, push 1)
                          -> 3 -> 4 (finish 4, push 4; finish 3, push 3)
                     finish 2, push 2
                finish 0, push 0
  finishOrder (bottom->top): [1, 4, 3, 2, 0]      pop order: 0, 2, 3, 4, 1

Pass 2 (transpose, pop 0 first — 0 is in the source SCC {0,1,2} of the original):
  pop 0: dfsTransposed(0): rev[0]=[1] -> visit 1: rev[1]=[2] -> visit 2: rev[2]=[0] visited.
         component = {0, 1, 2}          ✓ contained!  (rev[2]=[0] only — no escape edge)
  pop 2, 1: already visited -> skip
  pop 3: dfsTransposed(3): rev[3]=[2] visited.  component = {3}     ✓
  pop 4: dfsTransposed(4): rev[4]=[3] visited.  component = {4}     ✓
SCCs: [0, 1, 2], [3], [4] ✓
```

The containment invariant is directly observable at vertex `2`. In the original graph, the cross-component edge `2 -> 3` exits the strongly connected component `{0, 1, 2}`. In the transposed graph, this edge becomes `3 -> 2`, pointing into `{0, 1, 2}` rather than out of it. Consequently, when the second pass initiates a traversal inside `{0, 1, 2}`, its adjacency list `rev[2] = [0]` contains no edge leaving the component, confining the traversal strictly to `{0, 1, 2}`.

## Complexity

Let $V$ denote the number of vertices and $E$ denote the number of directed edges in the graph.

**Time Complexity.** Kosaraju's algorithm executes two complete depth-first traversals over all vertices and edges. Because the transposed adjacency list is populated incrementally during `addEdge`, constructing the transpose incurs $O(E)$ work amortized into graph construction:

$$
T(V, E) = O(V + E)
$$

Both `fillOrder` on `adj` and `dfsOnReversed` on `revAdj` mark each vertex once in `visited` and scan each directed edge list once, keeping total runtime strictly linear in the graph size.

**Space Complexity.** Storing both the original and transposed adjacency lists alongside the visited set and finish-order stack requires linear space in the size of the graph:

$$
S(V, E) = O(V + E)
$$

The `adj` and `revAdj` maps each store $E$ edge entries, while `visited`, `visitOrderStack`, and the recursion call stack each hold at most $V$ vertices.

## Variants and Follow-Ups

- **Tarjan's SCC Algorithm:** A single-pass depth-first traversal maintaining discovery timestamps and `lowLink` values achieves the same $O(V + E)$ time complexity without constructing a transposed graph. This variant directly addresses the standard follow-up asking whether strongly connected components can be computed without reversing the edges.
- **Condensation Graph:** Contracting each strongly connected component into a single super-vertex yields a directed acyclic graph (DAG). Applying topological sorting via [Kahn's algorithm](course-schedule-ii.md) to the condensation DAG enables solving minimum-edge strong connectivity augmentation (linking sinks to sources), 2-SAT, and cycle-free dynamic programming over component summaries.
- **Grouped Course Prerequisites:** In dependency graphs with mutually dependent prerequisite groups ([`src/main/kotlin/graph/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/graph/)), contracting strongly connected components allows each cyclic prerequisite cluster to be scheduled or analyzed as a single atomic unit.
- **Necessity of Both Edge Reversal and Reverse Finish Order:** Neither mechanism alone suffices. Running depth-first search on the transposed graph in an arbitrary vertex order can begin inside a non-sink component of the transpose and leak across reversed edges into other components. Conversely, traversing the original graph in reverse finish order follows edges out of source components into downstream components. Combining reverse finish order with the transposed graph ensures that every pass-2 traversal starts in a sink component of the remaining transposed condensation graph and therefore isolates exactly one strongly connected component.
