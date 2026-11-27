# Average of Levels in Binary Tree

> **Source:** [`src/main/kotlin/tree/bfs/AverageOfLevelsInBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bfs/AverageOfLevelsInBinaryTree.kt)
> **Pattern:** level-batched BFS with 64-bit floating-point sum accumulation · **Core page**

## The Problem

Given the `root` of a non-empty binary tree, return an array of the **average value** of the nodes on each level, ordered from depth `0` (the root) down to the deepest level. Answers within $10^{-5}$ of the exact value are accepted.

- Constraints: $1 \le n \le 10^4$, where $n$ is the number of nodes; $-2^{31} \le \text{node.val} \le 2^{31} - 1$.

## Examples

```
Example 1:
Input:  root = [3, 9, 20, null, null, 15, 7]
Output: [3.00000, 14.50000, 11.00000]
Explanation:
- Level 0: [3]       -> 3 / 1 = 3.0
- Level 1: [9, 20]   -> (9 + 20) / 2 = 14.5
- Level 2: [15, 7]   -> (15 + 7) / 2 = 11.0

Example 2:
Input:  root = [3, 9, 20, 15, 7]
Output: [3.00000, 14.50000, 11.00000]
Explanation:
- Level 0: [3]     -> 3 / 1 = 3.0
- Level 1: [9, 20] -> (9 + 20) / 2 = 14.5
- Level 2: [15, 7] -> (15 + 7) / 2 = 11.0 (both are children of node 9)
```

<figure>
<img src="../figures/ch05_average_of_levels_in_binary_tree.svg" alt="Average of Levels in Binary Tree diagram"/>
</figure>

## Intuition

Consider `root = [3, 9, 20, null, null, 15, 7]`. Start a FIFO queue containing only `[3]`. Before popping any node for the current depth, snapshot `size = queue.size = 1`. Popping exactly `size` nodes drains level 0 completely (`sum = 3.0`, average `3.0 / 1 = 3.0`) while appending level 1's children (`9` and `20`) to the back of the queue. At the start of the next iteration, `size = 2` isolates level 1 (`sum = 29.0`, average `14.5`) and enqueues level 2 (`15` and `7`). Snapshotting `queue.size` before each inner loop separates levels in place without storing depth integers alongside every node.

**Why a two-pass or depth-bucketed DFS is heavier on balanced trees.** A recursive DFS maintains two parallel arrays `sums[depth]` and `counts[depth]` indexed by depth and performs a second pass to divide `sums[d] / counts[d]`. While DFS uses $O(h)$ space (advantageous on wide, shallow trees), BFS computes each level's average online in a single pass with zero recursion stack and natural cache locality across levels.

**Formal loop invariant.** Let $Q$ be a FIFO queue initially containing `[root]` and let $L_d$ denote the set of all nodes at depth $d \ge 0$. At the beginning of outer iteration $d$:

1. $Q$ contains every node in $L_d$ in left-to-right order and contains zero nodes from any other depth.
2. Snapshotting $k = |Q| = |L_d|$ and executing exactly $k$ dequeue operations computes:
   $$
   \mu_d = \frac{1}{k} \sum_{u \in L_d} u.\text{val}
   $$
   while enqueuing every non-null child of $L_d$, which forms $L_{d+1}$ in left-to-right order.

Accumulating `sum` in 64-bit floating-point (`Double` / `f64`) prevents 32-bit signed integer overflow when summing up to $10^4$ nodes whose values can reach $2^{31} - 1$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Snapshot `size = queue.size` at the start of every BFS iteration to process one complete depth level at a time, accumulating the level sum in a 64-bit `Double` (`f64`) before dividing by `size`.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Node values span the full signed 32-bit range $[-2^{31}, 2^{31} - 1]$. Summing a level into a 32-bit `Int` (`i32`) overflows immediately when two nodes hold `Integer.MAX_VALUE`. Always accumulate into `Double` (`double` / `f64`) or 64-bit signed integers before dividing.

</div>

**Step-by-step state progression** on `root = [3, 9, 20, null, null, 15, 7]`:

| Depth $d$ | Queue at Level Start | `size` | Level `sum` | Average `sum / size` | Enqueued Children |
| ---: | :--- | ---: | ---: | ---: | :--- |
| 0 | `[3]` | `1` | `3.0` | `3.0` | `9, 20` |
| 1 | `[9, 20]` | `2` | `29.0` | `14.5` | `15, 7` |
| 2 | `[15, 7]` | `2` | `22.0` | `11.0` | `(none)` |

## Approach 1: DFS with Depth-Indexed Sum and Count Arrays

Traverse the tree recursively while passing `depth`, accumulating `sums[depth] += node.val` and `counts[depth] += 1`. After traversal finishes, compute `sums[d] / counts[d]` for each depth $d$. This runs in $O(n)$ time and $O(h)$ auxiliary space, at the cost of maintaining two resizable arrays and a second pass.

## Approach 2: Level-Batched BFS (Optimal)

```kotlin
import tree.TreeNode
import java.util.*

class AverageOfLevelsInBinaryTree {
    fun averageOfLevels(root: TreeNode?): DoubleArray {
        var result = mutableListOf<Double>()

        val queue = LinkedList<TreeNode>()

        queue.add(root!!)

        while (queue.isNotEmpty()) {
            var sum = 0.0
            val size = queue.size

            repeat(size) {
                val node = queue.poll()
                sum+= node.`val`

                node.left?.let{ queue.add(it) }
                node.right?.let{ queue.add(it) }

            }
            result.add(sum / size)
        }

        return result.toDoubleArray()
    }
}
```

```java
import java.util.*;

public class AverageOfLevelsInBinaryTree {
    public List<Double> averageOfLevels(TreeNode root) {
        List<Double> result = new ArrayList<>();
        if (root == null) return result;

        Deque<TreeNode> queue = new ArrayDeque<>();
        queue.offer(root);

        while (!queue.isEmpty()) {
            int size = queue.size();
            double sum = 0.0;

            for (int i = 0; i < size; i++) {
                TreeNode node = queue.poll();
                sum += node.val;

                if (node.left != null) queue.offer(node.left);
                if (node.right != null) queue.offer(node.right);
            }

            result.add(sum / size);
        }

        return result;
    }
}
```

```cpp
#include <queue>
#include <vector>

class AverageOfLevelsInBinaryTree {
public:
    std::vector<double> averageOfLevels(TreeNode* root) {
        std::vector<double> result;
        if (root == nullptr) return result;

        std::queue<TreeNode*> q;
        q.push(root);

        while (!q.empty()) {
            size_t size = q.size();
            double sum = 0.0;

            for (size_t i = 0; i < size; i++) {
                TreeNode* node = q.front();
                q.pop();
                sum += static_cast<double>(node->val);

                if (node->left != nullptr) q.push(node->left);
                if (node->right != nullptr) q.push(node->right);
            }

            result.push_back(sum / static_cast<double>(size));
        }

        return result;
    }
};
```

```python
from collections import deque
from typing import Optional

def average_of_levels(root: Optional["TreeNode"]) -> list[float]:
    if root is None:
        return []

    result: list[float] = []
    queue = deque([root])

    while queue:
        size = len(queue)
        level_sum = 0.0

        for _ in range(size):
            node = queue.popleft()
            level_sum += node.val
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

        result.append(level_sum / size)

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
    pub fn average_of_levels(&self, root: Option<NodeIndex>) -> Vec<f64> {
        let Some(root_idx) = root else {
            return Vec::new();
        };

        let mut result = Vec::new();
        let mut queue = VecDeque::from([root_idx]);

        while !queue.is_empty() {
            let size = queue.len();
            let mut sum = 0.0_f64;

            for _ in 0..size {
                let Some(idx) = queue.pop_front() else {
                    break;
                };
                let node = &self.nodes[idx];
                sum += node.val as f64;

                if let Some(left) = node.left {
                    queue.push_back(left);
                }
                if let Some(right) = node.right {
                    queue.push_back(right);
                }
            }

            result.push(sum / size as f64);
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
    pub fn average_of_levels(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<f64> {
        let Some(root_rc) = root else {
            return Vec::new();
        };

        let mut result = Vec::new();
        let mut queue = VecDeque::from([root_rc]);

        while !queue.is_empty() {
            let size = queue.len();
            let mut sum = 0.0_f64;

            for _ in 0..size {
                let Some(node_rc) = queue.pop_front() else {
                    break;
                };
                let (val, left, right) = {
                    let borrowed = node_rc.borrow();
                    (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
                };
                sum += val as f64;

                if let Some(lc) = left {
                    queue.push_back(lc);
                }
                if let Some(rc) = right {
                    queue.push_back(rc);
                }
            }

            result.push(sum / size as f64);
        }

        result
    }
}
```

## Dry Run

**Input:** `root = [3, 9, 20, null, null, 15, 7]`

```
Init: queue = [3], result = []

Depth 0: size = 1, sum = 0.0
  pop 3  -> sum = 3.0,  push 9, push 20
  result.add(3.0 / 1)   -> [3.0]

Depth 1: size = 2, sum = 0.0
  pop 9  -> sum = 9.0
  pop 20 -> sum = 29.0, push 15, push 7
  result.add(29.0 / 2)  -> [3.0, 14.5]

Depth 2: size = 2, sum = 0.0
  pop 15 -> sum = 15.0
  pop 7  -> sum = 22.0
  result.add(22.0 / 2)  -> [3.0, 14.5, 11.0]

Return [3.0, 14.5, 11.0]
```

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree. Every node is enqueued and dequeued once with $O(1)$ arithmetic:

$$
T(n) = O(n)
$$

**Space.** Let $w$ denote the maximum number of nodes at any single level ($w \le \lceil n / 2 \rceil$). The BFS queue stores at most $w$ nodes at once:

$$
S(n) = O(w) = O(n)
$$

## Variants and Follow-Ups

- **Find Largest Value in Each Tree Row** ([Find Largest Value In Each Tree Row](find-largest-value-in-each-tree-row.md)): replaces the running `sum` with `max` inside the identical level-batched BFS loop.
- **Binary Tree Level Order Traversal** ([Binary Tree Level Order Traversal](binary-tree-level-order-traversal.md)): collects the full list of values per depth instead of reducing each level to a scalar statistic.
- **Maximum Level Sum of a Binary Tree:** tracks the 1-indexed depth that maximizes the per-level sum, breaking ties in favor of the smallest depth.
