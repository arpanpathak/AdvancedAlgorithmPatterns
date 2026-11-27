# 5.16 Delete Node In A BST

> **Source:** [`src/main/kotlin/tree/bst/DeleteNodeinABST.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/DeleteNodeinABST.kt)
> **Pattern:** BST search and successor splice · **Core page**

## The Problem

Given the root of a binary search tree (BST) and a target integer `key`, delete the node with value `key` from the tree and return the root of the resulting valid BST. If `key` is not present, return the tree unchanged.

- Constraints: $0 \le n \le 10^4$.

## Examples

```
Example 1:
Input:  root = [5, 3, 6, 2, 4, null, 7], key = 3
Output: [5, 4, 6, 2, null, null, 7]
Explanation:
- Node 3 has two children (left = 2, right = 4), so its inorder successor is 4 (the minimum value in its right subtree).
- Replacing 3 with 4 and removing the original leaf 4 yields [5, 4, 6, 2, null, null, 7], which preserves the BST invariant.

Example 2:
Input:  root = [5, 3, 6, 2, 4, null, 7], key = 0
Output: [5, 3, 6, 2, 4, null, 7]
Explanation:
- Searching left from 5 -> 3 -> 2 -> null does not find 0, so the tree is returned unchanged.
```

<figure>
<img src="../figures/ch05_delete_node_in_a_bst.svg" alt="Delete Node In A BST diagram"/>
</figure>

## Intuition: Search and Handle 0, 1, or 2 Children

Trace the deletion on `root = [5,3,6,2,4,null,7]` with `key = 3`. Starting at root `5`, because `3 < 5`, the search moves left to node `3` and leaves the right subtree (`6` and `7`) untouched. At node `3`, both children (`2` and `4`) exist, so detaching `3` directly would orphan one of them. Instead, the smallest key in node `3`'s right subtree (`4`) overwrites `3`, and the duplicate leaf `4` is detached from the right subtree, yielding `[5,4,6,2,null,null,7]`.

A brute-force deletion strategy collects all remaining $n - 1$ keys from an $n$-node tree through an inorder traversal and constructs a fresh binary search tree from scratch. Although this guarantees valid ordering, it traverses every node regardless of tree balance and requires $\Theta(n)$ time and $\Theta(n)$ auxiliary memory even when the target sits near the root. A second brute-force attempt that promotes one child arbitrarily and re-inserts the orphaned subtree can degrade tree height and still visits the entire relocated subtree.

In a binary search tree of height $h$ (the number of edges on the longest root-to-leaf path), every node $u$ satisfies the strict ordering invariant $\max(\text{left}(u)) < u.\text{val} < \min(\text{right}(u))$, where $\text{left}(u)$ and $\text{right}(u)$ denote the left and right subtrees of $u$. Locating `key` therefore follows a single root-to-leaf path of length at most $h$, descending left when `key < root.val` and right when `key > root.val`. Once the target node $u$ is reached, three structural cases arise:

- **0 children (leaf):** return `null` so the parent detaches the node.
- **1 child:** return the non-null child so it replaces the deleted node in the parent link.
- **2 children:** overwrite the target value with its **inorder successor** $s = \min(\text{right}(u))$, the minimum key in `u.right`, then recursively delete $s$ from the right subtree.

Because $s$ is the minimum key in `u.right`, it satisfies $\max(\text{left}(u)) < s < x$ for every remaining key $x$ in `u.right`. In the algorithm, overwriting `u.val` with $s$ preserves ordering against both subtrees, and deleting $s$ from `u.right` reduces strictly to the 0-child or 1-child case because the minimum node of any BST has an empty left child.

<div class="callout keyidea">
<span class="label">Key idea</span>

Returning the updated subtree root from every recursive call `deleteNode(node, key)` eliminates parent pointers and unifies all three structural cases. In the 2-child case, replacing `node.val` with the inorder successor $s = \min(\text{right}(\text{node}))$ and invoking `deleteNode(node.right, s)` preserves the global BST invariant while bounding total work to $O(h)$ along a single root-to-leaf path.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Deleting the root of the entire tree changes the top-level reference whenever the root has zero or one child, so callers must retain the return value of `deleteNode(root, key)`. If `key` is absent from the tree, the search reaches `null` and returns `null` without mutating ancestor links; omitting the reassignment `root.left = deleteNode(root.left, key)` or `root.right = deleteNode(root.right, key)` prevents child detachment in the 0-child and 1-child cases.

</div>

The table below traces `root = [5,3,6,2,4,null,7]` with `key = 3`:

| Step | Active Call | Comparison / Case | Action Taken | Return Value |
| --- | --- | --- | --- | --- |
| 1 | `deleteNode(5, 3)` | `3 < 5` | Descend left into node `3` | Pending `5.left` |
| 2 | `deleteNode(3, 3)` | `3 == 3`, two children (`2`, `4`) | Compute `minValue(4) = 4`, overwrite node value `3 -> 4` | Pending `4.right` |
| 3 | `deleteNode(4, 4)` | `4 == 4`, `left == null` | Detach leaf by returning `right` (`null`) | `null` |
| 4 | Unwind at node `4` | Reattach `right = null` | Subtree rooted at `4` has `left = 2`, `right = null` | Node `4` |
| 5 | Unwind at node `5` | Reattach `left = 4` | Tree becomes `[5,4,6,2,null,null,7]` | Node `5` |

```kotlin
fun deleteNode(root: TreeNode?, key: Int): TreeNode? = when {
    root == null -> null
    key < root.`val` -> root.apply { left = deleteNode(left, key) }
    key > root.`val` -> root.apply { right = deleteNode(right, key) }
    else -> when {
        root.left == null -> root.right
        root.right == null -> root.left
        else -> {
            root.`val` = minValue(root.right!!)      // successor value
            root.right = deleteNode(root.right, root.`val`)   // delete the successor
            root
        }
    }
}
```

**Why recursion governs the design.** Each recursive call returns the updated root of its subtree, and the caller assigns that return value back to `left` or `right`. This follows the [5.0](pattern-primer.md) "return the new root" contract without requiring explicit parent pointers.

## Approach 1: Search and Successor Splice (Optimal)

```kotlin
class DeleteNodeinABST {
    /**
     * @param root BST root
     * @param key  value to delete
     * @return     new root
     */
    fun deleteNode(root: TreeNode?, key: Int): TreeNode? {
        return when {
            root == null -> null
            key < root.`val` -> root.apply { left = deleteNode(left, key) }
            key > root.`val` -> root.apply { right = deleteNode(right, key) }
            else -> when {
                root.left == null -> root.right
                root.right == null -> root.left
                else -> {
                    root.`val` = minValue(root.right!!)
                    root.right = deleteNode(root.right, root.`val`)
                    root
                }
            }
        }
    }

    private fun minValue(node: TreeNode): Int {
        var current = node
        while (current.left != null) current = current.left!!
        return current.`val`
    }
}
```

```java
public class DeleteNodeInABST {
    /**
     * @param root BST root
     * @param key  value to delete
     * @return     new root
     */
    public TreeNode deleteNode(TreeNode root, int key) {
        if (root == null) return null;

        if (key < root.val) { root.left = deleteNode(root.left, key); return root; }
        if (key > root.val) { root.right = deleteNode(root.right, key); return root; }

        if (root.left == null) return root.right;
        if (root.right == null) return root.left;

        root.val = minValue(root.right);                    // successor
        root.right = deleteNode(root.right, root.val);      // delete the successor
        return root;
    }

    private int minValue(TreeNode node) {
        while (node.left != null) node = node.left;
        return node.val;
    }
}
```

```cpp
class DeleteNodeInABST {
    int minValue(TreeNode* node) {
        while (node->left) node = node->left;
        return node->val;
    }

public:
    /**
     * @param root BST root
     * @param key  value to delete
     * @return     new root
     */
    TreeNode* deleteNode(TreeNode* root, int key) {
        if (!root) return nullptr;

        if (key < root->val) { root->left = deleteNode(root->left, key); return root; }
        if (key > root->val) { root->right = deleteNode(root->right, key); return root; }

        if (!root->left) return root->right;
        if (!root->right) return root->left;

        root->val = minValue(root->right);                  // successor
        root->right = deleteNode(root->right, root->val);   // delete the successor
        return root;
    }
};
```

```python
def delete_node(root: Optional["TreeNode"], key: int) -> Optional["TreeNode"]:
    """
    @param root: BST root
    @param key:  value to delete
    @return:     new root
    """
    if not root:
        return None

    if key < root.val:
        root.left = delete_node(root.left, key)
        return root
    if key > root.val:
        root.right = delete_node(root.right, key)
        return root

    if not root.left:
        return root.right
    if not root.right:
        return root.left

    def min_value(node):
        while node.left:
            node = node.left

        return node.val

    root.val = min_value(root.right)                 # successor
    root.right = delete_node(root.right, root.val)   # delete the successor
    return root
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub struct TreeArena {
    pub nodes: Vec<Node>,
}

impl TreeArena {
    /// Deletes `key` from the BST rooted at `root` and returns the new subtree root.
    pub fn delete_node(&mut self, root: Option<NodeIndex>, key: i32) -> Option<NodeIndex> {
        let idx = root?;
        let (val, left, right) = (
            self.nodes[idx].val,
            self.nodes[idx].left,
            self.nodes[idx].right,
        );

        if key < val {
            self.nodes[idx].left = self.delete_node(left, key);
            return Some(idx);
        }
        if key > val {
            self.nodes[idx].right = self.delete_node(right, key);
            return Some(idx);
        }

        if left.is_none() {
            return right;
        }
        let Some(right_idx) = right else {
            return left;
        };

        let successor = self.min_value(right_idx);
        self.nodes[idx].val = successor;
        self.nodes[idx].right = self.delete_node(Some(right_idx), successor);
        Some(idx)
    }

    fn min_value(&self, mut idx: NodeIndex) -> i32 {
        while let Some(left) = self.nodes[idx].left {
            idx = left;
        }
        self.nodes[idx].val
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root
    /// @param key  value to delete
    /// @return     new root
    pub fn delete_node(
        root: Option<Rc<RefCell<TreeNode>>>,
        key: i32,
    ) -> Option<Rc<RefCell<TreeNode>>> {
        fn min_value(mut node: Rc<RefCell<TreeNode>>) -> i32 {
            loop {
                let next = node.borrow().left.clone();
                match next {
                    Some(left) => node = left,
                    None => return node.borrow().val,
                }
            }
        }

        let node = root?;
        let (val, left, right) = {
            let borrowed = node.borrow();
            (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
        };

        if key < val {
            node.borrow_mut().left = Self::delete_node(left, key);
            return Some(node);
        }
        if key > val {
            node.borrow_mut().right = Self::delete_node(right, key);
            return Some(node);
        }

        if left.is_none() {
            return right;
        }
        let Some(right_node) = right else {
            return left;
        };

        let successor = min_value(right_node.clone());
        node.borrow_mut().val = successor;
        node.borrow_mut().right = Self::delete_node(Some(right_node), successor);
        Some(node)
    }
}
```

## Dry Run

**Input:** `root = [5,3,6,2,4,null,7]`, `key = 3`.

```
deleteNode(5, 3): 3 < 5 -> left = deleteNode(3, 3)
  deleteNode(3, 3): found.  two children:
    minValue(4-subtree) = 4.  root.val = 4.
    right = deleteNode(4, 4): found, left null -> return right (null).
    3's node now: val 4, left 2, right null.  return it.
left = 4-node.  return 5-node.

Output: [5,4,6,2,null,null,7] ✓
```

The successor (4) replaces the value 3 in place, and the original node containing 4 (a leaf) is removed by the recursive call. A leaf deletion returns `null`, and a single-child deletion returns that child; both propagate upward through the parent `left` and `right` link assignments.

## Complexity

**Time.** Let $n$ be the number of nodes in the tree and $h$ be the tree height. Both the search for `key` and any subsequent descent to the inorder successor follow a single root-to-leaf path bounded by $h$:

$$
T(n) = O(h)
$$

At each step the algorithm moves down one edge by comparing `key` (or the successor value $s$) against the current node, so total work scales with tree height ($O(\log n)$ for balanced trees and $O(n)$ for skewed trees).

**Space.** The recursion call stack stores one frame per visited ancestor along that root-to-leaf path of length at most $h$:

$$
S(n) = O(h)
$$

Because deletion mutates pointers in place without allocating auxiliary containers, memory usage equals the maximum call-stack depth.

## Variants and Follow-Ups

- **Insert Into A BST:** the simpler insertion counterpart that follows the same recursive root-return contract.
- **Validate BST and Recover BST** ([5.11](recover-binary-search-tree.md)): related problems centered on enforcing the BST ordering invariant.
- **Interview follow-up:** "Why use the inorder successor rather than the inorder predecessor?" Both choices are valid. The successor (minimum of the right subtree) and the predecessor (maximum of the left subtree) each satisfy the ordering bounds relative to both subtrees. The two-child case requires replacing the target with one of these two boundary values, and the recursive deletion removes the duplicate while preserving the BST structure.
