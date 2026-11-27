# 6.6 Min Cost To Connect All Points

> **Source:** [`src/main/kotlin/tree/mst/MinCostToConnectAllPointsKruskal.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/mst/MinCostToConnectAllPointsKruskal.kt)
> **Pattern:** Kruskal MST + Union-Find · **Core page**

## The Problem

Given a 0-indexed array `points` of $n$ distinct planar integer coordinates `points[i] = [x_i, y_i]`, the cost of connecting two points `points[i]` and `points[j]` with an undirected edge is their **Manhattan distance** $|x_i - x_j| + |y_i - y_j|$. Return an integer equal to the minimum total cost required to connect all $n$ points so that there is exactly one simple path between any pair of points (a minimum spanning tree of the implicit complete undirected graph on `points`). When $n = 1$, no edges are needed and the minimum cost is `0`.

- Constraints: $1 \le n \le 1000$; $-10^6 \le x_i, y_i \le 10^6$; all pairs $(x_i, y_i)$ are distinct.

## Examples

```
Input:  points = [[0,0],[2,2],[3,10],[5,2],[7,0]]
Output: 20
Explanation: Connecting the 5 points with 4 edges: (2,2)-(5,2) of cost 3, (0,0)-(2,2)
             of cost 4, (5,2)-(7,0) of cost 4, and (2,2)-(3,10) of cost 9 links all
             points into a single spanning tree with minimum total cost
             3 + 4 + 4 + 9 = 20.

Input:  points = [[0,0],[1,1],[1,0],[-1,1]]
Output: 4
Explanation: Edge (0,0)-(1,0) has Manhattan cost 1, edge (1,0)-(1,1) has cost 1, and
             edge (0,0)-(-1,1) (or (1,1)-(-1,1)) has cost 2. These 3 edges connect all
             4 points with minimum total cost 1 + 1 + 2 = 4.
```

<figure>
<img src="../figures/ch06_min_cost_to_connect_all_points.svg" alt="Min Cost To Connect All Points diagram"/>
</figure>

## Intuition: Minimum Spanning Tree over a Geometric Metric

Picture the five points from the first example `points = [[0,0],[2,2],[3,10],[5,2],[7,0]]` (labeled `A` through `E`) as five isolated stations on a grid where laying a cable between two stations costs their Manhattan distance (horizontal steps plus vertical steps). The cheapest cable is `B-D` at cost `3`, followed by `A-B` at cost `4` and `D-E` at cost `4`, merging `{A, B, D, E}` into one connected network at cumulative cost `11`. The next three cables in sorted order (`A-D`, `A-E`, and `B-E`, each costing `7`) join stations already linked inside `{A, B, D, E}` and are skipped; finally, `B-C` at cost `9` connects the remaining station `C`, completing a four-edge network of total cost `3 + 4 + 4 + 9 = 20`.

Formally, let $n$ be the number of input points, let $(x_i, y_i)$ and $(x_j, y_j)$ be the coordinates of points $i$ and $j$, and let $K_n$ denote the complete undirected graph on all $n$ points where every pair $(i, j)$ carries the Manhattan edge weight:

$$
w(i, j) = |x_i - x_j| + |y_i - y_j|
$$

In the algorithm, the nested preprocessing loops evaluate this sum for every unordered pair $i < j$ and append `Edge(i, j, w)` to the sortable edge list. Connecting all $n$ points at minimum total cost is the exact definition of a **minimum spanning tree (MST)** of $K_n$. Exhaustive search over all spanning trees fails immediately: by Cayley's formula, $K_n$ contains $n^{n-2}$ distinct spanning trees, which is astronomical even for $n = 20$. A local nearest-neighbor heuristic also fails because connecting each point to its closest neighbor can partition the plane into disconnected clusters with no edges bridging them.

Two classical greedy algorithms construct an exact MST in polynomial time:

- **Kruskal's algorithm:** Sort all edges in non-decreasing order of weight and add them sequentially, skipping any edge whose endpoints already belong to the same connected component. A Union-Find (disjoint-set) structure answers connectivity queries in nearly constant amortized time.
- **Prim's algorithm:** Grow a single tree outward from an arbitrary starting vertex, repeatedly selecting the minimum-weight edge connecting a tree vertex to a non-tree vertex without a global edge sort.

<div class="callout keyidea">
<span class="label">Key idea</span>

Kruskal's algorithm relies on the **cut property** of minimum spanning trees: for any partition $(S, V \setminus S)$ of the full vertex set $V$ into a non-empty subset $S$ and its complement $V \setminus S$, a minimum-weight edge crossing between $S$ and $V \setminus S$ belongs to at least one MST. Scanning edges in non-decreasing weight order applies this invariant inductively. When a candidate edge $(u, v)$ connecting two distinct components is inspected, every strictly lighter edge has already been considered, so $(u, v)$ is guaranteed to be a minimum-weight edge crossing the cut between the component of $u$ and the rest of the graph; in code, `uf.find(u) != uf.find(v)` detects that cut crossing, merges the two components via `uf.union(u, v)`, and adds `edge.weight` to `cost`.

</div>

<div class="callout warn">
<span class="label">Warning</span>

On a complete graph of $n = 1000$ points, materializing all $\binom{n}{2} = n(n - 1)/2 = 499{,}500$ unordered point pairs consumes $O(n^2)$ memory and $O(n^2 \log n)$ sorting time. Stopping early once $n - 1$ edges have been accepted avoids scanning the remaining heavier edges, although sorting still dominates runtime. When memory is tight, dense Prim's algorithm computes the same MST in $O(n^2)$ time and $O(n)$ space without storing the edge list.

</div>

**The Union-Find structure** maintains component membership for vertex indices `x` and `y`: `find(x)` uses *path compression* to attach traversed nodes directly to the component root, and `union(x, y)` uses *union by rank* to attach the shallower tree under the deeper tree, achieving amortized $O(\alpha(n))$ time per operation, where $\alpha(n)$ is the inverse Ackermann function (at most `4` for all practical inputs).

Tracing Kruskal's algorithm on the first example `points = [[0,0], [2,2], [3,10], [5,2], [7,0]]` (labeled `A` through `E`) shows how sorted edge inspection and cycle rejection build the MST:

| Step | Candidate Edge (Weight) | Roots Equal? | Action | Connected Components | Cumulative Cost |
| :--- | :--- | :---: | :--- | :--- | :---: |
| 1 | `(B, D, 3)` | No | Accept (`union`) | `{B, D}, {A}, {C}, {E}` | 3 |
| 2 | `(A, B, 4)` | No | Accept (`union`) | `{A, B, D}, {C}, {E}` | 7 |
| 3 | `(D, E, 4)` | No | Accept (`union`) | `{A, B, D, E}, {C}` | 11 |
| 4 | `(A, D, 7)` | Yes | Skip (cycle) | `{A, B, D, E}, {C}` | 11 |
| 5 | `(A, E, 7)` | Yes | Skip (cycle) | `{A, B, D, E}, {C}` | 11 |
| 6 | `(B, E, 7)` | Yes | Skip (cycle) | `{A, B, D, E}, {C}` | 11 |
| 7 | `(B, C, 9)` | No | Accept (`union`) | `{A, B, C, D, E}` | 20 |

<figure>
<img src="../figures/ch06_min_cost_to_connect_all_points_trace.svg" alt="Min Cost to Connect All Points Kruskal MST Trace"/>
</figure>

Once 4 edges ($n - 1$) are accepted, all 5 vertices belong to a single connected component and the remaining edges (`(C, D, 10)`, `(A, C, 13)`, `(C, E, 14)`) cannot reduce the cost.

## Approach 1: Prim's Algorithm on a Dense Graph

Maintain an array `dist[]` storing the minimum distance from each vertex to the growing tree. Repeat $n$ times: select the unvisited vertex with the smallest `dist` value, add it to the tree, and relax distances to all remaining unvisited vertices. This achieves $O(n^2)$ time and $O(n)$ space without a priority queue or an explicit edge list, outperforming Kruskal's algorithm on complete graphs.

## Approach 2: Kruskal's Algorithm with Union-Find

```kotlin
class MinCostToConnectAllPointsKruskal {
    data class Edge(val point1: Int, val point2: Int, val weight: Int)

    data class UnionFindNode(var parent: Int, var rank: Int)

    val manhattanDistance = { p1: IntArray, p2: IntArray -> abs(p1[0] - p2[0]) + abs(p1[1] - p2[1]) }

    class UnionFind(size: Int) {
        private val nodes = Array(size) { UnionFindNode(it, 0) }

        // find with path compression (tailrec — the loop is really a tail call)
        tailrec fun find(x: Int): Int {
            if (nodes[x].parent != x) {
                nodes[x].parent = find(nodes[x].parent)
            }
            return nodes[x].parent
        }

        fun union(x: Int, y: Int) {
            val rootX = find(x)
            val rootY = find(y)
            if (rootX != rootY) {
                when {
                    nodes[rootX].rank > nodes[rootY].rank -> nodes[rootY].parent = rootX
                    nodes[rootX].rank < nodes[rootY].rank -> nodes[rootX].parent = rootY
                    else -> {
                        nodes[rootY].parent = rootX
                        nodes[rootX].rank += 1
                    }
                }
            }
        }
    }

    /**
     * @param points points[i] = [x, y] coordinates
     * @return       minimum total Manhattan distance to connect all points
     */
    fun minCostConnectPoints(points: Array<IntArray>): Int {
        val edges = mutableListOf<Edge>()
        for (i in points.indices) {
            for (j in i + 1 until points.size) {
                edges.add(Edge(i, j, manhattanDistance(points[i], points[j])))
            }
        }
        edges.sortBy { it.weight }

        val uf = UnionFind(points.size)
        var cost = 0
        for (edge in edges) {
            if (uf.find(edge.point1) != uf.find(edge.point2)) {   // different components?
                uf.union(edge.point1, edge.point2)                 // safe to add — no cycle
                cost += edge.weight
            }
        }
        return cost
    }
}
```

```java
import java.util.*;

public class MinCostToConnectAllPoints {
    private int[] parent, rank;

    /**
     * @param points points[i] = [x, y] coordinates
     * @return       minimum total Manhattan distance to connect all points
     */
    public int minCostConnectPoints(int[][] points) {
        int n = points.length;
        List<int[]> edges = new ArrayList<>();          // {weight, i, j}

        for (int i = 0; i < n; i++) {
            for (int j = i + 1; j < n; j++) {
                int w = Math.abs(points[i][0] - points[j][0]) + Math.abs(points[i][1] - points[j][1]);
                edges.add(new int[]{w, i, j});
            }
        }
        edges.sort(Comparator.comparingInt(e -> e[0]));

        parent = new int[n];
        rank = new int[n];

        for (int i = 0; i < n; i++) parent[i] = i;

        int cost = 0, taken = 0;

        for (int[] e : edges) {
            if (union(e[1], e[2])) {                    // returns false if already connected
                cost += e[0];
                if (++taken == n - 1) break;            // MST has exactly n-1 edges
            }
        }

        return cost;
    }

    private int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    private boolean union(int x, int y) {
        int rx = find(x), ry = find(y);
        if (rx == ry) return false;
        if (rank[rx] < rank[ry]) parent[rx] = ry;          // union by rank
        else if (rank[rx] > rank[ry]) parent[ry] = rx;
        else { parent[ry] = rx; rank[rx]++; }
        return true;
    }
}
```

```cpp
#include <algorithm>
#include <numeric>
#include <vector>

class MinCostToConnectAllPoints {
    std::vector<int> parent, rank;

    int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    bool unite(int x, int y) {
        int rx = find(x), ry = find(y);
        if (rx == ry) return false;
        if (rank[rx] < rank[ry]) parent[rx] = ry;          // union by rank
        else if (rank[rx] > rank[ry]) parent[ry] = rx;
        else { parent[ry] = rx; rank[rx]++; }
        return true;
    }

public:
    /**
     * @param points points[i] = [x, y] coordinates
     * @return       minimum total Manhattan distance to connect all points
     */
    int minCostConnectPoints(std::vector<std::vector<int>>& points) {
        int n = points.size();
        std::vector<std::array<int,3>> edges;              // {weight, i, j}

        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++) {
                int w = std::abs(points[i][0] - points[j][0]) + std::abs(points[i][1] - points[j][1]);
                edges.push_back({w, i, j});
            }
        std::sort(edges.begin(), edges.end());

        parent.resize(n);
        rank.assign(n, 0);
        std::iota(parent.begin(), parent.end(), 0);

        int cost = 0, taken = 0;

        for (auto& [w, i, j] : edges) {
            if (unite(i, j)) {
                cost += w;
                if (++taken == n - 1) break;
            }
        }

        return cost;
    }
};
```

```python
def min_cost_connect_points(points: list[list[int]]) -> int:
    """
    @param points: points[i] = [x, y] coordinates
    @return:       minimum total Manhattan distance to connect all points
    """
    n = len(points)
    edges = []

    for i in range(n):
        for j in range(i + 1, n):
            w = abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1])
            edges.append((w, i, j))
    edges.sort()

    parent = list(range(n))
    rank = [0] * n

    def find(x: int) -> int:
        if parent[x] != x:
            parent[x] = find(parent[x])        # path compression

        return parent[x]

    def unite(x: int, y: int) -> bool:
        rx, ry = find(x), find(y)
        if rx == ry:
            return False
        if rank[rx] < rank[ry]:                # union by rank
            parent[rx] = ry
        elif rank[rx] > rank[ry]:
            parent[ry] = rx
        else:
            parent[ry] = rx
            rank[rx] += 1

        return True

    cost = taken = 0

    for w, i, j in edges:
        if unite(i, j):
            cost += w
            taken += 1
            if taken == n - 1:                 # MST has exactly n-1 edges
                break

    return cost
```

```rust
impl Solution {
    /// @param points points[i] = [x, y] coordinates
    /// @return       minimum total Manhattan distance to connect all points
    pub fn min_cost_connect_points(points: Vec<Vec<i32>>) -> i32 {
        let n = points.len();
        let mut edges = Vec::new();

        for i in 0..n {
            for j in (i + 1)..n {
                let w = (points[i][0] - points[j][0]).abs() + (points[i][1] - points[j][1]).abs();
                edges.push((w, i, j));
            }
        }
        edges.sort_unstable();

        let mut parent: Vec<usize> = (0..n).collect();
        let mut rank = vec![0u32; n];

        fn find(parent: &mut Vec<usize>, x: usize) -> usize {
            if parent[x] != x {
                parent[x] = find(parent, parent[x]);      // path compression
            }
            parent[x]
        }

        let mut cost = 0;
        let mut taken = 0;

        for (w, i, j) in edges {
            let (ri, rj) = (find(&mut parent, i), find(&mut parent, j));
            if ri != rj {
                if rank[ri] < rank[rj] {                  // union by rank
                    parent[ri] = rj;
                } else if rank[ri] > rank[rj] {
                    parent[rj] = ri;
                } else {
                    parent[rj] = ri;
                    rank[ri] += 1;
                }
                cost += w;
                taken += 1;
                if taken == n - 1 {
                    break;                                // MST has exactly n-1 edges
                }
            }
        }

        cost
    }
}
```

## Dry Run

**Input:** `points = [[0,0],[2,2],[3,10],[5,2],[7,0]]` (labeled `A` through `E`, indices `0` through `4`).

```
All 10 pairwise Manhattan edges:
  A-B=4, A-C=13, A-D=7, A-E=7, B-C=9, B-D=3, B-E=7, C-D=10, C-E=14, D-E=4
Sorted by weight:
  (B,D,3), (A,B,4), (D,E,4), (A,D,7), (A,E,7), (B,E,7), (B,C,9), (C,D,10), (A,C,13), (C,E,14)

Step | Edge     | find(u) != find(v) | Action         | Components          | cost
-----+----------+--------------------+----------------+---------------------+-----
  1  | (B,D, 3) | true               | union(B, D)    | {B,D},{A},{C},{E}   |   3
  2  | (A,B, 4) | true               | union(A, B)    | {A,B,D},{C},{E}     |   7
  3  | (D,E, 4) | true               | union(D, E)    | {A,B,D,E},{C}       |  11
  4  | (A,D, 7) | false              | skip (cycle)   | {A,B,D,E},{C}       |  11
  5  | (A,E, 7) | false              | skip (cycle)   | {A,B,D,E},{C}       |  11
  6  | (B,E, 7) | false              | skip (cycle)   | {A,B,D,E},{C}       |  11
  7  | (B,C, 9) | true               | union(B, C)    | {A,B,C,D,E}         |  20
  8  | (C,D,10) | false              | skip (all remaining edges skip)

Result: 4 accepted edges (n - 1), total cost = 3 + 4 + 4 + 9 = 20
```

The accepted edges (`B-D`, `A-B`, `D-E`, and `B-C`) match the example edge set. The skipped edges correspond to candidate pairs whose endpoints already belong to the same component, where adding the edge would introduce a cycle. The `find(u) != find(v)` predicate prevents cycle formation while preserving optimality.

## Complexity

Let $n$ denote the number of input points.

**Time.** Generating all $\binom{n}{2}$ pairwise edges requires $O(n^2)$ time, sorting dominates at $O(n^2 \log n)$, and each Union-Find operation takes amortized $O(\alpha(n))$ time:

$$
T(n) = O(n^2 \log n)
$$

Sorting the complete edge list dominates the runtime before the linear scan executes at most $O(n^2)$ `find` and `union` calls.

**Space.** Storing the complete edge list requires:

$$
S(n) = O(n^2)
$$

The `edges` list holds all $\binom{n}{2}$ point pairs, whereas the Union-Find `parent` and `rank` arrays require only $O(n)$ space.

## Variants & Follow-Ups

- **Prim's algorithm variant** ([`src/main/kotlin/tree/mst/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/tree/mst/)): On a complete graph, Prim's algorithm runs in $O(n^2)$ time and $O(n)$ space, avoiding the $O(n^2 \log n)$ edge sort required by Kruskal's algorithm.
- **Union-Find applications:** The disjoint-set structure applies directly to dynamic connectivity problems ([`src/main/kotlin/graph/dynamic_connectivity/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/graph/dynamic_connectivity/), [`src/main/kotlin/disjointset/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/disjointset/)), including Number of Provinces, Redundant Connection, and dynamic island counting.
- **Shortest paths on point sets:** Problems such as Minimum Cost To Reach Destination With Special Roads use the same implicit complete graph over planar coordinates under a shortest-path objective.
- **Correctness question:** *Why does skipping edges within the same component preserve optimality?* Any edge joining two vertices in the same connected component completes a cycle, and removing it does not disconnect the graph or increase total cost. By the cut property, the minimum-weight edge crossing between two distinct components is always safe to include, which is the exact invariant maintained by scanning edges in sorted order.
