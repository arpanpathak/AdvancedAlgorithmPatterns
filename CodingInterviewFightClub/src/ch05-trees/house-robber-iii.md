# 5.25 House Robber III

> **Source**: [`src/main/kotlin/graph/HouseRobber3.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/HouseRobber3.kt)
> **Pattern**: two-state tree DP · **Core page**

## The Problem

Given a binary tree where each node stores a non-negative integer value representing the amount of money in a house, compute the maximum total amount that can be robbed without robbing any two **directly connected** (parent-child) nodes.

- Constraints: $0 \le n \le 10^4$.

## Examples

```
Example 1:
Input:  root = [3, 2, 3, null, 3, null, 1]
Output: 7
Explanation:
- Robbing root 3 forces skipping its children (2 and 3), allowing grandchildren 3 and 1 to be robbed: 3 + 3 + 1 = 7.
- Skipping root 3 allows robbing at most max(2, 3) + max(3, 1) = 6, so the maximum is 7.

Example 2:
Input:  root = [3, 4, 5, 1, 3, null, 1]
Output: 9
Explanation:
- Skipping root 3 allows robbing both children 4 and 5: 4 + 5 = 9.
- Robbing root 3 instead yields 3 + 1 + 3 + 1 = 8 < 9, so the maximum is 9.
```

<figure>
<img src="../figures/ch05_house_robber_iii.svg" alt="House Robber III diagram"/>
</figure>

## Intuition: Post-Order Two-State Dynamic Programming

Trace the decision bottom-up on `root = [3,2,3,null,3,null,1]`, where root `3` has left child `2` (with right leaf `3`) and right child `3` (with right leaf `1`). At left child `2`, robbing `2` yields `2` (forcing leaf `3` to be skipped), whereas skipping `2` allows robbing leaf `3` for a total of `3`; node `2` therefore reports the pair `(rob = 2, skip = 3)` to its parent. Symmetrically, right child `3` reports `(rob = 3, skip = 1)`. At root `3`, robbing the root adds both children's `skip` values (`3 + 3 + 1 = 7`), whereas skipping the root takes the better option from each child (`max(2, 3) + max(3, 1) = 6`), giving `7`.

A direct top-down recursion `rob(u)` on a node $u$ compares taking $u$ plus its four grandchildren against skipping $u$ and taking its two children. Because `rob(u)` invokes both `rob(u.left)` and `rob(u.left.left)` (as well as `rob(u.left.right)`), the same grandchild subtrees are evaluated repeatedly across overlapping call paths, resulting in exponential time complexity $\Omega(2^h)$ on a tree of height $h$. Adding a memoization hash map over node pointers restores linear time at the cost of per-node hashing overhead and $O(n)$ extra heap memory for an $n$-node tree.

The problem computes the maximum-weight independent set of a rooted binary tree. For any subtree rooted at node $u$, every constraint imposed on $u$'s parent depends solely on whether $u$ is included or excluded. Define the two-component post-order state $\text{dp}(u) = (\text{rob}(u),\, \text{skip}(u))$, where $\text{rob}(u)$ is the maximum loot in $u$'s subtree when $u$ is robbed, $\text{skip}(u)$ is the maximum loot when $u$ is skipped, and $\text{left}(u)$ and $\text{right}(u)$ denote the left and right children of $u$:

$$
\text{rob}(u) = u.\text{val} + \text{skip}(\text{left}(u)) + \text{skip}(\text{right}(u))
$$

In the algorithm, robbing `node` adds `node.val` to the `skip` components (`left[1]` and `right[1]`) returned by both children so no parent-child edge has both endpoints selected.

$$
\text{skip}(u) = \max\bigl(\text{rob}(\text{left}(u)),\, \text{skip}(\text{left}(u))\bigr) + \max\bigl(\text{rob}(\text{right}(u)),\, \text{skip}(\text{right}(u))\bigr)
$$

In the algorithm, skipping `node` decouples both child subtrees so each child independently contributes the larger of its `rob` and `skip` totals.

With base case $\text{dp}(\text{null}) = (0, 0)$, each parent consumes both components from each child once during a post-order traversal, so no subproblem is recomputed and no memoization map is required.

<div class="callout keyidea">
<span class="label">Key idea</span>

Returning the pair `[robHere, skipHere]` from every post-order call lifts the include-or-exclude recurrence of [2.4](../ch02-dynamic-programming/house-robber.md) from a linear array to a binary tree. Robbing `node` forces both children into their `skip` state (`left[1]` and `right[1]`), whereas skipping `node` decouples both subtrees so each child independently takes `max(rob, skip)`.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Assuming that skipping `node` forces both children to be robbed (`skipHere = left[0] + right[0]`) is incorrect. On a tree containing two consecutive low-value levels such as `[4,1,null,2,null,3]`, the optimal independent set selects `4` and `3` while skipping two adjacent nodes (`1` and `2`). Computing `skipHere = maxOf(left[0], left[1]) + maxOf(right[0], right[1])` preserves the option to skip a child even when its parent is skipped.

</div>

The table below traces the post-order state progression on `root = [3,2,3,null,3,null,1]`:

| Step | Node Visited (Post-Order) | Left State `(rob, skip)` | Right State `(rob, skip)` | `robHere` | `skipHere` | Returned Pair |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `3` (right child of `2`) | `(0, 0)` | `(0, 0)` | `3 + 0 + 0 = 3` | `0 + 0 = 0` | `(3, 0)` |
| 2 | `2` (left child of root) | `(0, 0)` | `(3, 0)` | `2 + 0 + 0 = 2` | `0 + max(3, 0) = 3` | `(2, 3)` |
| 3 | `1` (right child of `3`) | `(0, 0)` | `(0, 0)` | `1 + 0 + 0 = 1` | `0 + 0 = 0` | `(1, 0)` |
| 4 | `3` (right child of root) | `(0, 0)` | `(1, 0)` | `3 + 0 + 0 = 3` | `0 + max(1, 0) = 1` | `(3, 1)` |
| 5 | `3` (root) | `(2, 3)` | `(3, 1)` | `3 + 3 + 1 = 7` | `max(2, 3) + max(3, 1) = 6` | `(7, 6)` |

```kotlin
fun dfs(node: TreeNode?): IntArray {
    if (node == null) return intArrayOf(0, 0)

    val left = dfs(node.left)
    val right = dfs(node.right)

    val robHere = node.`val` + left[1] + right[1]
    val skipHere = maxOf(left[0], left[1]) + maxOf(right[0], right[1])

    return intArrayOf(robHere, skipHere)
}
return maxOf(dfs(root)[0], dfs(root)[1])
```

**Why a two-state return is required.** The decision at a parent depends on both options for each child: robbing the parent forces both children to be skipped, whereas skipping the parent allows each child independently to take its better option. This extends the include-or-exclude recurrence from [2.4](../ch02-dynamic-programming/house-robber.md) from a linear array to a binary tree.

## Approach 1: Memoized Depth-First Search Over Node and State

A top-down recursion `rob(node, canRob)` with a memoization map over `(node, canRob)` pairs achieves the same asymptotic time complexity, at the cost of hash map overhead.

## Approach 2: Post-Order Pair Dynamic Programming (Optimal)

```kotlin
class HouseRobber3 {
    /**
     * @param root tree root
     * @return     max loot
     */
    fun rob(root: TreeNode?): Int {
        fun dfs(node: TreeNode?): IntArray {
            if (node == null) return intArrayOf(0, 0)

            val left = dfs(node.left)
            val right = dfs(node.right)

            val robHere = node.`val` + left[1] + right[1]
            val skipHere = maxOf(left[0], left[1]) + maxOf(right[0], right[1])

            return intArrayOf(robHere, skipHere)
        }

        val result = dfs(root)
        return maxOf(result[0], result[1])
    }
}
```

```java
public class HouseRobberIII {
    private int[] dfs(TreeNode node) {
        if (node == null) return new int[]{0, 0};

        int[] left = dfs(node.left);
        int[] right = dfs(node.right);

        int rob = node.val + left[1] + right[1];
        int skip = Math.max(left[0], left[1]) + Math.max(right[0], right[1]);

        return new int[]{rob, skip};
    }

    /**
     * @param root tree root
     * @return     max loot
     */
    public int rob(TreeNode root) {
        int[] result = dfs(root);
        return Math.max(result[0], result[1]);
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class HouseRobberIII {
    std::vector<int> dfs(TreeNode* node) {
        if (!node) return {0, 0};

        auto left = dfs(node->left);
        auto right = dfs(node->right);

        int rob = node->val + left[1] + right[1];
        int skip = std::max(left[0], left[1]) + std::max(right[0], right[1]);

        return {rob, skip};
    }

public:
    /**
     * @param root tree root
     * @return     max loot
     */
    int rob(TreeNode* root) {
        auto result = dfs(root);
        return std::max(result[0], result[1]);
    }
};
```

```python
def rob(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     max loot
    """
    def dfs(node):
        if not node:
            return (0, 0)

        left = dfs(node.left)
        right = dfs(node.right)

        rob_here = node.val + left[1] + right[1]
        skip_here = max(left) + max(right)

        return (rob_here, skip_here)

    return max(dfs(root))
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn rob(nodes: &[Node], root: Option<NodeIndex>) -> i32 {
    fn dfs(nodes: &[Node], idx: Option<NodeIndex>) -> (i32, i32) {
        let Some(i) = idx else {
            return (0, 0);
        };

        let left = dfs(nodes, nodes[i].left);
        let right = dfs(nodes, nodes[i].right);

        let rob_here = nodes[i].val + left.1 + right.1;
        let skip_here = left.0.max(left.1) + right.0.max(right.1);
        (rob_here, skip_here)
    }

    let (rob_root, skip_root) = dfs(nodes, root);
    rob_root.max(skip_root)
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     max loot
    pub fn rob(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: Option<Rc<RefCell<TreeNode>>>) -> (i32, i32) {
            let Some(n) = node else {
                return (0, 0);
            };
            let n = n.borrow();

            let left = dfs(n.left.clone());
            let right = dfs(n.right.clone());

            let rob_here = n.val + left.1 + right.1;
            let skip_here = left.0.max(left.1) + right.0.max(right.1);
            (rob_here, skip_here)
        }

        let (rob_root, skip_root) = dfs(root);
        rob_root.max(skip_root)
    }
}
```

## Dry Run

**Input:** `root = [3,2,3,null,3,null,1]`.

```
leaf 3: (3, 0).  leaf 1: (1, 0).
node 2 (right 3): rob = 2 + 0 + 0 = 2.  skip = 0 + 3 = 3.  -> (2, 3).
node 3 (right 1): rob = 3 + 0 + 0 = 3.  skip = 0 + 1 = 1.  -> (3, 1).
root 3 (left 2, right 3): rob = 3 + 3 + 1 = 7.  skip = max(2,3) + max(3,1) = 3 + 3 = 6.
Output: max(7, 6) = 7 ✓
```

## Complexity

**Time.** Let $n$ be the number of nodes in the tree. Each node is visited once in post-order:

$$
T(n) = O(n)
$$

Each node combines the two-element pairs returned by its children in constant time, eliminating all overlapping grandchild subproblems.

**Space.** Let $h$ be the height of the tree. The recursion stack depth equals $h$:

$$
S(n) = O(h)
$$

Each active call frame holds a fixed pair of integers, so memory scales with tree height ($O(\log n)$ for balanced trees and $O(n)$ for skewed trees).

## Variants and Follow-Ups

- **House Robber** ([2.4](../ch02-dynamic-programming/house-robber.md)): the linear-array predecessor of this tree dynamic programming formulation.
- **Binary Tree Maximum Path Sum** ([5.4](binary-tree-maximum-path-sum.md)): shares the post-order structured-return discipline across tree levels.
- **Interview follow-up:** "Why return two values per node?" A parent requires two distinct quantities from each child: the best result when the child is excluded (needed if the parent is robbed) and the unconstrained best result (needed if the parent is skipped). A single scalar cannot encode both constraints simultaneously, so the pair forms the minimal complete interface between adjacent levels.
