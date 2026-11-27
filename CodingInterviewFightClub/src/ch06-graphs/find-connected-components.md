# Find Connected Components

> **Source:** [`src/main/kotlin/graph/components/FindConnectedComponents.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/components/FindConnectedComponents.kt)
> **Pattern:** graph traversal (DFS and BFS) component partitioning · **Core page**

## The Problem

Given an undirected graph $G = (V, E)$ represented as a generic adjacency list `Map<T, List<T>>`, partition the vertex set $V$ into its maximal connected components. Every vertex in $V$ appears as a key in `adjacencyList` (with isolated vertices mapping to an empty list `[]`), and every undirected edge $\{u, v\}$ is stored symmetrically in both `adjacencyList[u]` and `adjacencyList[v]`. Two vertices $u, v \in V$ belong to the same component if and only if there exists a path between $u$ and $v$ in $G$. Return a list of vertex sets, one per connected component, in any order; if `adjacencyList` is empty, return an empty list `[]`.

- Constraints: $0 \le |V| \le 10^5$; $0 \le |E| \le 2 \cdot 10^5$; vertices have generic hashable type `T`.

## Examples

```
Input:  adjacencyList = {
          "A": ["B"], "B": ["A", "C"], "C": ["B"],
          "D": ["E"], "E": ["D"],
          "F": []
        }
Output: [{"A", "B", "C"}, {"D", "E"}, {"F"}]
Explanation: Starting from "A" traverses edge A-B and B-C to form {"A", "B", "C"}.
             Starting from "D" traverses edge D-E to form {"D", "E"}. Vertex "F" has
             no incident edges and forms the singleton component {"F"}.

Input:  adjacencyList = {
          1: [2, 4], 2: [1, 3], 3: [2, 4], 4: [1, 3]
        }
Output: [{1, 2, 3, 4}]
Explanation: Starting at vertex 1 visits neighbors 2 and 4, and from 2 visits 3,
             reaching all four vertices in a single traversal. Because the graph is a
             connected 4-cycle, all vertices form one connected component.
```

<figure>
<img src="../figures/ch06_find_connected_components.svg" alt="Find Connected Components diagram"/>
</figure>

## Intuition: Sweeping Every Unvisited Vertex into Its Equivalence Class

Consider the graph with edges `A-B`, `B-C`, `D-E`, and isolated vertex `F`. Sweeping the key list in order starts at `A` (unvisited) and runs a traversal that discovers `A`, `B`, and `C`, forming the first component `{"A", "B", "C"}`. Next, the sweep skips `B` and `C` because both are already in `visited`. At `D` (unvisited), a second traversal collects `{"D", "E"}`. Finally, `E` is skipped and `F` produces `{"F"}`. Every vertex is added to `visited` once and assigned to exactly one component.

### Why Baseline Approaches Fail

Testing reachability between every pair of vertices $(u, v)$ by running a separate search per pair requires $\binom{|V|}{2}$ traversals, costing $O(|V|^2 (|V| + |E|))$ time. Even computing transitive closure via matrix multiplication or Floyd-Warshall takes $O(|V|^3)$ time and $O(|V|^2)$ memory, which is infeasible when $|V| = 10^5$.

### Structural Invariant

Reachability in an undirected graph is an equivalence relation on $V$: it is reflexive ($u \sim u$), symmetric ($u \sim v \implies v \sim u$), and transitive ($u \sim v \land v \sim w \implies u \sim w$). Its equivalence classes are precisely the connected components of $G$.

Both depth-first search (DFS) and breadth-first search (BFS) preserve the invariant that whenever a search starts at an unvisited vertex $s$, it visits every vertex $v$ such that $s \sim v$ and no vertex outside the equivalence class $[s]$. Because the outer loop skips any vertex already in `visited`, each equivalence class is enumerated once and the output sets form an exact partition of $V$.

<div class="callout keyidea">
<span class="label">Key idea</span>

DFS and BFS compute the exact same partition of an undirected graph in $O(|V| + |E|)$ time. Prefer iterative BFS (or iterative DFS with an explicit stack) on deep path-like graphs to avoid call-stack overflow.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

If an edge `(u, v)` appears in `adjacencyList[u]` without `v` appearing as a top-level key in `adjacencyList`, an undirected representation is asymmetric and component membership can depend on traversal order. Ensure every undirected edge is stored symmetrically in both `adjacencyList[u]` and `adjacencyList[v]`.

</div>

### Intermediate State Progression

Tracing `A-B-C`, `D-E`, `F`:

| Outer Loop Key | Already Visited? | Traversal Order (BFS) | Emitted Component | `visited` Size |
|---|---|---|---|---|
| `A` | No | `A -> B -> C` | `{"A", "B", "C"}` | `3` |
| `B` | Yes | Skipped | None | `3` |
| `C` | Yes | Skipped | None | `3` |
| `D` | No | `D -> E` | `{"D", "E"}` | `5` |
| `E` | Yes | Skipped | None | `5` |
| `F` | No | `F` | `{"F"}` | `6` |

## Approach 1: Pairwise Reachability Matrix ($O(|V|^2 (|V| + |E|))$)

Run a reachability check for each vertex pair $(u, v)$ and group mutually reachable vertices. This approach avoids sharing a global `visited` set across vertices and wastes quadratic-to-cubic time recomputing identical connected regions.

## Approach 2: Global-Visited DFS and BFS Partitioning (Reference Implementation, Optimal)

```kotlin
data class Graph<T> (val adjacencyList: Map<T, List<T>>)

fun <T> Graph<T>.findConnectedComponentsDfs(): List<Set<T>> {
    val visited = mutableSetOf<T>()
    val components = mutableListOf<Set<T>>()

    fun dfs(node: T, component: MutableSet<T>) {
        visited.add(node).also { it -> component.add(node) }
        adjacencyList[node]?.forEach {
            if (!visited.contains(it))
                dfs(it, component)
        }
    }

    for (node in adjacencyList.keys) {
        if (!visited.contains(node))
            components.add(buildSet{ dfs(node, this)})
    }

    return components
}

fun <T> Graph<T>.findConnectedComponents(): List<Set<T>> {
    val visited = mutableSetOf<T>()
    val components = mutableListOf<Set<T>>()

    fun bfs(start: T, component: MutableSet<T>) {
        val queue = ArrayDeque<T>().apply { add(start) }
        while (queue.isNotEmpty()) {
            val node = queue.removeFirst()
            if (visited.add(node)) {
                component.add(node)
                adjacencyList[node]?.forEach { neighbor ->
                    if (neighbor !in visited) queue.add(neighbor)
                }
            }
        }
    }

    for (node in adjacencyList.keys) {
        if (node !in visited) {
            components.add(buildSet { bfs(node, this) })
        }
    }

    return components
}
```

```java
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import java.util.Set;

public class FindConnectedComponents {
    public <T> List<Set<T>> findConnectedComponents(Map<T, List<T>> adjacencyList) {
        Set<T> visited = new HashSet<>();
        List<Set<T>> components = new ArrayList<>();

        for (T start : adjacencyList.keySet()) {
            if (!visited.add(start)) {
                continue;
            }

            Set<T> component = new HashSet<>();
            Queue<T> queue = new ArrayDeque<>();
            queue.offer(start);

            while (!queue.isEmpty()) {
                T node = queue.poll();
                component.add(node);

                for (T neighbor : adjacencyList.getOrDefault(node, Collections.emptyList())) {
                    if (visited.add(neighbor)) {
                        queue.offer(neighbor);
                    }
                }
            }

            components.add(component);
        }

        return components;
    }
}
```

```cpp
#include <queue>
#include <unordered_map>
#include <unordered_set>
#include <vector>

template <typename T>
std::vector<std::unordered_set<T>> findConnectedComponents(
    const std::unordered_map<T, std::vector<T>>& adjacencyList
) {
    std::unordered_set<T> visited;
    std::vector<std::unordered_set<T>> components;

    for (const auto& [start, _] : adjacencyList) {
        if (visited.count(start)) {
            continue;
        }

        std::unordered_set<T> component;
        std::queue<T> q;
        visited.insert(start);
        q.push(start);

        while (!q.empty()) {
            T node = q.front();
            q.pop();
            component.insert(node);

            auto it = adjacencyList.find(node);
            if (it == adjacencyList.end()) {
                continue;
            }

            for (const T& neighbor : it->second) {
                if (visited.insert(neighbor).second) {
                    q.push(neighbor);
                }
            }
        }

        components.push_back(std::move(component));
    }

    return components;
}
```

```python
from collections import deque
from typing import TypeVar

T = TypeVar("T")

def find_connected_components(adjacency_list: dict[T, list[T]]) -> list[set[T]]:
    visited: set[T] = set()
    components: list[set[T]] = []

    for start in adjacency_list:
        if start in visited:
            continue

        visited.add(start)
        component: set[T] = set()
        queue: deque[T] = deque([start])

        while queue:
            node = queue.popleft()
            component.add(node)

            for neighbor in adjacency_list.get(node, ()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

        components.append(component)

    return components
```

```rust
use std::collections::{HashMap, HashSet, VecDeque};
use std::hash::Hash;

pub fn find_connected_components<T: Eq + Hash + Clone>(
    adjacency_list: &HashMap<T, Vec<T>>,
) -> Vec<HashSet<T>> {
    let mut visited = HashSet::new();
    let mut components = Vec::new();

    for start in adjacency_list.keys() {
        if !visited.insert(start.clone()) {
            continue;
        }

        let mut component = HashSet::new();
        let mut queue = VecDeque::new();
        queue.push_back(start.clone());

        while let Some(node) = queue.pop_front() {
            if let Some(neighbors) = adjacency_list.get(&node) {
                for neighbor in neighbors {
                    if visited.insert(neighbor.clone()) {
                        queue.push_back(neighbor.clone());
                    }
                }
            }
            component.insert(node);
        }

        components.push(component);
    }

    components
}
```

## Dry Run

**Input:** `adjacencyList = {A:[B], B:[A,C], C:[B], D:[E], E:[D], F:[]}`.

```
start=A: visited={A}, q=[A]
  pop A -> add B -> q=[B], visited={A,B}
  pop B -> add C -> q=[C], visited={A,B,C}
  pop C -> none  -> emit {A,B,C}
start=B, C: already in visited -> skip
start=D: visited={A,B,C,D}, q=[D]
  pop D -> add E -> q=[E], visited={A,B,C,D,E}
  pop E -> none  -> emit {D,E}
start=E: already in visited -> skip
start=F: visited={A,B,C,D,E,F}, q=[F]
  pop F -> none  -> emit {F}
return [{A,B,C}, {D,E}, {F}]
```

## Complexity

**Time.** Let $V = |V|$ and $E = |E|$. Each vertex is inserted into `visited` once and dequeued once; each undirected edge $(u, v)$ is scanned twice (once from $u$ and once from $v$):

$$
T(V, E) = O(V + E)
$$

**Space.** The `visited` set, output component sets, and traversal queue (or recursion stack for DFS) each hold at most $V$ vertices:

$$
S(V) = O(V)
$$

## Variants and Follow-Ups

- **Strongly Connected Components** ([strongly-connected-components.md](strongly-connected-components.md)): generalizes connected components to directed graphs using Kosaraju's or Tarjan's two-pass / low-link algorithms.
- **Disjoint Set Union (Union-Find):** When the input arrives as an edge stream rather than an adjacency list, Union-Find maintains components dynamically in $O((V + E)\,\alpha(V))$ time without building an adjacency list.
- **Accounts Merge** ([accounts-merge.md](accounts-merge.md)): applies connected-component partitioning to merge equivalence classes of user emails.
