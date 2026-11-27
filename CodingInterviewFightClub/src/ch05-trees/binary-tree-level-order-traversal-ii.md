# 5.26 Binary Tree Level Order Traversal II

> **Source**: [`src/main/kotlin/tree/bfs/BinaryTreeLevelOrderTraversal_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bfs/BinaryTreeLevelOrderTraversal_II.kt)
> **Pattern**: Level-fenced breadth-first search with reversal · **Core page**

## The Problem

Given the `root` of a binary tree, return the **bottom-up level-order traversal** of its node values as a list of lists. Nodes at the same depth are grouped together in left-to-right order, and the outer list is ordered from the deepest level up to depth `0` (the root). If the tree is empty, return an empty list `[]`.

- Constraints: $0 \le n \le 2000$, where $n$ is the number of nodes; $-1000 \le \text{node.val} \le 1000$.

## Examples

```
Example 1:
Input:  root = [3, 9, 20, null, null, 15, 7]
Output: [[15, 7], [9, 20], [3]]
Explanation:
- Top-down levels are depth 0: [3], depth 1: [9, 20], depth 2: [15, 7].
- Reversing the order of levels while keeping left-to-right order inside each level yields [[15, 7], [9, 20], [3]].

Example 2:
Input:  root = [1, 2, null, 3]
Output: [[3], [2], [1]]
Explanation:
- Top-down levels are depth 0: [1], depth 1: [2], depth 2: [3].
- Listing levels from deepest (depth 2) to root (depth 0) gives [[3], [2], [1]].
```

<figure>
<img src="../figures/ch05_binary_tree_level_order_traversal_ii.svg" alt="Binary Tree Level Order Traversal II diagram"/>
</figure>

## Intuition: Level-Fenced BFS with Head Insertion or Reversal

On the example tree `root = [3,9,20,null,null,15,7]`, scanning level by level from the root produces `[3]`, then `[9, 20]`, then `[15, 7]`. Each level already preserves left-to-right order within that depth, so inserting each finished level at the front of the output list (or reversing the outer list of three levels once at the end) yields `[[15,7],[9,20],[3]]` in a single top-down pass.

Let $n$ denote the number of nodes in the tree and $H$ denote its height (number of levels). Because a rooted binary tree provides no parent pointers and leaves may appear at different depths, traversal cannot start at the deepest level directly. A brute-force baseline computes the tree height $H$ first and executes $H$ separate depth-limited DFS passes (from depth $H - 1$ down to $0$), revisiting upper ancestors on each pass and degrading to $O(n \cdot H) = O(n^2)$ time on skewed trees. Another suboptimal baseline prepends each finished level to a contiguous array-backed list (`ArrayList.add(0, level)`), shifting all prior level references at every depth and incurring $O(H^2)$ extra work when $H = n$.

For each depth $d \in \{0, 1, \dots, H - 1\}$, let $L_d$ denote the ordered list of node values at depth $d$. The level-fenced breadth-first search (BFS) from [5.2](binary-tree-level-order-traversal.md) maintains the depth-purity invariant: at the start of iteration $d$, the FIFO queue contains every node in level $L_d$ in left-to-right order and no node from any other depth. Capturing `size = queue.size` isolates level $L_d$ while enqueuing the next level $L_{d+1}$ behind the fence, emitting levels in top-down sequence $L_0, L_1, \dots, L_{H-1}$. Because bottom-up level order preserves left-to-right order within each $L_d$ and inverts the outer sequence to $L_{H-1}, \dots, L_1, L_0$, prepending each completed level to a doubly linked list in $O(1)$ time (or appending to a dynamic array and reversing once in $O(H)$ time) yields the bottom-up ordering in $O(n)$ total time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Bottom-up level order preserves left-to-right ordering within every depth and reverses the outer sequence of levels. Running a single top-down level-fenced BFS and either prepending each level in $O(1)$ time to a doubly linked list or reversing the outer list once at the end achieves $O(n)$ time without multi-pass depth queries.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Guarding `root == null` before enqueuing prevents inserting a null reference into the queue, which would otherwise trigger a null-pointer dereference when reading `current.val`. In addition, head insertion (`addFirst`) runs in $O(1)$ time on a doubly linked list (`LinkedList`) or deque; calling `add(0, level)` on an array-backed `ArrayList` or `Vec` degrades to $O(H^2)$ time on skewed trees, making append-then-reverse strictly preferable for contiguous containers.

</div>

Tracing level-fenced BFS with head insertion on `root = [3,9,20,null,null,15,7]` tracks the queue frontier and the growing bottom-up output:

| Step | Depth $d$ | Queue at fence (`size`) | Dequeued `level` | Enqueued children | `result` after `addFirst` |
| --- | --- | --- | --- | --- | --- |
| 1 | `0` | `[3]` (`size = 1`) | `[3]` | `9, 20` | `[[3]]` |
| 2 | `1` | `[9, 20]` (`size = 2`) | `[9, 20]` | `15, 7` | `[[9, 20], [3]]` |
| 3 | `2` | `[15, 7]` (`size = 2`) | `[15, 7]` | none | `[[15, 7], [9, 20], [3]]` |

```kotlin
val result = LinkedList<List<Int>>()

while (queue.isNotEmpty()) {
    val size = queue.size
    val level = mutableListOf<Int>()

    repeat(size) {
        val current = queue.poll()
        level.add(current.`val`)
        current.left?.let { queue.offer(it) }
        current.right?.let { queue.offer(it) }
    }
    result.addFirst(level)     // bottom-up!
}
return result
```

## Approach 1: Level-Fenced BFS with Reversal (Optimal)

```kotlin
import java.util.*

class BinaryTreeLevelOrderTraversal_II {
    /**
     * @param root tree root
     * @return     bottom-up level order
     */
    fun levelOrderBottom(root: TreeNode?): List<List<Int>> {
        val result = LinkedList<List<Int>>()
        val queue = LinkedList<TreeNode>()

        if (root == null) return listOf()
        queue.offer(root)

        while (queue.isNotEmpty()) {
            val size = queue.size
            val level = mutableListOf<Int>()

            repeat(size) {
                val current = queue.poll()
                level.add(current.`val`)

                current.left?.let { queue.offer(it) }
                current.right?.let { queue.offer(it) }
            }
            result.addFirst(level)
        }
        return result
    }
}
```

```java
import java.util.*;

public class BinaryTreeLevelOrderTraversalII {
    /**
     * @param root tree root
     * @return     bottom-up level order
     */
    public List<List<Integer>> levelOrderBottom(TreeNode root) {
        LinkedList<List<Integer>> result = new LinkedList<>();
        if (root == null) return result;

        Queue<TreeNode> queue = new LinkedList<>();
        queue.offer(root);

        while (!queue.isEmpty()) {
            int size = queue.size();
            List<Integer> level = new ArrayList<>();

            for (int i = 0; i < size; i++) {
                TreeNode node = queue.poll();
                level.add(node.val);

                if (node.left != null) queue.offer(node.left);
                if (node.right != null) queue.offer(node.right);
            }
            result.addFirst(level);
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <queue>
#include <algorithm>

class BinaryTreeLevelOrderTraversalII {
public:
    /**
     * @param root tree root
     * @return     bottom-up level order
     */
    std::vector<std::vector<int>> levelOrderBottom(TreeNode* root) {
        std::vector<std::vector<int>> result;
        if (!root) return result;

        std::queue<TreeNode*> queue;
        queue.push(root);

        while (!queue.empty()) {
            int size = queue.size();
            std::vector<int> level;

            for (int i = 0; i < size; i++) {
                TreeNode* node = queue.front(); queue.pop();
                level.push_back(node->val);

                if (node->left) queue.push(node->left);
                if (node->right) queue.push(node->right);
            }
            result.push_back(level);
        }

        std::reverse(result.begin(), result.end());
        return result;
    }
};
```

```python
from collections import deque

def level_order_bottom(root: Optional["TreeNode"]) -> list[list[int]]:
    """
    @param root: tree root
    @return:     bottom-up level order
    """
    result = []
    if not root:
        return result

    queue = deque([root])

    while queue:
        level = []

        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)

            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        result.append(level)

    return result[::-1]
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::VecDeque;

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
    /// Returns node values grouped by level from bottom to top.
    pub fn level_order_bottom(&self, root: Option<NodeIndex>) -> Vec<Vec<i32>> {
        let Some(root_idx) = root else { return Vec::new() };

        let mut result = Vec::new();
        let mut queue = VecDeque::from([root_idx]);

        while !queue.is_empty() {
            let level_size = queue.len();
            let mut level = Vec::with_capacity(level_size);

            for _ in 0..level_size {
                if let Some(idx) = queue.pop_front() {
                    let node = &self.nodes[idx];
                    level.push(node.val);
                    if let Some(left) = node.left {
                        queue.push_back(left);
                    }
                    if let Some(right) = node.right {
                        queue.push_back(right);
                    }
                }
            }
            result.push(level);
        }

        result.reverse();
        result
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     bottom-up level order
    pub fn level_order_bottom(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
        let Some(root_node) = root else { return Vec::new() };

        let mut result = Vec::new();
        let mut queue = VecDeque::from([root_node]);

        while !queue.is_empty() {
            let level_size = queue.len();
            let mut level = Vec::with_capacity(level_size);

            for _ in 0..level_size {
                if let Some(node) = queue.pop_front() {
                    let borrowed = node.borrow();
                    level.push(borrowed.val);
                    if let Some(left) = borrowed.left.clone() {
                        queue.push_back(left);
                    }
                    if let Some(right) = borrowed.right.clone() {
                        queue.push_back(right);
                    }
                }
            }
            result.push(level);
        }

        result.reverse();
        result
    }
}
```

## Dry Run

**Input:** `root = [3,9,20,null,null,15,7]`.

```
top-down: [[3],[9,20],[15,7]] -> addFirst / reverse -> [[15,7],[9,20],[3]]
```

## Complexity

Let $n$ denote the number of nodes in the tree.

**Time.** Each node is enqueued and dequeued once, and reversing at most $n$ levels adds $O(n)$ work:

$$
T(n) = O(n)
$$

In the algorithm, each node enters and exits the BFS queue once, and either `addFirst` on a linked list runs in $O(1)$ time per level or a single final reversal swaps outer level references in linear time.

**Space.** Driven by the BFS queue and the output collection:

$$
S(n) = O(n)
$$

The output stores all $n$ node values grouped by level, and the BFS queue holds at most the widest level of the tree (up to $\lceil n/2 \rceil$ nodes in a complete binary tree).

## Variants and Follow-Ups

- **Binary Tree Level Order Traversal** ([5.2](binary-tree-level-order-traversal.md)): Implements the top-down version of the same level-fenced BFS.
- **Follow-up question:** Why use `addFirst` or `reverse()` instead of a separate stack of levels? Both produce the same result, while head insertion or in-place reversal preserves the standard level-fenced BFS structure from [5.2](binary-tree-level-order-traversal.md) and only inverts the output ordering.
