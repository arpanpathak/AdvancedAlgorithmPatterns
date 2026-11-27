# 17.3 Min Cost To Connect All Points (Prim's)

> **Source:** [`src/main/kotlin/tree/mst/MinCostToConnectAllPointsPrims.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/mst/MinCostToConnectAllPointsPrims.kt)
> **Pattern:** Prim's MST · **Core page**

## The Problem

Given an array `points` of $n$ planar coordinates `points[i] = [x_i, y_i]` (`0`-indexed from `0` to `n - 1`), model a complete undirected weighted graph in which every pair of points `(i, j)` is joined by an undirected edge whose weight is their **Manhattan distance** $|x_i - x_j| + |y_i - y_j|$. Return the **minimum total edge weight** required to connect all $n$ points into a single spanning tree (returning `0` when $n = 1$).

- Constraints: $1 \le n \le 1000$; $-10^6 \le x_i, y_i \le 10^6$; all point coordinates are distinct.

## Examples

```
Input:  points = [[0,0],[2,2],[3,10],[5,2],[7,0]]
Output: 20
Explanation: Selecting edges (0,1) of weight |0-2|+|0-2| = 4, (1,3) of weight
             |2-5|+|2-2| = 3, (3,4) of weight |5-7|+|2-0| = 4, and (1,2) of weight
             |2-3|+|2-10| = 9 connects all 5 points with 4 edges at minimum total
             spanning tree cost 4 + 3 + 4 + 9 = 20.

Input:  points = [[3,12],[-2,5],[-4,1]]
Output: 18
Explanation: Pairwise Manhattan distances are d(0,1) = |3-(-2)|+|12-5| = 12,
             d(1,2) = |-2-(-4)|+|5-1| = 6, and d(0,2) = |3-(-4)|+|12-1| = 18.
             Choosing the two lightest edges (1,2) and (0,1) connects all 3 points
             at total cost 6 + 12 = 18.
```

<figure>
<img src="../figures/ch17_min_cost_to_connect_all_points_prims.svg" alt="Min Cost To Connect All Points (Prim's) diagram"/>
</figure>

## Intuition: Growing a Single Tree via the Cut Property

Start at point `0` (`[0, 0]`) in the example `[[0,0], [2,2], [3,10], [5,2], [7,0]]`. The Manhattan distances from point `0` to the four outside points are `4`, `13`, `7`, and `7`, so the cheapest bridge out of `{0}` connects to point `1` (`[2, 2]`) at cost `4`. Once `{0, 1}` is connected, point `1` is only distance `3` from point `3` (`[5, 2]`), beating the earlier `7` from point `0`; next, point `3` reaches point `4` (`[7, 0]`) at cost `4`, and finally point `1` reaches point `2` (`[3, 10]`) at cost `9`, totaling `4 + 3 + 4 + 9 = 20`. At every step, grabbing the shortest cable connecting the current connected cluster to any outside point grows the minimum spanning tree one vertex at a time.

### Why the Baseline Fails

Because every pair of points among the $n$ input points can be connected, the underlying graph is complete with $n(n - 1)/2$ edges. Materializing and sorting all $O(n^2)$ edges upfront for Kruskal's algorithm ([6.6](../ch06-graphs/min-cost-to-connect-all-points.md)) allocates roughly $500{,}000$ edge objects at $n = 1000$ before the first union even executes.

### The Structural Invariant

Let $V$ denote the set of all $n$ points and $T \subseteq V$ denote the subset of points already added to the growing spanning tree. **Prim's algorithm** avoids building a global edge list by growing $T$ from vertex `0` via the **cut property** ([17.0](pattern-primer.md)): for any partition $(T, V \setminus T)$ of the vertices, the lightest edge crossing the cut belongs to some minimum spanning tree.

1. Seed a min-heap with `(dest = 0, weight = 0)`.
2. Extract the minimum-weight entry `(dest, weight)`. If `dest` is already in $T$ (`!notVisited.remove(dest)`), discard the stale entry; otherwise add `weight` to `totalCost` and push on-demand Manhattan distances `(neighbour, dist(dest, neighbour))` for all remaining vertices in `notVisited`.

In code, the min-heap `pq` maintains candidate crossing edges across the cut $(T, V \setminus T)$, and `notVisited.remove(dest)` atomically moves `dest` into $T$ while pruning outdated heap entries in $O(1)$ expected time upon extraction (mirroring [7.1](../ch07-heaps/top-k-frequent-elements.md)).

<div class="callout keyidea">
<span class="label">Key idea</span>

Computing Manhattan distances lazily as each vertex joins the tree avoids materializing an explicit adjacency list. Stopping the loop as soon as `notVisited.isEmpty()` terminates immediately once all $n$ vertices are connected, ignoring any leftover stale entries in the heap.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Do not mark a vertex as visited when *pushing* it into the min-heap; mark it only when *popping* it. A vertex may be pushed multiple times with progressively smaller edge weights from later tree vertices, and only the first (lightest) popped copy establishes its true MST edge.

</div>

### Intermediate State Progression (`points = [[0,0], [2,2], [3,10], [5,2], [7,0]]`)

| Step | Popped `(dest, weight)` | Action | Added to `totalCost` | `notVisited` Remaining |
|------|-------------------------|--------|----------------------|------------------------|
| 1 | `(0, 0)` | accept point `0` `[0,0]` | `0` | `{1, 2, 3, 4}` |
| 2 | `(1, 4)` | accept point `1` `[2,2]` (`d(0,1)=4`) | `4` | `{2, 3, 4}` |
| 3 | `(3, 3)` | accept point `3` `[5,2]` (`d(1,3)=3`) | `7` | `{2, 4}` |
| 4 | `(4, 4)` | accept point `4` `[7,0]` (`d(3,4)=4`) | `11` | `{2}` |
| 5 | `(2, 9)` | accept point `2` `[3,10]` (`d(1,2)=9`) | `20` | `{}` (halt) |

## Approach 1: Kruskal's Algorithm with Union-Find

As detailed in [6.6](../ch06-graphs/min-cost-to-connect-all-points.md), sorting all edges and uniting components with Disjoint Set Union runs in $O(E \log E)$ time. This approach is preferable for sparse graphs but requires materializing the entire edge list on complete graphs.

## Approach 2: Prim's Algorithm with a Frontier Min-Heap (Optimal for Dense Graphs)

```kotlin
import java.util.*
import kotlin.math.abs

class MinCostToConnectAllPointsPrims {
    data class Node(val dest: Int, val weight: Int)

    /**
     * @param points points[i] = [x, y]
     * @return       minimum cost to connect all points
     */
    fun minCostConnectPoints(points: Array<IntArray>): Int {
        fun dist(from: Int, to: Int) =
            abs(points[from][0] - points[to][0]) + abs(points[from][1] - points[to][1])

        val notVisited = points.indices.toMutableSet()
        val pq = PriorityQueue<Node>(compareBy { it.weight })
        pq.add(Node(0, 0))                     // seed: start the tree at point 0
        var totalCost = 0

        while (notVisited.isNotEmpty()) {
            val (dest, weight) = pq.poll()
            if (!notVisited.remove(dest)) continue   // stale entry: already in the tree

            totalCost += weight                      // cheapest crossing edge: take it
            for (neighbour in notVisited) {
                pq.add(Node(neighbour, dist(dest, neighbour)))   // extend the frontier
            }
        }
        return totalCost
    }
}
```

```java
import java.util.*;

public class MinCostToConnectAllPointsPrims {
    private record Node(int dest, int weight) {}

    /**
     * @param points points[i] = [x, y]
     * @return       minimum cost to connect all points
     */
    public int minCostConnectPoints(int[][] points) {
        Set<Integer> remaining = new HashSet<>();

        for (int i = 0; i < points.length; i++) remaining.add(i);

        PriorityQueue<Node> pq = new PriorityQueue<>(Comparator.comparingInt(Node::weight));
        pq.add(new Node(0, 0));                    // seed: start the tree at point 0
        int total = 0;

        while (!remaining.isEmpty()) {
            Node node = pq.poll();
            if (!remaining.remove(node.dest())) continue;   // stale entry

            total += node.weight();                // cheapest crossing edge: take it

            for (int other : remaining) {
                pq.add(new Node(other, dist(points, node.dest(), other)));  // extend frontier
            }
        }

        return total;
    }

    private int dist(int[][] p, int a, int b) {
        return Math.abs(p[a][0] - p[b][0]) + Math.abs(p[a][1] - p[b][1]);
    }
}
```

```cpp
#include <functional>
#include <queue>
#include <set>
#include <vector>
#include <cmath>

class MinCostToConnectAllPointsPrims {
public:
    /**
     * @param points points[i] = [x, y]
     * @return       minimum cost to connect all points
     */
    int minCostConnectPoints(std::vector<std::vector<int>>& points) {
        std::set<int> remaining;

        for (int i = 0; i < (int)points.size(); i++) remaining.insert(i);

        auto dist = [&](int a, int b) {
            return std::abs(points[a][0] - points[b][0]) + std::abs(points[a][1] - points[b][1]);
        };

        std::priority_queue<std::pair<int, int>,
                            std::vector<std::pair<int, int>>,
                            std::greater<>> pq;          // {weight, dest}
        pq.push({0, 0});                                 // seed: start the tree at point 0
        int total = 0;

        while (!remaining.empty()) {
            auto [weight, dest] = pq.top(); pq.pop();
            if (!remaining.erase(dest)) continue;        // stale entry

            total += weight;                             // cheapest crossing edge: take it

            for (int other : remaining) {
                pq.push({dist(dest, other), other});     // extend the frontier
            }
        }

        return total;
    }
};
```

```python
import heapq

def min_cost_connect_points(points: list[list[int]]) -> int:
    """
    @param points: points[i] = [x, y]
    @return:       minimum cost to connect all points
    """
    n = len(points)
    remaining = set(range(n))
    pq = [(0, 0)]                      # (weight, dest): seed the tree at point 0
    total = 0

    while remaining:
        weight, dest = heapq.heappop(pq)
        if dest not in remaining:
            continue                   # stale entry: already in the tree
        remaining.remove(dest)
        total += weight                # cheapest crossing edge: take it

        for other in remaining:
            d = abs(points[dest][0] - points[other][0]) + abs(points[dest][1] - points[other][1])
            heapq.heappush(pq, (d, other))     # extend the frontier

    return total
```

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashSet};

impl Solution {
    /// @param points points[i] = [x, y]
    /// @return       minimum cost to connect all points
    pub fn min_cost_connect_points(points: Vec<Vec<i32>>) -> i32 {
        let n = points.len();
        let mut remaining: HashSet<usize> = (0..n).collect();
        let mut pq: BinaryHeap<Reverse<(i32, usize)>> = BinaryHeap::new();
        pq.push(Reverse((0, 0)));            // seed the tree at point 0
        let mut total = 0;

        while !remaining.is_empty() {
            let Reverse((weight, dest)) = pq.pop().unwrap();
            if !remaining.remove(&dest) { continue; }   // stale entry
            total += weight;                 // cheapest crossing edge: take it

            for &other in &remaining {
                let d = (points[dest][0] - points[other][0]).abs()
                      + (points[dest][1] - points[other][1]).abs();
                pq.push(Reverse((d, other)));    // extend the frontier
            }
        }

        total
    }
}
```


## Dry run

**Input:** `points = [[0,0],[2,2],[3,10],[5,2],[7,0]]`.

```
distances: 0-1:4, 0-2:13, 0-3:7, 0-4:7, 1-2:9, 1-3:3, 1-4:7, 2-3:10, 2-4:14, 3-4:4

pq = [(0,0)], remaining = {0,1,2,3,4}, total = 0

pop (0,0): add 0.  total=0.   push (4,1),(7,3),(7,4),(13,2)
pop (4,1): add 1.  total=4.   push (3,3),(7,4),(9,2)
pop (3,3): add 3.  total=7.   push (4,4),(10,2)
pop (4,4): add 4.  total=11.  push (14,2)
pop (7,3): stale (3 in tree) -> skip.  pop (7,4): stale -> skip.
pop (9,2): add 2.  total=20.  (no remaining nodes to push)
remaining empty -> stop.  Output: 20 ✓
```

This trace illustrates the frontier discipline of the priority queue: after vertex 4 joins the tree, the stale entries `(7, 3)` and `(7, 4)` rise to the top of the heap and are immediately discarded by the `remove` check. Every accepted edge is the minimum-weight edge crossing the active cut, satisfying the cut property and ensuring that the resulting spanning tree is minimum.

## Complexity

**Time.** Each of the $n$ vertices inserts up to $O(n)$ frontier edges into the min-heap:

$$
T(n) = O(n^2 \log n)
$$

**Space.** Storing the frontier entries in the priority queue requires quadratic space in the worst case:

$$
S(n) = O(n^2)
$$

## Variants & follow-ups

- **Kruskal's algorithm** ([6.6](../ch06-graphs/min-cost-to-connect-all-points.md)): sorts edges globally and merges components with Union-Find in $O(E \log E)$ time, making it advantageous for sparse graphs. Together, the two implementations cover both ends of the MST density spectrum.
- **Dense Prim without a heap ($O(n^2)$):** maintains a `minDist` array recording the shortest edge from each outside vertex to the current tree and selects the minimum via a linear scan per iteration, eliminating the logarithmic heap factor on complete graphs.
- **Interview follow-up:** When asked why Prim's algorithm is preferable for dense graphs with implicit weights, explain that because all $n(n-1)/2$ Manhattan distances are computed on demand, there is no upfront edge list to allocate or sort. Whereas Kruskal's algorithm must materialize and sort $O(n^2)$ edges before selecting the first tree edge, Prim's algorithm computes distances incrementally and terminates as soon as all $n$ vertices enter the tree.
