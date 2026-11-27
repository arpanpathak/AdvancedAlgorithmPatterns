# 5.2 Binary Tree Level Order Traversal

> **Source:** [`src/main/kotlin/tree/BinaryTreeLevelOrderTraversal.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BinaryTreeLevelOrderTraversal.kt)
> **Pattern:** Breadth-first search with level fencing · **Core page**

## The Problem

Given the `root` of a binary tree, return the **level-order traversal** of its node values as a list of lists: nodes are grouped by depth from depth `0` (the root) downward to the deepest level, and ordered from left to right within each level. If the tree is empty (`root == null`), return an empty list `[]`.

- Constraints: $0 \le n \le 2000$, where $n$ is the number of nodes; $-1000 \le \text{node.val} \le 1000$.

## Examples

```
Example 1:
Input:      3
           / \
          9  20
             /  \
            15   7
Output: [[3], [9, 20], [15, 7]]
Explanation:
- Depth 0 contains only the root: [3].
- Depth 1 contains the children of 3 from left to right: [9, 20].
- Depth 2 contains the children of 20 from left to right: [15, 7].

Example 2:
Input:  root = [1, 2, null, 3]
Output: [[1], [2], [3]]
Explanation:
- Each depth holds a single node along the left spine: depth 0 -> [1], depth 1 -> [2], depth 2 -> [3].
```

<figure>
<img src="../figures/ch05_binary_tree_level_order_traversal.svg" alt="Binary Tree Level Order Traversal diagram"/>
</figure>

## Intuition: The Queue Holds the Frontier, and the Fence Delimits Each Level

On the example tree `root = [3,9,20,null,null,15,7]`, seeding the queue with root `3` gives a snapshot size of `1`; draining that `1` node records `[3]` and enqueues its children `9` and `20`. At the start of the second round, the queue holds `[9, 20]` with snapshot size `2`; draining exactly `2` nodes records `[9, 20]` while enqueuing `15` and `7` behind them for the third round, which records `[15, 7]`.

Let $n$ denote the number of nodes in the tree and $H$ denote its height (number of levels). A brute-force depth-by-depth recursive scan that collects all nodes at depth $0$, then depth $1$, up to depth $H - 1$ revisits upper-level ancestors on every pass, requiring $O(n \cdot H) = O(n^2)$ time on skewed trees. Even with a FIFO queue, an unfenced breadth-first search (BFS) loop (`while (queue.isNotEmpty())`) visits nodes in level order but flattens the tree into a single stream, losing the boundary between consecutive depths unless every queue entry carries an explicit depth integer or null sentinel markers are interleaved into the queue.

For each depth $d \in \{0, 1, \dots, H - 1\}$, let $L_d$ denote the ordered sequence of nodes at depth $d$, with node count $|L_d|$. Level-fenced BFS restores depth grouping without per-node metadata by enforcing a queue-purity invariant: at the start of outer iteration $d$, the queue contains every node in level $L_d$ in left-to-right order and contains no node from any other depth. Snapshotting `size = queue.size` freezes the exact cardinality $|L_d|$ of depth $d$. Processing precisely `size` nodes extracts $L_d$ in left-to-right order while appending their non-null children (`left` then `right`) to the rear of the queue; by induction, when the inner loop terminates, the queue holds precisely the next level $L_{d+1}$ in left-to-right order. This level-fencing idiom recurs across tree BFS problems, including Right Side View, Average of Levels, and Largest Value in Each Tree Row.

<div class="callout keyidea">
<span class="label">Key idea</span>

Snapshotting `size = queue.size` at the start of each outer BFS iteration establishes an implicit level fence without allocating per-node depth pairs or sentinel markers. Draining exactly `size` elements emits level $d$ while queuing level $d + 1$ behind the fence, maintaining the queue-purity invariant across all depths in $O(n)$ time.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Checking `root == null` before seeding the queue is mandatory; enqueuing a null root would enter the loop with `size = 1` and dereference `node.val`. Inside the inner loop, reading `queue.size` directly as the loop bound instead of caching it in `size` breaks the level fence immediately because enqueuing children mutates `queue.size` during the iteration.

</div>

Tracing level-fenced BFS on `root = [3,9,20,null,null,15,7]` tracks the queue frontier and accumulated levels across each outer iteration:

| Step | Depth $d$ | Queue at fence (`size`) | Dequeued `level` | Enqueued children | `result` |
| --- | --- | --- | --- | --- | --- |
| 1 | `0` | `[3]` (`size = 1`) | `[3]` | `9, 20` | `[[3]]` |
| 2 | `1` | `[9, 20]` (`size = 2`) | `[9, 20]` | `15, 7` | `[[3], [9, 20]]` |
| 3 | `2` | `[15, 7]` (`size = 2`) | `[15, 7]` | none | `[[3], [9, 20], [15, 7]]` |

## Approach 1: Depth-First Search with Depth Indexing

A recursive DFS that passes the current depth and appends each node value to `result[depth]` also runs in $O(n)$ time and $O(h)$ stack space. However, BFS aligns directly with level-by-level processing and avoids call-stack overflow on deep skewed trees.

## Approach 2: BFS with Level Fencing (Optimal)

```kotlin
/**
 * @param root the root of the binary tree
 * @return     the node values grouped by level, top to bottom
 */
fun levelOrder(root: TreeNode?): List<List<Int>> {
    val result = mutableListOf<List<Int>>()
    if (root == null) return result

    val queue: Queue<TreeNode> = LinkedList()
    queue.add(root)

    while (queue.isNotEmpty()) {
        val level = mutableListOf<Int>()
        val size = queue.size            // FENCE: how many nodes are in THIS level

        repeat(size) {
            val node = queue.poll()
            level.add(node.`val`)

            node.left?.let(queue::add)   // these belong to the NEXT level
            node.right?.let(queue::add)
        }
        result.add(level)
    }
    return result
}
```

```java
import java.util.*;

public class BinaryTreeLevelOrderTraversal {
    /**
     * @param root the root of the binary tree
     * @return     the node values grouped by level, top to bottom
     */
    public List<List<Integer>> levelOrder(TreeNode root) {
        List<List<Integer>> result = new ArrayList<>();
        if (root == null) return result;

        Queue<TreeNode> queue = new LinkedList<>();
        queue.add(root);

        while (!queue.isEmpty()) {
            int size = queue.size();                 // fence: current level size
            List<Integer> level = new ArrayList<>();

            for (int i = 0; i < size; i++) {
                TreeNode node = queue.poll();
                level.add(node.val);
                if (node.left != null) queue.add(node.left);
                if (node.right != null) queue.add(node.right);
            }
            result.add(level);
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <queue>

class BinaryTreeLevelOrderTraversal {
public:
    /**
     * @param root the root of the binary tree
     * @return     the node values grouped by level, top to bottom
     */
    std::vector<std::vector<int>> levelOrder(TreeNode* root) {
        std::vector<std::vector<int>> result;
        if (!root) return result;

        std::queue<TreeNode*> q;
        q.push(root);

        while (!q.empty()) {
            int size = (int)q.size();                // fence
            std::vector<int> level;

            for (int i = 0; i < size; i++) {
                TreeNode* node = q.front();
                q.pop();
                level.push_back(node->val);
                if (node->left) q.push(node->left);
                if (node->right) q.push(node->right);
            }
            result.push_back(level);
        }

        return result;
    }
};
```

```python
from collections import deque

def level_order(root: TreeNode | None) -> list[list[int]]:
    """
    @param root: the root of the binary tree
    @return:     the node values grouped by level, top to bottom
    """
    result: list[list[int]] = []
    if root is None:
        return result

    queue = deque([root])

    while queue:
        size = len(queue)                    # fence: current level size
        level: list[int] = []

        for _ in range(size):
            node = queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        result.append(level)

    return result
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
    /// Returns node values grouped by level from top to bottom.
    pub fn level_order(&self, root: Option<NodeIndex>) -> Vec<Vec<i32>> {
        let mut queue = VecDeque::<NodeIndex>::from_iter(root);
        let mut levels = Vec::<Vec<i32>>::new();

        while !queue.is_empty() {
            let mut level = Vec::<i32>::with_capacity(queue.len());

            for _ in 0..queue.len() {
                let Some(idx) = queue.pop_front() else { break };
                let node = &self.nodes[idx];

                level.push(node.val);
                queue.extend(node.left);
                queue.extend(node.right);
            }

            levels.push(level);
        }

        levels
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Solution {
    /// @param root the root of the binary tree
    /// @return     the node values grouped by level, top to bottom
    pub fn level_order(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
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

        result
    }
}
```

### Vertical Order Extension: `BinaryTreeVerticalOrderTraversal.kt`

Vertical-order BFS pairs each node with its column coordinate `(node, column)`. The reference source also preserves a commented-out DFS sketch alongside `TreeMap` and `getOrPut`:

```kotlin
// The commented-out functional DFS (the "what if" sketch):
//   fun dfs(node: TreeNode?, verticalIndex: Int = 0) {
//       if (node == null) return
//       val bucket = result.getOrPut(verticalIndex) { LinkedList() }
//       bucket.add(node.`val`)
//       dfs(node.left, verticalIndex - 1)
//       dfs(node.right, verticalIndex + 1)
//   }
//   return result.map { it.value }

// The BFS version uses an explicit state carrier:
data class VerticalIndex(val node: TreeNode, val verticalIndex: Int)

fun verticalOrder(root: TreeNode?): List<List<Int>> {
    if (root == null) return emptyList()
    val result = TreeMap<Int, ArrayList<Int>>()
    val queue: Queue<VerticalIndex> = LinkedList()
    queue.offer(VerticalIndex(root, 0))
    // ... BFS with (node, column) pairs; TreeMap keeps columns sorted
}
```

This comparison highlights three design points: the commented DFS shows why recursive visitation violates top-to-bottom column ordering, `getOrPut(verticalIndex) { LinkedList() }` initializes column buckets on demand, and the `VerticalIndex` data class exemplifies the state-carrying BFS pattern covered in [Chapter 6](../ch06-graphs/pattern-primer.md).

## Dry Run

**Input:** the tree above.

```
queue: [3]
  level 1: size=1 -> pop 3, enqueue 9, 20.  level=[3]
queue: [9, 20]
  level 2: size=2 -> pop 9 (leaf, nothing enqueued); pop 20, enqueue 15, 7.  level=[9, 20]
queue: [15, 7]
  level 3: size=2 -> pop 15, 7 (leaves).  level=[15, 7]
queue: []
Result: [[3], [9, 20], [15, 7]]
```

Snapshotting `size` before processing ensures that children (`15` and `7`) remain queued for level 3 even though they are enqueued while level 2 is still being drained.

## Complexity

Let $n$ denote the number of nodes in the tree and $w$ denote its maximum width (the largest number of nodes on any single level).

**Time.** Each node enters and leaves the queue exactly once:

$$
T(n) = O(n)
$$

In the algorithm, the inner loop dequeues each of the $n$ nodes once, appends its value to `level`, and inspects its two child pointers in constant time.

**Space.** Auxiliary queue space is $O(w)$, where $w$ is up to $\lceil n/2 \rceil$ in a complete binary tree, because the queue holds at most one full level frontier while transitioning from depth $d$ to depth $d + 1$.

## Variants and Follow-Ups

- **Binary Tree Level Order Traversal II** ([`src/main/kotlin/tree/bfs/BinaryTreeLevelOrderTraversal_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bfs/BinaryTreeLevelOrderTraversal_II.kt)): Runs the same BFS and reverses the collected list of levels.
- **Binary Tree Right Side View** ([`src/main/kotlin/tree/BinaryTreeRightSideView.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BinaryTreeRightSideView.kt)): Records the last node processed within each fenced level.
- **Average Of Levels / Largest Value Per Row** (`tree/bfs/`): Aggregates each level with a scalar reduction instead of storing every value.
- **Check Completeness Of A Binary Tree** (`tree/bfs/CheckCompletenessOfBinaryTree.kt`): Runs unfenced BFS and verifies that no non-null node appears after the first `null`.
- **Zigzag Level Order** ([`src/main/kotlin/tree/BinaryTreeZigZagLevelOrderTraversal.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BinaryTreeZigZagLevelOrderTraversal.kt)): Uses the same level-fenced BFS and reverses every alternating level.
- **Follow-up question:** How does memory usage behave on a large skewed tree? A BFS queue uses $O(1)$ space on a skewed tree (one node per level), whereas a balanced tree maximizes queue size at $O(n/2)$. By contrast, DFS stack space is $O(n)$ on a skewed tree and $O(\log n)$ on a balanced tree.
