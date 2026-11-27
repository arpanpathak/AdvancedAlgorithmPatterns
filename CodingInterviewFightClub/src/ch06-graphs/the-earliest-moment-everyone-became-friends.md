# 6.11 The Earliest Moment Everyone Became Friends

> **Source:** [`src/main/kotlin/disjointset/TheEarliestMomentEveryoneBecameFriends.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/disjointset/TheEarliestMomentEveryoneBecameFriends.kt)
> **Pattern:** DSU with a components counter · **Core page**

## The Problem

Given an array of friendship records `logs[i] = [timestamp, x, y]` indicating that individuals `x` and `y` became friends at time `timestamp`, together with an integer `n` denoting the total number of 0-indexed individuals labeled $0$ through $n - 1$, return the earliest timestamp at which every person becomes acquainted with every other person (directly or transitively), or `-1` if full connectivity is never achieved. Friendship is undirected (symmetric) and transitive, and `logs` may appear in arbitrary timestamp order.

- Constraints: $2 \le n \le 100$; $1 \le \lvert \text{logs} \rvert \le 10^4$; $0 \le \text{timestamp} \le 10^9$ (all timestamps are distinct); $0 \le x, y < n$ with $x \ne y$.

## Examples

```
Input:  logs = [[20190101,0,1],[20190104,3,4],[20190107,2,3],[20190211,1,5],
                [20190224,2,4],[20190301,0,3],[20190312,1,2],[20190322,4,5]], n = 6
Output: 20190301
Explanation: Sorting logs by timestamp and merging components yields:
             20190101 (0,1) -> 5 components; 20190104 (3,4) -> 4;
             20190107 (2,3) -> 3; 20190211 (1,5) -> 2 ({0,1,5} and {2,3,4});
             20190224 (2,4) is redundant within {2,3,4};
             20190301 (0,3) merges the final two components into 1.

Input:  logs = [[5,0,1],[1,1,2],[3,0,2]], n = 4
Output: -1
Explanation: After sorting to [1,1,2], [3,0,2], [5,0,1], the edges connect only
             {0, 1, 2}. Person 3 remains isolated in a second component, so full
             connectivity is never reached and -1 is returned.
```

<figure>
<img src="../figures/ch06_the_earliest_moment_everyone_became_friends.svg" alt="The Earliest Moment Everyone Became Friends diagram"/>
</figure>

## Intuition: Maintaining a Component Counter in Disjoint-Set Union

Consider the example with `n = 6` individuals, who begin as six separate singleton groups: `{0}, {1}, {2}, {3}, {4}, {5}`. Processing the sorted logs one by one merges distinct groups and reduces the group count by `1` each time: `(0, 1)` at `20190101` lowers the count to `5`, `(3, 4)` lowers it to `4`, `(2, 3)` to `3`, and `(1, 5)` to `2` (`{0, 1, 5}` and `{2, 3, 4}`). When `(2, 4)` arrives at `20190224`, `2` and `4` already belong to `{2, 3, 4}`, so the count remains `2`. Finally, `(0, 3)` at `20190301` bridges the last two groups, dropping the count to `1` and immediately identifying `20190301` as the earliest moment of full connectivity.

A direct graph-traversal baseline over $V = n$ vertices and $E$ friendship log entries sorts the logs by timestamp and, after adding each friendship edge to an adjacency list, executes a full BFS or DFS from vertex `0` to test whether all $n$ vertices are reachable. Repeating an $O(V + E)$ traversal after each of the $E$ events requires $O(E \cdot (V + E))$ time, recomputing global reachability from scratch even when a log entry connects vertices that were already acquainted.

Friendship is symmetric, reflexive, and transitive, partitioning the $n$ individuals into disjoint equivalence classes (connected components of the evolving graph $G_t$ containing all edges with timestamp at most $t$). Because edges are never deleted, the number of connected components $c(t)$ is monotonically non-increasing in $t$. Starting from $c = n$ singleton sets in a Disjoint-Set Union (DSU) structure ([6.9](redundant-connection.md)) where $\text{find}(x)$ returns the canonical root representative of person $x$, processing each chronologically sorted edge $(x, y)$ either merges two distinct components ($\text{find}(x) \neq \text{find}(y)$), decrementing $c$ by $1$, or forms an internal cycle ($\text{find}(x) = \text{find}(y)$), leaving $c$ unchanged. By monotonicity, the first timestamp that transitions $c$ to $1$ is provably the earliest moment of global connectivity. In the algorithm, `union(x, y)` compares `rootX` and `rootY`, links one root beneath the other and decrements `components` only when they differ, and the main loop returns `time` on the exact iteration where `components == 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Augmenting Disjoint-Set Union with a `components` counter initialized to $n$ and decremented strictly on distinct-root merges reduces the global connectivity check from an $O(V + E)$ graph traversal per edge to an $O(1)$ test (`components == 1`) after each $O(\alpha(n))$ union.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two boundary conditions break correctness if omitted. First, `logs` is not guaranteed to be sorted by timestamp; processing edges out of chronological order can return a later timestamp that happens to complete connectivity before an earlier bridging edge is processed. Second, decrementing `components` on every `union` call without checking `rootX != rootY` allows redundant cycle edges to reduce the counter prematurely and trigger a false early return.

</div>

Tracing the sorted example logs with `n = 6` shows how `components` tracks the partition state across merges and redundant edges:

| Step | Timestamp | Edge `(x, y)` | `find(x) != find(y)` | Resulting Partition | `components` |
|---|---|---|---|---|---|
| 0 | Init | `None` | `None` | `{0}, {1}, {2}, {3}, {4}, {5}` | `6` |
| 1 | `20190101` | `(0, 1)` | Yes | `{0, 1}, {2}, {3}, {4}, {5}` | `5` |
| 2 | `20190104` | `(3, 4)` | Yes | `{0, 1}, {2}, {3, 4}, {5}` | `4` |
| 3 | `20190107` | `(2, 3)` | Yes | `{0, 1}, {2, 3, 4}, {5}` | `3` |
| 4 | `20190211` | `(1, 5)` | Yes | `{0, 1, 5}, {2, 3, 4}` | `2` |
| 5 | `20190224` | `(2, 4)` | No (cycle) | `{0, 1, 5}, {2, 3, 4}` | `2` |
| 6 | `20190301` | `(0, 3)` | Yes | `{0, 1, 2, 3, 4, 5}` | `1` -> return `20190301` |

```
logs.sortBy { it[0] }                    # process friendships in time order
for (time, x, y) in logs:
    ds.union(x, y)
    if (ds.components == 1) return time  # first moment of full connectivity
return -1
```

Combining path compression in `find` with union by rank (attaching the shallower tree beneath the taller tree and incrementing the rank on ties) guarantees an amortized cost of $O(\alpha(n))$ per union operation, where $\alpha$ denotes the inverse Ackermann function.

## Approach 1: Repeated Graph Traversal per Timestamp

A naive baseline sorts the logs and, after inserting each edge into an adjacency list, executes a full BFS or DFS from vertex `0` to verify whether all $n$ vertices are reachable. Although correct, re-traversing the graph after every log entry requires $O(E \cdot (V + E))$ time in the worst case.

## Approach 2: Disjoint-Set Union with Component Counter (Optimal)

```kotlin
class DisjointSet(n: Int) {
    private val parent = IntArray(n) { it }
    private val rank = IntArray(n)
    var components = n
        private set

    fun find(x: Int): Int {
        if (parent[x] != x) parent[x] = find(parent[x])   // path compression
        return parent[x]
    }

    fun union(x: Int, y: Int) {
        val rootX = find(x)
        val rootY = find(y)
        if (rootX != rootY) {                              // a real merge
            when {
                rank[rootX] > rank[rootY] -> parent[rootY] = rootX
                rank[rootX] < rank[rootY] -> parent[rootX] = rootY
                else -> {                                  // tie: pick one, bump rank
                    parent[rootY] = rootX
                    rank[rootX]++
                }
            }
            components--                                   // one fewer component
        }
    }
}

class TheEarliestMomentEveryoneBecameFriends {
    /**
     * @param logs [timestamp, x, y] friendship events
     * @param n    number of people
     * @return     earliest time everyone is connected, or -1
     */
    fun earliestAcq(logs: Array<IntArray>, n: Int): Int {
        val ds = DisjointSet(n)
        logs.sortBy { it[0] }                              // process in time order

        logs.forEach { (time, x, y) ->
            ds.union(x, y)
            if (ds.components == 1) return time            // everyone connected
        }
        return -1
    }
}
```

```java
import java.util.*;

public class TheEarliestMomentEveryoneBecameFriends {
    private static class DisjointSet {
        int[] parent, rank;
        int components;

        DisjointSet(int n) {
            parent = new int[n];
            rank = new int[n];
            components = n;

            for (int i = 0; i < n; i++) parent[i] = i;
        }

        int find(int x) {
            if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
            return parent[x];
        }

        void union(int x, int y) {
            int rx = find(x), ry = find(y);
            if (rx == ry) return;                              // no merge
            if (rank[rx] > rank[ry]) parent[ry] = rx;
            else if (rank[rx] < rank[ry]) parent[rx] = ry;
            else { parent[ry] = rx; rank[rx]++; }              // tie
            components--;
        }
    }

    /**
     * @param logs [timestamp, x, y] friendship events
     * @param n    number of people
     * @return     earliest time everyone is connected, or -1
     */
    public int earliestAcq(int[][] logs, int n) {
        Arrays.sort(logs, Comparator.comparingInt(a -> a[0]));  // time order
        DisjointSet ds = new DisjointSet(n);

        for (int[] log : logs) {
            ds.union(log[1], log[2]);
            if (ds.components == 1) return log[0];              // everyone connected
        }

        return -1;
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class TheEarliestMomentEveryoneBecameFriends {
    struct DSU {
        std::vector<int> parent, rank;
        int components;
        DSU(int n) : parent(n), rank(n, 0), components(n) {
            for (int i = 0; i < n; i++) parent[i] = i;
        }
        int find(int x) {
            if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
            return parent[x];
        }
        void unite(int x, int y) {
            int rx = find(x), ry = find(y);
            if (rx == ry) return;
            if (rank[rx] > rank[ry]) parent[ry] = rx;
            else if (rank[rx] < rank[ry]) parent[rx] = ry;
            else { parent[ry] = rx; rank[rx]++; }
            components--;
        }
    };

public:
    /**
     * @param logs [timestamp, x, y] friendship events
     * @param n    number of people
     * @return     earliest time everyone is connected, or -1
     */
    int earliestAcq(std::vector<std::vector<int>>& logs, int n) {
        std::sort(logs.begin(), logs.end());                   // time order
        DSU ds(n);

        for (auto& log : logs) {
            ds.unite(log[1], log[2]);
            if (ds.components == 1) return log[0];             // everyone connected
        }

        return -1;
    }
};
```

```python
class DisjointSet:
    """@param n: number of people"""

    def __init__(self, n: int):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n

    def find(self, x: int) -> int:
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])   # path compression

        return self.parent[x]

    def union(self, x: int, y: int) -> None:
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return                                       # no merge
        if self.rank[rx] > self.rank[ry]:
            self.parent[ry] = rx
        elif self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
        else:
            self.parent[ry] = rx
            self.rank[rx] += 1                           # tie
        self.components -= 1                             # one fewer component

def earliest_acq(logs: list[list[int]], n: int) -> int:
    """
    @param logs: [timestamp, x, y] friendship events
    @param n:    number of people
    @return:     earliest time everyone is connected, or -1
    """
    ds = DisjointSet(n)
    logs.sort(key=lambda log: log[0])                    # time order

    for time, x, y in logs:
        ds.union(x, y)
        if ds.components == 1:
            return time                                  # everyone connected

    return -1
```

```rust
struct DisjointSet {
    parent: Vec<usize>,
    rank: Vec<i32>,
    components: i32,
}

impl DisjointSet {
    fn new(n: usize) -> Self {
        DisjointSet { parent: (0..n).collect(), rank: vec![0; n], components: n as i32 }
    }

    fn find(&mut self, x: usize) -> usize {
        if self.parent[x] != x {
            let root = self.find(self.parent[x]);
            self.parent[x] = root;                       // path compression
        }
        self.parent[x]
    }

    fn union(&mut self, x: usize, y: usize) {
        let (rx, ry) = (self.find(x), self.find(y));
        if rx == ry { return; }                          // no merge
        if self.rank[rx] > self.rank[ry] { self.parent[ry] = rx; }
        else if self.rank[rx] < self.rank[ry] { self.parent[rx] = ry; }
        else { self.parent[ry] = rx; self.rank[rx] += 1; }   // tie
        self.components -= 1;                            // one fewer component
    }
}

impl Solution {
    /// @param logs [timestamp, x, y] friendship events
    /// @param n    number of people
    /// @return     earliest time everyone is connected, or -1
    pub fn earliest_acq(logs: Vec<Vec<i32>>, n: i32) -> i32 {
        let mut logs = logs;
        logs.sort_by_key(|l| l[0]);                      // time order
        let mut ds = DisjointSet::new(n as usize);

        for log in logs {
            ds.union(log[1] as usize, log[2] as usize);
            if ds.components == 1 { return log[0]; }     // everyone connected
        }
        -1
    }
}
```

## Dry Run

**Input:** the example logs with `n = 6`.

```
components starts at 6.

t=20190101 (0,1): union -> {0,1} merged.        components=5
t=20190104 (3,4): union -> {3,4} merged.        components=4
t=20190107 (2,3): union -> {2,3,4} merged.      components=3
t=20190211 (1,5): union -> {0,1,5} merged.      components=2
t=20190224 (2,4): find(2) and find(4) same root -> no merge.  components stays 2.
t=20190301 (0,3): union -> {0,1,5} and {2,3,4} MERGE.  components=1 -> return 20190301 ✓
```

After processing timestamp `20190211`, the graph consists of two disjoint components, `{0, 1, 5}` and `{2, 3, 4}`. The subsequent event at `20190224` connects `2` and `4`, which already share a root, so the guard `rootX != rootY` leaves `components` unchanged at `2`. At timestamp `20190301`, the edge `(0, 3)` bridges the two remaining components, decrementing `components` to `1` and immediately terminating with `20190301`.

## Complexity

Let $E$ denote the number of friendship log entries, $n$ denote the number of individuals, and $\alpha(n)$ denote the inverse Ackermann function (at most $4$ for all practical inputs).

**Time Complexity.** Sorting the logs takes $O(E \log E)$ time, and processing up to $E$ union operations with path compression and union by rank takes $O(E \cdot \alpha(n))$ time:

$$
T(E, n) = O(E \log E + E \cdot \alpha(n))
$$

The initial chronological sort dominates runtime, whereas each subsequent `union` call flattens `parent` pointers along its root path and checks `components == 1` in near-constant amortized time.

**Space Complexity.** The `parent` and `rank` arrays require $O(n)$ space, plus $O(\log E)$ auxiliary stack space for in-place sorting:

$$
S(n) = O(n)
$$

Both DSU arrays allocate one integer slot per individual, without constructing an adjacency list of the $E$ edges.

## Variants and Follow-Ups

- **Redundant Connection ([6.9](redundant-connection.md)):** Uses the same Disjoint-Set Union primitive to detect the first edge whose endpoints already share a root, identifying a cycle rather than tracking global component count.
- **Number of Islands II and Accounts Merge (`disjointset/`):** Both problems rely on the same component-counting invariant, answering dynamic queries for the current number of disjoint sets in $O(1)$ time after each union.
- **Kruskal's Minimum Spanning Tree ([6.6](min-cost-to-connect-all-points.md)):** Sorting edges by weight and terminating once `components == 1` (equivalently, after $n - 1$ successful unions) mirrors the exact control flow of this algorithm.
- **Correctness of the Non-Redundant Merge Guard:** If `components` were decremented on every call to `union` regardless of whether `rootX != rootY`, internal cycle edges would spuriously reduce the counter and cause the algorithm to return a premature timestamp before the graph is actually connected. Checking `rootX != rootY` maintains the invariant that `components` equals the exact number of connected components at every step.
