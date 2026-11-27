# 5.13 Binary Tree ZigZag Level Order

> **Source:** [`src/main/kotlin/tree/BinaryTreeZigZagLevelOrderTraversal.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BinaryTreeZigZagLevelOrderTraversal.kt)
> **Pattern:** Level-fenced BFS with alternating insertion side · **Core page**

## The Problem

Given the root of a binary tree, return the zigzag level-order traversal of its node values: alternating between left-to-right on even-indexed levels and right-to-left on odd-indexed levels.

- Constraints: tree size $n \le 2000$.

## Examples

```
Example 1:
Input:  root = [3, 9, 20, null, null, 15, 7]
Output: [[3], [20, 9], [15, 7]]
Explanation:
- Level 0 (even, left-to-right): [3].
- Level 1 (odd, right-to-left):  [9, 20] reversed to [20, 9].
- Level 2 (even, left-to-right): [15, 7].

Example 2:
Input:  root = [1, 2, 3, 4, null, null, 5]
Output: [[1], [3, 2], [4, 5]]
Explanation:
- Level 0 (even, left-to-right): [1].
- Level 1 (odd, right-to-left):  [2, 3] reversed to [3, 2].
- Level 2 (even, left-to-right): [4, 5].
```

<figure>
<img src="../figures/ch05_zigzag_level_order.svg" alt="Binary Tree ZigZag Level Order diagram"/>
</figure>

## Intuition: Level-Fenced BFS with Parity-Controlled Insertion

Trace `root = [3,9,20,null,null,15,7]` level by level. A standard left-to-right breadth-first search dequeues level `0` as `3`, level `1` as `9` followed by `20`, and level `2` as `15` followed by `7`. Rather than changing the order in which nodes enter or leave the queue, keep the queue strictly left to right and toggle only the end of the level list where each dequeued value is inserted: on level `0` (even), append `3` to obtain `[3]`; on level `1` (odd), prepend `9` (`[9]`) and then prepend `20` (`[20, 9]`); on level `2` (even), append `15` and `7` to obtain `[15, 7]`.

Two straightforward alternatives fail or degrade asymptotically. First, alternating the child enqueue order (enqueueing `right` before `left` on odd levels) inside a single FIFO queue corrupts the traversal of subsequent levels, because nodes pushed in reverse order are still popped in FIFO rather than LIFO order. Second, storing each level in a contiguous dynamic array (`ArrayList` or `Vec`) and inserting at index `0` on odd levels shifts all previously inserted elements of that level, degrading a level of width $w$ from $O(w)$ to $O(w^2)$ and total runtime on an $n$-node wide tree to $O(n^2)$.

The traversal therefore retains the standard level-fenced breadth-first search from [5.2](binary-tree-level-order-traversal.md), modifying only the insertion end of the per-level container:

<div class="callout keyidea">
<span class="label">Key idea</span>

Decouple BFS traversal order from output order. Let $d$ be the zero-based depth of the current level, let $w$ be the number of nodes at depth $d$, and let $v_0, v_1, \dots, v_{w-1}$ be their values in left-to-right FIFO dequeue order. Writing each level into a double-ended structure (`LinkedList` / `deque` / `VecDeque`) appends at the back when $d \equiv 0 \pmod 2$ to preserve $[v_0, \dots, v_{w-1}]$, and prepends at the front when $d \equiv 1 \pmod 2$ to build $[v_{w-1}, \dots, v_0]$. Mechanically, flipping between `add` and `addFirst` reverses odd levels on the fly in $O(1)$ time per node without altering the BFS queue or running a second reversal pass.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The level boundary `levelSize = queue.size` must be captured once before the inner loop begins; reading `queue.size` as the loop condition would include newly enqueued children from depth $d + 1$ in the current level. Likewise, returning early when `root == null` prevents enqueueing a null wrapper that would otherwise emit an erroneous `[0]` level.

</div>

The table below traces the queue and per-level deque state on `root = [3,9,20,null,null,15,7]`:

| Step | `level` (Parity) | Dequeued Node | Insertion Operation | `currentLevel` | Queue After Enqueue |
|---|---|---|---|---|---|
| 1 | `0` (even, LTR) | `3` | `add(3)` | `[3]` | `[9, 20]` |
| 2 | `1` (odd, RTL) | `9` | `addFirst(9)` | `[9]` | `[20]` |
| 3 | `1` (odd, RTL) | `20` | `addFirst(20)` | `[20, 9]` | `[15, 7]` |
| 4 | `2` (even, LTR) | `15` | `add(15)` | `[15]` | `[7]` |
| 5 | `2` (even, LTR) | `7` | `add(7)` | `[15, 7]` | `[]` |

```kotlin
val queue: Queue<IndexedNode> = LinkedList()
var level = 0

while (queue.isNotEmpty()) {
    val levelSize = queue.size
    val currentLevel = LinkedList<Int>()

    for (i in 0 until levelSize) {
        val (currentNode, _) = queue.poll()

        if (level % 2 == 0) currentLevel.add(currentNode?.`val` ?: 0)
        else                currentLevel.addFirst(currentNode?.`val` ?: 0)   // zig!

        currentNode?.left?.let { queue.add(IndexedNode(it, 2 * i + 1)) }
        currentNode?.right?.let { queue.add(IndexedNode(it, 2 * i + 2)) }
    }
    level++
    result.add(currentLevel)
}
```

BFS continues to visit every level strictly from left to right. On odd-indexed levels, calling `addFirst` prepends each arriving value to a double-ended list so that the last visited node appears first, reversing the level in $O(1)$ time per node without a separate reversal pass.

In the Kotlin reference implementation, `IndexedNode` carries a `(node, index)` pair following the reusable BFS template from [5.2](binary-tree-level-order-traversal.md). Although the index field is not required for zigzag ordering itself, keeping the structure uniform simplifies adaptation to indexed level traversals.

## Approach 1: Standard BFS Followed by Odd-Level Reversal

Running standard level-order traversal and then reversing every odd-indexed level produces the same output, at the cost of a second linear pass over each odd level.

## Approach 2: Level Fence with Parity `addFirst` (Optimal)

```kotlin
import java.util.*

class BinaryTreeZigZagLevelOrderTraversal {
    data class IndexedNode(var node: TreeNode?, var index: Int)

    /**
     * @param root tree root
     * @return     zigzag level-order values
     */
    fun zigzagLevelOrder(root: TreeNode?): List<List<Int>> {
        val result = mutableListOf<MutableList<Int>>()
        if (root == null) return result

        val queue: Queue<IndexedNode> = LinkedList()
        queue.add(IndexedNode(root, 0))
        var level = 0

        while (queue.isNotEmpty()) {
            val levelSize = queue.size
            val currentLevel = LinkedList<Int>()

            for (i in 0 until levelSize) {
                val (currentNode, _) = queue.poll()

                if (level % 2 == 0) {
                    currentLevel.add(currentNode?.`val` ?: 0)
                } else {
                    currentLevel.addFirst(currentNode?.`val` ?: 0)
                }

                currentNode?.left?.let { queue.add(IndexedNode(it, 2 * i + 1)) }
                currentNode?.right?.let { queue.add(IndexedNode(it, 2 * i + 2)) }
            }
            level++
            result.add(currentLevel)
        }
        return result
    }
}
```

```java
import java.util.*;

public class BinaryTreeZigzagLevelOrderTraversal {
    /**
     * @param root tree root
     * @return     zigzag level-order values
     */
    public List<List<Integer>> zigzagLevelOrder(TreeNode root) {
        List<List<Integer>> result = new ArrayList<>();
        if (root == null) return result;

        Queue<TreeNode> queue = new LinkedList<>();
        queue.offer(root);
        boolean leftToRight = true;

        while (!queue.isEmpty()) {
            int size = queue.size();
            LinkedList<Integer> level = new LinkedList<>();

            for (int i = 0; i < size; i++) {
                TreeNode node = queue.poll();

                if (leftToRight) level.addLast(node.val);
                else level.addFirst(node.val);

                if (node.left != null) queue.offer(node.left);
                if (node.right != null) queue.offer(node.right);
            }
            leftToRight = !leftToRight;
            result.add(level);
        }

        return result;
    }
}
```

```cpp
#include <deque>
#include <queue>
#include <vector>

class BinaryTreeZigzagLevelOrderTraversal {
public:
    /**
     * @param root tree root
     * @return     zigzag level-order values
     */
    std::vector<std::vector<int>> zigzagLevelOrder(TreeNode* root) {
        std::vector<std::vector<int>> result;
        if (!root) return result;

        std::queue<TreeNode*> queue;
        queue.push(root);
        bool leftToRight = true;

        while (!queue.empty()) {
            std::size_t size = queue.size();
            std::deque<int> level;

            for (std::size_t i = 0; i < size; i++) {
                TreeNode* node = queue.front();
                queue.pop();

                if (leftToRight) level.push_back(node->val);
                else level.push_front(node->val);

                if (node->left) queue.push(node->left);
                if (node->right) queue.push(node->right);
            }
            leftToRight = !leftToRight;
            result.emplace_back(level.begin(), level.end());
        }

        return result;
    }
};
```

```python
from collections import deque

def zigzag_level_order(root: Optional["TreeNode"]) -> list[list[int]]:
    """
    @param root: tree root
    @return:     zigzag level-order values
    """
    result = []
    if not root:
        return result

    queue = deque([root])
    left_to_right = True

    while queue:
        level = deque()

        for _ in range(len(queue)):
            node = queue.popleft()

            if left_to_right:
                level.append(node.val)
            else:
                level.appendleft(node.val)

            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        result.append(list(level))
        left_to_right = not left_to_right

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
    pub fn zigzag_level_order(&self, root: Option<NodeIndex>) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let Some(root_idx) = root else {
            return result;
        };

        let mut queue = VecDeque::from([root_idx]);
        let mut left_to_right = true;

        while !queue.is_empty() {
            let level_size = queue.len();
            let mut level = VecDeque::with_capacity(level_size);

            for _ in 0..level_size {
                if let Some(idx) = queue.pop_front() {
                    let node = &self.nodes[idx];

                    if left_to_right {
                        level.push_back(node.val);
                    } else {
                        level.push_front(node.val);
                    }

                    if let Some(left) = node.left {
                        queue.push_back(left);
                    }
                    if let Some(right) = node.right {
                        queue.push_back(right);
                    }
                }
            }

            result.push(level.into_iter().collect());
            left_to_right = !left_to_right;
        }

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
    /// @return     zigzag level-order values
    pub fn zigzag_level_order(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let Some(root_node) = root else {
            return result;
        };

        let mut queue = VecDeque::from([root_node]);
        let mut left_to_right = true;

        while !queue.is_empty() {
            let level_size = queue.len();
            let mut level = VecDeque::with_capacity(level_size);

            for _ in 0..level_size {
                if let Some(node) = queue.pop_front() {
                    let n = node.borrow();

                    if left_to_right {
                        level.push_back(n.val);
                    } else {
                        level.push_front(n.val);
                    }

                    if let Some(left) = n.left.as_ref() {
                        queue.push_back(Rc::clone(left));
                    }
                    if let Some(right) = n.right.as_ref() {
                        queue.push_back(Rc::clone(right));
                    }
                }
            }

            result.push(level.into_iter().collect());
            left_to_right = !left_to_right;
        }

        result
    }
}
```

## Dry Run

**Input:** `root = [3,9,20,null,null,15,7]`.

```
level 0 (LTR): queue = [3].  poll 3 -> level [3].  enqueue 9, 20.  result = [[3]]
level 1 (RTL): poll 9 -> addFirst -> [9].  poll 20 -> addFirst -> [20, 9].
               enqueue 15, 7 (from 20).  result = [[3], [20, 9]]
level 2 (LTR): poll 15 -> [15].  poll 7 -> [15, 7].  result = [[3], [20, 9], [15, 7]]
```

The parity flip accounts for the entire difference from [5.2](binary-tree-level-order-traversal.md). The BFS queue never changes traversal direction; only the insertion end of the per-level container alternates.

## Complexity

**Time.** Let $n$ be the number of nodes in the tree. Each node is enqueued, dequeued, and inserted at either the front or back of its double-ended level container once:

$$
T(n) = O(n)
$$

Both `add` and `addFirst` run in $O(1)$ time, so every node performs constant total work across the entire traversal.

**Space.** The BFS queue and active level container hold at most one full level of the tree (up to $n / 2$ nodes on the bottom level of a complete binary tree):

$$
S(n) = O(n)
$$

Combined with the output list of all $n$ node values, total memory scales linearly with the number of nodes.

## Variants and Follow-Ups

- **Binary Tree Level Order Traversal** ([5.2](binary-tree-level-order-traversal.md)): the foundational level-fenced BFS from which zigzag traversal differs by a single insertion-side toggle.
- **Vertical Order Traversal:** uses the same data-class BFS template with column indices (see `BinaryTreeVerticalOrderTraversal.kt`, discussed in [5.2](binary-tree-level-order-traversal.md)).
- **Interview follow-up:** *Why use `addFirst` on a deque instead of calling `Collections.reverse(level)`?* Prepending to a double-ended structure takes $O(1)$ time per element and interleaves reversal with traversal, avoiding a second pass over odd-indexed levels. Using a boolean `leftToRight` flag is equivalent to testing `level % 2 == 0`.
