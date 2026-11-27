# 5.12 All Nodes Distance K In Binary Tree

> **Source:** [`src/main/kotlin/tree/AllNodesDistanceKinBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/AllNodesDistanceKinBinaryTree.kt)
> **Pattern:** Parent map with three-direction depth-first search · **Core page**

## The Problem

Given the `root` of a binary tree, a reference to a `target` node in that tree, and a non-negative integer `k`, return an array of the values of all nodes located at edge distance `k` from `target`. The distance between two nodes is the number of edges on the unique simple path connecting them, moving downward to children or upward to parents. The returned values may appear in any order.

- Constraints: $1 \le n \le 500$, where $n$ is the number of nodes; $0 \le \text{node.val} \le 500$; all node values are unique; `target` exists in the tree; $0 \le k \le 1000$.

## Examples

```
Example 1:
Input:  root = [3, 5, 1, 6, 2, 0, 8, null, null, 7, 4], target = 5, k = 2
Output: [7, 4, 1]
Explanation:
- Downward from 5: 5 -> 2 -> 7 (2 edges) and 5 -> 2 -> 4 (2 edges).
- Upward from 5: 5 -> 3 -> 1 (2 edges).
- Nodes at distance 1 (6, 2, 3) and distance 3 (0, 8) are excluded, leaving [7, 4, 1].

Example 2:
Input:  root = [1, 2, 3, null, 4], target = 2, k = 2
Output: [3]
Explanation:
- Node 2 has right child 4 (distance 1) and parent 1 (distance 1).
- Stepping one more edge from parent 1 reaches right child 3 at distance 2 (2 -> 1 -> 3).
- No descendant of 2 lies at distance 2, so the only node at distance 2 is [3].
```

<figure>
<img src="../figures/ch05_all_nodes_distance_k.svg" alt="All Nodes Distance K In Binary Tree diagram"/>
</figure>

## Intuition: Converting the Tree to an Undirected Graph via a Parent Map

On the example tree `root = [3,5,1,6,2,0,8,null,null,7,4]` with `target = 5` and `k = 2`, taking two steps outward from node `5` reaches `7` and `4` downward (through right child `2`) and also reaches `1` upward (stepping up to parent `3` and then down to `3`'s right child `1`). A rooted binary tree exposes directed downward pointers (`left` and `right`) without upward links, so stepping from `5` to `3` is impossible unless each node also records its parent.

Let $n$ denote the number of nodes in the tree and $k$ denote the target edge distance. Because `target` may reside anywhere inside the tree, nodes at distance $k$ can lie either inside the subtree rooted at `target` or outside it through one or more ancestors. A brute-force baseline that computes the lowest common ancestor and path length between `target` and every node $v$ via repeated tree scans requires $O(n^2)$ time. Materializing a full undirected adjacency list (`Map<TreeNode, List<TreeNode>>`) lowers the complexity to $O(n)$ time, but it duplicates every existing `left` and `right` reference in auxiliary neighbor lists, increasing memory overhead relative to storing a single parent pointer per node.

Viewing the tree as an undirected graph $T = (V, E)$ with vertex set $V$ and edge set $E$, every node $u \in V$ has at most three incident edges: `u.left`, `u.right`, and $\text{parent}(u)$ (with $\text{parent}(\text{root}) = \text{null}$). Because a tree has a unique simple path between any two vertices, the shortest-path distance $d(\text{target}, v)$ between `target` and any node $v$ equals the length of the unique acyclic path from `target` to $v$. Recording $\text{parent}(u)$ in one $O(n)$ depth-first pass turns the rooted tree into an implicit undirected graph of maximum degree $3$. A three-direction depth-first search (DFS) starting from `target` then explores `left`, `right`, and `parent` outward, decrementing the remaining distance budget `k` and collecting every node reached at remaining distance `0`:

<div class="callout keyidea">
<span class="label">Key idea</span>

Storing a single parent pointer per node transforms a directed rooted binary tree into an implicit undirected graph of maximum degree $3$ without constructing adjacency lists. A three-direction search (`left`, `right`, `parent`) from `target` with a `visited` set and a decrementing distance counter `k` visits each reachable vertex at most once and emits every node at exact graph distance $k$.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Introducing upward parent pointers turns every tree edge into a bidirectional $2$-cycle (`u -> parent(u) -> u`); omitting the `visited` set causes immediate infinite oscillation whenever $k \ge 2$. In the single-pass Kotlin formulation below, invoking `collectNodesAtDistanceK` as soon as `node == target` is safe because every ancestor of `target` already resides in `parentMap`, while descendants of sibling subtrees are reached strictly via `left` and `right` pointers and cannot step back into their already-visited parent. When $k = 0$, the base case records `target` immediately without expanding neighbors.

</div>

Tracing `collectNodesAtDistanceK(5, 2, {}, [])` on `root = [3,5,1,6,2,0,8,null,null,7,4]`, `target = 5`, `k = 2` illustrates how the search expands both downward into `target`'s subtree and upward through ancestor `3`:

| Step | Call `(node, k)` | Action | `visited` | `result` |
| --- | --- | --- | --- | --- |
| 1 | `(5, 2)` | Mark `5`; recurse on `left=6`, `right=2`, `parent=3` with `k=1` | `{5}` | `[]` |
| 2 | `(6, 1)` | Mark `6`; children are `null`, `parent=5` already visited | `{5, 6}` | `[]` |
| 3 | `(2, 1)` | Mark `2`; recurse on `left=7`, `right=4`, `parent=5` with `k=0` | `{5, 6, 2}` | `[]` |
| 4 | `(7, 0)` | Mark `7`; `k == 0`, record `7` | `{5, 6, 2, 7}` | `[7]` |
| 5 | `(4, 0)` | Mark `4`; `k == 0`, record `4` | `{5, 6, 2, 7, 4}` | `[7, 4]` |
| 6 | `(3, 1)` | Mark `3`; `left=5` visited, `parent=null`, recurse on `right=1` with `k=0` | `{5, 6, 2, 7, 4, 3}` | `[7, 4]` |
| 7 | `(1, 0)` | Mark `1`; `k == 0`, record `1` | `{5, 6, 2, 7, 4, 3, 1}` | `[7, 4, 1]` |

```kotlin
val parentMap = mutableMapOf<TreeNode, TreeNode?>()

fun dfs(node: TreeNode?, parent: TreeNode?) {
    if (node == null) return
    parentMap[node] = parent
    if (node == target) collectNodesAtDistanceK(node, k, mutableSetOf(), result)
    dfs(node.left, node)
    dfs(node.right, node)
}

fun collectNodesAtDistanceK(node: TreeNode?, k: Int, visited: MutableSet<TreeNode>, result: MutableList<Int>) {
    if (node == null || visited.contains(node)) return
    visited.add(node)
    when (k) {
        0 -> result.add(node.`val`)
        else -> {
            collectNodesAtDistanceK(node.left, k - 1, visited, result)
            collectNodesAtDistanceK(node.right, k - 1, visited, result)
            collectNodesAtDistanceK(parentMap[node], k - 1, visited, result)   // up!
        }
    }
}
```

**Why maintain a parent map?** Because `target` may reside below the root, reaching nodes outside its subtree requires traversing upward. Storing each node's parent in one linear pass enables bidirectional traversal without reconstructing a full adjacency list.

**Why maintain a `visited` set?** Once upward edges are introduced, the traversal can move up to a parent and back down into an already-explored subtree. Recording visited nodes prevents cycles, applying the same graph-traversal discipline described in [6.2](../ch06-graphs/clone-graph.md).

**Why decrement `k` at each recursive step?** The remaining distance counter serves as the depth-first analogue of the level boundary in [5.2](binary-tree-level-order-traversal.md). When `k == 0`, the current node is recorded; otherwise, the search expands to all three neighbors at distance `k - 1`.

## Approach 1: Full Adjacency List and Breadth-First Search

Constructing an explicit undirected adjacency list and executing breadth-first search (BFS) from `target` also solves the problem in $O(n)$ time and $O(n)$ space, but it allocates more auxiliary structure than storing a single parent pointer per node.

## Approach 2: Parent Map and Three-Direction DFS (Optimal)

```kotlin
class AllNodesDistanceKinBinaryTree {
    val parentMap = mutableMapOf<TreeNode, TreeNode?>()

    /**
     * @param root   tree root
     * @param target the center node
     * @param k      target distance
     * @return       values of nodes at distance k from target
     */
    fun distanceK(root: TreeNode?, target: TreeNode?, k: Int): List<Int> {
        val result = mutableListOf<Int>()

        fun dfs(node: TreeNode?, parent: TreeNode?) {
            if (node == null) return
            parentMap[node] = parent
            if (node == target) collectNodesAtDistanceK(node, k, mutableSetOf(), result)
            dfs(node.left, node)
            dfs(node.right, node)
        }

        dfs(root, null)
        return result
    }

    private fun collectNodesAtDistanceK(
        node: TreeNode?, k: Int, visited: MutableSet<TreeNode>, result: MutableList<Int>
    ) {
        if (node == null || visited.contains(node)) return
        visited.add(node)

        when (k) {
            0 -> result.add(node.`val`)
            else -> {
                collectNodesAtDistanceK(node.left, k - 1, visited, result)
                collectNodesAtDistanceK(node.right, k - 1, visited, result)
                collectNodesAtDistanceK(parentMap[node], k - 1, visited, result)
            }
        }
    }
}
```

```java
import java.util.*;

public class AllNodesDistanceK {
    private Map<TreeNode, TreeNode> parent = new HashMap<>();

    /**
     * @param root   tree root
     * @param target the center node
     * @param k      target distance
     * @return       values of nodes at distance k from target
     */
    public List<Integer> distanceK(TreeNode root, TreeNode target, int k) {
        buildParents(root, null);

        List<Integer> result = new ArrayList<>();
        collect(target, k, new HashSet<>(), result);
        return result;
    }

    private void buildParents(TreeNode node, TreeNode par) {
        if (node == null) return;
        parent.put(node, par);
        buildParents(node.left, node);
        buildParents(node.right, node);
    }

    private void collect(TreeNode node, int k, Set<TreeNode> visited, List<Integer> result) {
        if (node == null || visited.contains(node)) return;
        visited.add(node);

        if (k == 0) { result.add(node.val); return; }
        collect(node.left, k - 1, visited, result);
        collect(node.right, k - 1, visited, result);
        collect(parent.get(node), k - 1, visited, result);
    }
}
```

```cpp
#include <unordered_map>
#include <unordered_set>
#include <vector>

class AllNodesDistanceK {
    std::unordered_map<TreeNode*, TreeNode*> parent;

    void build(TreeNode* node, TreeNode* par) {
        if (!node) return;
        parent[node] = par;
        build(node->left, node);
        build(node->right, node);
    }

    void collect(TreeNode* node, int k, std::unordered_set<TreeNode*>& visited, std::vector<int>& result) {
        if (!node || visited.count(node)) return;
        visited.insert(node);

        if (k == 0) { result.push_back(node->val); return; }
        collect(node->left, k - 1, visited, result);
        collect(node->right, k - 1, visited, result);
        collect(parent[node], k - 1, visited, result);
    }

public:
    /**
     * @param root   tree root
     * @param target the center node
     * @param k      target distance
     * @return       values of nodes at distance k from target
     */
    std::vector<int> distanceK(TreeNode* root, TreeNode* target, int k) {
        build(root, nullptr);

        std::vector<int> result;
        std::unordered_set<TreeNode*> visited;
        collect(target, k, visited, result);
        return result;
    }
};
```

```python
def distance_k(root: Optional["TreeNode"], target: Optional["TreeNode"], k: int) -> list[int]:
    """
    @param root:   tree root
    @param target: the center node
    @param k:      target distance
    @return:       values of nodes at distance k from target
    """
    parent = {}

    def build(node, par):
        if not node:
            return
        parent[node] = par
        build(node.left, node)
        build(node.right, node)

    build(root, None)

    result = []

    def collect(node, depth, visited):
        if not node or node in visited:
            return
        visited.add(node)

        if depth == 0:
            result.append(node.val)
            return
        collect(node.left, depth - 1, visited)
        collect(node.right, depth - 1, visited)
        collect(parent.get(node), depth - 1, visited)

    collect(target, k, set())
    return result
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    /// Returns the values of all nodes at distance `k` from `target`.
    pub fn distance_k(&self, root: Option<NodeIndex>, target: NodeIndex, k: usize) -> Vec<i32> {
        let mut parent = vec![None; self.nodes.len()];
        self.build_parents(root, None, &mut parent);

        let mut visited = vec![false; self.nodes.len()];
        let mut result = Vec::new();
        self.collect(Some(target), k, &parent, &mut visited, &mut result);
        result
    }

    fn build_parents(
        &self,
        node: Option<NodeIndex>,
        par: Option<NodeIndex>,
        parent: &mut [Option<NodeIndex>],
    ) {
        let Some(idx) = node else { return };
        parent[idx] = par;
        self.build_parents(self.nodes[idx].left, Some(idx), parent);
        self.build_parents(self.nodes[idx].right, Some(idx), parent);
    }

    fn collect(
        &self,
        node: Option<NodeIndex>,
        depth: usize,
        parent: &[Option<NodeIndex>],
        visited: &mut [bool],
        result: &mut Vec<i32>,
    ) {
        let Some(idx) = node else { return };
        if visited[idx] {
            return;
        }
        visited[idx] = true;

        if depth == 0 {
            result.push(self.nodes[idx].val);
            return;
        }

        self.collect(self.nodes[idx].left, depth - 1, parent, visited, result);
        self.collect(self.nodes[idx].right, depth - 1, parent, visited, result);
        self.collect(parent[idx], depth - 1, parent, visited, result);
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::{HashMap, HashSet};
use std::rc::Rc;

impl Solution {
    /// @param root   tree root
    /// @param target the center node
    /// @param k      target distance
    /// @return       values of nodes at distance k from target
    pub fn distance_k(
        root: Option<Rc<RefCell<TreeNode>>>,
        target: Option<Rc<RefCell<TreeNode>>>,
        k: i32,
    ) -> Vec<i32> {
        type Link = Option<Rc<RefCell<TreeNode>>>;

        fn build(node: Link, par: Link, parent: &mut HashMap<i32, Link>) {
            let Some(n) = node else { return };
            let val = n.borrow().val;
            parent.insert(val, par);
            build(n.borrow().left.clone(), Some(Rc::clone(&n)), parent);
            build(n.borrow().right.clone(), Some(Rc::clone(&n)), parent);
        }

        fn collect(
            node: Link,
            depth: i32,
            parent: &HashMap<i32, Link>,
            visited: &mut HashSet<i32>,
            result: &mut Vec<i32>,
        ) {
            let Some(n) = node else { return };
            let val = n.borrow().val;
            if !visited.insert(val) {
                return;
            }

            if depth == 0 {
                result.push(val);
                return;
            }

            collect(n.borrow().left.clone(), depth - 1, parent, visited, result);
            collect(n.borrow().right.clone(), depth - 1, parent, visited, result);
            if let Some(par) = parent.get(&val) {
                collect(par.clone(), depth - 1, parent, visited, result);
            }
        }

        let mut parent = HashMap::new();
        build(root, None, &mut parent);

        let mut result = Vec::new();
        collect(target, k, &parent, &mut HashSet::new(), &mut result);
        result
    }
}
```

## Dry Run

**Input:** `root = [3,5,1,6,2,0,8,null,null,7,4]`, `target = 5`, `k = 2`.

```
parent map: 3->null, 5->3, 1->3, 6->5, 2->5, 0->1, 8->1, 7->2, 4->2

collect(5, 2, {}):
  depth 2 -> explore left(6,1), right(2,1), parent(3,1)
  collect(6, 1): children at depth 0: 6's children null -> nothing.
  collect(2, 1): left(7,0) -> add 7.  right(4,0) -> add 4.  parent(5) visited.
  collect(3, 1): left(5) visited.  right(1,0) -> add 1.  parent(null).

Output: [7,4,1]
```

The upward transition is the essential step: `collect(3, 1)` leaves the subtree rooted at `target`, ascends to node `3`, and then descends to node `1`. The `visited` set blocks re-entry into node `5`, preventing infinite oscillation between `5` and `3`. The distance counter ensures that only nodes at exact depth `2` are appended to the output.

## Complexity

Let $n$ denote the number of nodes in the tree.

**Time.** Each node is visited at most once during parent-map construction and at most once during collection:

$$
T(n) = O(n)
$$

In the algorithm, the first DFS inserts each of the $n$ nodes into `parentMap` once, and the three-direction DFS enters each reachable node at most once because the `visited` set blocks re-entry.

**Space.** The parent map, `visited` set, and recursion stack each require linear space in the worst case:

$$
S(n) = O(n)
$$

In memory, `parentMap` stores one parent pointer per node, `visited` tracks up to $n$ explored nodes, and the call stack grows up to the tree height (at most $n$ on a skewed tree).

## Variants and Follow-Ups

- **Clone Graph** ([6.2](../ch06-graphs/clone-graph.md)): Applies the same visited-set discipline to general graphs; adding parent pointers turns a tree into an undirected graph.
- **Binary Tree Level Order Traversal** ([5.2](binary-tree-level-order-traversal.md)): Contrasts a depth counter in DFS with level-boundary fencing in BFS.
- **Follow-up question:** Why does a tree traversal require a `visited` set here? A rooted tree is acyclic when traversed strictly top-down, but introducing parent pointers adds reverse edges that create two-cycles (such as `5 -> 3 -> 5`). Once traversal proceeds in three directions, the structure behaves as an undirected graph and cycle prevention becomes mandatory.
