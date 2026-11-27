# 5.3 Lowest Common Ancestor

> **Source:** [`src/main/kotlin/tree/LowestCommonAncestor.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/LowestCommonAncestor.kt)
> **Pattern:** post-order target propagation · **Core page**

## The Problem

Given the root of a binary tree and two nodes `p` and `q`, return their **lowest common ancestor (LCA)**: the deepest node that has both `p` and `q` as descendants, where a node is allowed to be a descendant of itself.

- Constraints: $2 \le n \le 10^5$; all node values are unique; `p != q`; both `p` and `q` exist in the tree.

## Examples

```
Example 1:
Input:      3
           / \
          5   1
         / \ / \
        6  2 0  8
          / \
         7   4
        p = 5, q = 1
Output: 3
Explanation:
- Node 5 lies in the left subtree of 3 and node 1 lies in the right subtree of 3.
- Therefore 3 is the deepest node that has both 5 and 1 as descendants.

Example 2:
Input:  root = [3, 5, 1, 6, 2, 0, 8, null, null, 7, 4], p = 5, q = 4
Output: 5
Explanation:
- Node 4 is a descendant of node 5 (5 -> 2 -> 4), and a node is allowed to be a descendant of itself.
- Thus node 5 is the deepest common ancestor of both 5 and 4.
```

<figure>
<img src="../figures/ch05_lowest_common_ancestor.svg" alt="Lowest Common Ancestor diagram"/>
</figure>

## Intuition: Bottom-Up Target Propagation

In the example tree rooted at `3`, consider `p = 5` and `q = 1`. Standing at `3`, the left subtree reports finding `5` and the right subtree reports finding `1`, so `3` identifies itself as the split point where the two targets meet. Now consider `p = 5` and `q = 4`, where `4` lies inside `5`'s subtree: the moment the traversal reaches `5`, it stops descending and reports `5` upward, while the entire right subtree rooted at `1` reports `null`. At the root `3`, receiving `5` from the left and `null` from the right means both targets reside in the left subtree and `5` is already their lowest common ancestor.

Two standard baselines reveal the trade-offs of computing an LCA without parent pointers in a tree of $n$ nodes and height $h$. Testing at each node whether `p` and `q` reside in its left or right subtrees via repeated containment traversals revisits lower subtrees at every level, degrading to $\Theta(n^2)$ time on skewed trees. Recording every node's parent in a hash map and intersecting ancestor chains runs in $O(n)$ time, but consumes $O(n)$ heap memory for hash tables even when the tree is balanced ($h = O(\log n)$).

A single post-order traversal resolves the LCA in $O(n)$ time and $O(h)$ stack space by propagating a four-state summary $f(u)$ upward from the subtree $T_u$ rooted at each node $u$:

- $f(u) = \text{null}$ if neither `p` nor `q` lies in $T_u$.
- $f(u) = p$ (respectively $q$) if $T_u$ contains `p` (respectively `q`) and excludes the other target.
- $f(u) = \text{LCA}(p, q)$ if $T_u$ contains both `p` and `q`.

In the algorithm, each recursive call returns that single reference $f(u)$ to its parent so no extra boolean flags or ancestor tables are needed. Because `u.left` and `u.right` root disjoint subtrees, the unique split node where one target lies in each child subtree is the first node whose recursive calls both return non-null values. When `u === p` or `u === q`, returning `u` immediately preserves the invariant in both subcases: if the other target is a descendant of `u`, then `u` is already the LCA; otherwise, `u` is the sole target in $T_u$ and must propagate upward to its ancestors.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every recursive call `lowestCommonAncestor(u, p, q)` returns `null` when $T_u$ contains neither target, the discovered target when $T_u$ contains one, or the LCA when $T_u$ contains both. At each internal node, `left != null && right != null` detects the exact split node and returns `u`, whereas `left ?: right` propagates the single non-null signal upward without auxiliary maps or global state.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Early termination at `root === p || root === q` depends strictly on the precondition that both `p` and `q` exist in the tree. If one target could be absent, short-circuiting upon seeing `p` would return `p` without verifying whether `q` exists anywhere in the tree. In addition, node comparisons must check object identity (`===` in Kotlin, `is` in Python, `Rc::ptr_eq` in Rust) rather than value equality whenever duplicate node values are possible.

</div>

<figure>
<img src="../figures/ch05_lowest_common_ancestor_trace.svg" alt="Lowest Common Ancestor split versus ancestor propagation trace"/>
</figure>

**Why post-order is required:** Whether a node is the LCA depends on what both child subtrees contain. Evaluating the children before deciding at the parent is the defining property of post-order traversal.

For the example tree with `p = 5` and `q = 4` (where `5` is an ancestor of `4`), post-order propagation executes the following states:

| Step | Node `u` | Base Match? | `left` Return | `right` Return | Propagated Value | Role |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `5` | Yes (`u === p`) | short-circuit | short-circuit | `5` | Target found; candidate LCA if `q` is inside `T_5` |
| 2 | `0` | No | `null` | `null` | `null` | Leaf with neither target |
| 3 | `8` | No | `null` | `null` | `null` | Leaf with neither target |
| 4 | `1` | No | `null` | `null` | `null` | Neither target in `T_1` |
| 5 | `3` | No | `5` | `null` | `5` | Single non-null branch propagates `5` as LCA |

## Approach 1: Parent-Pointer Map ($O(n)$ Space)

Perform a depth-first search to record each node's parent in a hash map, insert all ancestors of `p` into a hash set, and climb from `q` until reaching a node in that set. This runs in $O(n)$ time and $O(n)$ auxiliary space, and generalizes to arbitrary rooted trees or DAGs, whereas the recursive post-order solution requires no explicit parent table.

## Approach 2: Recursive Post-Order Propagation (Optimal)

```kotlin
class LowestCommonAncestor {
    /**
     * @param root the root of the binary tree
     * @param p    first target node
     * @param q    second target node
     * @return     the lowest common ancestor of p and q
     */
    fun lowestCommonAncestor(root: TreeNode?, p: TreeNode?, q: TreeNode?): TreeNode? {
        if (root == null || root === p || root === q) return root

        val left = lowestCommonAncestor(root.left, p, q)
        val right = lowestCommonAncestor(root.right, p, q)

        return if (left != null && right != null) root else left ?: right
    }
}
```

```java
public class LowestCommonAncestor {
    /**
     * @param root the root of the binary tree
     * @param p    first target node
     * @param q    second target node
     * @return     the lowest common ancestor of p and q
     */
    public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
        if (root == null || root == p || root == q) return root;

        TreeNode left = lowestCommonAncestor(root.left, p, q);
        TreeNode right = lowestCommonAncestor(root.right, p, q);

        if (left != null && right != null) return root;
        return left != null ? left : right;
    }
}
```

```cpp
class LowestCommonAncestor {
public:
    /**
     * @param root the root of the binary tree
     * @param p    first target node
     * @param q    second target node
     * @return     the lowest common ancestor of p and q
     */
    TreeNode* lowestCommonAncestor(TreeNode* root, TreeNode* p, TreeNode* q) {
        if (root == nullptr || root == p || root == q) return root;

        TreeNode* left = lowestCommonAncestor(root->left, p, q);
        TreeNode* right = lowestCommonAncestor(root->right, p, q);

        if (left && right) return root;
        return left ? left : right;
    }
};
```

```python
def lowest_common_ancestor(root: TreeNode | None, p: TreeNode, q: TreeNode) -> TreeNode | None:
    """
    @param root: the root of the binary tree
    @param p:    first target node
    @param q:    second target node
    @return:     the lowest common ancestor of p and q
    """
    if root is None or root is p or root is q:
        return root

    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)

    if left is not None and right is not None:
        return root

    return left if left is not None else right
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
    fn lowest_common_ancestor(
        &self,
        root: Option<NodeIndex>,
        p: NodeIndex,
        q: NodeIndex,
    ) -> Option<NodeIndex> {
        let idx = root?;
        if idx == p || idx == q {
            return Some(idx);
        }

        let left = self.lowest_common_ancestor(self.nodes[idx].left, p, q);
        let right = self.lowest_common_ancestor(self.nodes[idx].right, p, q);

        match (left, right) {
            (Some(_), Some(_)) => Some(idx),
            (Some(l), None) => Some(l),
            (None, Some(r)) => Some(r),
            (None, None) => None,
        }
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root the root of the binary tree
    /// @param p    first target node
    /// @param q    second target node
    /// @return     the lowest common ancestor of p and q
    pub fn lowest_common_ancestor(
        root: Option<Rc<RefCell<TreeNode>>>,
        p: Option<Rc<RefCell<TreeNode>>>,
        q: Option<Rc<RefCell<TreeNode>>>,
    ) -> Option<Rc<RefCell<TreeNode>>> {
        let node = root?;
        let is_target = |t: &Option<Rc<RefCell<TreeNode>>>| {
            t.as_ref().is_some_and(|target| Rc::ptr_eq(&node, target))
        };
        if is_target(&p) || is_target(&q) {
            return Some(node);
        }

        let (left_child, right_child) = {
            let n = node.borrow();
            (n.left.clone(), n.right.clone())
        };

        let left = Self::lowest_common_ancestor(left_child, p.clone(), q.clone());
        let right = Self::lowest_common_ancestor(right_child, p, q);

        match (left, right) {
            (Some(_), Some(_)) => Some(node),
            (Some(l), None) => Some(l),
            (None, Some(r)) => Some(r),
            (None, None) => None,
        }
    }
}
```

> **Rust note:** Using `Rc::ptr_eq` compares node identity in $O(1)$ time rather than performing a structural deep comparison via `PartialEq`. Calls to `p.clone()` and `q.clone()` increment reference counts in constant time without copying subtrees.

## Dry Run

**Input:** the tree above, with `p = 5` and `q = 1`. Each recursive frame propagates one value upward:

```
lowestCommonAncestor(3):
  left:  lowestCommonAncestor(5): root == p -> return 5   (subtree rooted at 5 short-circuits)
  right: lowestCommonAncestor(1): root == q -> return 1   (subtree rooted at 1 short-circuits)
  left = 5 != null and right = 1 != null -> return 3      (LCA)
```

Now trace `p = 5` and `q = 4`:

```
lowestCommonAncestor(3):
  left:  lowestCommonAncestor(5): root == p -> return 5
  right: lowestCommonAncestor(1) ->
           left:  lowestCommonAncestor(0) -> null
           right: lowestCommonAncestor(8) -> null
           left == null and right == null -> return null
  left = 5, right = null -> return 5                      (5 is an ancestor of 4)
```

The first trace demonstrates early termination: once a subtree root matches a target, descending further is unnecessary because that node is guaranteed to be the LCA if the second target lies within its subtree.

## Complexity

**Time.** For a tree of $n$ nodes, each node is visited at most once (target subtrees terminate early, while the worst-case bound remains linear):

$$
T(n) = O(n)
$$

Every visited frame performs constant-time reference comparisons and returns a single node reference upward.

**Space.** The recursion stack depth is bounded by the tree height $h$:

$$
S(n) = O(h), \quad h \in [\log n, n]
$$

At most $h$ active stack frames exist simultaneously along the current root-to-node path, ranging from $O(\log n)$ on a balanced tree to $O(n)$ on a skewed chain.

## Variants and Follow-Ups

- **LCA of a Binary Search Tree** ([`src/main/kotlin/tree/bst/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/tree/bst/)): the BST ordering property restricts the search to a single root-to-node path. Move left when both targets are smaller than the current node, move right when both are larger, and stop at the first split node in $O(h)$ time.
- **Lowest Common Ancestor II (Absent Targets):** when `p` or `q` may be absent from the tree, a single short-circuiting return cannot distinguish "one target found" from "one target is an ancestor of the other", so the algorithm must track whether both targets were actually visited.
- **Lowest Common Ancestor III** ([5.29](lowest-common-ancestor-iii.md)): nodes carry parent pointers, enabling an $O(1)$-space two-pointer climb.
- **LCA of Deepest Leaves / Kth Ancestor:** binary lifting precomputes $2^k$-th ancestors to answer ancestor and LCA queries in $O(\log n)$ time after $O(n \log n)$ preprocessing.
- **Follow-up question:** "Why does the `null` return not collide with the `root == p` return?" A successful lookup returns a non-null node reference, whereas `null` strictly indicates that neither target was found in that subtree. The two signals remain disjoint as long as both `p` and `q` are guaranteed to exist in the tree.
