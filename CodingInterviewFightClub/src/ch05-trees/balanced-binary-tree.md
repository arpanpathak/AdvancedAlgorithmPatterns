# 5.31 Balanced Binary Tree

> **Source**: [`src/main/kotlin/tree/BalancedBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BalancedBinaryTree.kt)
> **Pattern**: Post-order height computation with early termination · **Core page**

## The Problem

Given the `root` of a binary tree, determine whether it is **height-balanced**. A binary tree is height-balanced if, for every node in the tree, the heights of its left and right subtrees differ by at most $1$. An empty subtree has height $0$ and is balanced by definition.

- Constraints: $0 \le n \le 5000$, where $n$ is the number of nodes; $-10^4 \le \text{node.val} \le 10^4$.

## Examples

```
Example 1:
Input:  root = [3, 9, 20, null, null, 15, 7]
Output: true
Explanation:
- Subtree at 9 has height 1; subtree at 20 has left height 1 (node 15) and right height 1 (node 7), giving height 2.
- At root 3, |height(left) - height(right)| = |1 - 2| = 1 <= 1, and every subtree is balanced.

Example 2:
Input:  root = [1, 2, 2, 3, 3, null, null, 4, 4]
Output: false
Explanation:
- Left child 2 has height 3 (path 2 -> 3 -> 4), while right child 2 is a leaf with height 1.
- At root 1, |3 - 1| = 2 > 1, violating the height-balance condition.
```

<figure>
<img src="../figures/ch05_balanced_binary_tree.svg" alt="Balanced Binary Tree diagram"/>
</figure>

## Intuition: Post-Order Height Computation with an Imbalance Sentinel

Consider the unbalanced example `root = [1,2,2,3,3,null,null,4,4]`: the two leaf `4` nodes each report height `1` upward to their parent `3` (giving height `2`), the left `2` combines child heights `2` and `1` into height `3`, and the right `2` reports height `1`. When those two heights arrive at root `1`, their difference $|3 - 1| = 2$ exceeds `1`, immediately flagging the tree as unbalanced without scanning any subtree twice.

Let $n$ denote the number of nodes in the tree. A brute-force top-down balance check invokes a separate `height(node.left)` and `height(node.right)` traversal at every node before recursing on both children. On a skewed tree of $n$ nodes, `height` inspects $n - 1, n - 2, \dots, 1$ descendants across successive levels, producing $\Theta(n^2)$ total work because every subtree height is recomputed once per ancestor. Even on a balanced tree, top-down height recomputation incurs $\Theta(n \log n)$ time via the recurrence $T(n) = 2T(n/2) + \Theta(n)$, where $T(n)$ is the total work on an $n$-node tree that splits into two half-sized recursive calls plus a linear height scan.

Computing heights in post-order evaluates each subtree once and validates the balance condition as recursion unwinds. For any node $u$, define the augmented height function $f(u)$:

$$
f(u) = \begin{cases}
0 & \text{if } u = \text{null}, \\\\
-1 & \text{if } f(u.\text{left}) = -1 \lor f(u.\text{right}) = -1 \lor |f(u.\text{left}) - f(u.\text{right})| > 1, \\\\
1 + \max(f(u.\text{left}), f(u.\text{right})) & \text{otherwise.}
\end{cases}
$$

In the algorithm, each recursive call `checkHeight(u)` returns `0` at a null child, immediately returns `-1` to its parent whenever either subtree already returned `-1` or their heights differ by more than `1`, and otherwise returns `1 + max(leftHeight, rightHeight)` upward. Because every valid subtree height $h(u)$ of a node $u$ satisfies $h(u) \ge 0$, the value `-1` is disjoint from the codomain of valid heights and acts as an unambiguous failure sentinel propagated directly to the root.

<div class="callout keyidea">
<span class="label">Key idea</span>

Merging balance validation into a single post-order height computation eliminates redundant subtree scans. Encoding imbalance as the sentinel `-1` collapses validity and height into one integer return value and short-circuits ancestor evaluation as soon as any unbalanced subtree is discovered.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

An empty tree (`root == null`) has height `0` and is height-balanced by definition (`checkHeight(null) == 0 != -1`). Intercepting `leftHeight == -1` before evaluating `node.right` is required for correctness as well as early exit: without that guard, an unbalanced left subtree returning `-1` paired with a null right subtree returning `0` would satisfy $|-1 - 0| = 1 \le 1$ and falsely report a valid height of `1`.

</div>

Tracing `checkHeight` in post-order on the unbalanced input `root = [1,2,2,3,3,null,null,4,4]` shows each subtree height and the exact node where the balance invariant fails:

| Step | Post-order node | `leftHeight` | `rightHeight` | `\|left - right\|` | Returned value |
| --- | --- | --- | --- | --- | --- |
| 1 | `4` (left of `3L`) | `0` | `0` | `0` | `1` |
| 2 | `4` (right of `3L`) | `0` | `0` | `0` | `1` |
| 3 | `3` (left of `2L`) | `1` | `1` | `0` | `2` |
| 4 | `3` (right of `2L`) | `0` | `0` | `0` | `1` |
| 5 | `2` (left of `1`) | `2` | `1` | `1` | `3` |
| 6 | `2` (right of `1`) | `0` | `0` | `0` | `1` |
| 7 | `1` (root) | `3` | `1` | `2` (`> 1`) | `-1` (`false`) |

```kotlin
fun checkHeight(node: TreeNode?): Int {
    if (node == null) return 0

    val leftHeight = checkHeight(node.left)
    if (leftHeight == -1) return -1

    val rightHeight = checkHeight(node.right)
    if (rightHeight == -1) return -1

    if (abs(leftHeight - rightHeight) > 1) return -1

    return maxOf(leftHeight, rightHeight) + 1
}
return checkHeight(root) != -1
```

**Why use `-1` as a sentinel?** Valid subtree heights are non-negative integers, so `-1` is unambiguous. The first unbalanced subtree propagates `-1` directly to the root, short-circuiting unnecessary height calculations while avoiding auxiliary state (similar to the single-pass aggregation pattern in [5.4](binary-tree-maximum-path-sum.md)).

## Approach 1: Post-Order Height Check with Early Exit (Optimal)

```kotlin
class BalancedBinaryTree {
    /**
     * @param root tree root
     * @return     true iff height-balanced
     */
    fun isBalanced(root: TreeNode?): Boolean {
        fun checkHeight(node: TreeNode?): Int {
            if (node == null) return 0

            val leftHeight = checkHeight(node.left)
            if (leftHeight == -1) return -1

            val rightHeight = checkHeight(node.right)
            if (rightHeight == -1) return -1

            if (abs(leftHeight - rightHeight) > 1) return -1

            return maxOf(leftHeight, rightHeight) + 1
        }

        return checkHeight(root) != -1
    }
}
```

```java
public class BalancedBinaryTree {
    private int height(TreeNode node) {
        if (node == null) return 0;

        int left = height(node.left);
        if (left == -1) return -1;

        int right = height(node.right);
        if (right == -1) return -1;

        if (Math.abs(left - right) > 1) return -1;
        return Math.max(left, right) + 1;
    }

    /**
     * @param root tree root
     * @return     true iff height-balanced
     */
    public boolean isBalanced(TreeNode root) {
        return height(root) != -1;
    }
}
```

```cpp
#include <cstdlib>
#include <algorithm>

class BalancedBinaryTree {
    int height(TreeNode* node) {
        if (!node) return 0;

        int left = height(node->left);
        if (left == -1) return -1;

        int right = height(node->right);
        if (right == -1) return -1;

        if (std::abs(left - right) > 1) return -1;
        return std::max(left, right) + 1;
    }

public:
    /**
     * @param root tree root
     * @return     true iff height-balanced
     */
    bool isBalanced(TreeNode* root) {
        return height(root) != -1;
    }
};
```

```python
def is_balanced(root: Optional["TreeNode"]) -> bool:
    """
    @param root: tree root
    @return:     true iff height-balanced
    """
    def height(node):
        if not node:
            return 0

        left = height(node.left)
        if left == -1:
            return -1

        right = height(node.right)
        if right == -1:
            return -1

        if abs(left - right) > 1:
            return -1

        return max(left, right) + 1

    return height(root) != -1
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
    /// Returns `true` if the tree rooted at `root` is height-balanced.
    pub fn is_balanced(&self, root: Option<NodeIndex>) -> bool {
        self.check_height(root).is_some()
    }

    fn check_height(&self, node: Option<NodeIndex>) -> Option<usize> {
        let Some(idx) = node else { return Some(0) };

        let left = self.check_height(self.nodes[idx].left)?;
        let right = self.check_height(self.nodes[idx].right)?;

        if left.abs_diff(right) > 1 {
            return None;
        }

        Some(left.max(right) + 1)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     true iff height-balanced
    pub fn is_balanced(root: Option<Rc<RefCell<TreeNode>>>) -> bool {
        fn height(node: Option<Rc<RefCell<TreeNode>>>) -> i32 {
            let Some(n) = node else { return 0 };

            let left = height(n.borrow().left.clone());
            if left == -1 {
                return -1;
            }

            let right = height(n.borrow().right.clone());
            if right == -1 {
                return -1;
            }

            if (left - right).abs() > 1 {
                -1
            } else {
                left.max(right) + 1
            }
        }

        height(root) != -1
    }
}
```

## Dry Run

**Input:** `root = [1,2,2,3,3,null,null,4,4]`.

```
4 leaves: height 1.  3s: height 2.  left 2: left subtree 3 (h 2), right 3 (h 2) -> h 3.
right 2: height 1.  root 1: left 3 vs right 1 -> |2| > 1 -> -1 -> false
```

## Complexity

Let $n$ denote the number of nodes in the tree and $h$ denote its height.

**Time.** Each node is visited at most once:

$$
T(n) = O(n)
$$

In the algorithm, each call `checkHeight` performs constant work per node and returns immediately upon encountering `-1`, pruning any remaining sibling subtrees.

**Space.** Driven by the recursion stack depth $h$:

$$
S(n) = O(h)
$$

At any point during post-order traversal, the active call stack holds at most one root-to-leaf path of length $h$ (from $O(\log n)$ on a balanced tree to $O(n)$ on a skewed tree).

## Variants and Follow-Ups

- **Maximum Depth Of Binary Tree** ([5.1](maximum-depth-of-binary-tree.md)): Provides the underlying post-order height recurrence.
- **Follow-up question:** Why return `-1` instead of a `(balanced, height)` pair? Encoding the failure state as `-1` (or `None` in Rust's `Option<usize>`) combines validity and height into a single return value, achieving $O(n)$ time with no tuple allocations or shared mutable state.
