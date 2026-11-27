# 5.7 Construct Binary Tree From Preorder And Inorder

> **Source:** [`src/main/kotlin/tree/ConstructBinaryTreeFromPreorderAndInOrderTraversal.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/ConstructBinaryTreeFromPreorderAndInOrderTraversal.kt)
> **Pattern:** recursive range reconstruction with an index map · **Core page**

## The Problem

Given two integer arrays `preorder` (root, left subtree, right subtree) and `inorder` (left subtree, root, right subtree) representing valid traversals of the same binary tree with distinct node values, reconstruct and return the root of that binary tree.

- Constraints: $1 \le n \le 3000$, where $n$ is the number of nodes; $-3000 \le \text{preorder}[i], \text{inorder}[i] \le 3000$; all values are distinct; `preorder` and `inorder` are guaranteed to describe a valid binary tree.

## Examples

```
Example 1:
Input:  preorder = [3, 9, 20, 15, 7], inorder = [9, 3, 15, 20, 7]
Output: [3, 9, 20, null, null, 15, 7]
Explanation:
- preorder[0] = 3 is the root; in inorder, 3 sits at index 1, splitting left = [9] and right = [15, 20, 7].
- The next preorder value 9 becomes the left child of 3 (leaf).
- The next preorder value 20 becomes the right child of 3, splitting [15, 20, 7] into left child 15 and right child 7.

Example 2:
Input:  preorder = [1, 2, 3], inorder = [3, 2, 1]
Output: [1, 2, null, 3]
Explanation:
- Root 1 is at the end of inorder, so its right subtree is empty and its left subtree is [3, 2].
- Next preorder value 2 is the left child of 1, with left child 3 and no right child, forming a left-skewed chain 1 -> 2 -> 3.
```

<figure>
<img src="../figures/ch05_construct_binary_tree_from_preorder_and_inorder.svg" alt="Construct Binary Tree From Preorder And Inorder diagram"/>
</figure>

## Intuition: Complementary Information in the Two Traversals

Consider `preorder = [3, 9, 20, 15, 7]` and `inorder = [9, 3, 15, 20, 7]`. The first entry of `preorder` immediately identifies the root as `3`. Locating `3` at index `1` in `inorder` splits the remaining values into two disjoint halves: `[9]` to the left of `3` (the left subtree) and `[15, 20, 7]` to the right of `3` (the right subtree). Advancing the `preorder` cursor to `9` constructs the single-node left subtree; once that call returns, the cursor sits directly on `20`, which is the root of `[15, 20, 7]`, splitting it into `[15]` on the left and `[7]` on the right.

**Why the baseline fails.** Reconstructing a tree of $n$ nodes by slicing `preorder` and `inorder` into new subarrays and scanning `inorder` linearly to locate each root incurs $O(n)$ work per node. On a skewed tree of height $n$, letting $T(n)$ denote the running time on a subtree of $n$ nodes, the recurrence $T(n) = T(n - 1) + O(n)$ degrades to $\Theta(n^2)$ time and $\Theta(n^2)$ allocation overhead from repeated array copying, because each recursive call peels off a single root while linearly scanning and copying the remaining $n - 1$ elements.

**Structural invariant.** Together, the two traversals uniquely determine the tree structure:

- **`preorder`** supplies subtree roots in visitation order (`[root, left..., right...]`). A monotonically advancing `rootIndex` pointer identifies the next root to instantiate.
- **`inorder`** partitions each subtree (`[left..., root, right...]`). Given inclusive boundary indices `left` and `right` of the active `inorder` slice, locating the root value at index `mid` in `inorder` divides `[left, right]` into the left subtree range `[left, mid - 1]` and the right subtree range `[mid + 1, right]`.

Two invariants hold simultaneously on every recursive call `build(left, right)`:
1. If `left > right`, the inorder interval is empty and represents a null child.
2. Otherwise, `preorder[rootIndex]` is the exact root of the subtree occupying `inorder[left..right]`. Because the left subtree call `build(left, mid - 1)` executes completely before the right subtree call `build(mid + 1, right)`, the shared cursor `rootIndex` advances past all `mid - left` nodes of the left subtree before the right subtree begins. This eliminates explicit preorder slice boundaries while consuming `preorder` in exact sequential order.

**Role of the inorder index map.** Precomputing a `value -> inorder index` hash map reduces every split lookup from $O(n)$ linear search to $O(1)$ expected time, yielding $O(n)$ total time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Precompute a `value -> inorder index` hash map for $O(1)$ split lookups, and pair a single monotonically advancing `preorder` cursor with `[left, right]` inorder bounds. Recursing left before right keeps the cursor synchronized with the active subtree without slicing arrays, reducing total time from $O(n^2)$ to $O(n)$.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Recursion order is mandatory: constructing `node.right` before `node.left` desynchronizes `rootIndex` because `preorder` places all left-subtree roots ahead of right-subtree roots. Furthermore, all node values must be distinct, since duplicates break the bijection in the index map and make `mid` ambiguous. In languages with unsigned array indices (such as Rust), computing `mid - 1` when `mid == 0` underflows `usize`, so signed `isize` bounds are required for the `left > right` base case.

</div>

<figure>
<img src="../figures/ch05_construct_binary_tree_from_preorder_and_inorder_trace.svg" alt="Construct Binary Tree preorder cursor and inorder partitioning trace"/>
</figure>

**Intermediate state progression** on `preorder = [3, 9, 20, 15, 7]`, `inorder = [9, 3, 15, 20, 7]`:

| Step | Call `(left, right)` | `rootIndex` (Before -> After) | `rootVal` | `mid` | Left Range | Right Range |
| ---: | :--- | :--- | ---: | ---: | :--- | :--- |
| 1 | `build(0, 4)` | `0 -> 1` | `3` | `1` | `[0, 0]` | `[2, 4]` |
| 2 | `build(0, 0)` | `1 -> 2` | `9` | `0` | `[0, -1]` (null) | `[1, 0]` (null) |
| 3 | `build(2, 4)` | `2 -> 3` | `20` | `3` | `[2, 2]` | `[4, 4]` |
| 4 | `build(2, 2)` | `3 -> 4` | `15` | `2` | `[2, 1]` (null) | `[3, 2]` (null) |
| 5 | `build(4, 4)` | `4 -> 5` | `7` | `4` | `[4, 3]` (null) | `[5, 4]` (null) |

## Approach 1: Linear Scan in Inorder

Scanning `inorder` linearly at each recursive call to locate `mid` is correct, but degrades to $O(n^2)$ time when the tree is skewed.

## Approach 2: Precomputed Index Map with Range Recursion (Optimal)

```kotlin
class ConstructBinaryTreeFromPreorderAndInOrderTraversal {
    private val rootIndices = mutableMapOf<Int, Int>()

    /**
     * @param preorder preorder traversal (roots first)
     * @param inorder  inorder traversal (left, root, right)
     * @return        the rebuilt tree
     */
    fun buildTree(preorder: IntArray, inorder: IntArray): TreeNode? {
        // Build the value -> inorder index map
        inorder.forEachIndexed { index, value -> rootIndices[value] = index }
        var rootIndex = 0

        fun buildTree(left: Int, right: Int): TreeNode? {
            return when {
                left > right -> null                       // empty range: no subtree
                else -> {
                    val rootVal = preorder[rootIndex++]    // next preorder value is this root
                    TreeNode(rootVal).apply {
                        this.left = buildTree(left, rootIndices[rootVal]!! - 1)
                        this.right = buildTree(rootIndices[rootVal]!! + 1, right)
                    }
                }
            }
        }
        return buildTree(0, preorder.size - 1)
    }
}
```

```java
import java.util.*;

public class ConstructBinaryTreeFromPreorderAndInorder {
    private final Map<Integer, Integer> index = new HashMap<>();
    private int rootIdx = 0;

    /**
     * @param preorder preorder traversal (roots first)
     * @param inorder  inorder traversal (left, root, right)
     * @return         the rebuilt tree
     */
    public TreeNode buildTree(int[] preorder, int[] inorder) {
        for (int i = 0; i < inorder.length; i++) index.put(inorder[i], i);
        return build(preorder, 0, inorder.length - 1);
    }

    private TreeNode build(int[] preorder, int left, int right) {
        if (left > right) return null;                     // empty range: no subtree

        int rootVal = preorder[rootIdx++];                 // next preorder value is this root
        TreeNode node = new TreeNode(rootVal);
        int mid = index.get(rootVal);
        node.left = build(preorder, left, mid - 1);        // left subtree range
        node.right = build(preorder, mid + 1, right);      // right subtree range
        return node;
    }
}
```

```cpp
#include <unordered_map>
#include <vector>

class ConstructBinaryTreeFromPreorderAndInorder {
    std::unordered_map<int, int> index;
    int rootIdx = 0;

    TreeNode* build(const std::vector<int>& pre, int left, int right) {
        if (left > right) return nullptr;                  // empty range: no subtree

        int rootVal = pre[rootIdx++];                      // next preorder value is this root
        auto* node = new TreeNode(rootVal);
        int mid = index[rootVal];
        node->left = build(pre, left, mid - 1);            // left subtree range
        node->right = build(pre, mid + 1, right);          // right subtree range
        return node;
    }

public:
    /**
     * @param preorder preorder traversal (roots first)
     * @param inorder  inorder traversal (left, root, right)
     * @return         the rebuilt tree
     */
    TreeNode* buildTree(std::vector<int>& preorder, std::vector<int>& inorder) {
        for (int i = 0; i < (int)inorder.size(); i++) index[inorder[i]] = i;
        return build(preorder, 0, inorder.size() - 1);
    }
};
```

```python
def build_tree(preorder: list[int], inorder: list[int]) -> Optional["TreeNode"]:
    """
    @param preorder: preorder traversal (roots first)
    @param inorder:  inorder traversal (left, root, right)
    @return:         the rebuilt tree
    """
    index = {v: i for i, v in enumerate(inorder)}
    root_idx = 0

    def build(left: int, right: int) -> Optional["TreeNode"]:
        nonlocal root_idx
        if left > right:
            return None                          # empty range: no subtree

        root_val = preorder[root_idx]            # next preorder value is this root
        root_idx += 1
        mid = index[root_val]
        node = TreeNode(root_val)
        node.left = build(left, mid - 1)         # left subtree range
        node.right = build(mid + 1, right)       # right subtree range
        return node

    return build(0, len(preorder) - 1)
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
    pub fn build_tree(preorder: &[i32], inorder: &[i32]) -> (Self, Option<NodeIndex>) {
        let index: HashMap<i32, isize> = inorder
            .iter()
            .enumerate()
            .map(|(i, &v)| (v, i as isize))
            .collect();

        let mut arena = Self {
            nodes: Vec::with_capacity(preorder.len()),
        };
        let mut root_idx = 0;
        let root = arena.build(
            preorder,
            &index,
            &mut root_idx,
            0,
            preorder.len() as isize - 1,
        );
        (arena, root)
    }

    fn build(
        &mut self,
        pre: &[i32],
        index: &HashMap<i32, isize>,
        root_idx: &mut usize,
        left: isize,
        right: isize,
    ) -> Option<NodeIndex> {
        if left > right {
            return None;
        }

        let root_val = pre[*root_idx];
        *root_idx += 1;
        let mid = index[&root_val];

        let left_child = self.build(pre, index, root_idx, left, mid - 1);
        let right_child = self.build(pre, index, root_idx, mid + 1, right);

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
    /// @param preorder preorder traversal (roots first)
    /// @param inorder  inorder traversal (left, root, right)
    /// @return         the rebuilt tree
    pub fn build_tree(preorder: Vec<i32>, inorder: Vec<i32>) -> Option<Rc<RefCell<TreeNode>>> {
        fn build(
            pre: &[i32],
            index: &HashMap<i32, isize>,
            root_idx: &mut usize,
            left: isize,
            right: isize,
        ) -> Option<Rc<RefCell<TreeNode>>> {
            if left > right {
                return None;
            }

            let root_val = pre[*root_idx];
            *root_idx += 1;
            let mid = index[&root_val];

            let left_child = build(pre, index, root_idx, left, mid - 1);
            let right_child = build(pre, index, root_idx, mid + 1, right);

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
        let mut root_idx = 0;

        build(&preorder, &index, &mut root_idx, 0, preorder.len() as isize - 1)
    }
}
```

## Dry Run

**Input:** `preorder = [3,9,20,15,7]`, `inorder = [9,3,15,20,7]`.

```
index map: {9:0, 3:1, 15:2, 20:3, 7:4}.  rootIndex = 0

build(0,4): rootVal = preorder[0] = 3.  rootIndex=1.  mid = 1.
  left  = build(0, 0): rootVal = preorder[1] = 9.  rootIndex=2.  mid=0.
           left = build(0,-1) -> null.  right = build(1,0) -> null.  -> node 9.
  right = build(2, 4): rootVal = preorder[2] = 20.  rootIndex=3.  mid=3.
           left  = build(2, 2): rootVal = preorder[3] = 15.  rootIndex=4.  mid=2.
                    left = build(2,1) null.  right = build(3,2) null.  -> node 15.
           right = build(4, 4): rootVal = preorder[4] = 7.  rootIndex=5.  mid=4.
                    left = build(4,3) null.  right = build(5,4) null.  -> node 7.

Tree:  3 (left 9, right 20 (left 15, right 7))
```

The shared `rootIndex` advances once per node in preorder sequence. Because the recursion constructs the left subtree before the right subtree, `preorder[rootIndex]` aligns with each recursive call without requiring explicit preorder slice bounds.

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree. Each node is constructed once with $O(1)$ expected index lookup:

$$
T(n) = O(n)
$$

Populating the index map scans `inorder` once, and the recursion instantiates each of the $n$ nodes using a single constant-time hash lookup and pointer increment.

**Space.** Let $h$ denote the height of the reconstructed tree ($h \le n$). The index map stores $n$ entries and the recursion stack uses $O(h)$ space:

$$
S(n) = O(n)
$$

The `value -> inorder index` hash map holds all $n$ entries, dominating the $O(h)$ active recursion frames.

## Variants and Follow-Ups

- **Construct Binary Tree from Inorder and Postorder Traversal:** postorder yields roots from right to left; the same range partitioning applies, constructing the right subtree before the left subtree while decrementing the postorder index.
- **Serialize and Deserialize Binary Tree** ([Section 5.5](serialize-and-deserialize-binary-tree.md)): reconstructs a tree from a single traversal augmented with null sentinels rather than two traversals.
- **Construct Binary Tree from String** (`tree/ConstructBinaryTreeFromString.kt`): parses a parenthesized tree representation using the same shared-index recursive descent pattern.
- **Necessity of distinct values:** the `value -> inorder index` map relies on a bijection between node values and inorder positions. Duplicate values make `mid` ambiguous and leave the left-right partition ill-defined, so distinctness is required for a unique reconstruction.
