# 5.35 Path Sum

> **Source**: [`src/main/kotlin/tree/PathSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/PathSum.kt)
> **Pattern**: Root-to-leaf target subtraction · **Core page**

## The Problem

Given the root of a binary tree and an integer `targetSum`, determine whether the tree contains a **root-to-leaf** path whose node values sum to `targetSum`. A leaf is a node with no children.

- Constraints: $0 \le n \le 5000$.

## Examples

```
Example 1:
Input:  root = [5, 4, 8, 11, null, 13, 4, 7, 2, null, null, null, 1], targetSum = 22
Output: true
Explanation:
- The root-to-leaf path 5 -> 4 -> 11 -> 2 ends at leaf 2 and has sum 5 + 4 + 11 + 2 = 22.

Example 2:
Input:  root = [1, 2], targetSum = 1
Output: false
Explanation:
- Node 1 is not a leaf because it has left child 2; the only root-to-leaf path is 1 -> 2 with sum 3 != 1.
```

<figure>
<img src="../figures/ch05_path_sum.svg" alt="Path Sum diagram"/>
</figure>

## Intuition: Target Subtraction and the Leaf Test

Think of `targetSum` as a remaining budget that decreases as the traversal descends from the root toward a leaf. On the example tree `[5,4,8,11,null,13,4,7,2,null,null,null,1]` with `targetSum = 22`, stepping onto root `5` leaves a remaining budget of `22 - 5 = 17` for its children. Descending left to `4` leaves `17 - 4 = 13`, and descending to `11` leaves `13 - 11 = 2`. At leaf `7`, the remaining budget `2` does not equal `7`, so that branch returns `false`; backtracking to leaf `2`, the remaining budget `2` matches `2` exactly, confirming the path `5 -> 4 -> 11 -> 2`.

A brute-force baseline enumerates every root-to-leaf path into an explicit list and sums each list upon reaching a leaf. On a tree of $n$ nodes and height $h$ with $\Theta(n)$ leaves at depth $\Theta(h)$, materializing those paths consumes $O(n \cdot h)$ time and $O(n \cdot h)$ auxiliary memory. Even a recursive traversal that passes both an accumulated `runningSum` and `targetSum` duplicates state in every stack frame and obscures the local termination condition.

The optimal recursion formalizes this budget-subtraction idea as additive reduction along the root-to-node prefix. Let $r$ denote the root of the tree, $T$ denote the original `targetSum`, and $u$ be any node with ancestor set $\text{anc}(u)$ along the path from $r$ to $u$ (excluding $u$ itself). A root-to-leaf path passing through $u$ and terminating at a leaf $v$ sums to $T$ if and only if the sum of node values $\text{val}(w)$ over all nodes $w$ on the suffix path $P(u \leadsto v)$ from $u$ to $v$ satisfies:

$$\sum_{w \in P(u \leadsto v)} \text{val}(w) = T - \sum_{a \in \text{anc}(u)} \text{val}(a).$$

In the algorithm, this identity means each recursive call subtracts `root.val` from `targetSum` and passes only that single residual sum downward to `root.left` and `root.right`, eliminating any need to carry prior ancestor values. At any node $u$, the parameter `targetSum` therefore holds the exact residual sum $R(u)$ required from the subtree rooted at $u$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Subtracting `root.val` from `targetSum` before recursing into `root.left` and `root.right` folds the prefix sum and the global target into a single scalar invariant $R(u)$, the residual sum still needed from node $u$'s subtree. The global path-sum query then reduces to a local equality check $R(v) = \text{val}(v)$ at each leaf $v$, combined by short-circuiting logical disjunction across the left and right subtrees.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two edge cases invalidate careless base checks. First, evaluating `targetSum == 0` at a `null` child falsely accepts an empty tree (`root == null`, `targetSum == 0`) and falsely accepts an internal node with a missing child whose prefix sum happens to equal `targetSum` (for example, `root = [1, 2]` with `targetSum = 1`, where node `1` has a `null` right child yet remains an internal node). The equality check must execute strictly when `root.left == null && root.right == null`. Second, node values and `targetSum` may be negative, so the search cannot prune early when the residual target drops to zero or below zero at an internal node.

</div>

Tracing `targetSum = 22` on the example tree `[5,4,8,11,null,13,4,7,2,null,null,null,1]` illustrates how the residual target contracts along the active DFS branch:

| Step | Active Node | Residual `targetSum` | Leaf Check | Action / Return |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `5` | `22` | No (`left=4, right=8`) | Recurse left with `22 - 5 = 17` |
| 2 | `4` | `17` | No (`left=11`) | Recurse left with `17 - 4 = 13` |
| 3 | `11` | `13` | No (`left=7, right=2`) | Recurse left with `13 - 11 = 2` |
| 4 | `7` | `2` | Yes (`2 == 7` is `false`) | Return `false` |
| 5 | `2` | `2` | Yes (`2 == 2` is `true`) | Return `true` |
| 6 | `11 -> 4 -> 5` | `N/A` | Short-circuit `||` | Propagate `true`; right subtree of `5` is skipped |

```kotlin
fun hasPathSum(root: TreeNode?, targetSum: Int): Boolean {
    return when {
        root == null -> false
        root.left == null && root.right == null && targetSum == root.`val` -> true
        else -> hasPathSum(root.left, targetSum - root.`val`) ||
                hasPathSum(root.right, targetSum - root.`val`)
    }
}
```

## Approach 1: Target Subtraction (Optimal)

The recursive implementation checks the base cases (an empty subtree or a leaf) and otherwise delegates the reduced target to the left and right children.

```kotlin
class PathSum {
    /**
     * @param root      tree root
     * @param targetSum target sum
     * @return          true iff a root-to-leaf path sums to it
     */
    fun hasPathSum(root: TreeNode?, targetSum: Int): Boolean {
        return when {
            root == null -> false
            root.left == null && root.right == null && targetSum == root.`val` -> true
            else -> hasPathSum(root.left, targetSum - root.`val`) ||
                    hasPathSum(root.right, targetSum - root.`val`)
        }
    }
}
```

```java
public class PathSum {
    /**
     * @param root      tree root
     * @param targetSum target sum
     * @return          true iff a root-to-leaf path sums to it
     */
    public boolean hasPathSum(TreeNode root, int targetSum) {
        if (root == null) return false;
        if (root.left == null && root.right == null) return targetSum == root.val;

        return hasPathSum(root.left, targetSum - root.val)
            || hasPathSum(root.right, targetSum - root.val);
    }
}
```

```cpp
class PathSum {
public:
    /**
     * @param root      tree root
     * @param targetSum target sum
     * @return          true iff a root-to-leaf path sums to it
     */
    bool hasPathSum(TreeNode* root, int targetSum) {
        if (!root) return false;
        if (!root->left && !root->right) return targetSum == root->val;

        return hasPathSum(root->left, targetSum - root->val)
            || hasPathSum(root->right, targetSum - root->val);
    }
};
```

```python
def has_path_sum(root: Optional["TreeNode"], target_sum: int) -> bool:
    """
    @param root:       tree root
    @param target_sum: target sum
    @return:           true iff a root-to-leaf path sums to it
    """
    if not root:
        return False
    if not root.left and not root.right:
        return target_sum == root.val

    return (
        has_path_sum(root.left, target_sum - root.val)
        or has_path_sum(root.right, target_sum - root.val)
    )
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
    pub fn has_path_sum(&self, root: Option<NodeIndex>, target_sum: i32) -> bool {
        let Some(idx) = root else {
            return false;
        };
        let node = &self.nodes[idx];

        if node.left.is_none() && node.right.is_none() {
            return target_sum == node.val;
        }

        let remaining = target_sum - node.val;
        self.has_path_sum(node.left, remaining) || self.has_path_sum(node.right, remaining)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root       tree root
    /// @param target_sum target sum
    /// @return           true iff a root-to-leaf path sums to it
    pub fn has_path_sum(root: Option<Rc<RefCell<TreeNode>>>, target_sum: i32) -> bool {
        let Some(node) = root else {
            return false;
        };
        let borrowed = node.borrow();
        let val = borrowed.val;
        let left = borrowed.left.clone();
        let right = borrowed.right.clone();
        drop(borrowed);

        if left.is_none() && right.is_none() {
            return target_sum == val;
        }

        let remaining = target_sum - val;
        Self::has_path_sum(left, remaining) || Self::has_path_sum(right, remaining)
    }
}
```

## Reading the Code

```kotlin
fun hasPathSum(root: TreeNode?, targetSum: Int): Boolean {
    return when {
        root == null -> false
        root.left == null && root.right == null && targetSum == root.`val` -> true
        else -> hasPathSum(root.left, targetSum - root.`val`) ||
                hasPathSum(root.right, targetSum - root.`val`)
    }
}
```

The algorithm operates by backward reduction: rather than carrying an accumulated sum down the tree and comparing it to the target at each leaf, it subtracts each node's value upon descent and checks whether the remaining target matches the leaf value.

- **Null guard (`root == null -> false`):** An empty subtree cannot contain a root-to-leaf path. This guard also handles an empty input tree. An empty path with sum $0$ does *not* satisfy the specification because a valid path must terminate at a leaf node rather than a null child.
- **Leaf test (`root.left == null && root.right == null && targetSum == root.val`):** A complete root-to-leaf path is formed only when both children are absent. Because prior ancestors have already been subtracted from `targetSum`, this check reduces to a single equality test: the leaf must supply the exact remaining sum.
- **Recursive descent:** In the `else` branch, `targetSum - root.val` specifies the sum required from the remainder of the path. The logical OR (`||`) succeeds if either the left subtree or the right subtree contains a valid continuation, short-circuiting as soon as a valid path is found.
- **Subtraction versus accumulation:** Carrying a running sum `soFar` downward would require passing two integer parameters (`soFar` and `targetSum`) and evaluating `soFar + root.val == targetSum` at every leaf. Subtracting folds both quantities into a single parameter.

Tracing `targetSum = 22` on the example tree: node `5` leaves remainder `17`, node `4` leaves `13`, and node `11` leaves `2`. At leaf `7`, `2 != 7` returns `false`. Backtracking to leaf `2`, `2 == 2` holds and returns `true`, confirming the path `5 -> 4 -> 11 -> 2`.

## Dry Run

**Input:** the example tree with `targetSum = 22`.

```
5 -> 4 -> 11 -> 7: 5+4+11+7 = 27 (false)
5 -> 4 -> 11 -> 2: 5+4+11+2 = 22 (true) -> Output: true
```

## Complexity

**Time.** For a binary tree of $n$ nodes, each node is visited at most once in the worst case:

$$
T(n) = O(n)
$$

Each call performs $O(1)$ subtraction and leaf-check work, and short-circuiting `||` returns immediately once any matching root-to-leaf branch succeeds.

**Space.** For a tree of height $h$, the recursion stack depth is bounded by the longest root-to-leaf path:

$$
S(n) = O(h)
$$

At any point during traversal, the call stack holds one active frame per ancestor along the current branch, using $O(\log n)$ space on a balanced tree and $O(n)$ space on a skewed chain.

## Variants and Follow-Ups

- **Path Sum II:** Collect all root-to-leaf paths that sum to `targetSum`.
- **Path Sum III** ([5.9](path-sum-iii.md)): Count downward paths starting and ending at any nodes using a prefix-sum map.
- **Follow-up question:** *Why subtract instead of accumulate?* Maintaining `targetSum - soFar` eliminates the second state parameter and reduces the leaf check to a single equality comparison.
