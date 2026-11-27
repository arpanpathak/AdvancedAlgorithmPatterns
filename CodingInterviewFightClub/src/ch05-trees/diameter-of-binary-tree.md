# 5.10 Diameter Of Binary Tree

> **Source:** [`src/main/kotlin/graph/DiameterOfBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/DiameterOfBinaryTree.kt)
> **Pattern:** post-order height with global maximum · **Core page**

## The Problem

Given the root of a binary tree, return the **length of the longest path** between any two nodes in the tree. The length of a path is measured in edges, and the path does not need to pass through the root.

- Constraints: $0 \le n \le 10^4$.

## Examples

```
Example 1:
Input:  root = [1, 2, 3, 4, 5]
Output: 3
Explanation:
- Node 2 has left child 4 and right child 5; node 1 has left child 2 and right child 3.
- The longest simple path is 4 -> 2 -> 1 -> 3 (or 5 -> 2 -> 1 -> 3), which traverses 3 edges.

Example 2:
Input:  root = [1, 2]
Output: 1
Explanation:
- The tree has two nodes connected by a single edge 1 -> 2, so the diameter is 1.
```

<figure>
<img src="../figures/ch05_diameter_of_binary_tree.svg" alt="Diameter Of Binary Tree diagram"/>
</figure>

## Intuition: Maximize Left Height Plus Right Height Over All Nodes

Consider the example tree `root = [1,2,3,4,5]`, where root `1` has children `2` and `3`, and node `2` has leaves `4` and `5`. At node `2`, the longest path that turns at `2` is `4-2-5` (`2` edges), whereas the longest downward branch node `2` can offer its parent `1` is `2-4` or `2-5` (`1` edge). When root `1` receives height `1` from left child `2` and height `0` from right child `3`, joining both branches across the two edges incident to `1` yields `2 + 1 + 0 = 3` edges (`4-2-1-3` or `5-2-1-3`).

Every simple path in a tree has a unique **highest node** (the lowest common ancestor of its two endpoints). A brute-force algorithm treats each node $u$ in an $n$-node tree as a candidate highest node and invokes a separate height traversal on `u.left` and `u.right`. On a skewed tree of $n$ nodes, evaluating the $k$-th node from the top traverses all $n - k$ descendants below it, resulting in $\sum_{k=1}^{n} (n - k) = \Theta(n^2)$ total work because subtree heights are recomputed repeatedly from scratch.

Let $V$ denote the set of all nodes in the tree, and define the edge-based height $h(u)$ of a node $u$ as the number of edges on the longest downward path from $u$ to a leaf, with $h(\text{null}) = -1$. By structural induction, $h(u) = 1 + \max(h(\text{left}(u)),\, h(\text{right}(u)))$, where $\text{left}(u)$ and $\text{right}(u)$ denote the left and right children of $u$. For any node $u$, the longest simple path whose highest node is $u$ traverses the two edges to its children and descends the deepest path in each subtree:

$$
\text{diameter} = \max_{u \in V} \bigl(2 + h(\text{left}(u)) + h(\text{right}(u))\bigr)
$$

In the post-order traversal, each node $u$ computes its child heights `left` and `right` once, updates the running global maximum with the split path `2 + left + right`, and returns the single-branch height `1 + max(left, right)` to its parent in $O(1)$ work.

<div class="callout keyidea">
<span class="label">Key idea</span>

Decoupling the **returned value** from the **global optimum** eliminates the $\Theta(n^2)$ recomputation bottleneck. Each post-order frame computes `left` and `right` once, updates the shared maximum with the two-branch split `2 + left + right`, and returns the single-branch height `1 + max(left, right)` to its parent, following the same post-order structure used in [5.1](maximum-depth-of-binary-tree.md) and [5.4](binary-tree-maximum-path-sum.md).

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Returning `0` for a `null` node measures height in vertices rather than edges, which inflates `2 + left + right` by two edges and yields a non-zero diameter for a single-node tree. Calibrating `height(null) = -1` ensures that every leaf satisfies `height(leaf) = 1 + max(-1, -1) = 0` and evaluates its candidate diameter to `2 + (-1) + (-1) = 0`. In addition, the longest path can lie entirely inside a proper subtree, so evaluating the split candidate at the root alone fails whenever a deep subtree sits beneath a child whose sibling is shallow.

</div>

<figure>
<img src="../figures/ch05_diameter_of_binary_tree_trace.svg" alt="Diameter of Binary Tree post-order height and split trace"/>
</figure>

The table below traces the post-order state progression on `root = [1,2,3,4,5]`:

| Step | Node Visited (Post-Order) | `left` Height | `right` Height | Candidate `2 + left + right` | Running `max` | Returned Height `1 + max(left, right)` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `4` (leaf) | `-1` | `-1` | `0` | `0` | `0` |
| 2 | `5` (leaf) | `-1` | `-1` | `0` | `0` | `0` |
| 3 | `2` | `0` | `0` | `2` | `2` | `1` |
| 4 | `3` (leaf) | `-1` | `-1` | `0` | `2` | `0` |
| 5 | `1` (root) | `1` | `0` | `3` | `3` | `2` |

## Approach 1: Recomputed Subtree Heights ($O(n^2)$)

Computing both subtree heights from scratch at every node yields a correct result, but repeated traversals degrade to $O(n^2)$ time on skewed trees.

## Approach 2: Post-Order Height with Running Maximum (Optimal)

```kotlin
class DiameterOfBinaryTree {
    /**
     * @param root tree root
     * @return     longest path between any two nodes (in edges)
     */
    fun diameterOfBinaryTree(root: TreeNode?): Int {
        var max = 0

        fun height(root: TreeNode?): Int {
            if (null == root) return -1                 // edge-based height: null = -1

            val left = height(root.left)
            val right = height(root.right)

            max = maxOf(max, 2 + left + right)          // path through this node
            return 1 + maxOf(left, right)               // this node's height for the parent
        }

        height(root)
        return max
    }
}
```

```java
public class DiameterOfBinaryTree {
    private int max = 0;

    /**
     * @param root tree root
     * @return     longest path between any two nodes (in edges)
     */
    public int diameterOfBinaryTree(TreeNode root) {
        height(root);
        return max;
    }

    private int height(TreeNode node) {
        if (node == null) return -1;                    // edge-based height: null = -1

        int left = height(node.left);
        int right = height(node.right);

        max = Math.max(max, 2 + left + right);          // path through this node
        return 1 + Math.max(left, right);               // this node's height for the parent
    }
}
```

```cpp
class DiameterOfBinaryTree {
    int max = 0;

    int height(TreeNode* node) {
        if (!node) return -1;                           // edge-based height: null = -1

        int left = height(node->left);
        int right = height(node->right);

        max = std::max(max, 2 + left + right);          // path through this node
        return 1 + std::max(left, right);               // this node's height for the parent
    }

public:
    /**
     * @param root tree root
     * @return     longest path between any two nodes (in edges)
     */
    int diameterOfBinaryTree(TreeNode* root) {
        height(root);
        return max;
    }
};
```

```python
def diameter_of_binary_tree(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     longest path between any two nodes (in edges)
    """
    max_d = 0

    def height(node) -> int:
        nonlocal max_d
        if node is None:
            return -1                      # edge-based height: null = -1

        left = height(node.left)
        right = height(node.right)

        max_d = max(max_d, 2 + left + right)   # path through this node
        return 1 + max(left, right)            # this node's height for the parent

    height(root)
    return max_d
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn diameter_of_binary_tree(nodes: &[Node], root: Option<NodeIndex>) -> i32 {
    fn height(nodes: &[Node], idx: Option<NodeIndex>, max_diameter: &mut i32) -> i32 {
        let Some(i) = idx else {
            return -1; // edge-based height: null = -1
        };

        let left = height(nodes, nodes[i].left, max_diameter);
        let right = height(nodes, nodes[i].right, max_diameter);

        *max_diameter = (*max_diameter).max(2 + left + right);
        1 + left.max(right)
    }

    let mut max_diameter = 0;
    height(nodes, root, &mut max_diameter);
    max_diameter
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     longest path between any two nodes (in edges)
    pub fn diameter_of_binary_tree(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn height(node: Option<Rc<RefCell<TreeNode>>>, max_diameter: &mut i32) -> i32 {
            let Some(n) = node else {
                return -1; // edge-based height: null = -1
            };
            let n = n.borrow();

            let left = height(n.left.clone(), max_diameter);
            let right = height(n.right.clone(), max_diameter);

            *max_diameter = (*max_diameter).max(2 + left + right);
            1 + left.max(right)
        }

        let mut max_diameter = 0;
        height(root, &mut max_diameter);
        max_diameter
    }
}
```

## Dry Run

**Input:** `root = [1,2,3,4,5]` where node 1 has children 2 and 3, and node 2 has children 4 and 5.

```
height(4) = 1 + max(-1,-1) = 0.  height(5) = 0.
height(2): left=0, right=0.  max = max(0, 2+0+0) = 2.  return 1.
height(3) = 0.
height(1): left=1, right=0.  max = max(2, 2+1+0) = 3.  return 1.

Output: 3 ✓   (the path 4-2-1-3, three edges)
```

At node 2, the candidate path `4-2-5` updates `max` to 2. At node 1, combining the left height of 1 (through node 2 to 4 or 5) with the right height of 0 (node 3) produces candidate 3. Both the single-branch height returned to the parent and the two-branch diameter candidate are derived from the same pair of child heights in a single post-order traversal.

## Complexity

**Time.** Let $n$ be the number of nodes in the tree. Each node is visited once during the post-order traversal:

$$
T(n) = O(n)
$$

Each recursive frame reuses the heights returned by its two children in constant time instead of re-traversing either subtree.

**Space.** Let $h$ be the height of the tree. The recursion stack depth is bounded by $h$, which reaches $n$ in the worst case of a skewed tree:

$$
S(n) = O(n)
$$

More tightly, stack space is $O(h)$, giving $O(\log n)$ memory on balanced trees and $O(n)$ when every node has a single child.

## Variants and Follow-Ups

- **Binary Tree Maximum Path Sum** ([5.4](binary-tree-maximum-path-sum.md)): the weighted counterpart using the same post-order "global optimum plus single-branch return" pattern, summing node values instead of edge counts and clamping negative branch contributions to zero.
- **Diameter Of N-Array Tree** (`tree/DiameterOfNArrayTree.kt`): generalizes the two-branch sum to tracking the two largest child heights across an arbitrary number of children.
- **Longest Univalue Path** (`tree/LongestUnivaluePath.kt`): restricts valid edges to adjacent nodes with equal values.
- **Interview follow-up:** "Why return `-1` for a null node?" Measuring height in edges assigns leaves a height of $0$, so `1 + max(-1, -1) = 0`, and a single-node tree yields a diameter of `2 + (-1) + (-1) = 0`. The value `-1` calibrates the recurrence directly to edge counts.
