# 5.34 Binary Search Tree To Greater Sum Tree

> **Source**: [`src/main/kotlin/graph/bst/BinarySearchTreeToGreaterSumTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/bst/BinarySearchTreeToGreaterSumTree.kt)
> **Pattern**: Reverse in-order accumulation · **Core page**

## The Problem

Given the `root` of a Binary Search Tree (BST) with distinct integer keys, transform it in place into a **Greater Sum Tree** such that every node's original key is replaced by the sum of all keys in the BST that are greater than or equal to that original key. Return the root of the modified tree.

- Constraints: $1 \le n \le 100$, where $n$ is the number of nodes; $0 \le \text{node.val} \le 100$; all node values are unique.

## Examples

```
Example 1:
Input:  root = [4, 1, 6, 0, 2, 5, 7, null, null, null, 3, null, null, null, 8]
Output: [30, 36, 21, 36, 35, 26, 15, null, null, null, 33, null, null, null, 8]
Explanation:
- Descending keys are 8, 7, 6, 5, 4, 3, 2, 1, 0.
- Suffix sums replace each key: 8 -> 8, 7 -> 8+7 = 15, 6 -> 15+6 = 21, 5 -> 21+5 = 26,
  4 -> 26+4 = 30, 3 -> 30+3 = 33, 2 -> 33+2 = 35, 1 -> 35+1 = 36, 0 -> 36+0 = 36.

Example 2:
Input:  root = [0, null, 1]
Output: [1, null, 1]
Explanation:
- Descending keys are 1, 0.
- Key 1 has no larger keys, so it remains 1; key 0 becomes 0 + 1 = 1.
```

<figure>
<img src="../figures/ch05_binary_search_tree_to_greater_sum_tree.svg" alt="Binary Search Tree To Greater Sum Tree diagram"/>
</figure>

## Intuition: Reverse In-Order Traversal Accumulates Suffix Sums

On the example BST `root = [4,1,6,0,2,5,7,null,null,null,3,null,null,null,8]`, the keys in descending order are `8, 7, 6, 5, 4, 3, 2, 1, 0`. Starting at the rightmost node `8` with a running total of `0` and walking from largest key to smallest key produces each node's Greater Sum value directly: `8` becomes `0 + 8 = 8`, `7` becomes `8 + 7 = 15`, `6` becomes `15 + 6 = 21`, `5` becomes `21 + 5 = 26`, and root `4` becomes `26 + 4 = 30`.

Let $n$ denote the number of nodes in the BST. A brute-force baseline visits each node $u$ and performs a full tree scan to sum every node $v$ whose key satisfies $v.\text{val} \ge u.\text{val}$, running in $O(n^2)$ time. A second baseline collects all $n$ keys into an auxiliary array via standard ascending in-order traversal, computes suffix sums over the array, and writes the updated keys back in a subsequent pass; while linear in time, it requires $O(n)$ extra heap memory and multiple traversals.

Let $k_1 < k_2 < \dots < k_n$ denote the sorted sequence of distinct keys in the BST. For the $i$-th smallest key $k_i$, the target Greater Sum Tree value is the suffix sum $S_i$ over all indices $j$ from $i$ to $n$, with base case $S_{n+1} = 0$:

$$
S_i = \sum_{j=i}^{n} k_j = k_i + S_{i+1}, \qquad S_{n+1} = 0
$$

In the algorithm, reversing the standard in-order traversal to `right`, `node`, `left` visits keys in strictly descending order $k_n, k_{n-1}, \dots, k_1$; upon arriving at the node holding $k_i$, the single running scalar `sum` already holds $S_{i+1}$, so adding `node.val` to `sum` and writing `sum` back into `node.val` establishes $S_i$ in place before descending into the left subtree.

<div class="callout keyidea">
<span class="label">Key idea</span>

Replacing every BST key with the sum of all greater-or-equal keys is equivalent to computing suffix sums over the sorted key sequence. Traversing in reverse in-order (`right -> node -> left`) visits keys from largest to smallest so a single running accumulator `sum` supplies each node's exact suffix sum in $O(n)$ time and $O(h)$ stack space.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Updating `sum += node.val` must precede `node.val = sum`; reversing those two statements overwrites the original key before it contributes to the running total. Furthermore, when `sum` is stored as an instance field (as in Java or C++), resetting `sum = 0` at the entry of `bstToGst` prevents accumulated totals from leaking across repeated invocations on the same instance.

</div>

Tracing the reverse in-order walk on `root = [4,1,6,0,2,5,7,null,null,null,3,null,null,null,8]` demonstrates how each node receives its exact suffix sum upon arrival:

| Step | Visited node (original key) | `sum` before | `sum` after (`node.val`) | Next branch |
| --- | --- | --- | --- | --- |
| 1 | `8` | `0` | `8` | left (`null`) |
| 2 | `7` | `8` | `15` | left (`null`) |
| 3 | `6` | `15` | `21` | left (`5`) |
| 4 | `5` | `21` | `26` | left (`null`) |
| 5 | `4` | `26` | `30` | left (`1`) |
| 6 | `3` | `30` | `33` | left (`null`) |
| 7 | `2` | `33` | `35` | left (`null`) |
| 8 | `1` | `35` | `36` | left (`0`) |
| 9 | `0` | `36` | `36` | left (`null`) |

```kotlin
var sum = 0

fun bstToGst(root: TreeNode?): TreeNode? {
    if (root != null) {
        bstToGst(root.right)
        sum += root.`val`
        root.`val` = sum
        bstToGst(root.left)
    }
    return root
}
```

## Approach 1: Reverse In-Order Accumulation (Optimal)

```kotlin
class BinarySearchTreeToGreaterSumTree {
    /**
     * @param root BST root
     * @return     greater-sum tree root
     */
    fun bstToGst(root: TreeNode?): TreeNode? {
        var sum = 0

        fun dfs(node: TreeNode?) {
            if (node == null) return

            dfs(node.right)
            sum += node.`val`
            node.`val` = sum
            dfs(node.left)
        }

        dfs(root)
        return root
    }
}
```

```java
public class BinarySearchTreeToGreaterSumTree {
    private int sum = 0;

    private void dfs(TreeNode node) {
        if (node == null) return;

        dfs(node.right);
        sum += node.val;
        node.val = sum;
        dfs(node.left);
    }

    /**
     * @param root BST root
     * @return     greater-sum tree root
     */
    public TreeNode bstToGst(TreeNode root) {
        sum = 0;
        dfs(root);
        return root;
    }
}
```

```cpp
class BinarySearchTreeToGreaterSumTree {
    int sum = 0;

    void dfs(TreeNode* node) {
        if (!node) return;

        dfs(node->right);
        sum += node->val;
        node->val = sum;
        dfs(node->left);
    }

public:
    /**
     * @param root BST root
     * @return     greater-sum tree root
     */
    TreeNode* bstToGst(TreeNode* root) {
        sum = 0;
        dfs(root);
        return root;
    }
};
```

```python
def bst_to_gst(root: Optional["TreeNode"]) -> Optional["TreeNode"]:
    """
    @param root: BST root
    @return:     greater-sum tree root
    """
    total = 0

    def dfs(node):
        nonlocal total
        if not node:
            return

        dfs(node.right)
        total += node.val
        node.val = total
        dfs(node.left)

    dfs(root)
    return root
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
    /// Transforms the BST rooted at `root` into a greater-sum tree in place.
    pub fn bst_to_gst(&mut self, root: Option<NodeIndex>) {
        let mut running_sum = 0;
        self.reverse_inorder(root, &mut running_sum);
    }

    fn reverse_inorder(&mut self, node: Option<NodeIndex>, running_sum: &mut i32) {
        let Some(idx) = node else { return };

        let right = self.nodes[idx].right;
        let left = self.nodes[idx].left;

        self.reverse_inorder(right, running_sum);
        *running_sum += self.nodes[idx].val;
        self.nodes[idx].val = *running_sum;
        self.reverse_inorder(left, running_sum);
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root
    /// @return     greater-sum tree root
    pub fn bst_to_gst(root: Option<Rc<RefCell<TreeNode>>>) -> Option<Rc<RefCell<TreeNode>>> {
        fn dfs(node: Option<Rc<RefCell<TreeNode>>>, sum: &mut i32) {
            let Some(n) = node else { return };

            dfs(n.borrow().right.clone(), sum);
            *sum += n.borrow().val;
            n.borrow_mut().val = *sum;
            dfs(n.borrow().left.clone(), sum);
        }

        dfs(root.clone(), &mut 0);
        root
    }
}
```

## Dry Run

**Input:** `root = [4,1,6,0,2,5,7,null,null,null,3,null,null,null,8]`.

```
reverse inorder: 8 -> sum 8, val 8.  7 -> 15.  6 -> 21.  5 -> 26.  4 -> 30.
3 -> 33.  2 -> 35.  1 -> 36.  0 -> 36.
Output matches the expected tree
```

## Complexity

Let $n$ denote the number of nodes in the BST and $h$ denote its height.

**Time.** Each node is visited once during the single reverse in-order traversal:

$$
T(n) = O(n)
$$

At each node, the algorithm executes one addition and one in-place assignment to `node.val`, performing constant work per visit.

**Space.** Driven by the recursion stack depth $h$:

$$
S(n) = O(h)
$$

Besides the single scalar `sum`, the only auxiliary memory is the recursion call stack along the active root-to-leaf path of length at most $h$.

## Variants and Follow-Ups

- **Binary Tree Inorder Traversal (Iterative)** ([5.6](binary-tree-inorder-traversal-iterative.md)): Presents the standard ascending in-order traversal and its explicit-stack formulation.
- **Follow-up question:** Why does reverse in-order traversal suffice? The sum of all keys greater than or equal to a given key corresponds to a suffix sum over the sorted key sequence. Traversing in descending order computes every suffix sum in a single pass using one scalar accumulator.
