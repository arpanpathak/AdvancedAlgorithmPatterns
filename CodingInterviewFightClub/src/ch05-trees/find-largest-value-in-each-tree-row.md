# 5.17 Find Largest Value In Each Tree Row

> **Source:** [`src/main/kotlin/tree/bfs/FindLargestValueInEachTreeRow.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bfs/FindLargestValueInEachTreeRow.kt)
> **Pattern:** BFS level fence with per-level maximum · **Core page**

## The Problem

Given the `root` of a binary tree, return an array containing the **largest value in each row** (depth level) of the tree, ordered from depth `0` (the root) down to the deepest level. If the tree is empty (`root == null`), return an empty array `[]`.

- Constraints: $0 \le n \le 10^4$, where $n$ is the number of nodes; $-2^{31} \le \text{node.val} \le 2^{31} - 1$.

## Examples

```
Example 1:
Input:  root = [1, 3, 2, 5, 3, null, 9]
Output: [1, 3, 9]
Explanation:
- Row 0: [1]       -> max = 1
- Row 1: [3, 2]    -> max = 3
- Row 2: [5, 3, 9] -> max = 9

Example 2:
Input:  root = [-1, -5, -2]
Output: [-1, -2]
Explanation:
- Row 0: [-1]      -> max = -1
- Row 1: [-5, -2]  -> max = -2 (negative values require initializing each row maximum to -infinity)
```

<figure>
<img src="../figures/ch05_find_largest_value_in_each_tree_row.svg" alt="Find Largest Value In Each Tree Row diagram"/>
</figure>

## Intuition: Level-Order Traversal with a Per-Level Maximum

Trace `root = [1,3,2,5,3,null,9]` row by row: depth `0` holds `[1]` (maximum `1`), depth `1` holds `[3, 2]` (maximum `3`), and depth `2` holds `[5, 3, 9]` (maximum `9`), producing `[1, 3, 9]`. Starting with a queue containing `[1]`, recording `size = 1` instructs the inner loop to pop `1`, record row maximum `1`, and enqueue children `3` and `2`. On the next outer iteration, `size = 2` isolates `[3, 2]`, records maximum `3`, and enqueues `[5, 3, 9]` for the final row.

A two-pass level-order strategy first materializes every row of an $n$-node tree as an explicit list of node values (as in [5.2](binary-tree-level-order-traversal.md)) and then performs a second pass to compute the maximum of each sublist. Although asymptotically linear in time, buffering all $n$ node values into nested row containers consumes auxiliary memory proportional to the entire tree rather than a single frontier and duplicates per-node memory traffic.

Let $d \ge 0$ denote node depth (with the root at depth $0$), and let $L_d$ be the set of all nodes at depth $d$. In a breadth-first traversal backed by a FIFO queue, nodes are dequeued in non-decreasing order of $d$. If the queue contains exactly the nodes of $L_d$ at the start of an outer iteration, snapshotting `size = queue.size` establishes a **level fence**: the next `size` dequeue operations drain $L_d$ completely, while every non-null child enqueued during those `size` steps belongs exclusively to the next layer $L_{d+1}$. Folding `max = maxOf(max, current.val)` across those `size` nodes computes $\max_{u \in L_d} u.\text{val}$ (where $u$ ranges over all nodes in layer $L_d$) in $O(1)$ accumulator state per level.

<div class="callout keyidea">
<span class="label">Key idea</span>

Capturing `size = queue.size` before the inner loop partitions a single FIFO queue into consecutive depth layers $L_0, L_1, \dots, L_h$ (where $h$ is the tree height) without tagging nodes with depth integers or allocating per-row sublists. Streaming the maximum directly over the `size` nodes of $L_d$ emits one scalar per level and bounds auxiliary queue storage to the maximum tree width $w = \max_d |L_d|$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Node values can be negative, including $-2^{31}$ (`Int.MIN_VALUE`). Initializing the per-level accumulator to `0` returns `0` on rows whose values are strictly negative. Initializing `max = Int.MIN_VALUE` is exact for 32-bit signed integers because every valid node value satisfies $u.\text{val} \ge -2^{31}$. For an empty tree (`root == null`), skipping the initial `queue.offer` ensures the loop does not execute and an empty list is returned.

</div>

The table below traces `root = [1,3,2,5,3,null,9]`:

| Step | Depth $d$ | Queue at Level Fence | `size` | Polled Values | Row `max` | Enqueued Next Level | `result` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `0` | `[1]` | `1` | `1` | `1` | `3, 2` | `[1]` |
| 2 | `1` | `[3, 2]` | `2` | `3, 2` | `3` | `5, 3, 9` | `[1, 3]` |
| 3 | `2` | `[5, 3, 9]` | `3` | `5, 3, 9` | `9` | *(none)* | `[1, 3, 9]` |

```kotlin
val queue: Queue<TreeNode> = LinkedList()
root?.let { queue.offer(it) }

while (queue.isNotEmpty()) {
    val size = queue.size
    var max = Int.MIN_VALUE

    repeat(size) {
        val current = queue.poll()
        max = maxOf(max, current.`val`)

        current.left?.let { queue.offer(it) }
        current.right?.let { queue.offer(it) }
    }
    result.add(max)
}
```

**Role of the level fence.** Recording `size = queue.size` before the inner loop isolates all nodes belonging to the current depth. The running maximum resets at the start of each level, and children enqueued during the inner loop remain queued for the subsequent iteration.

## Approach 1: Depth-First Search with Depth-Indexed Maxima

A recursive traversal `dfs(node, depth)` can update `result[depth]` directly. For a tree with $n$ nodes and height $h$, this also runs in $O(n)$ time with $O(h)$ recursion stack space.

## Approach 2: Breadth-First Search with Level Fence (Optimal)

```kotlin
import java.util.*

class FindLargestValueInEachTreeRow {
    /**
     * @param root tree root
     * @return     max value per level
     */
    fun largestValues(root: TreeNode?): List<Int> {
        val result = mutableListOf<Int>()
        val queue: Queue<TreeNode> = LinkedList()
        root?.let { queue.offer(it) }

        while (queue.isNotEmpty()) {
            val size = queue.size
            var max = Int.MIN_VALUE

            repeat(size) {
                val current = queue.poll()
                max = maxOf(max, current.`val`)

                current.left?.let { queue.offer(it) }
                current.right?.let { queue.offer(it) }
            }
            result.add(max)
        }
        return result
    }
}
```

```java
import java.util.*;

public class FindLargestValueInEachTreeRow {
    /**
     * @param root tree root
     * @return     max value per level
     */
    public List<Integer> largestValues(TreeNode root) {
        List<Integer> result = new ArrayList<>();
        if (root == null) return result;

        Queue<TreeNode> queue = new LinkedList<>();
        queue.offer(root);

        while (!queue.isEmpty()) {
            int size = queue.size();
            int max = Integer.MIN_VALUE;

            for (int i = 0; i < size; i++) {
                TreeNode node = queue.poll();
                max = Math.max(max, node.val);

                if (node.left != null) queue.offer(node.left);
                if (node.right != null) queue.offer(node.right);
            }
            result.add(max);
        }

        return result;
    }
}
```

```cpp
#include <queue>
#include <vector>
#include <climits>

class FindLargestValueInEachTreeRow {
public:
    /**
     * @param root tree root
     * @return     max value per level
     */
    std::vector<int> largestValues(TreeNode* root) {
        std::vector<int> result;
        if (!root) return result;

        std::queue<TreeNode*> queue;
        queue.push(root);

        while (!queue.empty()) {
            int size = queue.size();
            int max = INT_MIN;

            for (int i = 0; i < size; i++) {
                TreeNode* node = queue.front(); queue.pop();
                max = std::max(max, node->val);

                if (node->left) queue.push(node->left);
                if (node->right) queue.push(node->right);
            }
            result.push_back(max);
        }

        return result;
    }
};
```

```python
from collections import deque

def largest_values(root: Optional["TreeNode"]) -> list[int]:
    """
    @param root: tree root
    @return:     max value per level
    """
    result = []
    if not root:
        return result

    queue = deque([root])

    while queue:
        level_max = float("-inf")

        for _ in range(len(queue)):
            node = queue.popleft()
            level_max = max(level_max, node.val)

            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        result.append(level_max)

    return result
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::VecDeque;

type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn largest_values(nodes: &[Node], root: Option<NodeIndex>) -> Vec<i32> {
    let mut result = Vec::new();
    let Some(root_idx) = root else {
        return result;
    };

    let mut queue = VecDeque::new();
    queue.push_back(root_idx);

    while !queue.is_empty() {
        let mut level_max = i32::MIN;

        for _ in 0..queue.len() {
            if let Some(idx) = queue.pop_front() {
                let node = &nodes[idx];
                level_max = level_max.max(node.val);

                if let Some(left) = node.left {
                    queue.push_back(left);
                }
                if let Some(right) = node.right {
                    queue.push_back(right);
                }
            }
        }
        result.push(level_max);
    }

    result
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     max value per level
    pub fn largest_values(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<i32> {
        let mut result = Vec::new();
        let Some(root_node) = root else {
            return result;
        };

        let mut queue = VecDeque::new();
        queue.push_back(root_node);

        while !queue.is_empty() {
            let mut level_max = i32::MIN;

            for _ in 0..queue.len() {
                if let Some(node) = queue.pop_front() {
                    let n = node.borrow();
                    level_max = level_max.max(n.val);

                    if let Some(left) = n.left.clone() {
                        queue.push_back(left);
                    }
                    if let Some(right) = n.right.clone() {
                        queue.push_back(right);
                    }
                }
            }
            result.push(level_max);
        }

        result
    }
}
```

## Dry Run

**Input:** `root = [1,3,2,5,3,null,9]`.

```
level 0: queue [1].  max = 1.  result [1].  enqueue 3, 2.
level 1: queue [3,2].  max(3, 2) = 3.  result [1,3].  enqueue 5, 3, 9.
level 2: queue [5,3,9].  max = 9.  result [1,3,9].  no children.

Output: [1,3,9] ✓
```

## Complexity

**Time.** Let $n$ be the number of nodes in the tree. Each node is enqueued and dequeued once:

$$
T(n) = O(n)
$$

Every node participates in one queue push, one queue pop, and one maximum comparison, so total work scales linearly with $n$.

**Space.** Let $w$ be the maximum number of nodes in any single level. The queue holds at most one full level at a time, which reaches up to $O(n)$ nodes in the bottom level of a complete binary tree:

$$
S(n) = O(n)
$$

More tightly, auxiliary queue storage is $O(w)$, while the output list stores one integer per level.

## Variants and Follow-Ups

- **Binary Tree Level Order Traversal** ([5.2](binary-tree-level-order-traversal.md)): the underlying level-fence traversal adapted here.
- **Maximum Level Sum** (`tree/bfs/MaximumLevelSumOfABinaryTreee.kt`): applies the same level fence to compute per-level sums and track the level index of the maximum sum.
- **Interview follow-up:** "Why prefer breadth-first search over depth-first search?" Both achieve $O(n)$ time. Breadth-first search aligns directly with level boundaries, resetting the maximum per row without maintaining depth indices or resizing a shared result list during traversal. Initializing the maximum to `Int.MIN_VALUE` is safe because every 32-bit signed integer node value is greater than or equal to it.
