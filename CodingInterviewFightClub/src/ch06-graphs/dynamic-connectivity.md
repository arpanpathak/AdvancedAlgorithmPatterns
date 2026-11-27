# 6.35 Dynamic Connectivity (Offline Reverse-Time Union-Find)

> **Source:** [`src/main/kotlin/disjointset/DynamicConnectivity.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/disjointset/DynamicConnectivity.kt)
> **Pattern:** reverse-time DSU · **Core page**

## The Problem

Consider an undirected social network with $n$ users labeled `0` through `n - 1`. Friendships are established over time and later some friendships are removed. The input consists of two collections:

- `allEdges`: every undirected friendship `(u, v)` that exists in the initial graph, annotated with a timestamp. Because friendships are undirected, `(u, v)` and `(v, u)` denote the same edge.
- `removals`: the sequence of distinct friendships removed in chronological order, from earliest to latest (every removed edge exists in `allEdges`).

Return an integer array `result` of length `removals.size` where `result[i]` reports the number of connected components in the graph immediately **after** the `i`-th removal `removals[i]` is performed.

- Constraints: classic offline Disjoint Set Union (DSU) problem; $1 \le n \le 10^5$; $0 \le |\text{allEdges}| \le 10^5$; $0 \le |\text{removals}| \le |\text{allEdges}|$.

## Examples

```
Input:  n = 4, allEdges = [(0,1), (1,2), (2,3)], removals = [(1,2), (0,1)]
Output: [2, 3]
Explanation: Initially all 4 users form 1 connected component {0, 1, 2, 3}.
             After removing (1, 2), the graph splits into {0, 1} and {2, 3} -> 2 components.
             After removing (0, 1), the graph splits into {0}, {1}, and {2, 3} -> 3 components.

Input:  n = 3, allEdges = [(0,1), (1,2), (0,2)], removals = [(0,2), (1,2)]
Output: [1, 2]
Explanation: Initially the triangle {0, 1, 2} forms 1 component.
             After removing (0, 2), vertices 0 and 2 remain connected via 0-1-2 -> 1 component.
             After removing (1, 2), vertex 2 disconnects from {0, 1} -> 2 components.
```

<figure>
<img src="../figures/ch06_dynamic_connectivity.svg" alt="Dynamic Connectivity diagram"/>
</figure>

## Intuition: Reversing Time to Convert Deletions into Unions

Consider the example chain of $n = 4$ users connected by $m = 3$ friendships `allEdges = [(0, 1), (1, 2), (2, 3)]`, with $q = 2$ chronological removals `[(1, 2), (0, 1)]`. Moving forward in time, deleting `(1, 2)` splits the chain into `{0, 1}` and `{2, 3}` (2 components), and deleting `(0, 1)` splits it further into `{0}`, `{1}`, and `{2, 3}` (3 components). Running this timeline in reverse makes the mechanism immediate: start from the final surviving graph containing only `(2, 3)` (3 components: `{0}`, `{1}`, `{2, 3}`), record `3`, restore `(0, 1)` to merge `{0}` and `{1}` into 2 components, record `2`, and finally restore `(1, 2)` to reunite all 4 users into 1 component.

Simulating $q$ edge deletions online in chronological order on a graph with $n$ vertices and $m$ edges by running a full breadth-first or depth-first search after each removal requires $O(q \cdot (n + m))$ time, because every deletion triggers a fresh scan over the remaining graph; this exceeds practical time limits when $n$, $m$, and $q$ approach $10^5$. Replacing repeated traversals with a standard Disjoint Set Union (DSU) structure fails in the forward direction: DSU supports merging equivalence classes in $O(\alpha(n))$ amortized time, where $\alpha(n)$ is the inverse Ackermann function (a slowly growing factor that stays at most 5 for all practical inputs), but path compression collapses ancestor pointers toward the root and discards the original spanning-tree edges needed to determine whether an alternate path still connects two vertices after a specific edge is deleted.

Because the entire sequence of removals is known in advance (an offline problem), reversing the direction of time transforms the non-monotonic sequence of unsupported edge deletions into a strictly monotonic sequence of standard edge insertions. Starting from the final surviving graph (every edge in `allEdges` not listed in `removals`), replaying `removals` in reverse chronological order preserves a clear invariant: **immediately before restoring `removals[i]`, `dsu.components` equals the exact number of connected components in the graph immediately after the `i`-th removal occurred**.

<div class="callout keyidea">
<span class="label">Key idea</span>

Reversing the timeline converts unsupported DSU edge deletions into standard $O(\alpha(n))$ unions. Building the final surviving graph first and replaying `removals` backward answers all connectivity-count queries in a single near-linear $O((n + m)\,\alpha(n))$ pass.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two boundary traps arise frequently. First, undirected edges may appear with reversed endpoint order between `allEdges` and `removals` (`(u, v)` versus `(v, u)`), so membership checks against `removedPairs` must test both orientations (or canonicalize pairs as `min(u, v)` and `max(u, v)`). Second, recording `dsu.components` *before* calling `dsu.union(u, v)` captures the count immediately *after* removal `i`, whereas recording it *after* `dsu.union(u, v)` captures the count immediately *before* removal `i`.

</div>

The offline reverse-time algorithm proceeds in two phases. First, it constructs the final state of the graph after all removals have occurred by unioning every edge in `allEdges` that does not appear in `removals`. Second, it iterates through `removals` in reverse chronological order. At each index `i`, the algorithm records the current component count and then unions the removed edge `(u, v)` back into the DSU, restoring the connectivity that existed prior to that removal.

Tracing `n = 4`, `allEdges = [(0,1), (1,2), (2,3)]`, and `removals = [(1,2), (0,1)]` illustrates both phases:

| Phase / Step | Edge Processed | Action | Disjoint Sets | `components` | `result` Snapshot |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | None | Initialize 4 singletons; `removedPairs = {(1,2), (0,1)}` | `{0}, {1}, {2}, {3}` | `4` | `[_, _]` |
| End-state build | `(2, 3)` | Surviving edge; `union(2, 3)` | `{0}, {1}, {2, 3}` | `3` | `[_, _]` |
| Reverse `i = 1` | `removals[1] = (0, 1)` | Record `result[1] = 3`, then `union(0, 1)` | `{0, 1}, {2, 3}` | `2` | `[_, 3]` |
| Reverse `i = 0` | `removals[0] = (1, 2)` | Record `result[0] = 2`, then `union(1, 2)` | `{0, 1, 2, 3}` | `1` | `[2, 3]` |

Maintaining a running `components` counter inside the DSU (initialized to $n$ and decremented upon every successful merge, as in [6.9](redundant-connection.md)) answers each connectivity-count query in $O(1)$ time. To identify surviving edges efficiently during the initial phase, all removed endpoints are stored in a hash set of pairs. Because the graph is undirected, membership checks test both `(u, v)` and `(v, u)` in $O(1)$ expected time.

## Approach 1: Repeated Graph Traversal per Removal

A direct simulation removes each edge in chronological order and runs a full breadth-first or depth-first search to count connected components. For $k$ removals on a graph with $n$ vertices and $m$ edges, this requires $O(k \cdot (n + m))$ time, which exceeds practical time limits when $n$, $m$, and $k$ approach $10^5$.

## Approach 2: Reverse-Time Disjoint Set Union (Optimal)

```kotlin
data class Edge(val u: Int, val v: Int, val time: Int)

class DSU(n: Int) {
    val parent = IntArray(n) { it }
    val size = IntArray(n) { 1 }
    public var components = n

    fun find(i: Int): Int = when (parent[i]) {
        i -> i
        else -> find(parent[i]).also { parent[i] = it }   // path compression
    }

    fun union(i: Int, j: Int): Boolean {
        val rootI = find(i)
        val rootJ = find(j)
        if (rootI == rootJ) return false

        when {                                          // union by size
            size[rootI] < size[rootJ] -> {
                parent[rootI] = rootJ
                size[rootJ] += size[rootI]
            }
            else -> {
                parent[rootJ] = rootI
                size[rootI] += size[rootJ]
            }
        }
        components--                                    // one fewer component
        return true
    }
}

fun solve(n: Int, allEdges: Array<Edge>, removals: Array<Edge>): IntArray {
    val dsu = DSU(n)

    // Set of "removed" edges for O(1) lookups
    val removedPairs = removals.map { it.u to it.v }.toSet()

    // 1. Build the end state: union every edge that is never removed
    for ((u, v, _) in allEdges) {
        if (u to v !in removedPairs && v to u !in removedPairs) {
            dsu.union(u, v)
        }
    }

    val result = IntArray(removals.size)

    // 2. Process removals backwards (unfriend -> friend)
    for (i in removals.indices.reversed()) {
        val (u, v, _) = removals[i]
        result[i] = dsu.components       // state before this removal
        dsu.union(u, v)                  // undo the removal
    }

    return result
}
```

```python
class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n

    def find(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]   # path halving
            i = self.parent[i]

        return i

    def union(self, i, j):
        ri, rj = self.find(i), self.find(j)
        if ri == rj:
            return False
        if self.size[ri] < self.size[rj]:
            ri, rj = rj, ri
        self.parent[rj] = ri
        self.size[ri] += self.size[rj]
        self.components -= 1
        return True

def solve(n, all_edges, removals):
    dsu = DSU(n)
    removed = {(u, v) for u, v, _ in removals}

    for u, v, _ in all_edges:
        if (u, v) not in removed and (v, u) not in removed:
            dsu.union(u, v)
    result = [0] * len(removals)

    for i in range(len(removals) - 1, -1, -1):
        u, v, _ = removals[i]
        result[i] = dsu.components
        dsu.union(u, v)

    return result
```

```java
class DynamicConnectivity {
    static class DSU {
        int[] parent, size;
        int components;
        DSU(int n) { parent = new int[n]; size = new int[n];
                     for (int i = 0; i < n; i++) parent[i] = i;
                     java.util.Arrays.fill(size, 1); components = n; }
        int find(int i) { return parent[i] == i ? i : (parent[i] = find(parent[i])); }
        boolean union(int i, int j) {
            int ri = find(i), rj = find(j);
            if (ri == rj) return false;
            if (size[ri] < size[rj]) { int t = ri; ri = rj; rj = t; }
            parent[rj] = ri; size[ri] += size[rj]; components--;
            return true;
        }
    }

    /**
     * @param n        number of nodes
     * @param allEdges every edge that ever exists
     * @param removals edges removed in chronological order
     * @return         component count before each removal
     */
    public int[] solve(int n, int[][] allEdges, int[][] removals) {
        DSU dsu = new DSU(n);
        java.util.Set<String> removed = new java.util.HashSet<>();

        for (int[] e : removals) removed.add(e[0] + "," + e[1]);

        for (int[] e : allEdges) {
            if (!removed.contains(e[0] + "," + e[1])
                    && !removed.contains(e[1] + "," + e[0])) dsu.union(e[0], e[1]);
        }

        int[] result = new int[removals.length];

        for (int i = removals.length - 1; i >= 0; i--) {
            result[i] = dsu.components;
            dsu.union(removals[i][0], removals[i][1]);
        }

        return result;
    }
}
```

## Walkthrough of the Implementation

Tracing `solve` in execution order clarifies how each invariant is maintained. First, `removedPairs` collects every edge scheduled for deletion into a hash set. Checking both `u to v` and `v to u` during the initial pass handles undirected symmetry, ensuring that removing `(1, 2)` also prevents `(2, 1)` from being merged prematurely into the end-state graph.

Second, the end-state loop unions every surviving edge from `allEdges` that does not belong to `removedPairs`. Upon completion of this loop, the DSU accurately encodes the partition of vertices remaining after all deletions have taken place, and `dsu.components` holds the final component count.

Third, the reverse loop iterates over `removals.indices.reversed()`, visiting the chronologically last removal first. For each edge `(u, v)`, storing `dsu.components` in `result[i]` captures the component count immediately *after* the `i`-th removal occurs (before that edge is restored). Calling `dsu.union(u, v)` then undoes the deletion by reintroducing the edge. If `u` and `v` are already in the same connected component through an alternate path, `union` returns `false` and leaves `components` unchanged. (If a specification instead requires the component count strictly *before* the `i`-th removal, recording `dsu.components` immediately after `dsu.union(u, v)` shifts each snapshot by one step.)

Combining union by size with path compression is essential for scalability. The algorithm executes up to $O(n + m)$ `find` and `union` calls; without both optimizations, tree height could grow linearly and degrade total runtime to $O(n^2)$. With both heuristics in place, each operation runs in $O(\alpha(n))$ amortized time, where $\alpha$ is the inverse Ackermann function.

## Dry Run

**Input:** `n = 4, allEdges = [(0,1),(1,2),(2,3)], removals = [(1,2),(0,1)]`.

```
removedPairs = {(1,2), (0,1)}
End-state build: (0,1) removed, (1,2) removed, (2,3) survives -> union(2,3).
  DSU: {0}, {1}, {2,3}.  components = 3.

Reverse loop:
  i=1: removals[1] = (0,1).  result[1] = 3.  union(0,1) -> {0,1}, {2,3}.  components = 2.
  i=0: removals[0] = (1,2).  result[0] = 2.  union(1,2) -> {0,1,2,3}.    components = 1.
Output: [2, 3]
```

This trace highlights the boundary convention between recording before versus after restoration. Recording `dsu.components` *before* calling `dsu.union(u, v)` produces `[2, 3]`, representing the component counts immediately after removing `(1, 2)` and immediately after removing `(0, 1)`. Recording `dsu.components` *after* calling `dsu.union(u, v)` produces `[1, 2]`, representing the component counts immediately before each respective removal.

## Complexity

**Time.** For $n$ vertices and $m$ total edges in `allEdges`, each edge is processed at most twice, once during the end-state construction and at most once during the reverse-time restoration pass. With path compression and union by size, where $\alpha(n)$ denotes the inverse Ackermann function, the total running time is nearly linear:

$$
T(n, m) = O((n + m)\, \alpha(n))
$$

In the algorithm, each vertex is initialized once and each edge triggers at most two DSU `union` calls (each compressing parent pointers and decrementing `components` upon a successful merge), while each hash-set membership lookup runs in $O(1)$ expected time.

**Space.** The DSU `parent` and `size` arrays require $O(n)$ space, and the `removedPairs` hash set plus the output array `result` require $O(m)$ space:

$$
S(n, m) = O(n + m)
$$

This bound reflects storing one parent pointer and one subtree size per vertex alongside one hash-set entry and one recorded snapshot per removed edge.

## Variants and Follow-Ups

Several related problems share the same Disjoint Set Union component-counting structure. **The Earliest Moment Everyone Became Friends** ([6.11](the-earliest-moment-everyone-became-friends.md)) operates in the forward-time direction, sorting edges chronologically and merging them until `components == 1`. **Number Of Islands II** ([6.21](number-of-islands-ii.md)) applies the identical running component counter to online land additions on a two-dimensional grid.

When edge insertions and deletions are interleaved arbitrarily, the simple reverse-time reduction no longer applies because the graph does not evolve monotonically. For offline interleaved queries, the standard solution builds a segment tree over the query timeline where each edge is inserted into the $O(\log q)$ tree nodes spanning its active lifetime, followed by a depth-first traversal over the segment tree using a **DSU with rollback** (union by size without path compression, maintaining an undo stack of parent and size mutations).

In technical discussions, the core justification for time reversal rests on the structural properties of DSU. Path compression flattens ancestor chains during `find` operations, making direct edge deletion impossible without reconstructing lost tree structure. Reversing the timeline converts every deletion into an insertion, aligning the workload with the monotone merge operation that DSU executes optimally.
