# Social Network Operations

> **Source:** [`src/main/kotlin/graph/dynamic_connectivity/SocialNetworkOperations.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/dynamic_connectivity/SocialNetworkOperations.kt)
> **Pattern:** dynamic connectivity (active-edge rebuild vs. offline segment tree over time with rollback DSU) · **Core page**

## The Problem

Design a dynamic social network starting with an empty undirected graph over user IDs (non-empty strings) that supports three operations:

1. `friend(a, b)`: Add an undirected friendship edge between users `a` and `b` (symmetric, so `(a, b)` and `(b, a)` represent the same edge).
2. `unfriend(a, b)`: Remove the undirected friendship edge between users `a` and `b` if it is currently active (a no-op if absent).
3. `connected(a, b)`: Return `true` if `a` and `b` currently belong to the same connected component of the friendship graph (including the reflexive case `a == b`), and `false` otherwise.

Because friendships can be both **added and removed**, standard Union-Find alone cannot answer `connected(a, b)` after deletions without either rebuilding the structure or using a dynamic connectivity technique.

- Constraints: $1 \le Q \le 10^5$ total operations; user IDs are non-empty strings.

## Examples

```
Input:  ops = [friend("Alice", "Bob"),
               friend("Bob", "Carol"),
               connected("Alice", "Carol"),
               unfriend("Bob", "Carol"),
               connected("Alice", "Carol"),
               friend("Alice", "Carol"),
               connected("Alice", "Carol")]
Output: [true, false, true]
Explanation: Adding Alice-Bob and Bob-Carol connects Alice to Carol via Bob (true).
             Removing Bob-Carol isolates Carol from {Alice, Bob} (false).
             Adding the direct edge Alice-Carol reconnects them (true).

Input:  ops = [connected("Dan", "Dan"),
               friend("Dan", "Eve"),
               friend("Eve", "Fay"),
               unfriend("Eve", "Dan"),
               connected("Dan", "Fay"),
               connected("Eve", "Fay")]
Output: [true, false, true]
Explanation: Every user is connected to themselves, so connected("Dan", "Dan") is true.
             Because friendships are undirected, unfriend("Eve", "Dan") removes edge
             Dan-Eve, disconnecting Dan from {Eve, Fay} (false) while Eve and Fay remain
             directly connected (true).
```

<figure>
<img src="../figures/ch06_social_network_operations.svg" alt="Social Network Operations diagram"/>
</figure>

## Intuition: Turning Edge Deletions into Time-Interval Lifetimes

Consider the six-step timeline above, indexed from `t = 0` to `t = 5`:
- Edge `("Alice", "Bob")` is added at `t = 0` and never removed, so its active lifetime is `[0, 5]`.
- Edge `("Bob", "Carol")` is added at `t = 1` and removed at `t = 3`, so its active lifetime is `[1, 2]`.
- Edge `("Alice", "Carol")` is added at `t = 5` and never removed, so its active lifetime is `[5, 5]`.

Instead of deleting edges from Union-Find (which destroys path-compressed trees), build a **segment tree over the operation timeline** $[0, Q - 1]$. Each edge's active interval $[l, r]$ decomposes into at most $O(\log Q)$ segment-tree nodes. A single depth-first traversal of this segment tree applies the edges stored at a node upon entering it, answers any `connected(a, b)` query at leaf time $t$, and **rolls back** the node's union operations upon exiting. Deletions disappear completely because they become stack pops on a rollback Union-Find.

### Why Baseline Approaches Fail

The baseline `FriendNetwork` implementation logs every `friend` and `unfriend` call and, on every `connected(a, b)` query, computes the currently active edges and rebuilds a fresh Union-Find from scratch. If there are $Q$ operations with $M$ active friendships and $\Theta(Q)$ connectivity queries, rebuilding on every query requires $O(Q \cdot M\,\alpha(N))$ time, which degrades to $O(Q^2)$ on large workloads.

### Structural Invariant

Let each operation occupy a discrete timestamp $t \in [0, Q - 1]$, and let every canonical undirected edge $e = \{\min(a, b), \max(a, b)\}$ be associated with one or more disjoint active time intervals $[l, r]$ during which $e$ is present in the graph.

1. **Interval Cover Invariant:** Placing edge $e$ onto the canonical $O(\log Q)$ segment-tree nodes covering $[l, r]$ guarantees that for every leaf timestamp $t$, the set of edges attached to nodes on the root-to-leaf path for $t$ equals the exact set of active edges at time $t$.
2. **Rollback DSU Invariant:** Using **union by size** *without* path compression guarantees that every `find` traverses at most $\lfloor \log_2 N \rfloor$ parent pointers in $O(\log N)$ worst-case time, and every `union` modifies exactly two fields (`parent[child]` and `size[root]`), which can be pushed onto a history stack and undone in $O(1)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Offline dynamic connectivity converts every edge deletion into an interval endpoint $[t_{\text{add}}, t_{\text{remove}} - 1]$ on a segment tree over time. Because segment-tree DFS enters and exits nodes in LIFO order, a rollback Union-Find (union by size without path compression) supports both edge additions and edge removals in $O(\log Q \log N)$ amortized time per operation.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two subtleties arise when modeling undirected friendships. First, normalize every undirected pair as `(min(a, b), max(a, b))` so `unfriend("Bob", "Alice")` cancels `friend("Alice", "Bob")`; the baseline `FriendNetwork` code stores ordered pairs `(a, b)` and removes all matching pairs with `removeAll`, which breaks if an edge is unfriended and later re-added. Second, never enable path compression inside a rollback DSU, because mutating intermediate parent pointers breaks $O(1)$ stack rollback.

</div>

### Intermediate State Progression

Tracing the 6-operation example (`t = 0..5`):

| Active Interval | Edge | Segment-Tree Coverage | Queries Covered |
|---|---|---|---|
| `[0, 5]` | `("Alice", "Bob")` | Root `[0, 5]` | `t = 2`, `t = 4`, `t = 5` |
| `[1, 2]` | `("Bob", "Carol")` | Node `[1, 2]` | `t = 2` (`true`) |
| `[5, 5]` | `("Alice", "Carol")` | Leaf `[5, 5]` | `t = 5` (`true`) |

At leaf `t = 2`, active root-to-leaf edges are `{("Alice", "Bob"), ("Bob", "Carol")}`, returning `true`. After exiting `[1, 2]`, `("Bob", "Carol")` rolls back, so leaf `t = 4` sees only `{("Alice", "Bob")}` and returns `false`. Leaf `t = 5` adds `("Alice", "Carol")` and returns `true`.

## Approach 1: Active-Edge Rebuild with Union-Find (Reference Implementation, $O(Q \cdot M\,\alpha(N))$)

The reference Kotlin class records all additions and removals in two lists and reconstructs a fresh path-compressed Union-Find over the remaining active edges whenever `connected(a, b)` is invoked. This is concise for small networks with rare queries, and serves as the baseline before optimizing to offline segment-tree rollback.

```kotlin
class FriendNetwork {
    private val adds = mutableListOf<Pair<String, String>>()
    private val removes = mutableListOf<Pair<String, String>>()

    fun friend(a: String, b: String) {
        adds.add(a to b)
    }

    fun unfriend(a: String, b: String) {
        removes.add(a to b)
    }

    fun connected(a: String, b: String): Boolean {
        val active = adds.toMutableSet()
        active.removeAll(removes)

        val groups = mutableMapOf<String, String>()

        fun find(x: String): String {
            if (groups[x] == null) groups[x] = x
            if (groups[x] != x) groups[x] = find(groups[x]!!)
            return groups[x]!!
        }

        for ((u, v) in active) {
            val ru = find(u)
            val rv = find(v)
            if (ru != rv) groups[rv] = ru
        }

        return find(a) == find(b)
    }
}
```

## Approach 2: Offline Dynamic Connectivity via Segment Tree Over Time and Rollback DSU (Optimal)

```kotlin
sealed class Operation {
    data class Friend(val a: String, val b: String) : Operation()
    data class Unfriend(val a: String, val b: String) : Operation()
    data class Connected(val a: String, val b: String) : Operation()
}

class OfflineSocialNetwork {
    fun process(ops: List<Operation>): List<Boolean> {
        val q = ops.size
        if (q == 0) return emptyList()

        val idMap = HashMap<String, Int>()
        fun idOf(name: String): Int = idMap.getOrPut(name) { idMap.size }

        val activeSince = HashMap<Pair<Int, Int>, Int>()
        val tree = Array(4 * q) { ArrayList<Pair<Int, Int>>() }
        val queries = arrayOfNulls<Pair<Int, Int>>(q)

        fun addInterval(node: Int, l: Int, r: Int, ql: Int, qr: Int, edge: Pair<Int, Int>) {
            if (ql > r || qr < l) return
            if (ql <= l && r <= qr) {
                tree[node].add(edge)
                return
            }
            val mid = (l + r) ushr 1
            addInterval(node * 2, l, mid, ql, qr, edge)
            addInterval(node * 2 + 1, mid + 1, r, ql, qr, edge)
        }

        for (t in 0 until q) {
            when (val op = ops[t]) {
                is Operation.Friend -> {
                    val u = idOf(op.a)
                    val v = idOf(op.b)
                    val edge = if (u < v) u to v else v to u
                    activeSince.putIfAbsent(edge, t)
                }
                is Operation.Unfriend -> {
                    val u = idOf(op.a)
                    val v = idOf(op.b)
                    val edge = if (u < v) u to v else v to u
                    val start = activeSince.remove(edge)
                    if (start != null && start <= t - 1) {
                        addInterval(1, 0, q - 1, start, t - 1, edge)
                    }
                }
                is Operation.Connected -> {
                    queries[t] = idOf(op.a) to idOf(op.b)
                }
            }
        }

        for ((edge, start) in activeSince) {
            addInterval(1, 0, q - 1, start, q - 1, edge)
        }

        val n = idMap.size
        val parent = IntArray(n) { it }
        val compSize = IntArray(n) { 1 }
        val history = ArrayDeque<Pair<Int, Int>>()
        val answers = ArrayList<Boolean>()

        fun find(x: Int): Int {
            var curr = x
            while (parent[curr] != curr) curr = parent[curr]
            return curr
        }

        fun union(u: Int, v: Int) {
            var ru = find(u)
            var rv = find(v)
            if (ru == rv) return
            if (compSize[ru] < compSize[rv]) {
                val tmp = ru; ru = rv; rv = tmp
            }
            parent[rv] = ru
            compSize[ru] += compSize[rv]
            history.addLast(rv to ru)
        }

        fun rollback(checkpoint: Int) {
            while (history.size > checkpoint) {
                val (child, root) = history.removeLast()
                parent[child] = child
                compSize[root] -= compSize[child]
            }
        }

        fun dfs(node: Int, l: Int, r: Int) {
            val checkpoint = history.size
            for ((u, v) in tree[node]) {
                union(u, v)
            }
            if (l == r) {
                val query = queries[l]
                if (query != null) {
                    answers.add(find(query.first) == find(query.second))
                }
            } else {
                val mid = (l + r) ushr 1
                dfs(node * 2, l, mid)
                dfs(node * 2 + 1, mid + 1, r)
            }
            rollback(checkpoint)
        }

        dfs(1, 0, q - 1)
        return answers
    }
}
```

```java
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class OfflineSocialNetwork {
    public record Op(String type, String a, String b) {}

    private List<int[]>[] tree;
    private int[][] queries;
    private int[] parent;
    private int[] size;
    private Deque<int[]> history;
    private List<Boolean> answers;

    @SuppressWarnings("unchecked")
    public List<Boolean> process(List<Op> ops) {
        int q = ops.size();
        answers = new ArrayList<>();
        if (q == 0) {
            return answers;
        }

        Map<String, Integer> idMap = new HashMap<>();
        Map<Long, Integer> activeSince = new HashMap<>();
        tree = new ArrayList[4 * q];

        for (int i = 0; i < 4 * q; i++) {
            tree[i] = new ArrayList<>();
        }
        queries = new int[q][];

        for (int t = 0; t < q; t++) {
            Op op = ops.get(t);
            int u = idMap.computeIfAbsent(op.a(), k -> idMap.size());
            int v = idMap.computeIfAbsent(op.b(), k -> idMap.size());
            int lo = Math.min(u, v);
            int hi = Math.max(u, v);
            long key = (((long) lo) << 32) | (hi & 0xffffffffL);

            if ("friend".equals(op.type())) {
                activeSince.putIfAbsent(key, t);
            } else if ("unfriend".equals(op.type())) {
                Integer start = activeSince.remove(key);
                if (start != null && start <= t - 1) {
                    addInterval(1, 0, q - 1, start, t - 1, new int[]{lo, hi});
                }
            } else {
                queries[t] = new int[]{u, v};
            }
        }

        for (Map.Entry<Long, Integer> entry : activeSince.entrySet()) {
            long key = entry.getKey();
            int lo = (int) (key >>> 32);
            int hi = (int) key;
            addInterval(1, 0, q - 1, entry.getValue(), q - 1, new int[]{lo, hi});
        }

        int n = idMap.size();
        parent = new int[n];
        size = new int[n];

        for (int i = 0; i < n; i++) {
            parent[i] = i;
            size[i] = 1;
        }
        history = new ArrayDeque<>();

        dfs(1, 0, q - 1);
        return answers;
    }

    private void addInterval(int node, int l, int r, int ql, int qr, int[] edge) {
        if (ql > r || qr < l) {
            return;
        }
        if (ql <= l && r <= qr) {
            tree[node].add(edge);
            return;
        }
        int mid = (l + r) >>> 1;
        addInterval(node * 2, l, mid, ql, qr, edge);
        addInterval(node * 2 + 1, mid + 1, r, ql, qr, edge);
    }

    private int find(int x) {
        while (parent[x] != x) {
            x = parent[x];
        }

        return x;
    }

    private void union(int u, int v) {
        int ru = find(u);
        int rv = find(v);
        if (ru == rv) {
            return;
        }
        if (size[ru] < size[rv]) {
            int tmp = ru;
            ru = rv;
            rv = tmp;
        }
        parent[rv] = ru;
        size[ru] += size[rv];
        history.push(new int[]{rv, ru});
    }

    private void rollback(int checkpoint) {
        while (history.size() > checkpoint) {
            int[] entry = history.pop();
            parent[entry[0]] = entry[0];
            size[entry[1]] -= size[entry[0]];
        }
    }

    private void dfs(int node, int l, int r) {
        int checkpoint = history.size();

        for (int[] edge : tree[node]) {
            union(edge[0], edge[1]);
        }

        if (l == r) {
            if (queries[l] != null) {
                answers.add(find(queries[l][0]) == find(queries[l][1]));
            }
        } else {
            int mid = (l + r) >>> 1;
            dfs(node * 2, l, mid);
            dfs(node * 2 + 1, mid + 1, r);
        }

        rollback(checkpoint);
    }
}
```

```cpp
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

struct SocialOp {
    std::string type;
    std::string a;
    std::string b;
};

class OfflineSocialNetwork {
public:
    std::vector<bool> process(const std::vector<SocialOp>& ops) {
        int q = static_cast<int>(ops.size());
        if (q == 0) {
            return {};
        }

        std::unordered_map<std::string, int> idMap;
        auto getId = [&](const std::string& name) {
            auto [it, inserted] = idMap.emplace(name, static_cast<int>(idMap.size()));
            return it->second;
        };

        std::vector<std::vector<std::pair<int, int>>> tree(4 * q);
        std::vector<std::pair<int, int>> queries(q, {-1, -1});
        std::unordered_map<uint64_t, int> activeSince;

        auto packEdge = [](int u, int v) -> uint64_t {
            int lo = std::min(u, v);
            int hi = std::max(u, v);
            return (static_cast<uint64_t>(lo) << 32) | static_cast<uint32_t>(hi);
        };

        auto addInterval = [&](auto&& self, int node, int l, int r, int ql, int qr, std::pair<int, int> edge) -> void {
            if (ql > r || qr < l) {
                return;
            }
            if (ql <= l && r <= qr) {
                tree[node].push_back(edge);
                return;
            }
            int mid = l + (r - l) / 2;
            self(self, node * 2, l, mid, ql, qr, edge);
            self(self, node * 2 + 1, mid + 1, r, ql, qr, edge);
        };

        for (int t = 0; t < q; ++t) {
            int u = getId(ops[t].a);
            int v = getId(ops[t].b);
            uint64_t key = packEdge(u, v);

            if (ops[t].type == "friend") {
                activeSince.emplace(key, t);
            } else if (ops[t].type == "unfriend") {
                auto it = activeSince.find(key);
                if (it != activeSince.end()) {
                    if (it->second <= t - 1) {
                        addInterval(addInterval, 1, 0, q - 1, it->second, t - 1, {std::min(u, v), std::max(u, v)});
                    }
                    activeSince.erase(it);
                }
            } else {
                queries[t] = {u, v};
            }
        }

        for (const auto& [key, start] : activeSince) {
            int lo = static_cast<int>(key >> 32);
            int hi = static_cast<int>(key & 0xffffffffu);
            addInterval(addInterval, 1, 0, q - 1, start, q - 1, {lo, hi});
        }

        int n = static_cast<int>(idMap.size());
        std::vector<int> parent(n);
        std::vector<int> compSize(n, 1);
        std::iota(parent.begin(), parent.end(), 0);
        std::vector<std::pair<int, int>> history;
        std::vector<bool> answers;

        auto find = [&](int x) {
            while (parent[x] != x) {
                x = parent[x];
            }

            return x;
        };

        auto unite = [&](int u, int v) {
            int ru = find(u);
            int rv = find(v);
            if (ru == rv) {
                return;
            }
            if (compSize[ru] < compSize[rv]) {
                std::swap(ru, rv);
            }
            parent[rv] = ru;
            compSize[ru] += compSize[rv];
            history.emplace_back(rv, ru);
        };

        auto rollback = [&](size_t checkpoint) {
            while (history.size() > checkpoint) {
                auto [child, root] = history.back();
                history.pop_back();
                parent[child] = child;
                compSize[root] -= compSize[child];
            }
        };

        auto dfs = [&](auto&& self, int node, int l, int r) -> void {
            size_t checkpoint = history.size();

            for (auto [u, v] : tree[node]) {
                unite(u, v);
            }

            if (l == r) {
                if (queries[l].first != -1) {
                    answers.push_back(find(queries[l].first) == find(queries[l].second));
                }
            } else {
                int mid = l + (r - l) / 2;
                self(self, node * 2, l, mid);
                self(self, node * 2 + 1, mid + 1, r);
            }

            rollback(checkpoint);
        };

        dfs(dfs, 1, 0, q - 1);
        return answers;
    }
};
```

```python
def process_social_network(ops: list[tuple[str, str, str]]) -> list[bool]:
    q = len(ops)
    if q == 0:
        return []

    id_map: dict[str, int] = {}

    def get_id(name: str) -> int:
        if name not in id_map:
            id_map[name] = len(id_map)

        return id_map[name]

    tree: list[list[tuple[int, int]]] = [[] for _ in range(4 * q)]
    queries: list[tuple[int, int] | None] = [None] * q
    active_since: dict[tuple[int, int], int] = {}

    def add_interval(node: int, l: int, r: int, ql: int, qr: int, edge: tuple[int, int]) -> None:
        if ql > r or qr < l:
            return
        if ql <= l and r <= qr:
            tree[node].append(edge)
            return
        mid = (l + r) // 2
        add_interval(node * 2, l, mid, ql, qr, edge)
        add_interval(node * 2 + 1, mid + 1, r, ql, qr, edge)

    for t, (op_type, a, b) in enumerate(ops):
        u, v = get_id(a), get_id(b)
        edge = (u, v) if u < v else (v, u)

        if op_type == "friend":
            active_since.setdefault(edge, t)
        elif op_type == "unfriend":
            start = active_since.pop(edge, None)
            if start is not None and start <= t - 1:
                add_interval(1, 0, q - 1, start, t - 1, edge)
        else:
            queries[t] = (u, v)

    for edge, start in active_since.items():
        add_interval(1, 0, q - 1, start, q - 1, edge)

    n = len(id_map)
    parent = list(range(n))
    size = [1] * n
    history: list[tuple[int, int]] = []
    answers: list[bool] = []

    def find(x: int) -> int:
        while parent[x] != x:
            x = parent[x]

        return x

    def union(u: int, v: int) -> None:
        ru, rv = find(u), find(v)
        if ru == rv:
            return
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]
        history.append((rv, ru))

    def rollback(checkpoint: int) -> None:
        while len(history) > checkpoint:
            child, root = history.pop()
            parent[child] = child
            size[root] -= size[child]

    def dfs(node: int, l: int, r: int) -> None:
        checkpoint = len(history)

        for u, v in tree[node]:
            union(u, v)

        if l == r:
            query = queries[l]
            if query is not None:
                answers.append(find(query[0]) == find(query[1]))
        else:
            mid = (l + r) // 2
            dfs(node * 2, l, mid)
            dfs(node * 2 + 1, mid + 1, r)

        rollback(checkpoint)

    dfs(1, 0, q - 1)
    return answers
```

```rust
use std::collections::HashMap;

pub enum SocialOp<'a> {
    Friend(&'a str, &'a str),
    Unfriend(&'a str, &'a str),
    Connected(&'a str, &'a str),
}

struct RollbackDsu {
    parent: Vec<usize>,
    size: Vec<usize>,
    history: Vec<(usize, usize)>,
}

impl RollbackDsu {
    fn new(n: usize) -> Self {
        Self {
            parent: (0..n).collect(),
            size: vec![1; n],
            history: Vec::new(),
        }
    }

    fn find(&self, mut x: usize) -> usize {
        while self.parent[x] != x {
            x = self.parent[x];
        }

        x
    }

    fn union(&mut self, u: usize, v: usize) {
        let mut ru = self.find(u);
        let mut rv = self.find(v);
        if ru == rv {
            return;
        }
        if self.size[ru] < self.size[rv] {
            std::mem::swap(&mut ru, &mut rv);
        }
        self.parent[rv] = ru;
        self.size[ru] += self.size[rv];
        self.history.push((rv, ru));
    }

    fn checkpoint(&self) -> usize {
        self.history.len()
    }

    fn rollback(&mut self, checkpoint: usize) {
        while self.history.len() > checkpoint {
            let Some((child, root)) = self.history.pop() else {
                break;
            };
            self.parent[child] = child;
            self.size[root] -= self.size[child];
        }
    }
}

fn add_interval(
    tree: &mut [Vec<(usize, usize)>],
    node: usize,
    l: usize,
    r: usize,
    ql: usize,
    qr: usize,
    edge: (usize, usize),
) {
    if ql > r || qr < l {
        return;
    }
    if ql <= l && r <= qr {
        tree[node].push(edge);
        return;
    }
    let mid = l + (r - l) / 2;
    add_interval(tree, node * 2, l, mid, ql, qr, edge);
    add_interval(tree, node * 2 + 1, mid + 1, r, ql, qr, edge);
}

fn dfs(
    tree: &[Vec<(usize, usize)>],
    queries: &[Option<(usize, usize)>],
    dsu: &mut RollbackDsu,
    answers: &mut Vec<bool>,
    node: usize,
    l: usize,
    r: usize,
) {
    let checkpoint = dsu.checkpoint();

    for &(u, v) in &tree[node] {
        dsu.union(u, v);
    }

    if l == r {
        if let Some((u, v)) = queries[l] {
            answers.push(dsu.find(u) == dsu.find(v));
        }
    } else {
        let mid = l + (r - l) / 2;
        dfs(tree, queries, dsu, answers, node * 2, l, mid);
        dfs(tree, queries, dsu, answers, node * 2 + 1, mid + 1, r);
    }

    dsu.rollback(checkpoint);
}

pub fn process_social_network(ops: &[SocialOp<'_>]) -> Vec<bool> {
    let q = ops.len();
    if q == 0 {
        return Vec::new();
    }

    let mut id_lookup: HashMap<String, usize> = HashMap::new();
    let mut active_since: HashMap<(usize, usize), usize> = HashMap::new();
    let mut tree: Vec<Vec<(usize, usize)>> = vec![Vec::new(); 4 * q];
    let mut queries: Vec<Option<(usize, usize)>> = vec![None; q];

    for (t, op) in ops.iter().enumerate() {
        let (a, b) = match *op {
            SocialOp::Friend(a, b) | SocialOp::Unfriend(a, b) | SocialOp::Connected(a, b) => (a, b),
        };

        let next_u = id_lookup.len();
        let u = *id_lookup.entry(a.to_string()).or_insert(next_u);
        let next_v = id_lookup.len();
        let v = *id_lookup.entry(b.to_string()).or_insert(next_v);
        let edge = if u < v { (u, v) } else { (v, u) };

        match *op {
            SocialOp::Friend(_, _) => {
                active_since.entry(edge).or_insert(t);
            }
            SocialOp::Unfriend(_, _) => {
                if let Some(start) = active_since.remove(&edge) && start < t {
                    add_interval(&mut tree, 1, 0, q - 1, start, t - 1, edge);
                }
            }
            SocialOp::Connected(_, _) => {
                queries[t] = Some((u, v));
            }
        }
    }

    for (edge, start) in active_since {
        add_interval(&mut tree, 1, 0, q - 1, start, q - 1, edge);
    }

    let mut dsu = RollbackDsu::new(id_lookup.len());
    let mut answers = Vec::new();
    dfs(&tree, &queries, &mut dsu, &mut answers, 1, 0, q - 1);
    answers
}
```

## Dry Run

**Input:** `friend(A,B), friend(B,C), connected(A,C), unfriend(B,C), connected(A,C), friend(A,C), connected(A,C)` ($t = 0 \dots 6$).

```
Intervals: (A,B) -> [0,6], (B,C) -> [1,2], (A,C) -> [5,6]
DFS enters [0,6]: union(A,B)              | history=[(B,A)]
  enters [0,3] -> [1,2]: union(B,C)       | history=[(B,A), (C,A)]
    leaf t=2: find(A)==find(C) -> true
  exits  [1,2]: rollback(C,A)             | history=[(B,A)]
  enters [4,6]:
    leaf t=4: find(A)==find(C) -> false
    node [5,6]: union(A,C)                | history=[(B,A), (C,A)]
      leaf t=6: find(A)==find(C) -> true
    exits [5,6]: rollback(C,A)            | history=[(B,A)]
exits [0,6]: rollback(B,A)                | history=[]
return [true, false, true]
```

## Complexity

**Time.** Let $Q$ be the total number of operations and $N \le 2Q$ be the number of distinct users. Each edge interval is placed on at most $O(\log Q)$ segment-tree nodes, producing $O(Q \log Q)$ total `union` and `rollback` calls during the DFS. Each `union` or `find` in the rollback DSU takes $O(\log N)$ worst-case time:

$$
T(Q, N) = O(Q \log Q \log N)
$$

**Space.** The segment tree stores $O(Q \log Q)$ edge references, and the rollback DSU arrays and history stack use $O(N)$ space:

$$
S(Q, N) = O(Q \log Q + N)
$$

## Variants and Follow-Ups

- **Dynamic Connectivity** ([dynamic-connectivity.md](dynamic-connectivity.md)): covers the general Union-Find dynamic connectivity framework when deletions are absent.
- **Online Dynamic Connectivity (Holm-de Lichtenberg-Thorup):** When queries must be answered strictly online without knowing future `unfriend` calls, a hierarchy of spanning forests with Euler tour trees answers updates and connectivity queries in $O(\log^2 N)$ amortized time.
- **The Earliest Moment Everyone Became Friends** ([the-earliest-moment-everyone-became-friends.md](the-earliest-moment-everyone-became-friends.md)): the add-only variant solved in $O(M \log M + M\,\alpha(N))$ time by sorting timestamps and counting remaining components.
