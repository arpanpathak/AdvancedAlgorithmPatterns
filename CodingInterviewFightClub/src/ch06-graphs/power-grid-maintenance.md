# Power Grid Maintenance

> **Source:** [`src/main/kotlin/disjointset/PowerGridMaintainance.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/disjointset/PowerGridMaintainance.kt)
> **Pattern:** Disjoint Set Union with per-component min-heap (lazy deletion) · **Core page**

## The Problem

A power network consists of $c$ power stations labeled $1$ through $c$, connected by undirected transmission lines given as pairs `connections[i] = [u, v]`. Stations connected directly or indirectly belong to the same **power grid** (connected component). Initially, all $c$ stations are operational (online).

Process a sequence of `queries`, where each query has one of two forms:

1. `[1, x]` (**maintenance check**): If station $x$ is online, station $x$ resolves the check itself and the answer is `x`. Otherwise, the operational station with the **smallest station ID** in the same power grid as $x$ resolves the check; if no operational station remains in that grid, the answer is `-1`.
2. `[2, x]` (**shutdown**): Take station $x$ offline. (The topology of the power grid does not change; offline stations remain members of their original component.)

Return an array containing the answers to all type-`1` queries in order.

- Constraints: $1 \le c \le 10^5$; $0 \le \text{connections.length} \le \min(10^5, c(c - 1)/2)$; $1 \le \text{queries.length} \le 2 \cdot 10^5$.

## Examples

```
Input:  c = 5, connections = [[1,2],[2,3],[3,4],[4,5]],
        queries = [[1,3],[2,1],[1,1],[2,2],[1,2]]
Output: [3, 2, 3]
Explanation:
  All 5 stations share one grid {1, 2, 3, 4, 5}.
  [1, 3] -> station 3 is online -> 3.
  [2, 1] -> station 1 goes offline.
  [1, 1] -> station 1 is offline; smallest online in grid is 2 -> 2.
  [2, 2] -> station 2 goes offline.
  [1, 2] -> station 2 is offline; smallest online in grid is 3 -> 3.

Input:  c = 3, connections = [], queries = [[1,1],[2,1],[1,1]]
Output: [1, -1]
Explanation: Station 1 is its own grid; after [2, 1], no online station remains.
```

<figure>
<img src="../figures/ch06_power_grid_maintenance.svg" alt="Power Grid Maintenance diagram"/>
</figure>

## Intuition: Static Components Plus Per-Component Minimum Tracking

Consider `c = 5` with chain `1 - 2 - 3 - 4 - 5`. Because shutting down a station never splits the power grid, the connected components are **completely static** throughout the entire query sequence. Once Disjoint Set Union (DSU) merges all `connections`, every station $x$ maps permanently to a component root $r = \operatorname{find}(x)$.

For each component root $r$, attach a min-heap (priority queue) preloaded with all station IDs in that component, and maintain a boolean array `online[1..c]` initialized to `true`.
- On `[2, x]`, set `online[x] = false` in $O(1)$ time without touching any heap.
- On `[1, x]`, if `online[x]` is `true`, return `x` immediately. Otherwise, look up component heap `heaps[find(x)]`, pop any offline stations sitting at the top (lazy deletion), and return the new top (or `-1` if the heap is empty).

### Why Baseline Approaches Fail

Scanning all stations in $x$'s component on every `[1, x]` query (via BFS/DFS or scanning an array of size $c$) takes $O(c)$ time per query. With $q = 2 \cdot 10^5$ queries and $c = 10^5$ stations in a single connected grid, per-query scanning degrades to $O(q \cdot c) \approx 2 \cdot 10^{10}$ operations and times out.

### Structural Invariant

Let $C(r) = \{v \in \{1, \dots, c\} \mid \operatorname{find}(v) = r\}$ be the static connected component represented by root $r$, and let $H_r$ be its min-heap. Two invariants hold after every operation:

1. **Containment:** Every currently online station in $C(r)$ is still present in $H_r$, because a station is popped from $H_r$ only when `online[top]` is already `false`, and stations never come back online.
2. **Amortized Deletion Bound:** Each station ID $v \in \{1, \dots, c\}$ is pushed into exactly one heap $H_{\operatorname{find}(v)}$ once during initialization and popped at most once across all queries.

Consequently, popping offline entries from the top of $H_r$ until `online[H_r.peek()]` is `true` (or $H_r$ becomes empty) always exposes the minimum online station ID in $C(r)$ in amortized $O(\log c)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Station shutdowns are monotonic (online to offline, never reversed) and do not sever grid connectivity. Pairing static Union-Find components with lazy-deletion min-heaps bounds total heap pops across the entire run to at most $c$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

A type-`2` query `[2, x]` may target a station `x` that is already offline, and a type-`1` query `[1, x]` on an online station must return `x` itself rather than the component minimum. Check `if (online[x])` before inspecting the component heap.

</div>

### Intermediate State Progression

Tracing `c = 5`, chain `1-2-3-4-5` (root `1`, heap `[1,2,3,4,5]`):

| Query | `online` Set | Heap Top Before / After Lazy Pop | Output Appended |
|---|---|---|---|
| Init | `{1, 2, 3, 4, 5}` | `1` / `1` | None |
| `[1, 3]` | `{1, 2, 3, 4, 5}` | `3` is online (heap untouched) | `3` |
| `[2, 1]` | `{2, 3, 4, 5}` | `1` (stale top remains lazily) | None |
| `[1, 1]` | `{2, 3, 4, 5}` | Pop `1` -> top is `2` | `2` |
| `[2, 2]` | `{3, 4, 5}` | `2` (stale top remains lazily) | None |
| `[1, 2]` | `{3, 4, 5}` | Pop `2` -> top is `3` | `3` |

## Approach 1: Per-Query Graph Traversal ($O(q \cdot (c + m))$)

Store the adjacency list and an `online` boolean array. For `[2, x]`, mark `online[x] = false`. For `[1, x]`, return `x` if online; otherwise run BFS/DFS from `x` over the entire component to find the minimum online station ID. This requires $O(c + m)$ time per query and $O(q \cdot (c + m))$ overall.

## Approach 2: Union-Find with Per-Component Lazy Min-Heap (Optimal)

```kotlin
import java.util.PriorityQueue

class PowerGridMaintenance {
    fun processQueries(
        c: Int,
        connections: Array<IntArray>,
        queries: Array<IntArray>
    ): IntArray {
        val parent = IntArray(c + 1) { it }
        val rank = IntArray(c + 1)

        fun find(x: Int): Int {
            var root = x
            while (parent[root] != root) {
                parent[root] = parent[parent[root]]
                root = parent[root]
            }
            return root
        }

        fun union(a: Int, b: Int) {
            val ra = find(a)
            val rb = find(b)
            if (ra == rb) return
            when {
                rank[ra] < rank[rb] -> parent[ra] = rb
                rank[ra] > rank[rb] -> parent[rb] = ra
                else -> {
                    parent[rb] = ra
                    rank[ra]++
                }
            }
        }

        for ((u, v) in connections) {
            union(u, v)
        }

        val heaps = HashMap<Int, PriorityQueue<Int>>()
        for (station in 1..c) {
            heaps.getOrPut(find(station)) { PriorityQueue() }.add(station)
        }

        val online = BooleanArray(c + 1) { true }
        val answers = ArrayList<Int>()

        for ((type, x) in queries) {
            if (type == 2) {
                online[x] = false
                continue
            }

            if (online[x]) {
                answers.add(x)
                continue
            }

            val heap = heaps[find(x)]
            while (heap != null && heap.isNotEmpty() && !online[heap.peek()]) {
                heap.poll()
            }
            answers.add(if (heap == null || heap.isEmpty()) -1 else heap.peek())
        }

        return answers.toIntArray()
    }
}
```

```java
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

public class PowerGridMaintenance {
    private int[] parent;
    private int[] rank;

    public int[] processQueries(int c, int[][] connections, int[][] queries) {
        parent = new int[c + 1];
        rank = new int[c + 1];

        for (int i = 1; i <= c; i++) {
            parent[i] = i;
        }

        for (int[] edge : connections) {
            union(edge[0], edge[1]);
        }

        Map<Integer, PriorityQueue<Integer>> heaps = new HashMap<>();

        for (int station = 1; station <= c; station++) {
            heaps.computeIfAbsent(find(station), k -> new PriorityQueue<>()).offer(station);
        }

        boolean[] online = new boolean[c + 1];
        Arrays.fill(online, true);
        List<Integer> answers = new ArrayList<>();

        for (int[] query : queries) {
            int type = query[0];
            int x = query[1];

            if (type == 2) {
                online[x] = false;
                continue;
            }

            if (online[x]) {
                answers.add(x);
                continue;
            }

            PriorityQueue<Integer> heap = heaps.get(find(x));

            while (heap != null && !heap.isEmpty() && !online[heap.peek()]) {
                heap.poll();
            }
            answers.add((heap == null || heap.isEmpty()) ? -1 : heap.peek());
        }

        int[] result = new int[answers.size()];

        for (int i = 0; i < answers.size(); i++) {
            result[i] = answers.get(i);
        }

        return result;
    }

    private int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }

        return x;
    }

    private void union(int a, int b) {
        int ra = find(a);
        int rb = find(b);
        if (ra == rb) {
            return;
        }
        if (rank[ra] < rank[rb]) {
            parent[ra] = rb;
        } else if (rank[ra] > rank[rb]) {
            parent[rb] = ra;
        } else {
            parent[rb] = ra;
            rank[ra]++;
        }
    }
}
```

```cpp
#include <functional>
#include <numeric>
#include <queue>
#include <unordered_map>
#include <vector>

class PowerGridMaintenance {
public:
    std::vector<int> processQueries(
        int c,
        const std::vector<std::vector<int>>& connections,
        const std::vector<std::vector<int>>& queries
    ) {
        std::vector<int> parent(c + 1);
        std::vector<int> rank(c + 1, 0);
        std::iota(parent.begin(), parent.end(), 0);

        auto find = [&](int x) {
            while (parent[x] != x) {
                parent[x] = parent[parent[x]];
                x = parent[x];
            }

            return x;
        };

        auto unite = [&](int a, int b) {
            int ra = find(a);
            int rb = find(b);
            if (ra == rb) {
                return;
            }
            if (rank[ra] < rank[rb]) {
                parent[ra] = rb;
            } else if (rank[ra] > rank[rb]) {
                parent[rb] = ra;
            } else {
                parent[rb] = ra;
                ++rank[ra];
            }
        };

        for (const auto& edge : connections) {
            unite(edge[0], edge[1]);
        }

        using MinHeap = std::priority_queue<int, std::vector<int>, std::greater<int>>;
        std::unordered_map<int, MinHeap> heaps;

        for (int station = 1; station <= c; ++station) {
            heaps[find(station)].push(station);
        }

        std::vector<bool> online(c + 1, true);
        std::vector<int> answers;

        for (const auto& query : queries) {
            int type = query[0];
            int x = query[1];

            if (type == 2) {
                online[x] = false;
                continue;
            }

            if (online[x]) {
                answers.push_back(x);
                continue;
            }

            auto& heap = heaps[find(x)];

            while (!heap.empty() && !online[heap.top()]) {
                heap.pop();
            }
            answers.push_back(heap.empty() ? -1 : heap.top());
        }

        return answers;
    }
};
```

```python
import heapq

def process_queries(
    c: int,
    connections: list[list[int]],
    queries: list[list[int]],
) -> list[int]:
    parent = list(range(c + 1))
    rank = [0] * (c + 1)

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]

        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra == rb:
            return
        if rank[ra] < rank[rb]:
            parent[ra] = rb
        elif rank[ra] > rank[rb]:
            parent[rb] = ra
        else:
            parent[rb] = ra
            rank[ra] += 1

    for u, v in connections:
        union(u, v)

    heaps: dict[int, list[int]] = {}

    for station in range(1, c + 1):
        root = find(station)
        heaps.setdefault(root, []).append(station)
    for heap in heaps.values():
        heapq.heapify(heap)

    online = [True] * (c + 1)
    answers: list[int] = []

    for q_type, x in queries:
        if q_type == 2:
            online[x] = False
            continue

        if online[x]:
            answers.append(x)
            continue

        heap = heaps[find(x)]

        while heap and not online[heap[0]]:
            heapq.heappop(heap)
        answers.append(heap[0] if heap else -1)

    return answers
```

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    pub fn process_queries(
        c: i32,
        connections: Vec<Vec<i32>>,
        queries: Vec<Vec<i32>>,
    ) -> Vec<i32> {
        let n = c as usize;
        let mut parent: Vec<usize> = (0..=n).collect();
        let mut rank = vec![0u8; n + 1];

        fn find(parent: &mut [usize], mut x: usize) -> usize {
            while parent[x] != x {
                parent[x] = parent[parent[x]];
                x = parent[x];
            }

            x
        }

        for edge in connections {
            let (u, v) = (edge[0] as usize, edge[1] as usize);
            let ra = find(&mut parent, u);
            let rb = find(&mut parent, v);
            if ra == rb {
                continue;
            }
            if rank[ra] < rank[rb] {
                parent[ra] = rb;
            } else if rank[ra] > rank[rb] {
                parent[rb] = ra;
            } else {
                parent[rb] = ra;
                rank[ra] += 1;
            }
        }

        let mut heaps: HashMap<usize, BinaryHeap<Reverse<usize>>> = HashMap::new();

        for station in 1..=n {
            let root = find(&mut parent, station);
            heaps.entry(root).or_default().push(Reverse(station));
        }

        let mut online = vec![true; n + 1];
        let mut answers = Vec::new();

        for query in queries {
            let q_type = query[0];
            let x = query[1] as usize;

            if q_type == 2 {
                online[x] = false;
                continue;
            }

            if online[x] {
                answers.push(x as i32);
                continue;
            }

            let root = find(&mut parent, x);
            let Some(heap) = heaps.get_mut(&root) else {
                answers.push(-1);
                continue;
            };

            while let Some(&Reverse(top)) = heap.peek() {
                if online[top] {
                    break;
                }
                heap.pop();
            }

            let chosen = heap.peek().map_or(-1, |&Reverse(top)| top as i32);
            answers.push(chosen);
        }

        answers
    }
}
```

## Dry Run

**Input:** `c = 5`, `connections = [[1,2],[2,3],[3,4],[4,5]]`, `queries = [[1,3],[2,1],[1,1],[2,2],[1,2]]`.

```
DSU build: all stations 1..5 share root 1; heaps[1] = [1, 2, 3, 4, 5]; online = [T, T, T, T, T]
query [1, 3]: online[3] is T -> append 3
query [2, 1]: online[1] = F
query [1, 1]: online[1] is F -> heaps[1] pops 1 (offline), peeks 2 (online) -> append 2
query [2, 2]: online[2] = F
query [1, 2]: online[2] is F -> heaps[1] pops 2 (offline), peeks 3 (online) -> append 3
return [3, 2, 3]
```

## Complexity

**Time.** Let $c$ be the number of stations, $m$ be the number of connections, and $q$ be the number of queries. Building the DSU takes $O((c + m)\,\alpha(c))$ time. Inserting all $c$ stations into their component heaps takes $O(c \log c)$ time (or $O(c)$ with bottom-up `heapify`). Across all $q$ queries, each of the $c$ stations is popped at most once in $O(\log c)$ time, and each `find` takes $O(\alpha(c))$ amortized time:

$$
T(c, m, q) = O\bigl((c + m + q)\,\alpha(c) + c \log c\bigr)
$$

**Space.** The DSU arrays, `online` array, and component heaps together store each station once:

$$
S(c) = O(c)
$$

## Variants and Follow-Ups

- **Reverse-Time Linear Alternative:** Because stations only move from online to offline, grouping stations into sorted per-component lists (iterating `1..c` in ascending order) and maintaining a single forward pointer per component eliminates the heap entirely, reducing the time complexity to $O((c + m + q)\,\alpha(c))$.
- **Stations Coming Back Online:** If a third query type `[3, x]` restores station `x` to online status, replace the lazy min-heap with a balanced BST (`TreeSet` in Java/Kotlin, `std::set` in C++, `BTreeSet` in Rust) per component to support both insertion and deletion in $O(\log c)$ time.
- **Number of Islands II** ([number-of-islands-ii.md](number-of-islands-ii.md)): handles dynamic component creation and merging via Union-Find.
