# 5.29 Lowest Common Ancestor III (Parent Pointers)

> **Source:** [`src/main/kotlin/tree/LowestCommonAncestor_III.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/LowestCommonAncestor_III.kt)
> **Pattern:** two-pointer parent climb · **Core page**

## The Problem

Given references to two distinct nodes `p` and `q` in a binary tree where every node maintains a `parent` pointer (with `root.parent == null`), return their **lowest common ancestor (LCA)**. The LCA is the deepest node in the tree that has both `p` and `q` as descendants, where a node is allowed to be a descendant of itself. The `root` is not passed as an argument; both `p` and `q` are guaranteed to exist in the same tree.

- Constraints: $2 \le n \le 10^4$, where $n$ is the number of nodes; all node values are unique; `p != q`.

## Examples

```
Example 1:
Input:  root = [3, 5, 1, 6, 2, 0, 8, null, null, 7, 4], p = 5, q = 1
Output: 3
Explanation:
- Ancestors of p = 5 climbing parent pointers: 5 -> 3.
- Ancestors of q = 1 climbing parent pointers: 1 -> 3.
- The deepest common node on both upward paths is 3.

Example 2:
Input:  root = [3, 5, 1, 6, 2, 0, 8, null, null, 7, 4], p = 5, q = 4
Output: 5
Explanation:
- Ancestors of p = 5: 5 -> 3.
- Ancestors of q = 4: 4 -> 2 -> 5 -> 3.
- Node 5 is a descendant of itself and an ancestor of 4, so the LCA is 5.
```

<figure>
<img src="../figures/ch05_lowest_common_ancestor_iii.svg" alt="Lowest Common Ancestor III diagram"/>
</figure>

## Intuition: Synchronizing Two Upward Pointers by Switching Starting Nodes

Consider a concrete tree where `p` sits at depth `3` along `p -> p1 -> lca -> root` and `q` sits at depth `2` along `q -> lca -> root`. If two pointers start at `p` and `q` and climb one `parent` link per step, they miss each other on the first pass because `q` reaches `lca` in `1` step while `p` needs `2`. However, if each pointer jumps to the opposite starting node upon climbing past `root`, the pointer from `p` climbs `3` edges to `root`, takes `1` jump to `q`, and climbs `1` edge to `lca` (`5` steps total). Meanwhile, the pointer from `q` climbs `2` edges to `root`, takes `1` jump to `p`, and climbs `2` edges to `lca` (also `5` steps total). Both pointers land on `lca` on the exact same iteration.

The hash-set baseline climbs from `p` to the root while inserting every ancestor into a hash set, then climbs from `q` until hitting the first recorded ancestor. On a tree of $n$ nodes and height $h$, this resolves the depth asymmetry in $O(h)$ time, but allocates $O(h)$ auxiliary hash-table memory (up to $O(n)$ on a skewed tree). Computing both depths explicitly in a first pass and advancing the deeper pointer by $|\text{depth}(p) - \text{depth}(q)|$ achieves $O(1)$ space, yet requires separate depth-measurement loops before the synchronized climb.

The parent pointers define two singly linked paths terminating at the root that merge at the LCA. Let $a$ be the number of upward edges from `p` to the LCA, $b$ be the number of upward edges from `q` to the LCA, and $c$ be the number of upward edges from the LCA to the root. Then $\text{depth}(p) = a + c$ and $\text{depth}(q) = b + c$. If pointer `parent1` climbs from `p` to the root ($a + c$ steps), switches to `q` when `parent` is `null` ($+1$ step), and climbs $b$ steps to the LCA, its total transition count matches that of `parent2`, which climbs from `q` to the root ($b + c$ steps), switches to `p` ($+1$ step), and climbs $a$ steps to the LCA:

$$
a + c + 1 + b = b + c + 1 + a
$$

Physically, jumping to the opposite starting node when `parent == null` appends the other node's pre-LCA segment to each pointer's climb, so both pointers synchronize and collide at the LCA on step $a + b + c + 1$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Switching a pointer to the opposite starting node upon reaching the root forces both pointers to traverse the symmetric path length $a + b + c + 1$ before reaching the LCA. Because $a + c + 1 + b = b + c + 1 + a$, the depth offset $|a - b|$ cancels automatically in $O(1)$ auxiliary space without measuring depths.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When `p` is an ancestor of `q`, the distance $a$ equals `0`, and the same identity holds: both pointers meet at `p` after $b + c + 1$ transitions. However, the loop relies on the problem guarantee that `p` and `q` belong to the same tree. If `p` and `q` belonged to disconnected trees, redirecting directly on `parent == null` without stopping at a shared `null` state would cycle indefinitely.

</div>

```kotlin
var parent1 = p
var parent2 = q

while (parent1 != parent2) {
    parent1 = parent1?.parent ?: q     // from p's side; restart at q at the top
    parent2 = parent2?.parent ?: p     // from q's side; restart at p at the top
}
return parent1
```

**Why the restart synchronizes both pointers:** Without knowing the depths of `p` and `q`, the two pointers start at different distances from the root. Switching starting nodes after reaching `null` forces both pointers to traverse the exact same total distance before reaching the LCA, following the same geometry as the two-pointer intersection analysis in [4.2](../ch04-linked-lists/linked-list-cycle.md).

Consider a tree with path `p -> p1 -> lca -> root` ($a = 2, c = 1$, depth $3$) and `q -> lca -> root` ($b = 1, c = 1$, depth $2$). Both pointers converge after $a + b + c + 1 = 5$ transitions:

| Step | `parent1` (Node, Depth) | `parent2` (Node, Depth) | Transition |
| --- | --- | --- | --- |
| 0 | `p` (depth `3`) | `q` (depth `2`) | Initial state (`parent1 != parent2`) |
| 1 | `p1` (depth `2`) | `lca` (depth `1`) | Both climb one `parent` edge |
| 2 | `lca` (depth `1`) | `root` (depth `0`) | Both climb one `parent` edge |
| 3 | `root` (depth `0`) | `p` (depth `3`) | `parent1` climbs; `parent2.parent` is `null`, restarts at `p` |
| 4 | `q` (depth `2`) | `p1` (depth `2`) | `parent1.parent` is `null`, restarts at `q`; `parent2` climbs |
| 5 | `lca` (depth `1`) | `lca` (depth `1`) | Both arrive at `lca` simultaneously; loop terminates |

## Approach 1: Ancestor Set ($O(h)$ Space)

Record all ancestors of `p` in a hash set by climbing `parent` pointers to the root, then climb from `q` until encountering the first node present in the set. This runs in $O(h)$ time and requires $O(h)$ auxiliary space.

## Approach 2: Two-Pointer Restart (Optimal)

```kotlin
class LowestCommonAncestor_III {
    class Node(var `val`: Int) {
        var left: TreeNode? = null
        var right: TreeNode? = null
        var parent: Node? = null
    }

    /**
     * @param p first node
     * @param q second node
     * @return  their lowest common ancestor
     */
    fun lowestCommonAncestor(p: Node?, q: Node?): Node? {
        var parent1 = p
        var parent2 = q

        while (parent1 != parent2) {
            parent1 = parent1?.parent ?: q
            parent2 = parent2?.parent ?: p
        }
        return parent1
    }
}
```

```java
public class LowestCommonAncestorIII {
    static class Node {
        int val;
        Node left, right, parent;
        Node(int v) { val = v; }
    }

    /**
     * @param p first node
     * @param q second node
     * @return  their lowest common ancestor
     */
    public Node lowestCommonAncestor(Node p, Node q) {
        Node a = p, b = q;

        while (a != b) {
            a = a.parent == null ? q : a.parent;
            b = b.parent == null ? p : b.parent;
        }

        return a;
    }
}
```

```cpp
class LowestCommonAncestorIII {
    struct Node {
        int val;
        Node* parent;
    };

public:
    /**
     * @param p first node
     * @param q second node
     * @return  their lowest common ancestor
     */
    Node* lowestCommonAncestor(Node* p, Node* q) {
        Node* a = p;
        Node* b = q;

        while (a != b) {
            a = a->parent ? a->parent : q;
            b = b->parent ? b->parent : p;
        }

        return a;
    }
};
```

```python
def lowest_common_ancestor(p: "Node", q: "Node") -> "Node":
    """
    @param p: first node
    @param q: second node
    @return:  their lowest common ancestor
    """
    a, b = p, q

    while a != b:
        a = a.parent if a.parent else q
        b = b.parent if b.parent else p

    return a
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
    parent: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    fn lowest_common_ancestor(&self, p: NodeIndex, q: NodeIndex) -> NodeIndex {
        let mut a = p;
        let mut b = q;

        while a != b {
            a = self.nodes[a].parent.unwrap_or(q);
            b = self.nodes[b].parent.unwrap_or(p);
        }

        a
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param p first node
    /// @param q second node
    /// @return  their lowest common ancestor
    pub fn lowest_common_ancestor(
        p: Option<Rc<RefCell<Node>>>,
        q: Option<Rc<RefCell<Node>>>,
    ) -> Option<Rc<RefCell<Node>>> {
        let (mut a, mut b) = (p.clone(), q.clone());

        while a.as_ref().map(Rc::as_ptr) != b.as_ref().map(Rc::as_ptr) {
            a = a.and_then(|n| n.borrow().parent.clone()).or_else(|| q.clone());
            b = b.and_then(|n| n.borrow().parent.clone()).or_else(|| p.clone());
        }

        a
    }
}
```

## Dry Run

**Input:** a tree in which `p` sits at depth 3, `q` sits at depth 2, and their LCA sits at depth 1.

```
Pointer a climbs from p (depth 3 -> 2 -> 1 -> 0 -> restarts at q, depth 2 -> 1).
Pointer b climbs from q (depth 2 -> 1 -> 0 -> restarts at p, depth 3 -> 2 -> 1).
Both pointers arrive at the LCA (depth 1) on the same iteration.
```

Each pointer traverses a total of $\text{depth}(p) + \text{depth}(q) - \text{depth}(\text{LCA}) + 1$ transitions (including the root-to-restart step) before meeting at the LCA. Because this sum is symmetric in `p` and `q`, both pointers converge simultaneously on their second climb.

## Complexity

**Time.** Let $\text{depth}(p)$ and $\text{depth}(q)$ denote the distances of `p` and `q` from the root. Each pointer climbs at most two root-to-node paths:

$$
T = O(\text{depth}(p) + \text{depth}(q))
$$

Each loop iteration advances `parent1` and `parent2` by one `parent` pointer (or one restart jump), terminating as soon as both pointers meet at the LCA.

**Space.** Constant auxiliary state:

$$
S = O(1)
$$

The algorithm stores only the two moving node references `parent1` and `parent2` without allocating an ancestor set or recursion stack.

## Variants and Follow-Ups

- **Lowest Common Ancestor** ([5.3](lowest-common-ancestor.md)): computes the LCA without parent pointers using post-order recursion from the root.
- **Follow-up question:** "Why are the two pointers guaranteed to meet at the LCA?" After restarting, both pointers have covered $\text{depth}(p) + \text{depth}(q) - \text{depth}(\text{LCA})$ upward edges (plus one restart transition) when reaching the LCA. Equal total path lengths guarantee simultaneous arrival, mirroring the linked-list intersection invariant in [4.2](../ch04-linked-lists/linked-list-cycle.md).
