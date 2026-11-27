# Maximum Sum BST in Binary Tree

> **Source:** [`src/main/kotlin/tree/MaximumSumBSTInBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/MaximumSumBSTInBinaryTree.kt)
> **Pattern:** bottom-up postorder DP returning `(isBST, sum, min, max)` · **Core page**

## The Problem

Given the `root` of a binary tree, return the maximum sum of keys of any subtree that is also a valid **Binary Search Tree (BST)**. A subtree rooted at node $u$ is a valid BST if:

1. Every node in the left subtree of $u$ has a key strictly less than $u.\text{val}$.
2. Every node in the right subtree of $u$ has a key strictly greater than $u.\text{val}$.
3. Both the left and right subtrees of $u$ are valid BSTs.

An empty subtree is a valid BST with sum $0$, so the answer is always at least $0$ (even if all node keys are negative).

- Constraints: $1 \le n \le 4 \times 10^4$, where $n$ is the number of nodes; $-4 \times 10^4 \le \text{node.val} \le 4 \times 10^4$.

## Examples

```
Example 1:
Input:  root = [1, 4, 3, 2, 4, 2, 5, null, null, null, null, null, null, 4, 6]
Output: 20
Explanation:
- The subtree rooted at 3 (with children 2 and 5, where 5 has children 4 and 6)
  is a valid BST with key sum 3 + 2 + 5 + 4 + 6 = 20.
- The root 1 is not a valid BST because its left subtree contains 4 > 1.

Example 2:
Input:  root = [-4, -2, -5]
Output: 0
Explanation:
- Every non-empty subtree has a negative sum, so the optimal valid BST is the empty subtree with sum 0.
```

<figure>
<img src="../figures/ch05_maximum_sum_bst_in_binary_tree.svg" alt="Maximum Sum BST in Binary Tree diagram"/>
</figure>

## Intuition

Consider the subtree rooted at `3` with left child `2` and right child `5` (whose children are `4` and `6`). To decide whether the subtree at `3` is a valid BST without rescanning its descendants, `3` needs only two boundary numbers from its children: the **maximum** key in its left subtree (`2`) and the **minimum** key in its right subtree (`4`). Because `2 < 3 < 4` and both child subtrees are already valid BSTs, the subtree at `3` is a valid BST with sum `3 + 2 + (5 + 4 + 6) = 20`, minimum `min(3, 2) = 2`, and maximum `max(3, 6) = 6`. Passing this four-field summary upward in postorder lets every node verify the global BST property in $O(1)$ time.

**Why the baseline fails.** Testing whether every node $u$ roots a valid BST by running a separate top-down validation DFS and sum DFS from $u$ visits all descendants of $u$ repeatedly. On a skewed chain of $n$ nodes, this costs $\sum_{i=1}^{n} i = \Theta(n^2)$ time.

**Formal postorder invariant.** For every node $u$ in the tree, define the postorder summary tuple:

$$
R(u) = (\text{isBST}(u),\; \text{sum}(u),\; \min(u),\; \max(u))
$$

For a null node, return the identity tuple $(\text{true}, 0, +\infty, -\infty)$. Using $+\infty$ for $\min(\text{null})$ and $-\infty$ for $\max(\text{null})$ ensures that a missing child satisfies both the strict inequality check and the propagated range update automatically:

- Let $L = R(u.\text{left})$ and $R_c = R(u.\text{right})$.
- Node $u$ roots a valid BST if and only if:
  $$
  L.\text{isBST} \;\land\; R_c.\text{isBST} \;\land\; u.\text{val} > L.\max \;\land\; u.\text{val} < R_c.\min
  $$
- When valid:
  $$
  \text{sum}(u) = u.\text{val} + L.\text{sum} + R_c.\text{sum}, \quad
  \min(u) = \min(u.\text{val}, L.\min), \quad
  \max(u) = \max(u.\text{val}, R_c.\max)
  $$
  Update the global maximum $\text{maxSum} \leftarrow \max(\text{maxSum}, \text{sum}(u))$, initialized to $0$ to account for the empty BST.
- When invalid, return $(\text{false}, 0, 0, 0)$; no ancestor of $u$ can be a valid BST.

<div class="callout keyidea">
<span class="label">Key idea</span>

Return a four-tuple `(isBST, sum, minVal, maxVal)` from a single postorder DFS, using `(true, 0, +INF, -INF)` as the null sentinel. Every node validates the entire subtree below it in $O(1)$ by checking `left.maxVal < node.val < right.minVal`.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Comparing `node.val` only against its immediate children (`node.left.val < node.val < node.right.val`) is incorrect: a grandchild in the left subtree can exceed `node.val` even when the immediate left child is smaller. In addition, initializing `maxSum` to $-\infty$ instead of `0` fails on all-negative trees, where the empty BST yields `0`.

</div>

**Step-by-step state progression** on the right subtree `[3, 2, 5, null, null, 4, 6]` of Example 1:

| Step | Node | Left Tuple `(isBST, sum, min, max)` | Right Tuple `(isBST, sum, min, max)` | Valid BST? | Returned Tuple | Global `maxSum` |
| ---: | ---: | :--- | :--- | :--- | :--- | ---: |
| 1 | `2` | `(T, 0, +INF, -INF)` | `(T, 0, +INF, -INF)` | Yes | `(T, 2, 2, 2)` | `2` |
| 2 | `4` | `(T, 0, +INF, -INF)` | `(T, 0, +INF, -INF)` | Yes | `(T, 4, 4, 4)` | `4` |
| 3 | `6` | `(T, 0, +INF, -INF)` | `(T, 0, +INF, -INF)` | Yes | `(T, 6, 6, 6)` | `6` |
| 4 | `5` | `(T, 4, 4, 4)` | `(T, 6, 6, 6)` | Yes (`4 < 5 < 6`) | `(T, 15, 4, 6)` | `15` |
| 5 | `3` | `(T, 2, 2, 2)` | `(T, 15, 4, 6)` | Yes (`2 < 3 < 4`) | `(T, 20, 2, 6)` | `20` |

## Approach 1: Top-Down BST Validation per Subtree

For each node in the tree, run an independent bounded-range BST validator and sum accumulator over its entire subtree. This requires $O(n^2)$ time in the worst case because deeper nodes are re-validated by every ancestor.

## Approach 2: Bottom-Up Postorder Summary Tuple (Optimal)

```kotlin
class MaximumSumBSTInBinaryTree {
    data class Result(val isBST: Boolean, val sum: Int, val min: Int, val max: Int)
    private var maxSum = 0

    fun maxSumBST(root: TreeNode?): Int {
        dfs(root)
        return maxSum
    }

    private fun dfs(node: TreeNode?): Result {
        // Base case: if the node is null, it's trivially a BST with sum = 0
        if (node == null) {
            return Result(true, 0, Int.MAX_VALUE, Int.MIN_VALUE)
        }

        // Recursively traverse the left and right subtrees
        val left = dfs(node.left)
        val right = dfs(node.right)

        // Check if the current node is a valid BST
        if (left.isBST && right.isBST && node.`val` > left.max && node.`val` < right.min) {
            // Current node is part of a valid BST
            val sum = node.`val` + left.sum + right.sum
            maxSum = maxOf(maxSum, sum) // Update the global max sum if needed
            // Return the result for this subtree
            return Result(
                isBST = true,
                sum = sum,
                min = minOf(node.`val`, left.min),
                max = maxOf(node.`val`, right.max)
            )
        }

        // If it's not a valid BST, return invalid information
        return Result(false, sum=0, min=0, max=0)
    }
}
```

```java
public class MaximumSumBSTInBinaryTree {
    private record Result(boolean isBst, int sum, int min, int max) {}

    private int maxSum = 0;

    public int maxSumBST(TreeNode root) {
        maxSum = 0;
        dfs(root);
        return maxSum;
    }

    private Result dfs(TreeNode node) {
        if (node == null) {
            return new Result(true, 0, Integer.MAX_VALUE, Integer.MIN_VALUE);
        }

        Result left = dfs(node.left);
        Result right = dfs(node.right);

        if (left.isBst && right.isBst && node.val > left.max && node.val < right.min) {
            int sum = node.val + left.sum + right.sum;
            maxSum = Math.max(maxSum, sum);
            return new Result(
                true,
                sum,
                Math.min(node.val, left.min),
                Math.max(node.val, right.max)
            );
        }

        return new Result(false, 0, 0, 0);
    }
}
```

```cpp
#include <algorithm>
#include <limits>

class MaximumSumBSTInBinaryTree {
    struct Result {
        bool isBst;
        int sum;
        int minVal;
        int maxVal;
    };

    int maxSum = 0;

    Result dfs(TreeNode* node) {
        if (node == nullptr) {
            return {true, 0, std::numeric_limits<int>::max(), std::numeric_limits<int>::min()};
        }

        Result left = dfs(node->left);
        Result right = dfs(node->right);

        if (left.isBst && right.isBst && node->val > left.maxVal && node->val < right.minVal) {
            int sum = node->val + left.sum + right.sum;
            maxSum = std::max(maxSum, sum);
            return {
                true,
                sum,
                std::min(node->val, left.minVal),
                std::max(node->val, right.maxVal)
            };
        }

        return {false, 0, 0, 0};
    }

public:
    int maxSumBST(TreeNode* root) {
        maxSum = 0;
        dfs(root);
        return maxSum;
    }
};
```

```python
from typing import Optional

def max_sum_bst(root: Optional["TreeNode"]) -> int:
    max_sum = 0
    pos_inf = float("inf")
    neg_inf = float("-inf")

    def dfs(node: Optional["TreeNode"]) -> tuple[bool, int, float, float]:
        nonlocal max_sum
        if node is None:
            return True, 0, pos_inf, neg_inf

        l_bst, l_sum, l_min, l_max = dfs(node.left)
        r_bst, r_sum, r_min, r_max = dfs(node.right)

        if l_bst and r_bst and l_max < node.val < r_min:
            curr_sum = node.val + l_sum + r_sum
            if curr_sum > max_sum:
                max_sum = curr_sum

            return True, curr_sum, min(node.val, l_min), max(node.val, r_max)

        return False, 0, 0, 0

    dfs(root)
    return max_sum
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct SubtreeInfo {
    is_bst: bool,
    sum: i32,
    min_val: i32,
    max_val: i32,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    pub fn max_sum_bst(&self, root: Option<NodeIndex>) -> i32 {
        let mut max_sum = 0;
        self.dfs(root, &mut max_sum);
        max_sum
    }

    fn dfs(&self, node: Option<NodeIndex>, max_sum: &mut i32) -> SubtreeInfo {
        let Some(idx) = node else {
            return SubtreeInfo {
                is_bst: true,
                sum: 0,
                min_val: i32::MAX,
                max_val: i32::MIN,
            };
        };

        let left = self.dfs(self.nodes[idx].left, max_sum);
        let right = self.dfs(self.nodes[idx].right, max_sum);
        let val = self.nodes[idx].val;

        if left.is_bst && right.is_bst && val > left.max_val && val < right.min_val {
            let sum = val + left.sum + right.sum;
            *max_sum = (*max_sum).max(sum);
            return SubtreeInfo {
                is_bst: true,
                sum,
                min_val: val.min(left.min_val),
                max_val: val.max(right.max_val),
            };
        }

        SubtreeInfo {
            is_bst: false,
            sum: 0,
            min_val: 0,
            max_val: 0,
        }
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

struct SubtreeInfo {
    is_bst: bool,
    sum: i32,
    min_val: i32,
    max_val: i32,
}

impl Solution {
    pub fn max_sum_bst(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, max_sum: &mut i32) -> SubtreeInfo {
            let Some(node_rc) = node else {
                return SubtreeInfo {
                    is_bst: true,
                    sum: 0,
                    min_val: i32::MAX,
                    max_val: i32::MIN,
                };
            };

            let (val, left_child, right_child) = {
                let borrowed = node_rc.borrow();
                (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
            };

            let left = dfs(&left_child, max_sum);
            let right = dfs(&right_child, max_sum);

            if left.is_bst && right.is_bst && val > left.max_val && val < right.min_val {
                let sum = val + left.sum + right.sum;
                *max_sum = (*max_sum).max(sum);
                return SubtreeInfo {
                    is_bst: true,
                    sum,
                    min_val: val.min(left.min_val),
                    max_val: val.max(right.max_val),
                };
            }

            SubtreeInfo {
                is_bst: false,
                sum: 0,
                min_val: 0,
                max_val: 0,
            }
        }

        let mut max_sum = 0;
        dfs(&root, &mut max_sum);
        max_sum
    }
}
```

## Dry Run

**Input:** `root = [1, 4, 3, 2, 4, 2, 5, null, null, null, null, null, null, 4, 6]`

```
Postorder evaluation:
  dfs(2) [left of 4] -> (true,  2,  2, 2), maxSum = 2
  dfs(4) [right of 4]-> (true,  4,  4, 4), maxSum = 4
  dfs(4) [left of 1] -> 4 < 4 is false     -> (false, 0, 0, 0)

  dfs(2) [left of 3] -> (true,  2,  2, 2), maxSum = 4
  dfs(4) [left of 5] -> (true,  4,  4, 4), maxSum = 4
  dfs(6) [right of 5]-> (true,  6,  6, 6), maxSum = 6
  dfs(5)             -> 4 < 5 < 6 is true  -> (true, 15, 4, 6), maxSum = 15
  dfs(3)             -> 2 < 3 < 4 is true  -> (true, 20, 2, 6), maxSum = 20

  dfs(1)             -> left.isBST is false -> (false, 0, 0, 0)

Return maxSum = 20
```

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree. Each node is visited once in postorder and performs $O(1)$ work:

$$
T(n) = O(n)
$$

**Space.** Let $h$ denote the height of the tree ($h \le n$). The recursion stack holds at most $h$ active frames, each storing a fixed-size summary tuple:

$$
S(n) = O(h)
$$

## Variants and Follow-Ups

- **Largest BST Subtree:** identical postorder tuple, replacing `sum` with node `count` (`1 + left.count + right.count`) to return the maximum number of nodes in any valid BST subtree.
- **Validate Binary Search Tree:** top-down range propagation `(lo, hi)` checks whether the entire tree is a BST in $O(n)$ time without needing bottom-up min/max aggregation.
- **Handling `Int.MIN_VALUE` or `Int.MAX_VALUE` Keys:** if node keys can equal `Int.MIN_VALUE` or `Int.MAX_VALUE`, widen `min` and `max` to 64-bit integers (`Long` / `i64`) or represent empty bounds with `Option<i32>` so sentinel values never collide with valid node keys.
