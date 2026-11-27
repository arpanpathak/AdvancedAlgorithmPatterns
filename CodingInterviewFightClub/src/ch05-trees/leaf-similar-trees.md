# 5.22 Leaf-Similar Trees

> **Source:** [`src/main/kotlin/tree/LeafSimilar.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/LeafSimilar.kt)
> **Pattern:** leaf-sequence equality · **Core page**

## The Problem

Given the roots of two binary trees `root1` and `root2`, return `true` if and only if the two trees are **leaf-similar**. A node is a *leaf* if both its left and right children are `null`. The *leaf-value sequence* of a tree is the ordered list of all leaf values read from left to right regardless of depth; two trees are leaf-similar when their leaf-value sequences are identical.

- Constraints: $1 \le n_1, n_2 \le 200$, where $n_1$ and $n_2$ are the node counts of the two trees; $0 \le \text{node.val} \le 200$.

## Examples

```
Example 1:
Input:  root1 = [3, 5, 1, 6, 2, 9, 8, null, null, 7, 4],
        root2 = [3, 5, 1, 6, 7, 4, 2, null, null, null, null, null, null, 9, 8]
Output: true
Explanation:
- In root1, the leaves from left to right are 6, 7, 4, 9, 8.
- In root2, the leaves from left to right are also 6, 7, 4, 9, 8, even though their depths differ.
- Because [6, 7, 4, 9, 8] == [6, 7, 4, 9, 8], return true.

Example 2:
Input:  root1 = [1, 2, 3], root2 = [1, 3, 2]
Output: false
Explanation:
- root1 has leaf-value sequence [2, 3], while root2 has leaf-value sequence [3, 2].
- Order matters, so [2, 3] != [3, 2] and the result is false.
```

<figure>
<img src="../figures/ch05_leaf_similar_trees.svg" alt="Leaf-Similar Trees diagram"/>
</figure>

## Intuition: Collect and Compare Leaf Sequences

Consider the example trees `root1 = [3,5,1,6,2,9,8,null,null,7,4]` and `root2 = [3,5,1,6,7,4,2,null,null,null,null,null,null,9,8]`. In `root1`, leaf `6` sits at depth `2`, leaves `7` and `4` sit deeper at depth `3` beneath node `2`, and leaves `9` and `8` sit at depth `2` beneath node `1`. Walking `root1` left-to-right via depth-first search collects `6`, descends to `7` and `4`, and finishes with `9` and `8`, producing `[6, 7, 4, 9, 8]`. Although `root2` places `7` and `4` at depth `2` and pushes `9` and `8` down to depth `3`, the same left-to-right depth-first walk yields `[6, 7, 4, 9, 8]`, confirming both trees are leaf-similar.

A breadth-first (level-order) traversal visits nodes in non-decreasing order of depth rather than horizontal position. On `root1`, level-order traversal visits depth-`2` leaves `6, 9, 8` before depth-`3` leaves `7, 4`, producing an incorrect leaf sequence. Conversely, testing structural isomorphism between `root1` and `root2` is overly restrictive: two trees with different internal topologies and depths can still share an identical left-to-right leaf sequence.

In any rooted binary tree of $n$ nodes, the left-to-right order of leaves is uniquely determined by lowest common ancestors: for any two leaves $u$ and $v$ with lowest common ancestor $w$, leaf $u$ precedes leaf $v$ if and only if $u$ lies in `w.left` and $v$ lies in `w.right`. Every depth-first traversal that explores `node.left` before `node.right` (preorder, inorder, or post-order) visits every node in `w.left` before entering `w.right`. Filtering the visit stream by the leaf predicate `node.left == null && node.right == null` therefore yields the exact left-to-right leaf sequence in $O(n)$ time per tree.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because depth-first search exhausts the entire left subtree of every ancestor before entering its right subtree, appending `node.val` whenever `node.left == null && node.right == null` constructs the canonical left-to-right leaf sequence regardless of leaf depth. Two trees are leaf-similar if and only if their extracted sequences match in length and element-by-element value.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

A node with exactly one non-null child is an internal node rather than a leaf. Testing `node.left == null || node.right == null` instead of `&&` erroneously records single-child internal nodes into the leaf list. In addition, a single-node tree produces the one-element sequence `[root.val]`, and leaf sequences of unequal length must evaluate to `false` even when the shorter sequence is a prefix of the longer one.

</div>

The table below traces leaf collection on `root1 = [3,5,1,6,2,9,8,null,null,7,4]`:

| Step | Visited Node (`root1`) | `left == null && right == null` | Action | `leaves1` State |
| --- | --- | --- | --- | --- |
| 1 | `3` -> `5` | `false` | Descend left | `[]` |
| 2 | `6` | `true` | Append `6` | `[6]` |
| 3 | `2` | `false` | Descend left to `7` | `[6]` |
| 4 | `7` | `true` | Append `7` | `[6, 7]` |
| 5 | `4` | `true` | Append `4` | `[6, 7, 4]` |
| 6 | `1` | `false` | Descend left to `9` | `[6, 7, 4]` |
| 7 | `9` | `true` | Append `9` | `[6, 7, 4, 9]` |
| 8 | `8` | `true` | Append `8` | `[6, 7, 4, 9, 8]` |

```kotlin
fun dfs(node: TreeNode?, leafValues: MutableList<Int>) {
    if (node != null) {
        if (node.left == null && node.right == null) leafValues.add(node.`val`)
        dfs(node.left, leafValues)
        dfs(node.right, leafValues)
    }
}
return leaves1 == leaves2
```

**Why left-to-right order is guaranteed.** Preorder traversal visits the entire left subtree of every ancestor before visiting the right subtree. Consequently, leaves are appended in strict left-to-right order regardless of their depths, and direct sequence equality determines the answer.

## Approach 1: Streaming Comparison ($O(h)$ Space)

Using two explicit stacks or lazy generators to yield one leaf at a time from each tree avoids storing full leaf lists and terminates early upon the first mismatch, reducing auxiliary space to $O(h_1 + h_2)$, where $h_1$ and $h_2$ are the heights of `root1` and `root2`.

## Approach 2: Collect and Compare (Optimal)

```kotlin
class LeafSimilar {
    /**
     * @param root1 first tree
     * @param root2 second tree
     * @return      true iff leaf sequences match
     */
    fun leafSimilar(root1: TreeNode?, root2: TreeNode?): Boolean {
        val leaves1 = mutableListOf<Int>()
        val leaves2 = mutableListOf<Int>()

        dfs(root1, leaves1)
        dfs(root2, leaves2)

        return leaves1 == leaves2
    }

    fun dfs(node: TreeNode?, leafValues: MutableList<Int>) {
        if (node != null) {
            if (node.left == null && node.right == null) leafValues.add(node.`val`)
            dfs(node.left, leafValues)
            dfs(node.right, leafValues)
        }
    }
}
```

```java
import java.util.*;

public class LeafSimilarTrees {
    private void dfs(TreeNode node, List<Integer> leaves) {
        if (node == null) return;
        if (node.left == null && node.right == null) leaves.add(node.val);
        dfs(node.left, leaves);
        dfs(node.right, leaves);
    }

    /**
     * @param root1 first tree
     * @param root2 second tree
     * @return      true iff leaf sequences match
     */
    public boolean leafSimilar(TreeNode root1, TreeNode root2) {
        List<Integer> a = new ArrayList<>(), b = new ArrayList<>();
        dfs(root1, a);
        dfs(root2, b);
        return a.equals(b);
    }
}
```

```cpp
#include <vector>

class LeafSimilarTrees {
    void dfs(TreeNode* node, std::vector<int>& leaves) {
        if (!node) return;
        if (!node->left && !node->right) leaves.push_back(node->val);
        dfs(node->left, leaves);
        dfs(node->right, leaves);
    }

public:
    /**
     * @param root1 first tree
     * @param root2 second tree
     * @return      true iff leaf sequences match
     */
    bool leafSimilar(TreeNode* root1, TreeNode* root2) {
        std::vector<int> a, b;
        dfs(root1, a);
        dfs(root2, b);
        return a == b;
    }
};
```

```python
def leaf_similar(root1: Optional["TreeNode"], root2: Optional["TreeNode"]) -> bool:
    """
    @param root1: first tree
    @param root2: second tree
    @return:      true iff leaf sequences match
    """
    def leaves(node):
        if not node:
            return []
        if not node.left and not node.right:
            return [node.val]

        return leaves(node.left) + leaves(node.right)

    return leaves(root1) == leaves(root2)
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn leaf_similar(
    nodes1: &[Node],
    root1: Option<NodeIndex>,
    nodes2: &[Node],
    root2: Option<NodeIndex>,
) -> bool {
    fn collect(nodes: &[Node], idx: Option<NodeIndex>, out: &mut Vec<i32>) {
        let Some(i) = idx else {
            return;
        };

        let node = &nodes[i];
        if node.left.is_none() && node.right.is_none() {
            out.push(node.val);
            return;
        }
        collect(nodes, node.left, out);
        collect(nodes, node.right, out);
    }

    let (mut a, mut b) = (Vec::new(), Vec::new());
    collect(nodes1, root1, &mut a);
    collect(nodes2, root2, &mut b);
    a == b
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root1 first tree
    /// @param root2 second tree
    /// @return      true iff leaf sequences match
    pub fn leaf_similar(
        root1: Option<Rc<RefCell<TreeNode>>>,
        root2: Option<Rc<RefCell<TreeNode>>>,
    ) -> bool {
        fn collect(node: Option<Rc<RefCell<TreeNode>>>, out: &mut Vec<i32>) {
            let Some(n) = node else {
                return;
            };
            let borrowed = n.borrow();
            let left = borrowed.left.clone();
            let right = borrowed.right.clone();

            if left.is_none() && right.is_none() {
                out.push(borrowed.val);
                return;
            }
            collect(left, out);
            collect(right, out);
        }

        let (mut a, mut b) = (Vec::new(), Vec::new());
        collect(root1, &mut a);
        collect(root2, &mut b);
        a == b
    }
}
```

## Dry Run

**Input:** `root1 = [3,5,1,6,2,9,8,null,null,7,4]`, `root2` as in the example above.

```
root1 leaves (preorder): 6 (from 5's left), 7, 4 (from 2), 9, 8 (from 1) -> [6,7,4,9,8]
root2 leaves: 6, 7, 4, 9, 8 -> [6,7,4,9,8]

[6,7,4,9,8] == [6,7,4,9,8] -> true ✓
```

## Complexity

**Time.** Let $n_1$ and $n_2$ be the number of nodes in `root1` and `root2`. Both trees are traversed once, and the collected leaf sequences are compared element by element:

$$
T(n) = O(n_1 + n_2)
$$

Every node is visited once during depth-first collection, and sequence equality checks at most $\min(n_1, n_2)$ leaf values.

**Space.** Storing both leaf sequences along with the recursion stacks of heights $h_1 \le n_1$ and $h_2 \le n_2$ requires linear space in the total number of nodes:

$$
S = O(n_1 + n_2)
$$

In balanced trees, roughly half of all nodes are leaves, so the two extracted leaf lists dominate auxiliary memory.

## Variants and Follow-Ups

- **Find Largest Value In Each Tree Row** ([5.17](find-largest-value-in-each-tree-row.md)): a sibling traversal problem that aggregates values by depth rather than collecting leaves.
- **Interview follow-up:** "Why use depth-first traversal rather than breadth-first traversal for collecting leaves?" Preorder, inorder, and post-order depth-first traversals all visit leaves in left-to-right order. Breadth-first (level-order) traversal groups nodes by depth, which places shallower right-side leaves ahead of deeper left-side leaves and violates the required sequence order.
