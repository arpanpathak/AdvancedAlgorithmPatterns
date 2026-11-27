# 5.20 Range Sum Of BST

> **Source:** [`src/main/kotlin/graph/bst/RangeSumOfBST.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/bst/RangeSumOfBST.kt)
> **Pattern:** BST-pruned traversal · **Core page**

## The Problem

Given the root of a binary search tree (BST) and two integers `low` and `high`, return the sum of values of all nodes with a value in the inclusive range `[low, high]`.

- Constraints: $1 \le n \le 2 \times 10^4$; all node values are unique.

## Examples

```
Example 1:
Input:  root = [10, 5, 15, 3, 7, null, 18], low = 7, high = 15
Output: 32
Explanation:
- Nodes with values in [7, 15] are 7, 10, and 15.
- Nodes 3 (< 7) and 18 (> 15) are pruned by BST bounds, yielding 7 + 10 + 15 = 32.

Example 2:
Input:  root = [10, 5, 15, 3, 7, 13, 18, 1, null, 6], low = 6, high = 10
Output: 23
Explanation:
- Because root 10 == high, its entire right subtree (15, 13, 18) is pruned immediately.
- In the left subtree, nodes 6 and 7 lie in [6, 10], while 5, 3, and 1 fall below low = 6.
- Total sum = 6 + 7 + 10 = 23.
```

<figure>
<img src="../figures/ch05_range_sum_of_bst.svg" alt="Range Sum Of BST diagram"/>
</figure>

## Intuition: Pruning Out-of-Range Subtrees

Walk through the example tree `root = [10,5,15,3,7,null,18]` with query interval `[low, high] = [7, 15]`. Root `10` lies inside `[7, 15]`, so both of its subtrees can contain valid keys. Descending left to `5`, every node in `5`'s left subtree (such as `3`) must be strictly smaller than `5`, which is already below `low = 7`; skipping `5.left` prunes that entire branch immediately while still descending right to `7`. Symmetrically, on the right side at `15`, every node in `15`'s right subtree (such as `18`) is strictly greater than `15 = high`, so `15.right` is pruned without visiting `18`. Only `10`, `7`, and `15` contribute to the final sum `32`.

An unpruned depth-first or breadth-first traversal instead inspects all $n$ nodes of the tree and tests membership in `[low, high]` at each visit. Let $k$ denote the number of nodes whose values lie within `[low, high]`. Although correct, an unpruned traversal always incurs $\Theta(n)$ work even when $k \ll n$ in a balanced tree, wasting time exploring subtrees that are provably disjoint from `[low, high]`.

In a BST with unique keys, every node $u$ with value $\text{val}(u)$ partitions its descendants into two open intervals: every key $x$ in `u.left` satisfies $x < \text{val}(u)$, and every key $y$ in `u.right` satisfies $y > \text{val}(u)$. Consequently, if $\text{val}(u) \le \text{low}$, the entire left subtree lies strictly below `low` and cannot intersect `[low, high]`. Symmetrically, if $\text{val}(u) \ge \text{high}$, the entire right subtree lies strictly above `high` and can be pruned without visiting any of its nodes. In the recursive traversal, these two inequalities translate directly into the guards `node.val > low` before `dfs(node.left)` and `node.val < high` before `dfs(node.right)`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Guarding recursive descent with the two strict inequalities `node.val > low` (for `node.left`) and `node.val < high` (for `node.right`) confines the traversal to the two root-to-boundary search paths of height $h$ and the $k$ in-range nodes, reducing time complexity from $\Theta(n)$ to $O(h + k)$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The strict guards `node.val > low` and `node.val < high` depend directly on the unique-key guarantee of the problem statement. When $\text{val}(u) = \text{low}$, uniqueness ensures that every key in `u.left` is strictly less than `low`. In BST variants that permit duplicate keys in the left or right subtree, pruning on equality would omit duplicate boundary keys, requiring the corresponding guard to relax to `>=` or `<=`.

</div>

Tracing `root = [10,5,15,3,7,null,18]` with `low = 7` and `high = 15` in exact in-order execution sequence shows nodes `3` and `18` being pruned before recursion enters them:

| Step | Active Node | Left Guard (`val > 7`) | In `[7, 15]` | Right Guard (`val < 15`) | Running `sum` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `10` (enter) | `10 > 7` (recurse `5`) | Deferred (in-order) | Deferred | `0` |
| 2 | `5` | `5 > 7` false (prune `3`) | No | `5 < 15` (recurse `7`) | `0` |
| 3 | `7` | `7 > 7` false (prune `null`) | Yes (`+7`) | `7 < 15` (recurse `null`) | `7` |
| 4 | `10` (resume) | Completed | Yes (`+10`) | `10 < 15` (recurse `15`) | `17` |
| 5 | `15` | `15 > 7` (recurse `null`) | Yes (`+15`) | `15 < 15` false (prune `18`) | `32` |

```kotlin
fun dfs(node: TreeNode?) {
    if (node == null) return

    if (node.`val` > low) dfs(node.left)       // left may still hold values >= low
    if (node.`val` in low..high) sum += node.`val`
    if (node.`val` < high) dfs(node.right)     // right may still hold values <= high
}
```

**Correctness of the conditional guards:** Because keys in a BST are unique, a node with $\text{val} \le \text{low}$ guarantees that its entire left subtree contains values strictly below `low`. The two strict inequality guards restrict the traversal strictly to the neighborhood of `[low, high]`.

## Approach 1: Full Traversal

Visiting every node and summing values that fall within `[low, high]` produces the correct result in $O(n)$ time, but ignores the BST ordering property.

## Approach 2: Pruned Traversal (Optimal)

Guarding each recursive call against `low` and `high` eliminates subtrees that cannot contain in-range keys.

```kotlin
class RangeSumOfBST {
    /**
     * @param root BST root
     * @param low  range lower bound
     * @param high range upper bound
     * @return     sum of values in [low, high]
     */
    fun rangeSumBST(root: TreeNode?, low: Int, high: Int): Int {
        var sum = 0

        fun dfs(node: TreeNode?) {
            if (node == null) return

            if (node.`val` > low) dfs(node.left)
            if (node.`val` in low..high) sum += node.`val`
            if (node.`val` < high) dfs(node.right)
        }

        dfs(root)
        return sum
    }
}
```

```java
public class RangeSumOfBST {
    private int sum = 0;

    private void dfs(TreeNode node, int low, int high) {
        if (node == null) return;

        if (node.val > low) dfs(node.left, low, high);
        if (node.val >= low && node.val <= high) sum += node.val;
        if (node.val < high) dfs(node.right, low, high);
    }

    /**
     * @param root BST root
     * @param low  range lower bound
     * @param high range upper bound
     * @return     sum of values in [low, high]
     */
    public int rangeSumBST(TreeNode root, int low, int high) {
        sum = 0;
        dfs(root, low, high);
        return sum;
    }
}
```

```cpp
class RangeSumOfBST {
    int sum = 0;

    void dfs(TreeNode* node, int low, int high) {
        if (!node) return;

        if (node->val > low) dfs(node->left, low, high);
        if (node->val >= low && node->val <= high) sum += node->val;
        if (node->val < high) dfs(node->right, low, high);
    }

public:
    /**
     * @param root BST root
     * @param low  range lower bound
     * @param high range upper bound
     * @return     sum of values in [low, high]
     */
    int rangeSumBST(TreeNode* root, int low, int high) {
        sum = 0;
        dfs(root, low, high);
        return sum;
    }
};
```

```python
def range_sum_bst(root: Optional["TreeNode"], low: int, high: int) -> int:
    """
    @param root: BST root
    @param low:  range lower bound
    @param high: range upper bound
    @return:     sum of values in [low, high]
    """
    total = 0

    def dfs(node):
        nonlocal total
        if not node:
            return

        if node.val > low:
            dfs(node.left)
        if low <= node.val <= high:
            total += node.val
        if node.val < high:
            dfs(node.right)

    dfs(root)
    return total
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
    pub fn range_sum_bst(&self, root: Option<NodeIndex>, low: i32, high: i32) -> i32 {
        let Some(idx) = root else {
            return 0;
        };
        let node = &self.nodes[idx];
        let mut sum = if node.val >= low && node.val <= high {
            node.val
        } else {
            0
        };

        if node.val > low {
            sum += self.range_sum_bst(node.left, low, high);
        }
        if node.val < high {
            sum += self.range_sum_bst(node.right, low, high);
        }

        sum
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root
    /// @param low  range lower bound
    /// @param high range upper bound
    /// @return     sum of values in [low, high]
    pub fn range_sum_bst(root: Option<Rc<RefCell<TreeNode>>>, low: i32, high: i32) -> i32 {
        let Some(node) = root else {
            return 0;
        };
        let borrowed = node.borrow();
        let val = borrowed.val;
        let left = borrowed.left.clone();
        let right = borrowed.right.clone();
        drop(borrowed);

        let mut sum = if val >= low && val <= high { val } else { 0 };
        if val > low {
            sum += Self::range_sum_bst(left, low, high);
        }
        if val < high {
            sum += Self::range_sum_bst(right, low, high);
        }

        sum
    }
}
```

## Dry Run

**Input:** `root = [10,5,15,3,7,null,18]`, `low = 7, high = 15`.

```
dfs(10): 10 > 7 -> recurse left.  10 in [7,15] -> +10.  10 < 15 -> recurse right.
  dfs(5): 5 > 7 is false -> prune left (node 3 and its descendants are < 5 < 7).
          5 not in [7,15].  5 < 15 -> recurse right.
    dfs(7): 7 > 7 is false -> prune left (strictly < 7 in a unique-key BST).
            7 in [7,15] -> +7.  7 < 15 -> recurse right (null).
  dfs(15): 15 > 7 -> recurse left (null).  15 in [7,15] -> +15.
           15 < 15 is false -> prune right (node 18 > 15).

Output: 10 + 7 + 15 = 32
```

## Complexity

**Time.** On a BST of $n$ total nodes, height $h$, and $k$ nodes inside `[low, high]`, only the root-to-boundary paths and the $k$ in-range nodes are visited:

$$
T(n) = O(h + k) \quad (k = \text{number of in-range nodes})
$$

The two boundary guards steer recursion down at most two $O(h)$ search paths toward `low` and `high` while exploring only the $k$ valid keys between them and pruning every out-of-range subtree.

**Space.** The recursion stack depth is bounded by the tree height $h$:

$$
S(n) = O(h)
$$

At any moment, the call stack holds at most one active `dfs` frame per level along the current root-to-leaf path.

## Variants and Follow-Ups

- **Binary Search Tree Iterator** ([18.12](../ch18-design-caches/bst-iterator.md)): Streaming in-order traversal over a BST.
- **Follow-up question:** *Why are the strict inequality guards (`val > low` and `val < high`) exact?* In a BST with unique keys, every key in the left subtree of a node is strictly smaller than that node's value. Consequently, whenever `val <= low`, the entire left subtree lies below `low` and can be pruned without missing any valid key. The symmetric argument justifies pruning the right subtree whenever `val >= high`. If duplicate keys were permitted in the left or right subtree, the corresponding guard would be relaxed to `>=` or `<=`.
