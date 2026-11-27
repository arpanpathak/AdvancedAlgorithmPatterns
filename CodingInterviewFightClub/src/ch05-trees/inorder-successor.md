# 5.24 Inorder Successor In BST

> **Source**: [`src/main/kotlin/tree/bst/InorderSuccessor.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/InorderSuccessor.kt)
> **Pattern**: BST walk with successor memory · **Core page**

## The Problem

Given the root of a binary search tree (BST) and a node `p` in the tree, return the **inorder successor** of `p`, defined as the node with the smallest key strictly greater than `p.val`. Return `null` if no such node exists.

- Constraints: $1 \le n \le 10^4$; node `p` exists in the tree.

## Examples

```
Example 1:
Input:  root = [2, 1, 3], p = 1
Output: 2
Explanation:
- The sorted inorder sequence of keys is [1, 2, 3].
- The smallest key strictly greater than p = 1 is node 2.

Example 2:
Input:  root = [5, 3, 6, 2, 4, null, null, 1], p = 6
Output: null
Explanation:
- The sorted inorder sequence of keys is [1, 2, 3, 4, 5, 6].
- Node 6 holds the maximum key in the BST, so no node has a strictly greater value; return null.
```

<figure>
<img src="../figures/ch05_inorder_successor.svg" alt="Inorder Successor In BST diagram"/>
</figure>

## Intuition: Descend and Record Every Left Turn

Trace the search on `root = [2,1,3]` with `p = 1`. Starting at `current = 2`, because `1 < 2`, node `2` is a valid candidate strictly greater than `p`; the walk records `successor = 2` and turns left into `1` to look for a tighter upper bound. At `current = 1`, `1 < 1` is false, so the walk moves right to `1.right` (`null`) and terminates, returning the saved candidate `2`. On the second example (`root = [5,3,6,2,4,null,null,1]`, `p = 6`), every node visited satisfies `6 >= current.val`, so the walk moves right at `5` and `6` without ever recording a candidate and returns `null`.

Performing a full inorder traversal of an $n$-node tree yields all keys in sorted order, after which the element immediately following `p` can be returned. That baseline visits $\Theta(n)$ nodes and requires $\Theta(n)$ auxiliary memory (or $\Theta(h)$ stack space with early termination, where $h$ is the tree height), discarding the BST ordering property that prunes an entire subtree at every comparison.

Let $V$ denote the set of all nodes in the BST. By definition, the inorder successor of `p` is the unique node $u \in V$ attaining $\min \{u.\text{val} \mid u \in V,\, u.\text{val} > p.\text{val}\}$. During a root-to-leaf descent maintaining a traversal pointer `current` and a candidate pointer `successor`, the following loop invariant holds before every iteration: `successor` holds the node with the smallest key strictly greater than `p.val` among all ancestors already visited, and any strictly tighter candidate must reside in the subtree rooted at `current`.

- If `p.val < current.val`, `current` is a strictly tighter upper bound than any prior left-turn ancestor; record `successor = current` and descend left to search for a smaller candidate.
- Otherwise (`p.val >= current.val`), neither `current` nor any node in `current.left` has a key strictly greater than `p.val`; prune both and descend right.

<div class="callout keyidea">
<span class="label">Key idea</span>

Recording `successor = current` on every left branch unifies both structural cases of BST successor lookup (the leftmost node of `p.right` when `p.right != null`, and the lowest ancestor containing `p` in its left subtree when `p.right == null`) into a single $O(h)$-time, $O(1)$-space iterative descent with no parent pointers.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Using `<=` instead of strict `<` in the left-branch condition causes `p` itself to overwrite `successor` upon reaching `current == p`, returning `p` rather than its successor. Under strict `<`, reaching `current == p` takes the right branch into `p.right`: if `p.right` exists, the walk descends its left spine to its minimum; if `p.right` is `null`, the loop terminates immediately and preserves the last recorded left-turn ancestor (or `null` when `p` holds the maximum key in the tree).

</div>

The table below traces `root = [2,1,3]` with `p = 1`:

| Step | `current` | Comparison (`p.val < current.val`) | `successor` After Step | Next `current` |
| --- | --- | --- | --- | --- |
| 1 | `2` | `1 < 2` (true) | `2` | `2.left` (`1`) |
| 2 | `1` | `1 < 1` (false) | `2` | `1.right` (`null`) |
| 3 | `null` | Loop terminates | `2` | *(return `2`)* |

```kotlin
var successor: TreeNode? = null
var current = root

while (current != null) {
    if (p!!.`val` < current.`val`) {
        successor = current      // candidate: the smallest so far that's > p
        current = current.left
    } else {
        current = current.right
    }
}
return successor
```

**Why the last left turn yields the successor.** Every node at which the walk turns left has a value strictly greater than `p.val`, and descending left narrows the search to strictly smaller values. Consequently, the final left-turn node encountered before the walk terminates is the tightest upper bound on `p.val`, which is the exact inorder successor. This applies the BST descent pattern from [5.3](lowest-common-ancestor.md) with a single candidate pointer.

## Approach 1: Inorder Traversal List ($O(n)$ Space)

Collecting the full inorder traversal into a list and returning the element after `p` is correct, but it requires $O(n)$ time and $O(n)$ auxiliary space without exploiting the BST ordering invariant.

## Approach 2: Successor-Memory Walk (Optimal)

```kotlin
class InorderSuccessor {
    /**
     * @param root BST root
     * @param p    target node
     * @return     inorder successor of p
     */
    fun inorderSuccessor(root: TreeNode?, p: TreeNode?): TreeNode? {
        var successor: TreeNode? = null
        var current = root

        while (current != null) {
            if (p!!.`val` < current.`val`) {
                successor = current
                current = current.left
            } else {
                current = current.right
            }
        }
        return successor
    }
}
```

```java
public class InorderSuccessorInBST {
    /**
     * @param root BST root
     * @param p    target node
     * @return     inorder successor of p
     */
    public TreeNode inorderSuccessor(TreeNode root, TreeNode p) {
        TreeNode successor = null;

        while (root != null) {
            if (p.val < root.val) {
                successor = root;
                root = root.left;
            } else {
                root = root.right;
            }
        }

        return successor;
    }
}
```

```cpp
class InorderSuccessorInBST {
public:
    /**
     * @param root BST root
     * @param p    target node
     * @return     inorder successor of p
     */
    TreeNode* inorderSuccessor(TreeNode* root, TreeNode* p) {
        TreeNode* successor = nullptr;

        while (root) {
            if (p->val < root->val) {
                successor = root;
                root = root->left;
            } else {
                root = root->right;
            }
        }

        return successor;
    }
};
```

```python
def inorder_successor(root: Optional["TreeNode"], p: Optional["TreeNode"]) -> Optional["TreeNode"]:
    """
    @param root: BST root
    @param p:    target node
    @return:     inorder successor of p
    """
    successor = None

    while root:
        if p.val < root.val:
            successor = root
            root = root.left
        else:
            root = root.right

    return successor
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn inorder_successor(
    nodes: &[Node],
    root: Option<NodeIndex>,
    target: NodeIndex,
) -> Option<NodeIndex> {
    let target_val = nodes[target].val;
    let mut current = root;
    let mut successor = None;

    while let Some(idx) = current {
        if target_val < nodes[idx].val {
            successor = Some(idx);
            current = nodes[idx].left;
        } else {
            current = nodes[idx].right;
        }
    }

    successor
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root
    /// @param p    target node
    /// @return     inorder successor of p
    pub fn inorder_successor(
        root: Option<Rc<RefCell<TreeNode>>>,
        p: Option<Rc<RefCell<TreeNode>>>,
    ) -> Option<Rc<RefCell<TreeNode>>> {
        let target = p?;
        let p_val = target.borrow().val;
        let mut current = root;
        let mut successor = None;

        while let Some(node) = current {
            let (val, left, right) = {
                let borrowed = node.borrow();
                (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
            };

            if p_val < val {
                successor = Some(node);
                current = left;
            } else {
                current = right;
            }
        }

        successor
    }
}
```

## Dry Run

**Input:** `root = [2,1,3], p = 1`.

```
cur=2: 1 < 2 -> successor=2.  cur=1.
cur=1: 1 < 1? no -> cur=1.right = null.
Output: 2 ✓

Input: p = 2: cur=2: 2 < 2? no -> cur=3.  cur=3: 2 < 3 -> successor=3.  cur=null.
Output: 3 ✓
```

## Complexity

**Time.** Let $n$ be the number of nodes and $h$ be the tree height. The descent follows a single path from the root to a `null` child, bounded by $h$:

$$
T(n) = O(h)
$$

Each iteration compares `p.val` against `current.val` and discards an entire subtree, yielding $O(\log n)$ time for balanced trees and $O(n)$ for skewed trees.

**Space.** Only constant pointer variables (`current` and `successor`) are maintained:

$$
S(n) = O(1)
$$

Because the descent is iterative, no call stack or auxiliary list is allocated.

## Variants and Follow-Ups

- **BST Iterator** ([18.12](../ch18-design-caches/bst-iterator.md)): the streaming version that yields successive inorder nodes on demand.
- **Interview follow-up:** "Why does the last left turn always identify the successor, even when `p` has a right subtree?" If `p` has a right subtree, the walk moves right at `p` and then turns left repeatedly down the left spine of `p.right`, making the leftmost node of `p.right` the final left turn. If `p` has no right subtree, the walk exits through `p.right == null`, preserving the lowest ancestor whose left subtree contains `p`. In both cases, no parent pointers are needed.
