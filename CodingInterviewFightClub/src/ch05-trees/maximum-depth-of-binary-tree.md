# 5.1 Maximum Depth of Binary Tree

> **Source:** [`src/main/kotlin/tree/MaximumDepthOfBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/MaximumDepthOfBinaryTree.kt)
> **Pattern:** post-order recursion · **Core page (minimal tree DP)**

## The Problem

Given the root of a binary tree, return its **maximum depth**: the number of nodes along the longest path from the root down to the farthest leaf.

- Constraints: $0 \le n \le 10^4$.

## Examples

```
Input:      3
           / \
          9  20
             /  \
            15   7
Output: 3   (the path 3 -> 20 -> 15 contains three nodes)
```

<figure>
<img src="../figures/ch05_maximum_depth_of_binary_tree.svg" alt="Maximum Depth of Binary Tree diagram"/>
</figure>

## Intuition: Recursive Definition of Subtree Depth

Measuring tree depth by enumerating every root-to-leaf path explicitly allocates path buffers and repeats ancestor traversal across sibling leaves. Breadth-first level counting avoids recursion limits, but its queue holds up to the maximum tree width $w$, which reaches $\lceil n/2 \rceil = \Theta(n)$ on a complete binary tree. By contrast, post-order recursion requires only $O(h)$ stack space ($O(\log n)$ on balanced trees) and no auxiliary containers.

The problem exhibits exact optimal substructure over disjoint subtrees: any longest path from `node` to a leaf consists of `node` followed by a longest path in either `node.left` or `node.right`. Consequently, the depth of a subtree obeys a direct recurrence:

$$
\text{depth}(node) =
\begin{cases}
0 & node = null \\[1mm]
1 + \max\!\big(\text{depth}(node.left),\; \text{depth}(node.right)\big) & \text{otherwise}
\end{cases}
$$

The `+ 1` accounts for the current node, and `max` selects the deeper child subtree. The base case `null -> 0` terminates the recursion because an empty subtree contains no nodes. This is a post-order evaluation: both child depths must be computed before the parent's depth can be combined, making it the simplest complete instance of tree dynamic programming with no auxiliary state.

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

**Time.** Every node is visited once:

$$
T(n) = O(n)
$$

**Space.** Recursion stack proportional to tree height $h$:

$$
S(n) = O(h), \quad h \in [\log n, n]
$$

## Variants and Follow-Ups

- **Balanced Binary Tree** ([`src/main/kotlin/tree/BalancedBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BalancedBinaryTree.kt)): uses the same post-order traversal, checking `|left - right| <= 1` at each node and propagating an unbalanced sentinel (such as `-1`) upward.
- **Diameter of Binary Tree** ([5.10](diameter-of-binary-tree.md)): combines both child depths via addition (`left + right`) as a global candidate while returning `1 + max(left, right)` upward.
- **Minimum Depth of Binary Tree:** replaces `max` with `min`, with the boundary condition that a node with only one child must follow the non-null child rather than treating the null branch as a leaf of depth `0`.
- **Follow-up question:** "How can this be implemented iteratively?" Either via level-order BFS counting level boundaries ([5.2](binary-tree-level-order-traversal.md)) or via an explicit stack storing `(node, depth)` pairs. Both run in $O(n)$ time.
