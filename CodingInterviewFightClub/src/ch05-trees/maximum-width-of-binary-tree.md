# Maximum Width of Binary Tree

> **Source:** [`src/main/kotlin/tree/MaximumWidthOfBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/MaximumWidthOfBinaryTree.kt)
> **Pattern:** level-order BFS with complete-binary-tree heap indexing · **Core page**

## The Problem

Given the `root` of a binary tree, return the **maximum width** among all levels of the tree. The width of one level is defined as the length between the leftmost and rightmost non-null nodes on that level, where any null nodes between those two endpoints are also counted as they would appear in a complete binary tree.

- Constraints: $1 \le n \le 3000$, where $n$ is the number of nodes; $-100 \le \text{node.val} \le 100$; the answer is guaranteed to fit in a signed 32-bit integer.

## Examples

```
Example 1:
Input:  root = [1, 3, 2, 5, 3, null, 9]
Output: 4
Explanation:
- Level 0: [1]             -> indices [0..0], width = 1
- Level 1: [3, 2]          -> indices [1..2], width = 2
- Level 2: [5, 3, null, 9] -> indices [3..6], width = 6 - 3 + 1 = 4

Example 2:
Input:  root = [1, 3, 2, 5, null, null, 9, 6, null, 7]
Output: 7
Explanation:
- Level 3 has node 6 at the leftmost slot and node 7 at the rightmost slot,
  spanning 7 slots including the 5 null positions between them.
```

<figure>
<img src="../figures/ch05_maximum_width_of_binary_tree.svg" alt="Maximum Width of Binary Tree diagram"/>
</figure>

## Intuition

Consider `root = [1, 3, 2, 5, 3, null, 9]`. Assign every node the position it would occupy in a zero-indexed complete binary tree array: root `1` gets index `0`; any node at index $i$ assigns `2 * i + 1` to its left child and `2 * i + 2` to its right child. On level 2, node `5` receives index `3` (`2 * 1 + 1`), node `3` receives `4`, the missing left child of `2` would occupy `5`, and node `9` receives `6` (`2 * 2 + 2`). Even though slot `5` is never enqueued, the arithmetic difference `right - left + 1 = 6 - 3 + 1 = 4` counts every interior gap in $O(1)$ time.

**Why the baseline fails.** Explicitly enqueuing `null` placeholders during BFS to measure level lengths requires $O(2^d)$ nodes at depth $d$. On a skewed tree of depth 50, this allocates $2^{50}$ null entries and exhausts both time and memory immediately.

**Formal heap-indexing invariant.** For any node $u$ at depth $d$ with zero-based complete-tree index $\text{idx}(u)$:

$$
\text{idx}(u.\text{left}) = 2 \cdot \text{idx}(u) + 1, \qquad \text{idx}(u.\text{right}) = 2 \cdot \text{idx}(u) + 2
$$

Because BFS processes each level strictly from left to right, the first node dequeued on level $d$ has the minimum index $L_d$ and the last node dequeued on level $d$ has the maximum index $R_d$. The exact width of level $d$ is:

$$
W_d = R_d - L_d + 1
$$

**Overflow normalization.** In a deep skewed tree ($d \ge 31$), raw indices grow as $2^d$ and overflow 32-bit (and for $d \ge 64$, 64-bit) integers. Subtracting $L_d$ from every node index on level $d$ before computing its children (`norm = current.index - left`) shifts the leftmost node of every level back to `0` while preserving all pairwise differences $R_d - L_d$ identically.

<div class="callout keyidea">
<span class="label">Key idea</span>

Pair every node in the BFS queue with its complete-binary-tree heap index (`2 * i + 1` for left, `2 * i + 2` for right). Each level's width equals `lastIndex - firstIndex + 1`, counting all interior null gaps without ever enqueuing a null node.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Without per-level normalization, a right-skewed chain of depth 32 overflows signed 32-bit `index`, and a chain of depth 64 overflows 64-bit integers. Re-basing each node's index to `rel = index - levelStart` before computing `2 * rel + 1` and `2 * rel + 2` (or using wrapping unsigned arithmetic in Rust) keeps indices bounded by the true maximum width.

</div>

**Step-by-step state progression** on `root = [1, 3, 2, 5, 3, null, 9]`:

| Level | Queue `(val, index)` | `left` | `right` | Level Width `right - left + 1` | `maxWidth` |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 0 | `[(1, 0)]` | `0` | `0` | `1` | `1` |
| 1 | `[(3, 1), (2, 2)]` | `1` | `2` | `2` | `2` |
| 2 | `[(5, 3), (3, 4), (9, 6)]` | `3` | `6` | `4` | `4` |

## Approach 1: BFS with Null Placeholders

Materializing null children down to the deepest non-null level makes level width equal to the trimmed queue length, but takes $O(2^h)$ time and space when the tree is sparse or skewed.

## Approach 2: Level-Order BFS with Heap Indexing (Optimal)

```kotlin
import java.util.*

class MaximumWidthOfBinaryTree {
    data class Node(var node: TreeNode?, var index: Int)

    fun widthOfBinaryTree(root: TreeNode?): Int {
        val queue: Queue<Node> = LinkedList<Node>()
        var max = 0
        queue.add(Node(root, 0))

        while (queue.isNotEmpty()) {
            var size = queue.size
            var left = queue.peek().index
            var right = left
            repeat(size) {
                val current = queue.poll()
                right = current.index

                current.node?.left?.let { queue.add(Node(it, 2 * current.index + 1)) }
                current.node?.right?.let { queue.add(Node(it, 2 * current.index + 2)) }
            }

            max = maxOf(max, right - left + 1)
        }

        return max
    }
}
```

```java
import java.util.*;

public class MaximumWidthOfBinaryTree {
    private record IndexedNode(TreeNode node, long index) {}

    public int widthOfBinaryTree(TreeNode root) {
        if (root == null) return 0;

        Deque<IndexedNode> queue = new ArrayDeque<>();
        queue.offer(new IndexedNode(root, 0L));
        long maxWidth = 0;

        while (!queue.isEmpty()) {
            int size = queue.size();
            long left = queue.peek().index();
            long right = left;

            for (int i = 0; i < size; i++) {
                IndexedNode current = queue.poll();
                long normalized = current.index() - left;
                right = current.index();

                if (current.node().left != null) {
                    queue.offer(new IndexedNode(current.node().left, 2 * normalized + 1));
                }
                if (current.node().right != null) {
                    queue.offer(new IndexedNode(current.node().right, 2 * normalized + 2));
                }
            }

            maxWidth = Math.max(maxWidth, right - left + 1);
        }

        return (int) maxWidth;
    }
}
```

```cpp
#include <algorithm>
#include <cstdint>
#include <queue>
#include <utility>

class MaximumWidthOfBinaryTree {
public:
    int widthOfBinaryTree(TreeNode* root) {
        if (root == nullptr) return 0;

        std::queue<std::pair<TreeNode*, uint64_t>> q;
        q.push({root, 0});
        uint64_t maxWidth = 0;

        while (!q.empty()) {
            size_t size = q.size();
            uint64_t left = q.front().second;
            uint64_t right = left;

            for (size_t i = 0; i < size; i++) {
                auto [node, idx] = q.front();
                q.pop();
                right = idx;
                uint64_t normalized = idx - left;

                if (node->left != nullptr) {
                    q.push({node->left, 2 * normalized + 1});
                }
                if (node->right != nullptr) {
                    q.push({node->right, 2 * normalized + 2});
                }
            }

            maxWidth = std::max(maxWidth, right - left + 1);
        }

        return static_cast<int>(maxWidth);
    }
};
```

```python
from collections import deque
from typing import Optional

def width_of_binary_tree(root: Optional["TreeNode"]) -> int:
    if root is None:
        return 0

    queue = deque([(root, 0)])
    max_width = 0

    while queue:
        size = len(queue)
        left = queue[0][1]
        right = left

        for _ in range(size):
            node, idx = queue.popleft()
            right = idx
            normalized = idx - left

            if node.left is not None:
                queue.append((node.left, 2 * normalized + 1))
            if node.right is not None:
                queue.append((node.right, 2 * normalized + 2))

        max_width = max(max_width, right - left + 1)

    return max_width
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
    pub fn width_of_binary_tree(&self, root: Option<NodeIndex>) -> i32 {
        let Some(root_idx) = root else {
            return 0;
        };

        let mut queue = VecDeque::from([(root_idx, 0_u64)]);
        let mut max_width = 0_u64;

        while !queue.is_empty() {
            let level_size = queue.len();
            let Some(&(_, left)) = queue.front() else {
                break;
            };
            let mut right = left;

            for _ in 0..level_size {
                let Some((node_idx, pos)) = queue.pop_front() else {
                    break;
                };
                right = pos;
                let norm = pos - left;

                if let Some(left_child) = self.nodes[node_idx].left {
                    queue.push_back((left_child, 2 * norm + 1));
                }
                if let Some(right_child) = self.nodes[node_idx].right {
                    queue.push_back((right_child, 2 * norm + 2));
                }
            }

            max_width = max_width.max(right - left + 1);
        }

        max_width as i32
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Solution {
    pub fn width_of_binary_tree(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        let Some(root_rc) = root else {
            return 0;
        };

        let mut queue = VecDeque::from([(root_rc, 0_u64)]);
        let mut max_width = 0_u64;

        while !queue.is_empty() {
            let level_size = queue.len();
            let Some(&(_, left)) = queue.front() else {
                break;
            };
            let mut right = left;

            for _ in 0..level_size {
                let Some((node_rc, pos)) = queue.pop_front() else {
                    break;
                };
                right = pos;
                let norm = pos - left;

                let (left_child, right_child) = {
                    let borrowed = node_rc.borrow();
                    (borrowed.left.clone(), borrowed.right.clone())
                };

                if let Some(lc) = left_child {
                    queue.push_back((lc, 2 * norm + 1));
                }
                if let Some(rc) = right_child {
                    queue.push_back((rc, 2 * norm + 2));
                }
            }

            max_width = max_width.max(right - left + 1);
        }

        max_width as i32
    }
}
```

## Dry Run

**Input:** `root = [1, 3, 2, 5, 3, null, 9]`

```
Init: queue = [(1, 0)], max = 0

Level 0 (size = 1):
  left = 0
  pop (1, 0) -> right = 0, push (3, 1), (2, 2)
  width = 0 - 0 + 1 = 1 -> max = 1

Level 1 (size = 2):
  left = 1
  pop (3, 1) -> right = 1, push (5, 3), (3, 4)
  pop (2, 2) -> right = 2, push (9, 6)
  width = 2 - 1 + 1 = 2 -> max = 2

Level 2 (size = 3):
  left = 3
  pop (5, 3) -> right = 3
  pop (3, 4) -> right = 4
  pop (9, 6) -> right = 6
  width = 6 - 3 + 1 = 4 -> max = 4

Return 4
```

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree. Every non-null node is enqueued and dequeued exactly once with $O(1)$ arithmetic:

$$
T(n) = O(n)
$$

**Space.** Let $w$ denote the maximum number of non-null nodes on any single level ($w \le \lceil n / 2 \rceil$). The BFS queue stores at most $w$ pairs simultaneously:

$$
S(n) = O(w) = O(n)
$$

## Variants and Follow-Ups

- **DFS with First-Index Array:** a preorder DFS recording the first index seen at each depth (`firstAtDepth[depth]`) computes `max(maxWidth, idx - firstAtDepth[depth] + 1)` in $O(n)$ time and $O(h)$ space, reducing auxiliary memory on wide, balanced trees.
- **Check Completeness of a Binary Tree:** uses the same heap-indexing property (or a null-seen flag in BFS) to verify whether all $n$ nodes occupy contiguous indices `0..n-1`.
- **Binary Tree Level Order Traversal** ([Binary Tree Level Order Traversal](binary-tree-level-order-traversal.md)): shares the exact fixed-size level-batching BFS loop without position arithmetic.
