# 5.21 Longest Univalue Path

> **Source:** [`src/main/kotlin/tree/LongestUnivaluePath.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/LongestUnivaluePath.kt)
> **Pattern:** post-order chain and global best · **Core page**

## The Problem

Given the root of a binary tree, return the length of the longest path in which every node has the same value. Path length is measured in edges, and the path may bend through a common ancestor rather than staying strictly downward.

- Constraints: $0 \le n \le 10^4$.

## Examples

```
Example 1:
Input:  root = [5, 4, 5, 1, 1, null, 5]
Output: 2
Explanation:
- Starting at root 5 and stepping through right child 5 to right grandchild 5 forms the path 5 -> 5 -> 5.
- This path contains 3 nodes of value 5 connected by 2 edges, which is the longest univalue path.

Example 2:
Input:  root = [1, 4, 5, 4, 4, null, 5]
Output: 2
Explanation:
- Left child 4 connects to both its left child 4 and its right child 4, forming the bent path 4 <- 4 -> 4 (2 edges).
- Right child 5 connects to only one child 5 (1 edge), so the longest univalue path has length 2.
```

<figure>
<img src="../figures/ch05_longest_univalue_path.svg" alt="Longest Univalue Path diagram"/>
</figure>

## Intuition: Reporting a Straight Chain While Updating a Bent Global Best

In the first example `root = [5,4,5,1,1,null,5]`, the root `5` connects to its right child `5`, which connects to its own right child `5`, forming a two-edge chain `5 -> 5 -> 5`. In the second example `[1,4,5,4,4,null,5]`, the node `4` matches both its left child `4` and its right child `4`, forming a bent path `4 <- 4 -> 4` of length `2`. A parent above that `4` could extend either the left arm or the right arm, never both at once, because a valid path cannot split into three directions.

A brute-force baseline evaluates each node $u$ independently by launching downward traversals into its left and right subtrees to measure the longest equal-value chains starting at $u$. In a tree of $n$ nodes that is skewed or carries the same value everywhere, a node at depth $d$ is revisited by all $d$ of its ancestors. Summing the remaining chain length $(n - i)$ over each node position $i = 1, \dots, n$ yields:

$$
\sum_{i=1}^{n} (n - i) = \Theta(n^2)
$$

In the algorithm, that quadratic cost comes from repeatedly re-walking the same downward matching edges from every ancestor above them.

The structural invariant that removes this redundancy is that every univalue path in a binary tree has a unique highest node $u$ (the lowest common ancestor of its two endpoints). At $u$, the path decomposes into at most two edge-disjoint downward univalue chains: one entering `u.left` and one entering `u.right`. Let $L(u)$ denote the edge length of the longest single-direction downward univalue chain starting at $u$, and let $c$ denote a child of $u$. Because a downward chain starting at $c$ extends to $u$ if and only if $c.\text{val} = u.\text{val}$, a single post-order traversal computes both child contributions in $O(1)$ work per node.

<div class="callout keyidea">
<span class="label">Key idea</span>

At each node $u$, compute `currentLeft = left + 1` if `u.left.val == u.val` (else `0`) and `currentRight = right + 1` if `u.right.val == u.val` (else `0`). The longest univalue path whose highest node is $u$ bends through $u$ with length `currentLeft + currentRight` and updates `maxLength`, whereas the value returned to $u$'s parent is restricted to the single straight chain $\max(\text{currentLeft}, \text{currentRight})$ because a parent cannot extend a path that already branches into two subtrees.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Even when a child's value differs from `node.val`, the recursive calls `dfs(node.left)` and `dfs(node.right)` must execute before resetting the branch contribution to `0`. Skipping a mismatched child would miss a longer univalue path contained entirely inside that child's subtree. Furthermore, path length counts edges rather than vertices, so an empty or single-node tree returns `0`, and each matching parent-child edge adds `1` to the child's returned edge count.

</div>

```kotlin
var maxLength = 0

fun dfs(node: TreeNode?): Int {
    if (node == null) return 0

    val left = dfs(node.left)
    val right = dfs(node.right)

    val currentLeft = if (node.left?.`val` == node.`val`) left + 1 else 0
    val currentRight = if (node.right?.`val` == node.`val`) right + 1 else 0

    maxLength = maxOf(maxLength, currentLeft + currentRight)   // bend through me
    return maxOf(currentLeft, currentRight)                     // straight chain up
}
```

**Why a value mismatch resets the branch to `0`:** A child with a different value contributes nothing to the current node's univalue chain. Because every node along the chain must carry the same value, any mismatch terminates that branch at length `0`.

**Why `maxLength` differs from the return value:** This follows the global-best structure used in [5.4](binary-tree-maximum-path-sum.md). A bent path through a node is a valid candidate for the overall answer, while the upward return value must remain a single straight chain because a parent cannot extend a path that already branches into two subtrees.

For `root = [5,4,5,1,1,null,5]`, post-order evaluation updates the local chain lengths and global maximum as follows:

| Step | Node | `left` | `right` | `currentLeft` | `currentRight` | `maxLength` | Return Up |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `1` (left leaf of `4`) | `0` | `0` | `0` | `0` | `0` | `0` |
| 2 | `1` (right leaf of `4`) | `0` | `0` | `0` | `0` | `0` | `0` |
| 3 | `4` (left of root) | `0` | `0` | `0` (`1 != 4`) | `0` (`1 != 4`) | `0` | `0` |
| 4 | `5` (right leaf of right `5`) | `0` | `0` | `0` | `0` | `0` | `0` |
| 5 | `5` (right of root) | `0` | `0` | `0` (`null`) | `1` (`5 == 5`) | `1` | `1` |
| 6 | `5` (root) | `0` | `1` | `0` (`4 != 5`) | `2` (`5 == 5`) | `2` | `2` |

## Approach 1: Per-Node Path Scan ($O(n^2)$)

Starting from each node, walk downward along equal-value branches to find the longest path passing through that node. This is correct but runs in $O(n^2)$ time on skewed or uniform trees due to repeated traversals.

## Approach 2: Post-Order Chain Report (Optimal)

```kotlin
class LongestUnivaluePath {
    /**
     * @param root tree root
     * @return     length of the longest univalue path (in edges)
     */
    fun longestUnivaluePath(root: TreeNode?): Int {
        var maxLength = 0

        fun dfs(node: TreeNode?): Int {
            if (node == null) return 0

            val left = dfs(node.left)
            val right = dfs(node.right)

            val currentLeft = if (node.left?.`val` == node.`val`) left + 1 else 0
            val currentRight = if (node.right?.`val` == node.`val`) right + 1 else 0

            maxLength = maxOf(maxLength, currentLeft + currentRight)
            return maxOf(currentLeft, currentRight)
        }

        dfs(root)
        return maxLength
    }
}
```

```java
public class LongestUnivaluePath {
    private int best = 0;

    private int dfs(TreeNode node) {
        if (node == null) return 0;

        int left = dfs(node.left);
        int right = dfs(node.right);

        int cl = node.left != null && node.left.val == node.val ? left + 1 : 0;
        int cr = node.right != null && node.right.val == node.val ? right + 1 : 0;

        best = Math.max(best, cl + cr);        // bend through current node
        return Math.max(cl, cr);               // straight chain upward
    }

    /**
     * @param root tree root
     * @return     length of the longest univalue path (in edges)
     */
    public int longestUnivaluePath(TreeNode root) {
        best = 0;
        dfs(root);
        return best;
    }
}
```

```cpp
#include <algorithm>

class LongestUnivaluePath {
    int best = 0;

    int dfs(TreeNode* node) {
        if (!node) return 0;

        int left = dfs(node->left);
        int right = dfs(node->right);

        int cl = node->left && node->left->val == node->val ? left + 1 : 0;
        int cr = node->right && node->right->val == node->val ? right + 1 : 0;

        best = std::max(best, cl + cr);        // bend through current node
        return std::max(cl, cr);               // straight chain upward
    }

public:
    /**
     * @param root tree root
     * @return     length of the longest univalue path (in edges)
     */
    int longestUnivaluePath(TreeNode* root) {
        best = 0;
        dfs(root);
        return best;
    }
};
```

```python
def longest_univalue_path(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     length of the longest univalue path (in edges)
    """
    best = 0

    def dfs(node):
        nonlocal best
        if not node:
            return 0

        left = dfs(node.left)
        right = dfs(node.right)

        cl = left + 1 if node.left and node.left.val == node.val else 0
        cr = right + 1 if node.right and node.right.val == node.val else 0

        best = max(best, cl + cr)        # bend through current node
        return max(cl, cr)               # straight chain upward

    dfs(root)
    return best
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
    fn longest_univalue_path(&self, root: Option<NodeIndex>) -> i32 {
        let mut best = 0;
        self.dfs(root, &mut best);
        best
    }

    fn dfs(&self, node: Option<NodeIndex>, best: &mut i32) -> i32 {
        let Some(idx) = node else { return 0; };
        let current = &self.nodes[idx];

        let left = self.dfs(current.left, best);
        let right = self.dfs(current.right, best);

        let left_chain = match current.left {
            Some(l) if self.nodes[l].val == current.val => left + 1,
            _ => 0,
        };
        let right_chain = match current.right {
            Some(r) if self.nodes[r].val == current.val => right + 1,
            _ => 0,
        };

        *best = (*best).max(left_chain + right_chain);
        left_chain.max(right_chain)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     length of the longest univalue path (in edges)
    pub fn longest_univalue_path(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: Option<Rc<RefCell<TreeNode>>>, best: &mut i32) -> i32 {
            let Some(n) = node else { return 0; };
            let n = n.borrow();

            let left = dfs(n.left.clone(), best);
            let right = dfs(n.right.clone(), best);

            let cl = if n.left.as_ref().is_some_and(|l| l.borrow().val == n.val) {
                left + 1
            } else {
                0
            };
            let cr = if n.right.as_ref().is_some_and(|r| r.borrow().val == n.val) {
                right + 1
            } else {
                0
            };

            *best = (*best).max(cl + cr);
            cl.max(cr)
        }

        let mut best = 0;
        dfs(root, &mut best);
        best
    }
}
```

## Dry Run

**Input:** `root = [5,4,5,1,1,null,5]`.

```
dfs(4): children 1, 1 (mismatch) -> cl=0, cr=0, report 0, best=0
dfs(right 5): left null -> cl=0; right 5 returns 0 and matches -> cr=0+1=1, best=1, report 1
dfs(root 5): left 4 mismatches -> cl=0; right 5 matches -> cr=1+1=2
  best = max(1, 0 + 2) = 2, report 2

Output: 2
```

The right child `5` receives `cr = 1` from its right child `5`, and the root `5` extends that chain to `cr = 2`, forming the straight `5 -> 5 -> 5` path of 2 edges. When a node has matching children on both sides, the `cl + cr` candidate records the bent path through that node.

## Complexity

**Time.** For a tree with $n$ nodes, each node is visited once:

$$
T(n) = O(n)
$$

Each recursive frame performs two child-value comparisons and two maximum updates, so every edge is inspected once.

**Space.** The recursion stack depth is bounded by the tree height $h$ (ranging from $\log n$ for a balanced tree to $n$ for a skewed chain):

$$
S(n) = O(h)
$$

At most $h$ stack frames remain active simultaneously along a single root-to-leaf path, with no auxiliary containers allocated.

## Variants and Follow-Ups

- **Binary Tree Maximum Path Sum** ([5.4](binary-tree-maximum-path-sum.md)): uses the same separation between a bent global-best candidate and a straight upward return, aggregating sums rather than edge counts.
- **Diameter of Binary Tree** ([5.10](diameter-of-binary-tree.md)): applies the same post-order edge-counting structure without the equal-value constraint.
- **Follow-up question:** "Why does the upward return value differ from the global best?" A parent can only extend a straight downward chain from a child; a path that already bends at a child cannot continue upward without forming a three-way branch. Separating the usable straight return from the global bent candidate keeps both quantities exact.
