# 5.4 Binary Tree Maximum Path Sum

> **Source:** [`src/main/kotlin/tree/BinaryTreeMaximumPathSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/BinaryTreeMaximumPathSum.kt)
> **Pattern:** post-order traversal with a global optimum · **Core page**

## The Problem

Given the `root` of a non-empty binary tree, return the **maximum path sum** of any non-empty path in the tree. A *path* is any sequence of one or more nodes connected by parent-child edges that starts and ends at any node, visits each node at most once, and does not need to pass through the root.

- Constraints: $1 \le n \le 3 \times 10^4$, where $n$ is the number of nodes; $-1000 \le \text{node.val} \le 1000$.

## Examples

```
Example 1:
Input:      -10
           /  \
          9    20
              /  \
             15   7
        (level-order: [-10, 9, 20, null, null, 15, 7])
Output: 42
Explanation:
- The optimal path is 15 -> 20 -> 7, with sum 15 + 20 + 7 = 42.
- Passing through root -10 lowers the total (9 + (-10) + 20 + 15 = 34 < 42).

Example 2:
Input:  root = [-3]
Output: -3
Explanation:
- A valid path must contain at least one node, so the only path is [-3] with sum -3.
```

<figure>
<img src="../figures/ch05_binary_tree_maximum_path_sum.svg" alt="Binary Tree Maximum Path Sum diagram"/>
</figure>

## Intuition: Partial Return Value Versus Global Optimum

Consider the example tree `[-10, 9, 20, null, null, 15, 7]`. Standing at node `20`, its left child contributes `15` and its right child contributes `7`. Combining both branches forms the complete arch `15 -> 20 -> 7` with sum `15 + 20 + 7 = 42`. However, node `20` cannot pass `42` upward to its parent `-10`, because extending from `-10` into both `15` and `7` would fork at `20` and violate the simple-path constraint. Instead, node `20` records `42` as a candidate global answer and hands its parent the better single downward branch, `15 + 20 = 35`.

**Why the baseline fails.** In a tree with $n$ nodes, every unordered pair of vertices defines a unique simple path passing through their lowest common ancestor, yielding $\binom{n}{2} + n = \Theta(n^2)$ distinct paths. Launching a depth-first search from every node to evaluate all path sums requires $\Omega(n^2)$ time (on the order of $9 \times 10^8$ operations at $n = 3 \times 10^4$) because shared edges are traversed repeatedly across overlapping paths.

**Structural invariant.** Every simple path in a binary tree has a unique highest node $v$ (the lowest common ancestor of its two endpoints). Viewed from any node $v$, a path takes one of three forms:

1. **Straight-up path:** starts in the subtree rooted at $v$ and ends at $v$, allowing the parent of $v$ to extend it.
2. **Split path through $v$:** starts in the left subtree of $v$, passes through $v$, and ends in the right subtree of $v$. The parent cannot extend this path because both children of $v$ are already used.
3. **Contained path:** lies completely within a proper subtree of $v$ without touching $v$.

For any node $v$ with integer value $v.\text{val}$, left child $v.\text{left}$, and right child $v.\text{right}$, let $\text{gain}(v)$ denote the maximum sum of a downward path starting at $v$ (form 1), and let $\text{apex}(v)$ denote the maximum sum of a path whose highest node is $v$ (forms 1 and 2 combined):

$$
\text{gain}(v) = v.\text{val} + \max\bigl(0,\, \text{gain}(v.\text{left}),\, \text{gain}(v.\text{right})\bigr)
$$

In the recursion, $\text{gain}(v)$ is the exact single-branch sum `currentMax` returned upward to the parent of $v$, discarding any negative child branch through the $0$ clamp.

$$
\text{apex}(v) = v.\text{val} + \max\bigl(0,\, \text{gain}(v.\text{left})\bigr) + \max\bigl(0,\, \text{gain}(v.\text{right})\bigr)
$$

In the algorithm, $\text{apex}(v)$ is computed as `maxSoFar` and tested against the global accumulator `ans` before control returns to the parent.

Because every path in the tree has a unique apex, the global optimum equals $\max_{v} \text{apex}(v)$. To separate extendable and complete paths, the recursive function returns the **partial** value (`currentMax` $= \text{gain}(v)$) to the parent while updating a **global** accumulator `ans` with `maxSoFar` $= \text{apex}(v)$. This follows the [global optimum idiom](pattern-primer.md).

**Implicit zero-clamping for negative branches.** Because node values may be negative, an optimal path may consist of a single node (such as `-3` in the second example), and any child subtree with a negative best sum should be omitted. The expression `currentMax = max(max(left, right) + node.val, node.val)` handles this implicitly: if both `left` and `right` are negative, extending into either child lowers the sum below `node.val`, so `currentMax` falls back to `node.val` alone. Likewise, `maxSoFar = max(currentMax, left + right + node.val)` is algebraically equivalent to `node.val + max(0, left) + max(0, right)`: whenever one child is negative and the other is positive, `left + right + node.val` is strictly smaller than `currentMax`, so `maxSoFar` retains the single positive branch.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every simple path in a binary tree has a unique highest node (its apex). A single post-order traversal visits each node once, returning the best extendable single-branch sum `currentMax` to the parent while testing the complete split-path candidate `maxSoFar` against the global accumulator `ans`.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two boundary errors frequently break this recurrence. First, initializing `ans` to `0` fails on all-negative trees such as `[-3]`, where `0` masks the true maximum `-3`; `ans` must start at `Int.MIN_VALUE` (or $-\infty$). Second, returning `maxSoFar` instead of `currentMax` violates the simple-path constraint by permitting a parent to extend a split path that already uses both children of `v`.

</div>

<figure>
<img src="../figures/ch05_binary_tree_maximum_path_sum_trace.svg" alt="Binary Tree Maximum Path Sum post-order state trace"/>
</figure>

**Intermediate state progression** on `[-10, 9, 20, null, null, 15, 7]`:

| Step | Node | `left` | `right` | `currentMax` (Returned) | `maxSoFar` (Apex) | Global `ans` |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `9` | `0` | `0` | `9` | `9` | `9` |
| 2 | `15` | `0` | `0` | `15` | `15` | `15` |
| 3 | `7` | `0` | `0` | `7` | `7` | `15` |
| 4 | `20` | `15` | `7` | `35` | `42` | `42` |
| 5 | `-10` | `9` | `35` | `25` | `34` | `42` |

## Approach 1: All-Pairs Traversal

Running a depth-first search from every node to evaluate all path sums takes at least $O(n^2)$ time, which is impractical for $n = 3 \times 10^4$. A post-order traversal visits each node once.

## Approach 2: Post-Order Traversal with a Global Optimum (Optimal)

```kotlin
class BinaryTreeMaximumPathSum {
    /**
     * @param root the root of the binary tree
     * @return     the maximum sum over all paths in the tree
     */
    fun maxPathSum(root: TreeNode?): Int {
        var ans = Int.MIN_VALUE

        fun getMaxPathSum(node: TreeNode?): Int {
            if (node == null) return 0

            val left = getMaxPathSum(node.left)
            val right = getMaxPathSum(node.right)

            val currentMax = maxOf(maxOf(left, right) + node.`val`, node.`val`)  // straight-up
            val maxSoFar = maxOf(currentMax, left + right + node.`val`)          // through node
            ans = maxOf(maxSoFar, ans)                                           // global best

            return currentMax                                                   // hand to parent
        }

        getMaxPathSum(root)
        return ans
    }
}
```

```java
public class BinaryTreeMaximumPathSum {
    private int ans = Integer.MIN_VALUE;

    /**
     * @param root the root of the binary tree
     * @return     the maximum sum over all paths in the tree
     */
    public int maxPathSum(TreeNode root) {
        getMaxPathSum(root);
        return ans;
    }

    private int getMaxPathSum(TreeNode node) {
        if (node == null) return 0;

        int left = getMaxPathSum(node.left);
        int right = getMaxPathSum(node.right);

        int currentMax = Math.max(Math.max(left, right) + node.val, node.val);  // straight-up
        int maxSoFar = Math.max(currentMax, left + right + node.val);           // through node
        ans = Math.max(maxSoFar, ans);                                          // global best

        return currentMax;                                                      // hand to parent
    }
}
```

```cpp
#include <algorithm>
#include <climits>

class BinaryTreeMaximumPathSum {
    int ans = INT_MIN;

    /**
     * @param node current subtree root
     * @return     best straight-up path sum ending at node (for the parent)
     */
    int getMaxPathSum(TreeNode* node) {
        if (node == nullptr) return 0;

        int left = getMaxPathSum(node->left);
        int right = getMaxPathSum(node->right);

        int currentMax = std::max(std::max(left, right) + node->val, node->val);
        int maxSoFar = std::max(currentMax, left + right + node->val);
        ans = std::max(maxSoFar, ans);

        return currentMax;
    }

public:
    /**
     * @param root the root of the binary tree
     * @return     the maximum sum over all paths in the tree
     */
    int maxPathSum(TreeNode* root) {
        getMaxPathSum(root);
        return ans;
    }
};
```

```python
def max_path_sum(root: TreeNode | None) -> int:
    """
    @param root: the root of the binary tree
    @return:     the maximum sum over all paths in the tree
    """
    ans = float("-inf")

    def get_max_path_sum(node: TreeNode | None) -> int:
        nonlocal ans
        if node is None:
            return 0

        left = get_max_path_sum(node.left)
        right = get_max_path_sum(node.right)

        current_max = max(max(left, right) + node.val, node.val)  # straight-up
        max_so_far = max(current_max, left + right + node.val)    # through node
        ans = max(max_so_far, ans)                                # global best

        return current_max                                        # hand to parent

    get_max_path_sum(root)
    return ans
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
    pub fn max_path_sum(&self, root: Option<NodeIndex>) -> i32 {
        let mut ans = i32::MIN;
        self.dfs(root, &mut ans);
        ans
    }

    fn dfs(&self, node: Option<NodeIndex>, ans: &mut i32) -> i32 {
        let Some(idx) = node else {
            return 0;
        };

        let n = &self.nodes[idx];
        let left = self.dfs(n.left, ans);
        let right = self.dfs(n.right, ans);

        let current_max = (left.max(right) + n.val).max(n.val);
        let max_so_far = current_max.max(left + right + n.val);
        *ans = (*ans).max(max_so_far);

        current_max
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root the root of the binary tree
    /// @return     the maximum sum over all paths in the tree
    pub fn max_path_sum(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, ans: &mut i32) -> i32 {
            let Some(rc) = node else {
                return 0;
            };

            let n = rc.borrow();
            let left = dfs(&n.left, ans);
            let right = dfs(&n.right, ans);

            let current_max = (left.max(right) + n.val).max(n.val);
            let max_so_far = current_max.max(left + right + n.val);
            *ans = (*ans).max(max_so_far);

            current_max
        }

        let mut ans = i32::MIN;
        dfs(&root, &mut ans);
        ans
    }
}
```

## Dry Run

**Input:** `[-10, 9, 20, null, null, 15, 7]`.

```
dfs(-10):  ans=-inf
  dfs(9):  leaf -> left=0, right=0
           currentMax = max(0+9, 9) = 9
           maxSoFar   = max(9, 0+0+9) = 9        ans = 9
           return 9
  dfs(20):
    dfs(15): leaf -> currentMax=15, maxSoFar=15  ans = max(9,15) = 15, return 15
    dfs(7):  leaf -> currentMax=7,  maxSoFar=7   ans = 15, return 7
    currentMax = max(max(15,7)+20, 20) = 35      (straight-up: 15->20)
    maxSoFar   = max(35, 15+7+20) = 42           (through: 15->20->7)
    ans = max(15, 42) = 42, return 35
  currentMax = max(max(9,35)+(-10), -10) = max(25, -10) = 25
  maxSoFar   = max(25, 9+35-10) = 34
  ans = max(42, 34) = 42
Answer: 42
```

At node `20`, the returned value is `35` (the parent may only extend the `15 -> 20` branch), while the global variable records `42` (the complete `15 -> 20 -> 7` path that cannot be extended upward). This illustrates the separation between partial return values and complete path candidates.

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree. Every node is visited once:

$$
T(n) = O(n)
$$

Each recursive frame performs $O(1)$ comparisons and additions after its two child calls return, so total work scales linearly with $n$.

**Space.** Let $h$ denote the height of the tree, which ranges from $\log n$ for a balanced tree to $n$ for a skewed chain. The recursion stack depth equals $h$:

$$
S(n) = O(h), \quad h \in [\log n, n]
$$

At most $h$ stack frames are active simultaneously along any root-to-leaf recursion path.

## Variants and Follow-Ups

- **Diameter of Binary Tree:** uses the same post-order structure with one change: `maxSoFar = left + right` (measuring edge counts instead of weighted node sums).
- **Longest Univalue Path** ([`src/main/kotlin/tree/LongestUnivaluePath.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/LongestUnivaluePath.kt)): retains a straight-up branch only when the value of the child matches the value of the parent.
- **Maximum Product of Splitted Binary Tree** ([`src/main/kotlin/tree/MaximumProductOfSplittedBinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/MaximumProductOfSplittedBinaryTree.kt)): performs a post-order pass to compute every subtree sum, then maximizes `sum * (total - sum)`.
- **All-negative trees:** if every node value is negative, the optimal path consists of the single node with the largest (least negative) value. The `node.val` term in `currentMax` preserves this single-node candidate.
- **Initialization of `ans`:** `ans` must be initialized to `Int.MIN_VALUE` (or $-\infty$) rather than `0`. Initializing to `0` would mask the true maximum whenever all path sums are negative.
