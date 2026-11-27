# 5.8 Binary Tree Right Side View

> **Source:** [`src/main/kotlin/tree/BinaryTreeRightSideView.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BinaryTreeRightSideView.kt)
> **Pattern:** right-first DFS with first-visit-per-level · **Core page**

## The Problem

Given the `root` of a binary tree, imagine standing to the right side of the tree and return the values of the nodes visible from that side, ordered from top (depth `0`) to bottom. At each depth level, exactly one node is visible: the rightmost non-null node on that level, even if it belongs to the left subtree. If the tree is empty, return `[]`.

- Constraints: $0 \le n \le 100$, where $n$ is the number of nodes; $-100 \le \text{node.val} \le 100$.

## Examples

```
Example 1:
Input:  root = [1, 2, 3, null, 5, null, 4]
Output: [1, 3, 4]
Explanation:
- Level 0: [1]    -> rightmost is 1.
- Level 1: [2, 3] -> rightmost is 3 (blocks 2).
- Level 2: [5, 4] -> rightmost is 4 (blocks 5).

Example 2:
Input:  root = [1, 2, 3, 4]
Output: [1, 3, 4]
Explanation:
- Level 0: [1]    -> rightmost is 1.
- Level 1: [2, 3] -> rightmost is 3.
- Level 2: [4]    -> node 3 has no children, so left-subtree node 4 is unobstructed and visible from the right.
```

<figure>
<img src="../figures/ch05_binary_tree_right_side_view.svg" alt="Binary Tree Right Side View diagram"/>
</figure>

## Intuition: First Node Visited at Each Depth from the Right

Imagine standing to the right of the example tree `[1, 2, 3, null, 5, null, 4]` and looking horizontally across each level. At depth `0`, node `1` is visible; at depth `1`, node `3` blocks node `2`; at depth `2`, node `4` (under `3`) blocks node `5` (under `2`), producing `[1, 3, 4]`. If a depth-first search visits the right child before the left child, it reaches `1` (depth `0`), then `3` (depth `1`), then `4` (depth `2`) first, claiming each depth slot before any node in the left subtree (`2` or `5`) is visited.

**Why the baseline fails.** Following only `node.right` pointers from the root fails whenever the left subtree extends deeper than the right subtree, omitting visible nodes below the bottom of the right spine. Conversely, a level-order breadth-first search ([Section 5.2](binary-tree-level-order-traversal.md)) is correct, but requires an explicit queue proportional to the maximum tree width $w$ (the largest number of nodes on any single level). On a balanced tree of $n$ nodes, the bottom level contains $\lceil n / 2 \rceil$ nodes, so the queue consumes $\Theta(n)$ auxiliary space.

**Structural invariant.** Consider a right-first pre-order traversal (`node`, `node.right`, `node.left`). For any two distinct nodes $u$ and $v$ at the same depth $d$ (measured from the root at depth $0$), let $a$ be their lowest common ancestor. Node $u$ lies strictly to the right of $v$ if and only if $u$ resides in the right subtree of $a$ and $v$ resides in the left subtree of $a$. Because right-first pre-order explores the entire right subtree of $a$ before entering its left subtree, $u$ is guaranteed to be visited before $v$. By induction over all nodes at depth $d$, the rightmost node at depth $d$ is the first node reached at depth $d$:

```
dfs(node, level):
    if node == null: return
    if level == rightSide.size: rightSide.add(node.val)   # first visit to this depth
    dfs(node.right, level + 1)                            # visit right subtree first
    dfs(node.left, level + 1)
```

**Why `level == rightSide.size` selects the rightmost node.** Let $k > 0$ be any positive depth. Because a node at depth $k$ can be reached only through its parent at depth $k - 1$, depths are discovered contiguously from $0$ upward. The list `rightSide` grows by one entry per newly reached depth, strictly in top-down order. The first time the traversal reaches depth $k$, `rightSide` holds exactly $k$ elements (for depths $0$ through $k - 1$), so `level == rightSide.size` evaluates to true on that initial visit and evaluates to false (`level < rightSide.size`) on all subsequent visits to depth $k$.

<div class="callout keyidea">
<span class="label">Key idea</span>

In a right-first pre-order traversal (`root -> right -> left`), the first node encountered at any depth $k$ is the rightmost node at depth $k$. Checking `level == rightSide.size` detects that first visit in $O(1)$ time without a queue or per-depth map, using $O(h)$ recursion stack space.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

A common error is descending only along `node.right` links. On an asymmetric tree such as `[1, 2, 3, 4]`, node `4` is the left child of `2` at depth $2$, while `3` is a leaf at depth $1$; `4` is still visible from the right, so the traversal must visit `node.left` after `node.right`. In addition, an empty tree (`root == null`) must return immediately without accessing child pointers.

</div>

**Intermediate state progression** on `root = [1, 2, 3, null, 5, null, 4]`:

| Step | Call | `level` | `rightSide.size` (Before) | First Visit? | `rightSide` (After) |
| ---: | :--- | ---: | ---: | :--- | :--- |
| 1 | `dfs(1, 0)` | `0` | `0` | Yes (`0 == 0`) | `[1]` |
| 2 | `dfs(3, 1)` | `1` | `1` | Yes (`1 == 1`) | `[1, 3]` |
| 3 | `dfs(4, 2)` | `2` | `2` | Yes (`2 == 2`) | `[1, 3, 4]` |
| 4 | `dfs(2, 1)` | `1` | `3` | No (`1 < 3`) | `[1, 3, 4]` |
| 5 | `dfs(5, 2)` | `2` | `3` | No (`2 < 3`) | `[1, 3, 4]` |

**Comparison with breadth-first search.** A level-order traversal ([Section 5.2](binary-tree-level-order-traversal.md)) requires an explicit queue and level boundary tracking, selecting the final node of each level. The right-first DFS achieves the same $O(n)$ time complexity using the recursion shape of [Section 5.1](maximum-depth-of-binary-tree.md) with $O(h)$ stack space instead of $O(w)$ queue space.

## Approach 1: Breadth-First Search with Level Fencing

A breadth-first traversal with level fencing ([Section 5.2](binary-tree-level-order-traversal.md)) records the last node dequeued at each level. This approach is correct and runs in $O(n)$ time and $O(w)$ space, where $w$ is the maximum width of the tree.

## Approach 2: Right-First DFS with First-Visit Tracking (Optimal)

```kotlin
class BinaryTreeRightSideView {
    /**
     * @param root tree root
     * @return     the rightmost value of each level
     */
    fun rightSideView(root: TreeNode?): List<Int> {
        val rightSide = mutableListOf<Int>()

        fun dfs(node: TreeNode?, level: Int) {
            when {
                node == null -> return
                level == rightSide.size -> rightSide.add(node.`val`)   // first visit to this depth
            }
            dfs(node?.right, level + 1)    // right first: the first visitor is the rightmost
            dfs(node?.left, level + 1)
        }
        dfs(root, 0)
        return rightSide
    }
}
```

```java
import java.util.*;

public class BinaryTreeRightSideView {
    private final List<Integer> rightSide = new ArrayList<>();

    /**
     * @param root tree root
     * @return     the rightmost value of each level
     */
    public List<Integer> rightSideView(TreeNode root) {
        dfs(root, 0);
        return rightSide;
    }

    private void dfs(TreeNode node, int level) {
        if (node == null) return;
        if (level == rightSide.size()) rightSide.add(node.val);   // first visit to this depth
        dfs(node.right, level + 1);    // right first
        dfs(node.left, level + 1);
    }
}
```

```cpp
#include <vector>

class BinaryTreeRightSideView {
    std::vector<int> rightSide;

    void dfs(TreeNode* node, int level) {
        if (!node) return;
        if (level == (int)rightSide.size()) rightSide.push_back(node->val);   // first visit
        dfs(node->right, level + 1);    // right first
        dfs(node->left, level + 1);
    }

public:
    /**
     * @param root tree root
     * @return     the rightmost value of each level
     */
    std::vector<int> rightSideView(TreeNode* root) {
        dfs(root, 0);
        return rightSide;
    }
};
```

```python
def right_side_view(root: Optional["TreeNode"]) -> list[int]:
    """
    @param root: tree root
    @return:     the rightmost value of each level
    """
    right_side = []

    def dfs(node, level: int) -> None:
        if node is None:
            return
        if level == len(right_side):      # first visit to this depth
            right_side.append(node.val)
        dfs(node.right, level + 1)        # right first
        dfs(node.left, level + 1)

    dfs(root, 0)
    return right_side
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
    pub fn right_side_view(&self, root: Option<NodeIndex>) -> Vec<i32> {
        let mut right_side = Vec::new();
        self.dfs(root, 0, &mut right_side);
        right_side
    }

    fn dfs(&self, node: Option<NodeIndex>, level: usize, right_side: &mut Vec<i32>) {
        let Some(idx) = node else {
            return;
        };

        let n = &self.nodes[idx];
        if level == right_side.len() {
            right_side.push(n.val);
        }

        self.dfs(n.right, level + 1, right_side);
        self.dfs(n.left, level + 1, right_side);
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     the rightmost value of each level
    pub fn right_side_view(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<i32> {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, level: usize, right_side: &mut Vec<i32>) {
            let Some(rc) = node else {
                return;
            };

            let n = rc.borrow();
            if level == right_side.len() {
                right_side.push(n.val);
            }

            dfs(&n.right, level + 1, right_side);
            dfs(&n.left, level + 1, right_side);
        }

        let mut right_side = Vec::new();
        dfs(&root, 0, &mut right_side);
        right_side
    }
}
```

## Dry Run

**Input:** `root = [1,2,3,null,5,null,4]` (level 1 has `2` on the left and `3` on the right; level 2 has `5` under `2` and `4` under `3`).

```
dfs(1, 0): level 0 == size 0 -> add 1.   rightSide = [1]
  dfs(3, 1): level 1 == size 1 -> add 3. rightSide = [1,3]
    dfs(4, 2): level 2 == size 2 -> add 4.  rightSide = [1,3,4]   (3's right child first)
    dfs(null, 2) -> return.
  dfs(2, 1): level 1 != size 3 -> no add.   (2 is not the rightmost of level 1)
    dfs(5, 2): level 2 != size 3 -> no add. (5 is not the rightmost of level 2)
    dfs(null, 2) -> return.

Output: [1,3,4]
```

The right-first ordering resolves level 2: node `4` (in the right subtree) is visited before node `5` (in the left subtree), so `4` claims the slot where `level == rightSide.size`. The size condition checks whether a depth has been claimed yet, avoiding any separate level-tracking structure.

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree. Every node is visited once:

$$
T(n) = O(n)
$$

Each recursive call performs one constant-time size check and at most one list append before descending into its right and left children.

**Space.** Let $h$ denote the height of the tree. The recursion stack depth is $O(h)$, which reaches $O(n)$ for a skewed tree:

$$
S(n) = O(n)
$$

At most $h$ stack frames are active along a root-to-leaf path, and the output list `rightSide` stores one value per tree level.

## Variants and Follow-Ups

- **Binary Tree Level Order Traversal** ([Section 5.2](binary-tree-level-order-traversal.md)): the breadth-first counterpart using level fencing and recording the final node of each level.
- **Find Largest Value in Each Tree Row** (`tree/bfs/`): applies the same per-level indexing, updating each level entry with the maximum value rather than keeping the first visit.
- **Binary Tree Zigzag Level Order Traversal** (`tree/BinaryTreeZigZagLevelOrderTraversal.kt`): extends level-order traversal with alternating per-level insertion directions.
- **Equality guard versus inequality guard:** `level == rightSide.size` is exact because the traversal visits depth $k$ only after depth $k - 1$ has been recorded. Thus `rightSide.size` equals the count of recorded levels, equality fires on the first visit to depth $k$, and all subsequent visits to depth $k$ satisfy `level < rightSide.size` and are skipped.
