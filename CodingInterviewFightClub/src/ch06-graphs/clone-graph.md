# 6.2 Clone Graph

> **Source:** [`src/main/kotlin/graph/CloneGraph.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/CloneGraph.kt)
> **Pattern:** DFS + memo map · **Core page**

## The Problem

Given a reference to a node in a connected, undirected, simple graph (no self-loops and no repeated edges), return a **deep copy** of the entire graph. Each node stores a unique 1-indexed integer value (`val` in `1..V`) and a list of neighbor references. The returned graph must allocate new node instances with identical values and adjacency structure, sharing no node references with the original graph. If the input reference is `null` (an empty graph with `0` vertices), return `null`.

- Constraints: $0 \le V \le 100$; $1 \le \text{Node.val} \le 100$ with distinct values; the graph is connected, undirected, and simple.

## Examples

```
Input:  adjList = [[2,4],[1,3],[2,4],[1,3]]
Output: [[2,4],[1,3],[2,4],[1,3]]
Explanation: Node 1 connects to nodes 2 and 4; node 2 connects to 1 and 3; node 3
             connects to 2 and 4; node 4 connects to 1 and 3. The deep copy allocates
             four new Node instances forming the same 4-cycle 1-2-3-4-1, with no
             shared object references (clone[i] != original[i] for all i).

Input:  adjList = [[]]
Output: [[]]
Explanation: The graph contains a single node (val = 1) with an empty neighbor list.
             The deep copy returns a newly allocated Node(1) whose neighbor list is
             empty and whose reference is distinct from the input node.
```

<figure>
<img src="../figures/ch06_clone_graph.svg" alt="Clone Graph diagram"/>
</figure>

## Intuition: Clone with a Memo Before Recursing

Consider the 4-cycle `1-2-3-4-1` from the example, where node `1` connects to `2` and `4`, and node `2` connects back to `1` and `3`. Starting a deep copy at node `1` creates `clone1` and follows the edge to `2`; when cloning `2`, its neighbor list points straight back to `1`. Without a record that `1` already has a mirror node `clone1`, the traversal bounces `1 -> 2 -> 1 -> 2` indefinitely or allocates endless duplicate copies of node `1`.

More generally, a recursive tree-copying procedure fails immediately on an undirected graph because every undirected edge between two adjacent vertices `u` and `v` (`u <-> v`) forms a 2-cycle. Without cycle tracking, traversing `u -> v -> u -> ...` causes unbounded recursion and stack overflow, or allocates infinitely many duplicate instances of the same vertex. Replacing the map with a plain boolean `visited` set also falls short: when DFS encounters a back-edge to an already-visited vertex, the algorithm still needs a reference to that vertex's previously allocated mirror node in order to wire the cloned adjacency list.

A hash map `original -> clone` establishes a structural bijection between the original graph and its deep copy while serving two roles simultaneously:

1. **Memoization:** When `map[original]` already exists, return the existing clone rather than allocating a duplicate.
2. **Visited tracking:** Any node present in the map has already been discovered and requires no further recursion.

The central invariant is registration order: **insert `(original, clone)` into the map before recursing into `original.neighbors`**. Maintaining this pre-recursion invariant guarantees that every vertex currently active on the call stack or already completed has a unique mirror instance retrievable in $O(1)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

The `original -> clone` hash map acts simultaneously as a visited set and an allocation cache. For a graph with $V$ vertices and $E$ undirected edges, registering each mirror node before descending into its neighbors ensures that every back-edge and cross-edge resolves to the unique clone in $O(1)$ time, preserving graph isomorphism in a single $O(V + E)$ traversal.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Inserting `map[original] = clone` *after* recursing into neighbors breaks cycle termination. On a single undirected edge `1 <-> 2`, cloning `1` recurses into `2`, which immediately follows the reverse edge back to `1` before `1` is present in `map`, causing infinite recursion and stack overflow. Guard `node == null` at function entry so empty graphs return `null` cleanly.

</div>

Tracing the 4-cycle `1-2-3-4-1` (`1:[2,4]`, `2:[1,3]`, `3:[2,4]`, `4:[1,3]`) shows how pre-recursion registration resolves every back-edge without re-entering a vertex:

| Step | Recursive Call | Map Lookup | Action Taken | `map` Keys | Cloned Neighbors Wired |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `cloneGraph(1)` | Miss | Allocate `clone1`, register `1 -> clone1` | `{1}` | `clone1: []` |
| 2 | `cloneGraph(2)` | Miss | Allocate `clone2`, register `2 -> clone2` | `{1, 2}` | `clone2: []` |
| 3 | `cloneGraph(1)` (from `2`) | Hit | Return `clone1` (back-edge stopped) | `{1, 2}` | `clone2: [clone1]` |
| 4 | `cloneGraph(3)` (from `2`) | Miss | Allocate `clone3`, register `3 -> clone3` | `{1, 2, 3}` | `clone3: []` |
| 5 | `cloneGraph(2)` (from `3`) | Hit | Return `clone2` (back-edge stopped) | `{1, 2, 3}` | `clone3: [clone2]` |
| 6 | `cloneGraph(4)` (from `3`) | Miss | Allocate `clone4`, register `4 -> clone4` | `{1, 2, 3, 4}` | `clone4: []` |
| 7 | `cloneGraph(1)`, `cloneGraph(3)` (from `4`) | Hit, Hit | Return `clone1`, `clone3`; `clone4` completes | `{1, 2, 3, 4}` | `clone4: [clone1, clone3]` |
| 8 | Unwind `3 -> 2 -> 1`, then `cloneGraph(4)` (from `1`) | Hit | Wire `clone4` into `clone3`, `clone3` into `clone2`, `clone2` and `clone4` into `clone1` | `{1, 2, 3, 4}` | All four adjacency lists complete |

**Choice of DFS over BFS:** Breadth-first search with the same `original -> clone` map achieves identical asymptotic complexity. Recursive DFS aligns directly with the inductive structure of deep copying: allocate the current node, record it, and recursively populate its neighbor list.

## Approach 1: Recursive DFS with a Clone Map (Optimal)

```kotlin
data class Node(val `val`: Int, val neighbors: MutableList<Node?> = mutableListOf())

class CloneGraph {
    val map = mutableMapOf<Node, Node>()          // original -> clone (memo + visited)

    /**
     * @param node an original graph node (any node of the graph)
     * @return     the deep copy of the graph
     */
    fun cloneGraph(node: Node?): Node? {
        if (node == null) return null
        map[node]?.let { return it }              // already cloned -> hand back the clone

        val clonedNode = Node(node.`val`).also { map[node] = it }   // register FIRST
        node.neighbors.forEach { clonedNode.neighbors.add(cloneGraph(it)) }

        return clonedNode
    }
}
```

```java
import java.util.*;

public class CloneGraph {
    private Map<Node, Node> map = new HashMap<>();

    /**
     * @param node an original graph node (any node of the graph)
     * @return     the deep copy of the graph
     */
    public Node cloneGraph(Node node) {
        if (node == null) return null;
        if (map.containsKey(node)) return map.get(node);

        Node clone = new Node(node.val);          // register before recursing (breaks cycles)
        map.put(node, clone);

        for (Node neighbor : node.neighbors) {
            clone.neighbors.add(cloneGraph(neighbor));
        }

        return clone;
    }

    static class Node {
        public int val;
        public List<Node> neighbors = new ArrayList<>();
        public Node(int val) { this.val = val; }
    }
}
```

```cpp
#include <unordered_map>
#include <vector>

class CloneGraph {
    std::unordered_map<Node*, Node*> map;

    /**
     * @param node an original graph node (any node of the graph)
     * @return     the deep copy of the graph
     */
    Node* cloneGraph(Node* node) {
        if (node == nullptr) return nullptr;
        if (map.count(node)) return map[node];

        Node* clone = new Node(node->val);        // register before recursing (breaks cycles)
        map[node] = clone;

        for (Node* neighbor : node->neighbors) {
            clone->neighbors.push_back(cloneGraph(neighbor));
        }

        return clone;
    }
};
```

```python
def clone_graph(node: Node | None) -> Node | None:
    """
    @param node: an original graph node (any node of the graph)
    @return:     the deep copy of the graph
    """
    clones: dict[Node, Node] = {}

    def dfs(original: Node | None) -> Node | None:
        if original is None:
            return None
        if original in clones:
            return clones[original]               # already cloned -> return existing clone

        clone = Node(original.val)
        clones[original] = clone                  # register before recursing (breaks cycles)
        clone.neighbors = [dfs(n) for n in original.neighbors]
        return clone

    return dfs(node)
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    val: i32,
    neighbors: Vec<NodeIndex>,
}

struct GraphArena {
    nodes: Vec<Node>,
}

impl GraphArena {
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32) -> NodeIndex {
        let index = self.nodes.len();
        self.nodes.push(Node {
            val,
            neighbors: Vec::new(),
        });
        index
    }

    /// Deep-copies the connected component reachable from `start` into a new arena.
    fn clone_from(&self, start: Option<NodeIndex>) -> (Self, Option<NodeIndex>) {
        let Some(root) = start else {
            return (Self::new(), None);
        };

        let mut target = Self::new();
        let mut clones: HashMap<NodeIndex, NodeIndex> = HashMap::new();
        let cloned_root = self.dfs_clone(root, &mut target, &mut clones);
        (target, Some(cloned_root))
    }

    fn dfs_clone(
        &self,
        original: NodeIndex,
        target: &mut Self,
        clones: &mut HashMap<NodeIndex, NodeIndex>,
    ) -> NodeIndex {
        if let Some(&cloned_idx) = clones.get(&original) {
            return cloned_idx;
        }

        // Register before recursing to break cycles.
        let cloned_idx = target.alloc(self.nodes[original].val);
        clones.insert(original, cloned_idx);

        for &neighbor in &self.nodes[original].neighbors {
            let cloned_neighbor = self.dfs_clone(neighbor, target, clones);
            target.nodes[cloned_idx].neighbors.push(cloned_neighbor);
        }

        cloned_idx
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

impl Solution {
    /// @param node an original graph node (any node of the graph)
    /// @return     the deep copy of the graph
    pub fn clone_graph(node: Option<Rc<RefCell<Node>>>) -> Option<Rc<RefCell<Node>>> {
        let mut clones: HashMap<*const RefCell<Node>, Rc<RefCell<Node>>> = HashMap::new();

        fn dfs(
            node: Option<Rc<RefCell<Node>>>,
            clones: &mut HashMap<*const RefCell<Node>, Rc<RefCell<Node>>>,
        ) -> Option<Rc<RefCell<Node>>> {
            let original = node?;
            let raw = Rc::as_ptr(&original);
            if let Some(clone) = clones.get(&raw) {
                return Some(clone.clone());
            }

            let clone = Rc::new(RefCell::new(Node::new(original.borrow().val)));
            clones.insert(raw, clone.clone());    // register before recursing (breaks cycles)

            let neighbors = original.borrow().neighbors.clone();

            for neighbor in neighbors {
                if let Some(cloned_neighbor) = dfs(neighbor, clones) {
                    clone.borrow_mut().neighbors.push(cloned_neighbor);
                }
            }
            Some(clone)
        }

        dfs(node, &mut clones)
    }
}
```

> **Rust note:** In the LeetCode signature, the map is keyed by raw pointer (`Rc::as_ptr`) because `Node` does not implement `Hash` or `Eq`. The pointer provides a stable identity for the duration of the traversal because the original nodes outlive the map. The arena formulation eliminates `Rc<RefCell<Node>>` entirely by indexing into a contiguous `Vec<Node>`.

## Dry Run

**Input:** the 4-cycle `1-2-3-4-1` (adjacency: `1:[2,4]`, `2:[1,3]`, `3:[2,4]`, `4:[1,3]`).

```
cloneGraph(1):  map={}
  not in map -> create clone1, register: map={1:clone1}
  neighbor 2: cloneGraph(2)
    create clone2, register: map={1:clone1, 2:clone2}
    neighbor 1: cloneGraph(1) -> map hit; return clone1    (back-edge, no recursion)
    neighbor 3: cloneGraph(3)
      create clone3, register
      neighbor 2 -> map hit; return clone2
      neighbor 4 -> cloneGraph(4)
        create clone4, register
        neighbor 1 -> map hit; return clone1
        neighbor 3 -> map hit; return clone3
      -> clone4 complete
    -> clone3 complete: neighbors [clone2, clone4]
  -> clone2 complete: neighbors [clone1, clone3]
  neighbor 4: cloneGraph(4) -> map hit; return clone4
-> clone1 complete: neighbors [clone2, clone4]  (matches original structure)
```

Every back-edge resolves through the map in $O(1)$ time, and the maximum recursion depth equals the DFS depth of the graph (at most $V$).

## Complexity

**Time.** Let $V$ be the number of vertices and $E$ be the number of undirected edges in the connected graph. Each vertex is cloned once, and each undirected edge is traversed twice (once from each endpoint):

$$
T(V, E) = O(V + E)
$$

In the algorithm, each vertex triggers one `Node` allocation and one `map` insertion, while each undirected edge triggers two $O(1)$ `map` lookups to wire neighbor references from both endpoints.

**Space.** The hash map stores $V$ entries, and the recursion stack holds at most $V$ active frames:

$$
S(V, E) = O(V)
$$

In memory, `map` holds one `(original, clone)` pair per vertex, and the call stack reaches depth at most $V$ when the graph forms a single chain.

## Variants and Follow-Ups

- **BFS formulation:** Uses the same `original -> clone` map with a queue in place of recursion. Each dequeued vertex iterates over its neighbors, allocating and registering any unseen neighbor before enqueuing it. The asymptotic complexity is identical, and registering before enqueuing serves the same cycle-breaking invariant.
- **Copy List With Random Pointer** ([`src/main/kotlin/linkedlist/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/linkedlist/)): Applies the same `original -> copy` memoization pattern to a linked list augmented with arbitrary random pointers.
- **Grid flood fill:** Performs DFS or BFS on an implicit grid graph where in-place cell mutation replaces the external visited map.
- **Follow-up analysis:** *What fails if registration occurs after recursing into neighbors?* On a 2-cycle `1 <-> 2`, cloning `1` recurses to `2`, which follows the edge back to `1`. Because `1` has not yet been inserted into the map, the call recurses into `1` again, leading to unbounded recursion and stack overflow.
