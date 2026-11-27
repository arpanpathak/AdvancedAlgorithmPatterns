# Boundary of Binary Tree

> **Source:** [`src/main/kotlin/tree/BoundaryOfBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BoundaryOfBinaryTree.kt)
> **Pattern:** three-phase boundary decomposition (left spine, leaves, reversed right spine) · **Core page**

## The Problem

Given the `root` of a binary tree, return the values of its **boundary** in anti-clockwise direction starting from the root. The boundary is the concatenation of four disjoint components:

1. The **root** value.
2. The **left boundary**: the path from `root.left` downward, always stepping to the left child when present and otherwise to the right child, excluding any leaf node. If `root.left` is null, the left boundary is empty.
3. All **leaf nodes** (nodes with neither a left nor a right child) visited from left to right, excluding the root itself when the tree has only one node.
4. The **right boundary** in reverse (bottom-to-top) order: the path from `root.right` downward, always stepping to the right child when present and otherwise to the left child, excluding any leaf node. If `root.right` is null, the right boundary is empty.

- Constraints: $1 \le n \le 10^4$, where $n$ is the number of nodes in the tree; $-1000 \le \text{node.val} \le 1000$.

## Examples

```
Example 1:
Input:  root = [1, 2, 3, 4, 5, 6, null, null, null, 7, 8, 9, 10]
Output: [1, 2, 4, 7, 8, 9, 10, 6, 3]
Explanation:
- Root: [1]
- Left boundary (non-leaf): [2] (node 4 is a leaf, so it belongs to the leaf phase)
- Leaves (left to right): [4, 7, 8, 9, 10]
- Right boundary (non-leaf, bottom to top): [6, 3]

Example 2:
Input:  root = [1, null, 2, 3, 4]
Output: [1, 3, 4, 2]
Explanation:
- Root: [1]
- Left boundary: [] (root.left is null)
- Leaves: [3, 4]
- Right boundary (bottom to top): [2]
```

<figure>
<img src="../figures/ch05_boundary_of_binary_tree.svg" alt="Boundary of Binary Tree diagram"/>
</figure>

## Intuition

Consider the tree rooted at `1`, with left child `2` (children `4` and `5`, where `5` has children `7` and `8`) and right child `3` (left child `6`, which has children `9` and `10`). Tracing the perimeter anti-clockwise starts at `1`, descends the left edge through `2` (stopping before `4` because `4` is a leaf), sweeps across the bottom leaves `4, 7, 8, 9, 10` from left to right, and climbs the right edge from `6` back up to `3`. Separating the perimeter into independent passes prevents double-counting the bottom-left and bottom-right corner leaves (`4` and `10`).

**Why a single level-order scan fails.** Recording the first and last node of every BFS level misses interior leaves that sit at shallower depths than deeper subtrees (for example, node `4` at depth 2 when nodes `7, 8, 9, 10` sit at depth 3), and it misorders leaves relative to the right boundary when subtrees have uneven heights.

**Formal decomposition invariant.** Let $V$ be the set of nodes in the tree with root $r$. Partition the boundary nodes into four mutually disjoint sequences:

- $R = [r]$ (the root alone).
- $L$: the sequence of internal (non-leaf) nodes visited by starting at $u = r.\text{left}$ and repeatedly setting $u \leftarrow u.\text{left}$ if $u.\text{left} \neq \text{null}$, else $u.\text{right}$.
- $F$: the sequence of all leaf nodes in $V \setminus \{r\}$ ordered by a standard left-to-right DFS (preorder, inorder, or postorder all visit leaves in identical left-to-right order).
- $B$: the reversal of the sequence of internal (non-leaf) nodes visited by starting at $u = r.\text{right}$ and repeatedly setting $u \leftarrow u.\text{right}$ if $u.\text{right} \neq \text{null}$, else $u.\text{left}$.

Because $L$ and $B$ strictly exclude leaves, $L \cap F = \emptyset$ and $B \cap F = \emptyset$. Because $L$ lies strictly in the left subtree of $r$ and $B$ lies strictly in the right subtree of $r$, $L \cap B = \emptyset$. Finally, $r$ is excluded from $L$, $B$, and $F$ (via the `isRoot` guard), so $R \mathbin{\Vert} L \mathbin{\Vert} F \mathbin{\Vert} B$ contains every boundary node exactly once in anti-clockwise order.

<div class="callout keyidea">
<span class="label">Key idea</span>

Decompose the anti-clockwise perimeter into four disjoint phases: root, non-leaf left spine, left-to-right leaves (excluding the root), and reversed non-leaf right spine. Excluding leaves from both spine walks guarantees zero duplicate corner nodes without hash sets or parent pointers.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

A single-node tree (`root.left == null && root.right == null`) makes the root itself a leaf. Adding `root.val` in Step 1 and then running a leaf collector without excluding the root duplicates the root value and outputs `[1, 1]` instead of `[1]`. A second trap is walking `root` itself when computing the left or right boundary: if `root.left` is null, the left boundary must remain empty rather than falling back to `root.right`.

</div>

**Step-by-step state progression** on `root = [1, 2, 3, 4, 5, 6, null, null, null, 7, 8, 9, 10]`:

| Phase | Starting Node | Visited Path / Nodes | Appended to Result | Cumulative `result` |
| :--- | :--- | :--- | :--- | :--- |
| 1. Root | `1` | `1` | `[1]` | `[1]` |
| 2. Left boundary | `2` (`root.left`) | `2 -> 4` (`4` is leaf, skipped) | `[2]` | `[1, 2]` |
| 3. Leaves (DFS) | `1` (`isRoot = true`) | `4, 7, 8, 9, 10` | `[4, 7, 8, 9, 10]` | `[1, 2, 4, 7, 8, 9, 10]` |
| 4. Right boundary | `3` (`root.right`) | `3 -> 6 -> 10` (`10` skipped), reversed | `[6, 3]` | `[1, 2, 4, 7, 8, 9, 10, 6, 3]` |

## Approach 1: Single-Pass DFS with Boundary Flags

A single preorder DFS can classify each node as left-boundary, right-boundary, leaf, or interior by passing two boolean flags (`isLeftBound`, `isRightBound`) down the recursion. Left-boundary nodes are appended in preorder, leaves at base cases, and right-boundary nodes in postorder. While this also runs in $O(n)$ time and $O(h)$ stack space, propagating the boolean transition rules across missing siblings is error-prone under interview time pressure compared to separating the three passes explicitly.

## Approach 2: Four-Phase Explicit Decomposition (Optimal)

```kotlin
class BoundaryOfBinaryTree {
    fun boundaryOfBinaryTree(root: TreeNode?): List<Int> {
        val result = mutableListOf<Int>()
        if (root == null) return result

        // Step 1: Add the root node
        result.add(root.`val`)

        // Step 2: Add the left boundary (excluding leaves)
        addLeftBoundary(root.left, result)

        // Step 3: Add all leaf nodes (excluding root if it is a leaf)
        addLeaves(root, result, isRoot = true)

        // Step 4: Add the right boundary (excluding leaves, in reverse order)
        val rightBoundary = mutableListOf<Int>()
        addRightBoundary(root.right, rightBoundary)
        result.addAll(rightBoundary.reversed())

        return result
    }

    private fun addLeftBoundary(node: TreeNode?, result: MutableList<Int>) {
        var current = node
        while (current != null) {
            // Don't add leaf nodes to the left boundary
            if (current.left != null || current.right != null) {
                result.add(current.`val`)
            }
            // Move down the left child, or the right if left is null
            current = current.left ?: current.right
        }
    }

    private fun addLeaves(node: TreeNode?, result: MutableList<Int>, isRoot: Boolean) {
        if (node == null) return
        // If it's a leaf node and it's not the root, add it to the result
        if (node.left == null && node.right == null && !isRoot) {
            result.add(node.`val`)
            return
        }
        // Otherwise, continue the traversal for both subtrees
        addLeaves(node.left, result, isRoot = false)
        addLeaves(node.right, result, isRoot = false)
    }

    private fun addRightBoundary(node: TreeNode?, result: MutableList<Int>) {
        var current = node
        while (current != null) {
            // Don't add leaf nodes to the right boundary
            if (current.left != null || current.right != null) {
                result.add(current.`val`)
            }
            // Move down the right child, or the left if right is null
            current = current.right ?: current.left
        }
    }
}
```

```java
import java.util.*;

public class BoundaryOfBinaryTree {
    public List<Integer> boundaryOfBinaryTree(TreeNode root) {
        List<Integer> result = new ArrayList<>();
        if (root == null) return result;

        result.add(root.val);
        addLeftBoundary(root.left, result);
        addLeaves(root, result, true);

        List<Integer> rightBoundary = new ArrayList<>();
        addRightBoundary(root.right, rightBoundary);
        Collections.reverse(rightBoundary);
        result.addAll(rightBoundary);

        return result;
    }

    private void addLeftBoundary(TreeNode node, List<Integer> result) {
        TreeNode current = node;

        while (current != null) {
            if (current.left != null || current.right != null) {
                result.add(current.val);
            }
            current = (current.left != null) ? current.left : current.right;
        }
    }

    private void addLeaves(TreeNode node, List<Integer> result, boolean isRoot) {
        if (node == null) return;
        if (node.left == null && node.right == null && !isRoot) {
            result.add(node.val);
            return;
        }
        addLeaves(node.left, result, false);
        addLeaves(node.right, result, false);
    }

    private void addRightBoundary(TreeNode node, List<Integer> result) {
        TreeNode current = node;

        while (current != null) {
            if (current.left != null || current.right != null) {
                result.add(current.val);
            }
            current = (current.right != null) ? current.right : current.left;
        }
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class BoundaryOfBinaryTree {
    void addLeftBoundary(TreeNode* node, std::vector<int>& result) {
        TreeNode* current = node;

        while (current != nullptr) {
            if (current->left != nullptr || current->right != nullptr) {
                result.push_back(current->val);
            }
            current = (current->left != nullptr) ? current->left : current->right;
        }
    }

    void addLeaves(TreeNode* node, std::vector<int>& result, bool isRoot) {
        if (node == nullptr) return;
        if (node->left == nullptr && node->right == nullptr && !isRoot) {
            result.push_back(node->val);
            return;
        }
        addLeaves(node->left, result, false);
        addLeaves(node->right, result, false);
    }

    void addRightBoundary(TreeNode* node, std::vector<int>& result) {
        TreeNode* current = node;

        while (current != nullptr) {
            if (current->left != nullptr || current->right != nullptr) {
                result.push_back(current->val);
            }
            current = (current->right != nullptr) ? current->right : current->left;
        }
    }

public:
    std::vector<int> boundaryOfBinaryTree(TreeNode* root) {
        std::vector<int> result;
        if (root == nullptr) return result;

        result.push_back(root->val);
        addLeftBoundary(root->left, result);
        addLeaves(root, result, true);

        std::vector<int> rightBoundary;
        addRightBoundary(root->right, rightBoundary);
        std::reverse(rightBoundary.begin(), rightBoundary.end());
        result.insert(result.end(), rightBoundary.begin(), rightBoundary.end());

        return result;
    }
};
```

```python
from typing import Optional

def boundary_of_binary_tree(root: Optional["TreeNode"]) -> list[int]:
    if root is None:
        return []

    result = [root.val]

    def add_left_boundary(node: Optional["TreeNode"]) -> None:
        current = node

        while current is not None:
            if current.left is not None or current.right is not None:
                result.append(current.val)
            current = current.left if current.left is not None else current.right

    def add_leaves(node: Optional["TreeNode"], is_root: bool) -> None:
        if node is None:
            return
        if node.left is None and node.right is None and not is_root:
            result.append(node.val)
            return
        add_leaves(node.left, False)
        add_leaves(node.right, False)

    def add_right_boundary(node: Optional["TreeNode"], buf: list[int]) -> None:
        current = node

        while current is not None:
            if current.left is not None or current.right is not None:
                buf.append(current.val)
            current = current.right if current.right is not None else current.left

    add_left_boundary(root.left)
    add_leaves(root, True)

    right_boundary: list[int] = []
    add_right_boundary(root.right, right_boundary)
    result.extend(reversed(right_boundary))

    return result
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
    pub fn boundary_of_binary_tree(&self, root: Option<NodeIndex>) -> Vec<i32> {
        let Some(root_idx) = root else {
            return Vec::new();
        };

        let mut result = vec![self.nodes[root_idx].val];
        self.add_left_boundary(self.nodes[root_idx].left, &mut result);
        self.add_leaves(Some(root_idx), &mut result, true);

        let mut right_boundary = Vec::new();
        self.add_right_boundary(self.nodes[root_idx].right, &mut right_boundary);
        right_boundary.reverse();
        result.extend(right_boundary);

        result
    }

    fn is_leaf(&self, idx: NodeIndex) -> bool {
        let node = &self.nodes[idx];
        node.left.is_none() && node.right.is_none()
    }

    fn add_left_boundary(&self, mut current: Option<NodeIndex>, result: &mut Vec<i32>) {
        while let Some(idx) = current {
            if !self.is_leaf(idx) {
                result.push(self.nodes[idx].val);
            }
            current = self.nodes[idx].left.or(self.nodes[idx].right);
        }
    }

    fn add_leaves(&self, node: Option<NodeIndex>, result: &mut Vec<i32>, is_root: bool) {
        let Some(idx) = node else {
            return;
        };

        if self.is_leaf(idx) && !is_root {
            result.push(self.nodes[idx].val);
            return;
        }

        self.add_leaves(self.nodes[idx].left, result, false);
        self.add_leaves(self.nodes[idx].right, result, false);
    }

    fn add_right_boundary(&self, mut current: Option<NodeIndex>, result: &mut Vec<i32>) {
        while let Some(idx) = current {
            if !self.is_leaf(idx) {
                result.push(self.nodes[idx].val);
            }
            current = self.nodes[idx].right.or(self.nodes[idx].left);
        }
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    pub fn boundary_of_binary_tree(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<i32> {
        let Some(root_rc) = root else {
            return Vec::new();
        };

        let (root_val, left_start, right_start) = {
            let borrowed = root_rc.borrow();
            (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
        };

        let mut result = vec![root_val];
        Self::add_left_boundary(left_start, &mut result);
        Self::add_leaves(&Some(root_rc), &mut result, true);

        let mut right_boundary = Vec::new();
        Self::add_right_boundary(right_start, &mut right_boundary);
        right_boundary.reverse();
        result.extend(right_boundary);

        result
    }

    fn add_left_boundary(mut current: Option<Rc<RefCell<TreeNode>>>, result: &mut Vec<i32>) {
        while let Some(node_rc) = current {
            let (val, next) = {
                let node = node_rc.borrow();
                let is_leaf = node.left.is_none() && node.right.is_none();
                let next = node.left.clone().or_else(|| node.right.clone());
                (if is_leaf { None } else { Some(node.val) }, next)
            };

            if let Some(v) = val {
                result.push(v);
            }
            current = next;
        }
    }

    fn add_leaves(node: &Option<Rc<RefCell<TreeNode>>>, result: &mut Vec<i32>, is_root: bool) {
        let Some(node_rc) = node else {
            return;
        };

        let (val, left, right, is_leaf) = {
            let borrowed = node_rc.borrow();
            let is_leaf = borrowed.left.is_none() && borrowed.right.is_none();
            (borrowed.val, borrowed.left.clone(), borrowed.right.clone(), is_leaf)
        };

        if is_leaf && !is_root {
            result.push(val);
            return;
        }

        Self::add_leaves(&left, result, false);
        Self::add_leaves(&right, result, false);
    }

    fn add_right_boundary(mut current: Option<Rc<RefCell<TreeNode>>>, result: &mut Vec<i32>) {
        while let Some(node_rc) = current {
            let (val, next) = {
                let node = node_rc.borrow();
                let is_leaf = node.left.is_none() && node.right.is_none();
                let next = node.right.clone().or_else(|| node.left.clone());
                (if is_leaf { None } else { Some(node.val) }, next)
            };

            if let Some(v) = val {
                result.push(v);
            }
            current = next;
        }
    }
}
```

## Dry Run

**Input:** `root = [1, 2, 3, 4, 5, 6, null, null, null, 7, 8, 9, 10]`

```
Step 1 (root):
  result = [1]

Step 2 (left boundary from root.left = 2):
  current = 2  (non-leaf) -> push 2; step to left (4)
  current = 4  (leaf)     -> skip;   step to null
  result = [1, 2]

Step 3 (leaves DFS from root = 1, isRoot = true):
  visit 1 (not leaf) -> visit 2 -> visit 4 (leaf) -> push 4
                                -> visit 5 -> visit 7 (leaf) -> push 7
                                           -> visit 8 (leaf) -> push 8
                     -> visit 3 -> visit 6 -> visit 9 (leaf) -> push 9
                                           -> visit 10 (leaf) -> push 10
  result = [1, 2, 4, 7, 8, 9, 10]

Step 4 (right boundary from root.right = 3):
  current = 3  (non-leaf) -> push 3 to rightBoundary; step to left (6)
  current = 6  (non-leaf) -> push 6 to rightBoundary; step to right (10)
  current = 10 (leaf)     -> skip;                    step to null
  reverse(rightBoundary) = [6, 3]
  result = [1, 2, 4, 7, 8, 9, 10, 6, 3]
```

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree and $h$ denote its height ($h \le n$). The left-boundary walk and right-boundary walk each visit at most $h$ nodes, the leaf DFS visits all $n$ nodes once, and reversing the right boundary takes $O(h)$ time:

$$
T(n) = O(h) + O(n) + O(h) = O(n)
$$

**Space.** The leaf DFS uses $O(h)$ call-stack frames, and the temporary `rightBoundary` buffer holds at most $h$ values:

$$
S(n) = O(h)
$$

In the worst case (a skewed tree where $h = n$), auxiliary space is $O(n)$, excluding the output list itself.

## Variants and Follow-Ups

- **Binary Tree Right Side View** ([Binary Tree Right Side View](binary-tree-right-side-view.md)): collects the rightmost visible node at every depth, even if it lies inside the left subtree, rather than tracing a single root-to-leaf spine.
- **Clockwise Boundary:** reverse the concatenation order to root, top-down right boundary, right-to-left leaves, and bottom-up left boundary.
- **Morris Leaf Collection:** replacing the recursive `addLeaves` pass with a Morris traversal lowers auxiliary space for leaf collection to $O(1)$ while keeping the temporary right-boundary buffer at $O(h)$.
