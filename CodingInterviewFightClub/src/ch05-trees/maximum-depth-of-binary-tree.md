# 5.1 Maximum Depth of Binary Tree

> **Source:** [`src/main/kotlin/tree/MaximumDepthOfBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/MaximumDepthOfBinaryTree.kt)
> **Pattern:** post-order recursion · **Core page (minimal tree DP)**

## The Problem

Given the `root` of a binary tree, return its **maximum depth**: the number of nodes along the longest downward path from the root node to the farthest leaf node. A *leaf* is a node with no children. An empty tree (`root == null`) has maximum depth `0`, and a single-node tree has maximum depth `1`.

- Constraints: $0 \le n \le 10^4$, where $n$ is the number of nodes; $-100 \le \text{node.val} \le 100$.

## Examples

```
Example 1:
Input:      3
           / \
          9  20
             /  \
            15   7
Output: 3
Explanation:
- Root-to-leaf paths are 3 -> 9 (2 nodes), 3 -> 20 -> 15 (3 nodes), and 3 -> 20 -> 7 (3 nodes).
- The maximum node count among all root-to-leaf paths is 3.

Example 2:
Input:  root = [1, null, 2]
Output: 2
Explanation:
- The only root-to-leaf path is 1 -> 2, which contains 2 nodes.
```

<figure>
<img src="../figures/ch05_maximum_depth_of_binary_tree.svg" alt="Maximum Depth of Binary Tree diagram"/>
</figure>

## Intuition: Recursive Definition of Subtree Depth

In the example tree `[3,9,20,null,null,15,7]`, the left child `9` is a leaf of depth `1`, while the right child `20` sits above two leaves (`15` and `7`) and therefore has depth `2`. Standing at the root `3`, the longest root-to-leaf path must continue into the taller of those two subtrees (`max(1, 2) = 2`) and add `1` for node `3` itself, yielding `3`. Every node resolves its own subtree depth from the two integers returned by its left and right children.

Measuring tree depth by enumerating every root-to-leaf path explicitly allocates path buffers and repeats ancestor traversal across sibling leaves. On a tree of $n$ nodes, breadth-first level counting avoids recursion limits, but its queue holds up to the maximum tree width $w$, which reaches $\lceil n/2 \rceil = \Theta(n)$ on a complete binary tree. By contrast, post-order recursion requires only $O(h)$ stack space, where $h$ is the tree height ($O(\log n)$ on balanced trees), and no auxiliary containers.

The problem exhibits exact optimal substructure over disjoint subtrees: any longest path from `node` to a leaf consists of `node` followed by a longest path in either `node.left` or `node.right`. Let $\text{depth}(node)$ denote the maximum number of nodes along a downward path starting at `node`. That quantity obeys a direct recurrence:

$$
\text{depth}(node) =
\begin{cases}
0 & node = null \\\\[1mm]
1 + \max\!\big(\text{depth}(node.left),\; \text{depth}(node.right)\big) & \text{otherwise}
\end{cases}
$$

In the algorithm, each recursive frame awaits the integer depths returned by `node.left` and `node.right`, picks the larger branch, adds `1` for `node` itself, and returns that value to its parent (with `null` returning `0` to terminate the recursion). Because both child depths must be computed before the parent's depth can be combined, this post-order evaluation is the simplest complete instance of tree dynamic programming with no auxiliary state.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because left and right subtrees are disjoint, `maxDepth(u)` depends strictly on `maxDepth(u.left)` and `maxDepth(u.right)`. Evaluating both children first and returning `1 + max(left, right)` visits every node once in $O(n)$ time with $O(h)$ call-stack space.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Maximum depth here counts nodes rather than edges, so an empty tree (`root == null`) has depth `0` and a single leaf has depth `1` (under edge-count height definitions, those values would be `-1` and `0`). In addition, a skewed chain of $n$ nodes creates a call stack of height $h = n$, so an iterative stack or BFS traversal is necessary if $n$ can exceed the runtime stack limit.

</div>

For the example tree `[3,9,20,null,null,15,7]`, post-order evaluation resolves each subtree depth as follows:

| Step | Node `u` | `depth(u.left)` | `depth(u.right)` | `1 + max(left, right)` | Subtree Role |
| --- | --- | --- | --- | --- | --- |
| 1 | `9` | `0` | `0` | `1` | Leaf node |
| 2 | `15` | `0` | `0` | `1` | Leaf node |
| 3 | `7` | `0` | `0` | `1` | Leaf node |
| 4 | `20` | `1` | `1` | `2` | Internal node combining two leaves |
| 5 | `3` | `1` | `2` | `3` | Root; selects deeper right subtree (`20`) |

## Approach 1: Breadth-First Search (Level Counting)

A level-order traversal ([5.2](binary-tree-level-order-traversal.md)) can count tree depth by incrementing a counter once per level boundary. This runs in $O(n)$ time and $O(w)$ space, where $w$ is the maximum width of the tree.

## Approach 2: Recursive Post-Order Traversal (Optimal)

```kotlin
/**
 * @param root the root of the binary tree
 * @return     the maximum depth (longest root-to-leaf node count)
 */
fun maxDepth(root: TreeNode?): Int {
    if (root == null) return 0
    return 1 + maxOf(maxDepth(root.left), maxDepth(root.right))
}
```

```java
public class MaximumDepthOfBinaryTree {
    /**
     * @param root the root of the binary tree
     * @return     the maximum depth (longest root-to-leaf node count)
     */
    public int maxDepth(TreeNode root) {
        if (root == null) return 0;
        return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
    }
}
```

```cpp
#include <algorithm>

class MaximumDepthOfBinaryTree {
public:
    /**
     * @param root the root of the binary tree
     * @return     the maximum depth (longest root-to-leaf node count)
     */
    int maxDepth(TreeNode* root) {
        if (root == nullptr) return 0;
        return 1 + std::max(maxDepth(root->left), maxDepth(root->right));
    }
};
```

```python
def max_depth(root: TreeNode | None) -> int:
    """
    @param root: the root of the binary tree
    @return:     the maximum depth (longest root-to-leaf node count)
    """
    if root is None:
        return 0

    return 1 + max(max_depth(root.left), max_depth(root.right))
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
    fn max_depth(&self, root: Option<NodeIndex>) -> i32 {
        let Some(idx) = root else { return 0; };
        let node = &self.nodes[idx];
        1 + self.max_depth(node.left).max(self.max_depth(node.right))
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root the root of the binary tree
    /// @return     the maximum depth (longest root-to-leaf node count)
    pub fn max_depth(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        let Some(node) = root else { return 0; };
        let n = node.borrow();
        1 + Self::max_depth(n.left.clone()).max(Self::max_depth(n.right.clone()))
    }
}
```

## Reading the Code: Step-by-Step Mechanics

```kotlin
fun maxDepth(root: TreeNode?): Int {
    if (root == null) return 0
    return 1 + maxOf(maxDepth(root.left), maxDepth(root.right))
}
```

Each clause maps directly to the recurrence:

- **Base case (`if (root == null) return 0`):** An empty subtree has depth `0`. Every leaf has two null children and therefore evaluates to `1 + max(0, 0) = 1`.
- **Recursive calls (`maxDepth(root.left)` and `maxDepth(root.right)`):** Both child subtrees are resolved before the current frame computes its result, producing a bottom-up post-order evaluation.
- **Combination (`maxOf(...)`):** The longest path through the current node continues through the taller child subtree. If one child is null (depth `0`) and the other has depth `7`, the result is `1 + 7 = 8`.
- **Node contribution (`+ 1`):** Each active stack frame adds `1` for the current node, so a chain of `k` nodes returns depth `k`.

Unrolling the example gives `maxDepth(9) = 1`, `maxDepth(15) = 1`, `maxDepth(7) = 1`, `maxDepth(20) = 1 + max(1, 1) = 2`, and `maxDepth(3) = 1 + max(1, 2) = 3`.

## Dry Run

**Input:** the tree above. Each indented line represents one active stack frame:

```
maxDepth(3):
  maxDepth(9): 9 is a leaf -> 1 + max(0, 0) = 1
  maxDepth(20):
    maxDepth(15): 1 + max(0, 0) = 1
    maxDepth(7):  1 + max(0, 0) = 1
    -> 1 + max(1, 1) = 2
  -> 1 + max(1, 2) = 3
Answer: 3
```

The maximum call-stack depth equals the tree height (`3` in this example), which accounts for the $O(h)$ space complexity and the stack-overflow risk on deeply skewed trees.

## Complexity

**Time.** For a tree of $n$ nodes, every node is visited once:

$$
T(n) = O(n)
$$

Each recursive call executes one null check, one maximum comparison, and one addition in $O(1)$ time per node.

**Space.** The recursion stack depth is bounded by the tree height $h$:

$$
S(n) = O(h), \quad h \in [\log n, n]
$$

At most $h$ stack frames are live simultaneously along a root-to-leaf path, ranging from $O(\log n)$ on a balanced tree to $O(n)$ on a skewed chain.

## Variants and Follow-Ups

- **Balanced Binary Tree** ([`src/main/kotlin/tree/BalancedBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BalancedBinaryTree.kt)): uses the same post-order traversal, checking `|left - right| <= 1` at each node and propagating an unbalanced sentinel (such as `-1`) upward.
- **Diameter of Binary Tree** ([5.10](diameter-of-binary-tree.md)): combines both child depths via addition (`left + right`) as a global candidate while returning `1 + max(left, right)` upward.
- **Minimum Depth of Binary Tree:** replaces `max` with `min`, with the boundary condition that a node with only one child must follow the non-null child rather than treating the null branch as a leaf of depth `0`.
- **Follow-up question:** "How can this be implemented iteratively?" Either via level-order BFS counting level boundaries ([5.2](binary-tree-level-order-traversal.md)) or via an explicit stack storing `(node, depth)` pairs. Both run in $O(n)$ time.
