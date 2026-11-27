# 5.11 Recover Binary Search Tree

> **Source:** [`src/main/kotlin/tree/bst/RecoverBinarySearchTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/RecoverBinarySearchTree.kt)
> **Pattern:** In-order detection of swapped nodes · **Core page**

## The Problem

Two nodes of a binary search tree (BST) have been swapped by mistake. Restore the tree **without changing its structure**, using $O(1)$ auxiliary space beyond the recursion stack (or true $O(1)$ space with Morris traversal).

- Constraints: $2 \le n \le 10^4$; exactly two nodes are swapped.

## Examples

```
Example 1:
Input:  root = [1, 3, null, null, 2]
Output: [3, 1, null, null, 2]
Explanation:
- Inorder traversal of the corrupted tree visits [3, 2, 1], showing two inversions: 3 > 2 and 2 > 1.
- The first inversion gives first = 3 and the final inversion gives second = 1; swapping 3 and 1 restores the sorted inorder sequence [1, 2, 3].

Example 2:
Input:  root = [3, 1, 4, null, null, 2]
Output: [2, 1, 4, null, null, 3]
Explanation:
- Inorder traversal visits [1, 3, 2, 4], showing a single adjacent inversion 3 > 2.
- Swapping 3 and 2 restores the valid BST with inorder sequence [1, 2, 3, 4].
```

<figure>
<img src="../figures/ch05_recover_binary_search_tree.svg" alt="Recover Binary Search Tree diagram"/>
</figure>

## Intuition: Detecting Inversions in an In-Order Walk

An in-order walk of a valid BST visits its keys in strictly increasing order, so swapping two nodes leaves an immediate signature as one or two downward steps. In the first example `[1,3,null,null,2]`, the sorted order `1, 2, 3` has `1` and `3` swapped, so an in-order walk sees `3, 2, 1` and flags two drops: `3 > 2` and `2 > 1`. The larger misplaced node (`3`) is the left element of the first drop, and the smaller misplaced node (`1`) is the right element of the final drop. In the second example `[3,1,4,null,null,2]`, the in-order walk sees `1, 3, 2, 4` and flags only one drop, `3 > 2`, because `2` and `3` were adjacent in sorted order; once again, `3` is the left element of the first drop and `2` is the right element of the final (and only) drop.

A baseline approach collects all $n$ node values during an in-order traversal into an auxiliary array, sorts the array in $O(n \log n)$ time, and writes the sorted values back into the tree in a second pass. This baseline wastes $\Theta(n)$ heap memory and incurs comparison-sorting overhead despite knowing that exactly two elements are out of place.

Formally, let $a_1 < a_2 < \dots < a_n$ denote the strictly increasing in-order sequence of the $n$ nodes in a valid BST, and suppose two distinct elements $a_i$ and $a_j$ at positions $i < j$ are swapped. Placing the larger value $a_j$ at position $i$ and the smaller value $a_i$ at position $j$ creates **either one or two descending adjacent pairs** (`prev.val > node.val`):

- If $j = i + 1$ (an *adjacent* swap, such as `[1, 3, 2, 4]`), exactly one inversion occurs: $(a_j, a_i) = (3, 2)$.
- If $j > i + 1$ (a *non-adjacent* swap, such as `[1, 4, 3, 2, 5]`), exactly two inversions occur: $(a_j, a_{i+1}) = (4, 3)$ and $(a_{j-1}, a_i) = (3, 2)$.

In both cases, the larger misplaced node $a_j$ is the left element (`prev`) of the first inversion, and the smaller misplaced node $a_i$ is the right element (`node`) of the final inversion. Translating this directly into pointer updates during an in-order walk (as in [5.7](binary-tree-inorder-traversal-iterative.md)), locking `first = prev` on the first violation and overwriting `second = node` on every violation locates both nodes in one $O(n)$ pass without materializing the sequence.

<div class="callout keyidea">
<span class="label">Key idea</span>

Recording `first = prev` once on the first ordering violation (`prev.val > node.val`) and unconditionally updating `second = node` on every violation unifies adjacent and non-adjacent swaps. After the in-order traversal completes, swapping `first.val` and `second.val` restores the BST invariant in place.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two subtle mistakes corrupt recovery. First, terminating the traversal immediately upon encountering the first inversion fails for all non-adjacent swaps, because `second` initially captures the intermediate neighbor $a_{i+1}$ rather than the true second misplaced node $a_i$. Second, initializing `prev` to a sentinel scalar such as `Int.MIN_VALUE` fails if a valid node itself stores `Int.MIN_VALUE`; tracking a nullable `TreeNode?` reference (`prev = null`) eliminates value-range collisions entirely.

</div>

Tracing `root = [1,3,null,null,2]` (whose corrupted in-order sequence is `3, 2, 1`, representing a non-adjacent swap of `1` and `3`) shows how `first` stays locked while `second` updates on the second inversion:

| Step | Visited `node` | `prev` Before | Violation (`prev.val > node.val`) | `first` | `second` | `prev` After |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `3` | `null` | No | `null` | `null` | `3` |
| 2 | `2` | `3` | Yes (`3 > 2`) | `3` (recorded) | `2` | `2` |
| 3 | `1` | `2` | Yes (`2 > 1`) | `3` (retained) | `1` (updated) | `1` |
| 4 | Post-DFS | `1` | Swap `first.val` and `second.val` | `3 -> 1` | `1 -> 3` | In-order restored: `1, 2, 3` |

```
first = null; second = null; prev = null
dfs(node):
    dfs(node.left)
    if prev != null && prev.val > node.val:   # ordering violation
        if first == null: first = prev        # first misplaced node
        second = node                         # second misplaced node (updated on each violation)
    prev = node
    dfs(node.right)
swap(first.val, second.val)
```

**Choice of in-order traversal:** Because the BST invariant is equivalent to a sorted in-order sequence, a single $O(n)$ in-order pass suffices to locate both misplaced nodes. The recursive `dfs` below is the concise form; the iterative stack traversal in [5.7](binary-tree-inorder-traversal-iterative.md) or Morris threading provides an iterative alternative.

## Approach 1: Collect, Sort, and Rewrite ($O(n)$ Space)

Collecting all node values in-order, sorting the resulting list, and writing the sorted values back into the tree is straightforward, but violates the $O(1)$ extra-space objective.

## Approach 2: In-Order Traversal with `prev`, `first`, and `second` (Optimal)

Tracking three node references during a single in-order traversal identifies the two misplaced nodes directly.

```kotlin
class RecoverBinarySearchTree {
    /**
     * @param root BST root with exactly two swapped nodes
     */
    fun recoverTree(root: TreeNode?) {
        var first: TreeNode? = null
        var second: TreeNode? = null
        var prev: TreeNode? = null

        fun dfs(node: TreeNode?) {
            if (node == null) return

            dfs(node.left)

            // Identify swapped nodes
            if (prev != null && prev!!.`val` > node.`val`) {
                if (first == null) {
                    first = prev          // first out-of-order node
                }
                second = node             // second out-of-order node
            }
            prev = node

            dfs(node.right)
        }

        dfs(root)

        // Swap the values of the two nodes
        first?.let { f ->
            second?.let { s ->
                val temp = f.`val`
                f.`val` = s.`val`
                s.`val` = temp
            }
        }
    }
}
```

```java
public class RecoverBinarySearchTree {
    private TreeNode first = null, second = null, prev = null;

    private void dfs(TreeNode node) {
        if (node == null) return;

        dfs(node.left);

        if (prev != null && prev.val > node.val) {
            if (first == null) first = prev;   // first misplaced node
            second = node;                     // second misplaced node
        }
        prev = node;

        dfs(node.right);
    }

    /**
     * @param root BST root with exactly two swapped nodes
     */
    public void recoverTree(TreeNode root) {
        dfs(root);

        int t = first.val;
        first.val = second.val;
        second.val = t;
    }
}
```

```cpp
#include <utility>

class RecoverBinarySearchTree {
    TreeNode* first = nullptr;
    TreeNode* second = nullptr;
    TreeNode* prev = nullptr;

    void dfs(TreeNode* node) {
        if (!node) return;

        dfs(node->left);

        if (prev && prev->val > node->val) {
            if (!first) first = prev;   // first misplaced node
            second = node;              // second misplaced node
        }
        prev = node;

        dfs(node->right);
    }

public:
    /**
     * @param root BST root with exactly two swapped nodes
     */
    void recoverTree(TreeNode* root) {
        dfs(root);
        std::swap(first->val, second->val);
    }
};
```

```python
def recover_tree(root: Optional["TreeNode"]) -> None:
    """
    @param root: BST root with exactly two swapped nodes
    """
    first = second = prev = None

    def dfs(node):
        nonlocal first, second, prev
        if not node:
            return

        dfs(node.left)

        if prev and prev.val > node.val:
            if first is None:
                first = prev            # first misplaced node
            second = node               # second misplaced node
        prev = node

        dfs(node.right)

    dfs(root)
    first.val, second.val = second.val, first.val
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
    pub fn recover_tree(&mut self, root: Option<NodeIndex>) {
        let mut first: Option<NodeIndex> = None;
        let mut second: Option<NodeIndex> = None;
        let mut prev: Option<NodeIndex> = None;

        self.inorder(root, &mut first, &mut second, &mut prev);

        if let (Some(f), Some(s)) = (first, second) {
            let temp = self.nodes[f].val;
            self.nodes[f].val = self.nodes[s].val;
            self.nodes[s].val = temp;
        }
    }

    fn inorder(
        &self,
        node: Option<NodeIndex>,
        first: &mut Option<NodeIndex>,
        second: &mut Option<NodeIndex>,
        prev: &mut Option<NodeIndex>,
    ) {
        let Some(idx) = node else {
            return;
        };

        self.inorder(self.nodes[idx].left, first, second, prev);

        if let Some(p) = *prev {
            if self.nodes[p].val > self.nodes[idx].val {
                if first.is_none() {
                    *first = Some(p);
                }
                *second = Some(idx);
            }
        }
        *prev = Some(idx);

        self.inorder(self.nodes[idx].right, first, second, prev);
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root with exactly two swapped nodes
    pub fn recover_tree(root: &mut Option<Rc<RefCell<TreeNode>>>) {
        let mut first: Option<Rc<RefCell<TreeNode>>> = None;
        let mut second: Option<Rc<RefCell<TreeNode>>> = None;
        let mut prev: Option<Rc<RefCell<TreeNode>>> = None;

        fn dfs(
            node: Option<Rc<RefCell<TreeNode>>>,
            first: &mut Option<Rc<RefCell<TreeNode>>>,
            second: &mut Option<Rc<RefCell<TreeNode>>>,
            prev: &mut Option<Rc<RefCell<TreeNode>>>,
        ) {
            let Some(n) = node else {
                return;
            };
            let (left, right, val) = {
                let borrowed = n.borrow();
                (borrowed.left.clone(), borrowed.right.clone(), borrowed.val)
            };

            dfs(left, first, second, prev);

            if let Some(p) = prev.clone() {
                if p.borrow().val > val {
                    if first.is_none() {
                        *first = Some(p);
                    }
                    *second = Some(n.clone());
                }
            }
            *prev = Some(n);

            dfs(right, first, second, prev);
        }

        dfs(root.clone(), &mut first, &mut second, &mut prev);
        if let (Some(f), Some(s)) = (first, second) {
            std::mem::swap(&mut f.borrow_mut().val, &mut s.borrow_mut().val);
        }
    }
}
```

## Dry Run

**Input:** `root = [1,3,null,null,2]` (values `1` and `3` swapped).

```
in-order: 3, 2, 1   (the sorted order should be 1, 2, 3)

dfs(3): prev=null -> prev=3
dfs(2): prev=3.  3 > 2 -> violation.  first=3, second=2.  prev=2
dfs(1): prev=2.  2 > 1 -> violation.  first stays 3, second=1.  prev=1

swap(first=3, second=1) -> in-order becomes 1, 2, 3
```

Two inversions occur because `3` and `1` are non-adjacent in the sorted order: the first pair `(3, 2)` fixes `first = 3`, and the second pair `(2, 1)` updates `second = 1`. For an adjacent swap such as `[1, 3, 2, 4]`, the single inversion `(3, 2)` sets `first = 3` and `second = 2` directly. Recording `first` once and overwriting `second` on every inversion handles both cases uniformly.

## Complexity

**Time.** For a BST of $n$ nodes, the algorithm performs one complete in-order traversal:

$$
T(n) = O(n)
$$

Each node is compared once against `prev` in $O(1)$ time, followed by a single $O(1)$ value swap between `first` and `second`.

**Space.** For a tree of height $h$, auxiliary space is bounded by the recursion stack depth (reducible to $O(1)$ auxiliary space using Morris traversal):

$$
S(n) = O(h)
$$

Outside the $h$ ancestor frames on the call stack, the algorithm maintains only three node references (`first`, `second`, and `prev`).

## Variants and Follow-Ups

- **Binary Tree Inorder Traversal** ([5.7](binary-tree-inorder-traversal-iterative.md)): The underlying traversal pattern; Morris threading eliminates the stack to achieve $O(1)$ space.
- **Validate Binary Search Tree** (`tree/bst/ValidateBinarySearchTree.kt`): Uses the same `prev`-pointer invariant to verify BST ordering rather than repair it.
- **Follow-up question:** *Why does overwriting `second = node` on every violation work for both adjacent and non-adjacent swaps?* When the swapped nodes are adjacent in sorted order, only one inversion occurs and `second` captures its right element. When they are non-adjacent, two inversions occur and `second` ends up referencing the right element of the second inversion, which is the smaller of the two swapped nodes. Guarding `first` with `if (first == null)` preserves the larger swapped node from the first inversion.
