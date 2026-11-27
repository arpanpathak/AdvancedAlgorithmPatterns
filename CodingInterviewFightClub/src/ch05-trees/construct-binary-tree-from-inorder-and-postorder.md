# Construct Binary Tree from Inorder and Postorder

> **Source:** [`src/main/kotlin/tree/ConstructBinaryTreeFromInorderAndPostOrderTraversal.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/ConstructBinaryTreeFromInorderAndPostOrderTraversal.kt)
> **Pattern:** reverse postorder cursor with inorder index-map partitioning · **Core page**

## The Problem

Given two integer arrays `inorder` and `postorder` representing the inorder and postorder traversals of the same binary tree, reconstruct and return the binary tree.

- Constraints: $1 \le n \le 3000$, where $n$ is the number of nodes; `-3000 <= inorder[i], postorder[i] <= 3000`; all node values are distinct; `inorder` and `postorder` are guaranteed to be valid traversals of the same tree.

## Examples

```
Example 1:
Input:  inorder = [9, 3, 15, 20, 7], postorder = [9, 15, 7, 20, 3]
Output: [3, 9, 20, null, null, 15, 7]
Explanation:
- The last element of postorder is 3 (root).
- In inorder, 3 sits at index 1, splitting the tree into left = [9] and right = [15, 20, 7].
- Reading postorder backward next gives 20 as the right-subtree root, splitting [15, 20, 7] into left = [15] and right = [7], and 9 as the left child of 3.

Example 2:
Input:  inorder = [-1], postorder = [-1]
Output: [-1]
Explanation:
- Both traversals contain a single value -1, which forms a one-node tree with no left or right children.
```

<figure>
<img src="../figures/ch05_construct_binary_tree_from_inorder_and_postorder.svg" alt="Construct Binary Tree from Inorder and Postorder diagram"/>
</figure>

## Intuition

Consider `inorder = [9, 3, 15, 20, 7]` and `postorder = [9, 15, 7, 20, 3]`. Because postorder visits `[left..., right..., root]`, the last entry `3` is immediately the root of the entire tree. Looking up `3` in `inorder` gives index `1`, which partitions the remaining values into `[9]` (the left subtree) and `[15, 20, 7]` (the right subtree). Stepping backward in `postorder` lands on `20`, which is the root of the **right** subtree `[15, 20, 7]` rather than the left subtree. Constructing the right subtree first consumes `20`, `7`, and `15` in exact reverse postorder, leaving the cursor positioned directly on `9` when the left subtree begins.

**Why the baseline fails.** Scanning `inorder` linearly to locate each root and allocating sliced subarrays at every call yields the recurrence $T(n) = T(n - 1) + O(n)$ on a skewed tree of $n$ nodes, degrading to $\Theta(n^2)$ time and $\Theta(n^2)$ copying overhead.

**Formal invariant.** Let $I[0..n-1]$ denote `inorder`, $P[0..n-1]$ denote `postorder`, and $M: \text{value} \to \text{index}$ be a precomputed hash map satisfying $I[M(v)] = v$ for every node value $v$. Maintain a shared cursor `postIndex` initialized to $n - 1$. On every recursive call `build(left, right)` over inclusive bounds `[left, right]` in $I$:

1. If `left > right`, the inorder interval is empty and corresponds to a null child.
2. Otherwise, $v = P[\text{postIndex}]$ is the exact root of the subtree spanning $I[\text{left}..\text{right}]$. Decrement `postIndex`, let $m = M(v)$, and recurse on the right range $[m + 1, \text{right}]$ **before** the left range $[\text{left}, m - 1]$.

Because postorder places the entire right subtree immediately before the root, reading $P$ backward visits every right-subtree root before any left-subtree root. After `build(m + 1, right)` completes, `postIndex` has decremented by exactly $\text{right} - m$ steps and points directly to the root of $I[\text{left}..m - 1]$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Precompute a `value -> inorder index` hash map for $O(1)$ split lookups, iterate `postorder` backward with a single shared cursor, and build the **right** subtree before the **left** subtree so the cursor remains synchronized without slicing arrays.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Building `node.left` before `node.right` corrupts the tree because decrementing `postIndex` from the root enters the right subtree first, not the left. In languages with unsigned indices such as Rust, computing `mid - 1` when `mid == 0` underflows `usize`, so signed `isize` bounds are required for the `left > right` base case.

</div>

**Step-by-step state progression** on `inorder = [9, 3, 15, 20, 7]`, `postorder = [9, 15, 7, 20, 3]`:

| Step | Call `(left, right)` | `postIndex` (Before -> After) | `rootVal` | `mid` | Right Range (First) | Left Range (Second) |
| ---: | :--- | :--- | ---: | ---: | :--- | :--- |
| 1 | `build(0, 4)` | `4 -> 3` | `3` | `1` | `[2, 4]` | `[0, 0]` |
| 2 | `build(2, 4)` | `3 -> 2` | `20` | `3` | `[4, 4]` | `[2, 2]` |
| 3 | `build(4, 4)` | `2 -> 1` | `7` | `4` | `[5, 4]` (null) | `[4, 3]` (null) |
| 4 | `build(2, 2)` | `1 -> 0` | `15` | `2` | `[3, 2]` (null) | `[2, 1]` (null) |
| 5 | `build(0, 0)` | `0 -> -1` | `9` | `0` | `[1, 0]` (null) | `[0, -1]` (null) |

## Approach 1: Linear Inorder Search and Array Slicing

Searching `inorder` linearly for `postorder[postIndex]` at each recursive call avoids building a hash map, but costs $O(n)$ per node on skewed trees and $O(n^2)$ total time.

## Approach 2: Inverted Inorder Index Map with Reverse Postorder Cursor (Optimal)

```kotlin
class ConstructBinaryTreeFromInorderAndPostOrderTraversal {
    fun buildTree(inorder: IntArray, postorder: IntArray): TreeNode? {
        // Build Inverted InOrder Index Map
        val rootIndices = mutableMapOf<Int, Int>()
        inorder.forEachIndexed { index, value -> rootIndices[value] = index }

        var postIndex = postorder.size - 1

        fun buildTree(left: Int, right: Int): TreeNode? {
            return when {
                left > right -> null
                else -> {
                    val rootVal = postorder[postIndex--]
                    TreeNode(rootVal).apply {
                        this.right = buildTree(rootIndices[rootVal]!! + 1, right)  // Build right subtree first
                        this.left = buildTree(left, rootIndices[rootVal]!! - 1)    // Build left subtree
                    }
                }
            }
        }

        return buildTree(0, inorder.size - 1)
    }
}
```

```java
import java.util.*;

public class ConstructBinaryTreeFromInorderAndPostorder {
    private final Map<Integer, Integer> index = new HashMap<>();
    private int postIdx;

    public TreeNode buildTree(int[] inorder, int[] postorder) {
        index.clear();

        for (int i = 0; i < inorder.length; i++) {
            index.put(inorder[i], i);
        }
        postIdx = postorder.length - 1;
        return build(postorder, 0, inorder.length - 1);
    }

    private TreeNode build(int[] postorder, int left, int right) {
        if (left > right) return null;

        int rootVal = postorder[postIdx--];
        int mid = index.get(rootVal);

        TreeNode node = new TreeNode(rootVal);
        node.right = build(postorder, mid + 1, right);
        node.left = build(postorder, left, mid - 1);
        return node;
    }
}
```

```cpp
#include <unordered_map>
#include <vector>

class ConstructBinaryTreeFromInorderAndPostorder {
    std::unordered_map<int, int> index;
    int postIdx = 0;

    TreeNode* build(const std::vector<int>& postorder, int left, int right) {
        if (left > right) return nullptr;

        int rootVal = postorder[postIdx--];
        int mid = index[rootVal];

        auto* node = new TreeNode(rootVal);
        node->right = build(postorder, mid + 1, right);
        node->left = build(postorder, left, mid - 1);
        return node;
    }

public:
    TreeNode* buildTree(std::vector<int>& inorder, std::vector<int>& postorder) {
        index.clear();

        for (int i = 0; i < static_cast<int>(inorder.size()); i++) {
            index[inorder[i]] = i;
        }
        postIdx = static_cast<int>(postorder.size()) - 1;
        return build(postorder, 0, static_cast<int>(inorder.size()) - 1);
    }
};
```

```python
from typing import Optional

def build_tree(inorder: list[int], postorder: list[int]) -> Optional["TreeNode"]:
    index = {v: i for i, v in enumerate(inorder)}
    post_idx = len(postorder) - 1

    def build(left: int, right: int) -> Optional["TreeNode"]:
        nonlocal post_idx
        if left > right:
            return None

        root_val = postorder[post_idx]
        post_idx -= 1
        mid = index[root_val]

        node = TreeNode(root_val)
        node.right = build(mid + 1, right)
        node.left = build(left, mid - 1)
        return node

    return build(0, len(inorder) - 1)
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;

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
    pub fn build_tree(inorder: &[i32], postorder: &[i32]) -> (Self, Option<NodeIndex>) {
        let index: HashMap<i32, isize> = inorder
            .iter()
            .enumerate()
            .map(|(i, &v)| (v, i as isize))
            .collect();

        let mut arena = Self {
            nodes: Vec::with_capacity(postorder.len()),
        };
        let mut post_idx = postorder.len() as isize - 1;
        let root = arena.build(
            postorder,
            &index,
            &mut post_idx,
            0,
            inorder.len() as isize - 1,
        );
        (arena, root)
    }

    fn build(
        &mut self,
        postorder: &[i32],
        index: &HashMap<i32, isize>,
        post_idx: &mut isize,
        left: isize,
        right: isize,
    ) -> Option<NodeIndex> {
        if left > right || *post_idx < 0 {
            return None;
        }

        let root_val = postorder[*post_idx as usize];
        *post_idx -= 1;
        let Some(&mid) = index.get(&root_val) else {
            return None;
        };

        let right_child = self.build(postorder, index, post_idx, mid + 1, right);
        let left_child = self.build(postorder, index, post_idx, left, mid - 1);

        let id = self.nodes.len();
        self.nodes.push(Node {
            val: root_val,
            left: left_child,
            right: right_child,
        });
        Some(id)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

impl Solution {
    pub fn build_tree(inorder: Vec<i32>, postorder: Vec<i32>) -> Option<Rc<RefCell<TreeNode>>> {
        fn build(
            postorder: &[i32],
            index: &HashMap<i32, isize>,
            post_idx: &mut isize,
            left: isize,
            right: isize,
        ) -> Option<Rc<RefCell<TreeNode>>> {
            if left > right || *post_idx < 0 {
                return None;
            }

            let root_val = postorder[*post_idx as usize];
            *post_idx -= 1;
            let Some(&mid) = index.get(&root_val) else {
                return None;
            };

            let right_child = build(postorder, index, post_idx, mid + 1, right);
            let left_child = build(postorder, index, post_idx, left, mid - 1);

            Some(Rc::new(RefCell::new(TreeNode {
                val: root_val,
                left: left_child,
                right: right_child,
            })))
        }

        let index: HashMap<i32, isize> = inorder
            .iter()
            .enumerate()
            .map(|(i, &v)| (v, i as isize))
            .collect();
        let mut post_idx = postorder.len() as isize - 1;

        build(
            &postorder,
            &index,
            &mut post_idx,
            0,
            inorder.len() as isize - 1,
        )
    }
}
```

## Dry Run

**Input:** `inorder = [9, 3, 15, 20, 7]`, `postorder = [9, 15, 7, 20, 3]`

```
rootIndices = {9: 0, 3: 1, 15: 2, 20: 3, 7: 4},  postIndex = 4

build(0, 4): rootVal = postorder[4] = 3,  postIndex = 3,  mid = 1
  right = build(2, 4): rootVal = postorder[3] = 20, postIndex = 2, mid = 3
            right = build(4, 4): rootVal = postorder[2] = 7,  postIndex = 1, mid = 4
                      right = build(5, 4) -> null
                      left  = build(4, 3) -> null
                      -> node 7
            left  = build(2, 2): rootVal = postorder[1] = 15, postIndex = 0, mid = 2
                      right = build(3, 2) -> null
                      left  = build(2, 1) -> null
                      -> node 15
            -> node 20 (left 15, right 7)
  left  = build(0, 0): rootVal = postorder[0] = 9,  postIndex = -1, mid = 0
            right = build(1, 0) -> null
            left  = build(0, -1) -> null
            -> node 9
  -> node 3 (left 9, right 20 (left 15, right 7))
```

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree. Building the hash map takes $O(n)$ expected time, and each of the $n$ recursive calls performs one $O(1)$ map lookup and one node allocation:

$$
T(n) = O(n)
$$

**Space.** Let $h$ denote the height of the tree ($h \le n$). The hash map stores $n$ entries and the recursion stack holds at most $h$ frames:

$$
S(n) = O(n) + O(h) = O(n)
$$

## Variants and Follow-Ups

- **Construct Binary Tree from Preorder and Inorder** ([Construct Binary Tree From Preorder And Inorder](construct-binary-tree-from-preorder-and-inorder.md)): mirror image that advances a `preorder` cursor forward and builds the left subtree before the right subtree.
- **Construct Binary Tree from Preorder and Postorder:** uniquely determines the tree only when the tree is full (every node has 0 or 2 children), because a single child cannot be distinguished as left versus right without an inorder traversal.
- **Iterative Stack Reconstruction:** scanning `postorder` in reverse with an explicit stack and a reverse `inorder` pointer eliminates the hash map while preserving $O(n)$ time and $O(h)$ space.
