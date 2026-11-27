# 5.32 Count Nodes Equal To Average Of Subtree

> **Source:** [`src/main/kotlin/tree/CountNodeEqualsAverage.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/CountNodeEqualsAverage.kt)
> **Pattern:** post-order subtree `(sum, count)` pair · **Core page**

## The Problem

Given the root of a binary tree, return the number of nodes whose value equals the integer-division average (rounded down) of all node values in their subtree, including the node itself.

- Constraints: $1 \le n \le 1000$; $0 \le \text{val} \le 1000$.

## Examples

```
Example 1:
Input:  root = [4, 8, 5, 0, 1, null, 6]
Output: 5
Explanation:
- Leaf 0: sum = 0, count = 1 -> floor(0 / 1) = 0 == 0 (match).
- Leaf 1: sum = 1, count = 1 -> floor(1 / 1) = 1 == 1 (match).
- Leaf 6: sum = 6, count = 1 -> floor(6 / 1) = 6 == 6 (match).
- Node 8 (subtree {8, 0, 1}): sum = 9, count = 3 -> floor(9 / 3) = 3 != 8 (no match).
- Node 5 (subtree {5, 6}): sum = 11, count = 2 -> floor(11 / 2) = 5 == 5 (match).
- Root 4 (all 6 nodes): sum = 24, count = 6 -> floor(24 / 6) = 4 == 4 (match).
- Total matching nodes = 5.

Example 2:
Input:  root = [1]
Output: 1
Explanation:
- The single node 1 has subtree sum 1 and count 1, so floor(1 / 1) = 1 == 1 (match).
```

<figure>
<img src="../figures/ch05_count_nodes_equal_to_average.svg" alt="Count Nodes Equal To Average Of Subtree diagram"/>
</figure>

## Intuition: Post-Order `(sum, count)` Aggregation

Consider the example tree `[4, 8, 5, 0, 1, null, 6]`, where root `4` has left child `8` (with leaves `0` and `1`) and right child `5` (with right leaf `6`). Rather than recounting every descendant from scratch at each node, each subtree reports two numbers upward to its parent: the total sum of its values and its node count. Leaves `0` and `1` return `(0, 1)` and `(1, 1)` to node `8`, which adds itself to form `(0 + 1 + 8, 1 + 1 + 1) = (9, 3)`; its integer average is `9 / 3 = 3`, which does not equal `8`. On the right, leaf `6` returns `(6, 1)` to node `5`, giving `(11, 2)` and floor average `11 / 2 = 5`, a match. Finally, root `4` combines `(9, 3)` and `(11, 2)` into `(24, 6)` with average `24 / 6 = 4`, bringing the total matching nodes (`0`, `1`, `6`, `5`, and `4`) to `5`.

**Why the baseline fails.** Computing the average of each subtree independently by running a nested traversal from every node visits each node at depth $d$ (measured from the root at depth $0$) a total of $d + 1$ times. On a skewed tree of $n$ nodes, indexing nodes $i = 1, \dots, n$ down the chain, total work reaches $\sum_{i=1}^{n} i = \Theta(n^2)$ time due to redundant summation of overlapping subtrees.

**Mathematical invariant.** Both subtree sum and subtree cardinality are additive over disjoint child subtrees. For any non-null node $v$ with integer value $v.\text{val}$, left subtree $L$, and right subtree $R$, let $\text{sum}(\cdot)$ denote the sum of all node values in a subtree and $\text{size}(\cdot)$ denote its node count:

$$
\text{sum}(v) = v.\text{val} + \text{sum}(L) + \text{sum}(R), \qquad \text{size}(v) = 1 + \text{size}(L) + \text{size}(R)
$$

In the post-order helper, each call adds `node.val` and `1` to the `(sum, count)` pairs returned by its left and right children, tests `node.val == sum / size`, and returns the updated pair to its parent. The base case for an empty child is $(\text{sum}(\text{null}), \text{size}(\text{null})) = (0, 0)$. Because post-order traversal resolves $L$ and $R$ before processing $v$, returning a `(sum, count)` pair from each recursive call computes both quantities bottom-up in a single pass:

```kotlin
data class Result(val sum: Int, val count: Int)

var count = 0

fun dfs(node: TreeNode?): Result {
    if (node == null) return Result(0, 0)

    val left = dfs(node.left)
    val right = dfs(node.right)

    val sum = node.`val` + left.sum + right.sum
    val size = 1 + left.count + right.count

    if (node.`val` == sum / size) count++
    return Result(sum, size)
}
```

At every node, the subtree sum is `node.val + left.sum + right.sum` and the subtree size is `1 + left.count + right.count`. Because `size >= 1` for every non-null node, integer division `sum / size` is always well-defined.

<div class="callout keyidea">
<span class="label">Key idea</span>

Bundle the additive subtree sum and subtree size into a single post-order `(sum, count)` return tuple. Each node combines its children's pairs in $O(1)$ time, checks `node.val == sum / size`, and eliminates repeated subtree scans, reducing total time from $O(n^2)$ to $O(n)$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The problem specifies integer division rounded down (for example, `11 / 2 == 5` matches node `5`), rather than floating-point rounding to the nearest integer. Because $1 \le n \le 1000$ and $0 \le \text{val} \le 1000$, the maximum subtree sum is $10^6$, which fits safely inside a 32-bit signed integer without overflow, and `size >= 1` guarantees no division by zero on non-null nodes. When `count` is stored as an instance field, it must be reset to `0` at the start of `averageOfSubtree` to avoid stale counts across repeated invocations.

</div>

**Intermediate state progression** on `root = [4, 8, 5, 0, 1, null, 6]`:

| Step | Node | Left `(sum, size)` | Right `(sum, size)` | Combined `(sum, size)` | Floor Avg (`sum / size`) | Match? | Running `count` |
| ---: | ---: | :--- | :--- | :--- | ---: | :--- | ---: |
| 1 | `0` | `(0, 0)` | `(0, 0)` | `(0, 1)` | `0` | Yes | `1` |
| 2 | `1` | `(0, 0)` | `(0, 0)` | `(1, 1)` | `1` | Yes | `2` |
| 3 | `8` | `(0, 1)` | `(1, 1)` | `(9, 3)` | `3` | No | `2` |
| 4 | `6` | `(0, 0)` | `(0, 0)` | `(6, 1)` | `6` | Yes | `3` |
| 5 | `5` | `(0, 0)` | `(6, 1)` | `(11, 2)` | `5` | Yes | `4` |
| 6 | `4` | `(9, 3)` | `(11, 2)` | `(24, 6)` | `4` | Yes | `5` |

## Approach 1: Post-Order Pair Return (Optimal)

```kotlin
class CountNodeEqualsAverage {
    data class Result(val sum: Int, val count: Int)

    var count = 0

    /**
     * @param root tree root
     * @return     count of nodes equal to their subtree average
     */
    fun averageOfSubtree(root: TreeNode?): Int {
        count = 0
        dfs(root)
        return count
    }

    private fun dfs(node: TreeNode?): Result {
        if (node == null) return Result(0, 0)

        val left = dfs(node.left)
        val right = dfs(node.right)

        val sum = node.`val` + left.sum + right.sum
        val size = 1 + left.count + right.count

        if (node.`val` == sum / size) count++
        return Result(sum, size)
    }
}
```

```java
public class CountNodesEqualToAverage {
    private int count = 0;

    private int[] dfs(TreeNode node) {
        if (node == null) return new int[]{0, 0};

        int[] left = dfs(node.left);
        int[] right = dfs(node.right);

        int sum = node.val + left[0] + right[0];
        int size = 1 + left[1] + right[1];

        if (node.val == sum / size) count++;
        return new int[]{sum, size};
    }

    /**
     * @param root tree root
     * @return     count of nodes equal to their subtree average
     */
    public int averageOfSubtree(TreeNode root) {
        count = 0;
        dfs(root);
        return count;
    }
}
```

```cpp
class CountNodesEqualToAverage {
    int count = 0;

    std::pair<int, int> dfs(TreeNode* node) {
        if (!node) return {0, 0};

        auto [ls, lc] = dfs(node->left);
        auto [rs, rc] = dfs(node->right);

        int sum = node->val + ls + rs;
        int size = 1 + lc + rc;

        if (node->val == sum / size) count++;
        return {sum, size};
    }

public:
    /**
     * @param root tree root
     * @return     count of nodes equal to their subtree average
     */
    int averageOfSubtree(TreeNode* root) {
        count = 0;
        dfs(root);
        return count;
    }
};
```

```python
def average_of_subtree(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     count of nodes equal to their subtree average
    """
    count = 0

    def dfs(node):
        nonlocal count
        if not node:
            return (0, 0)

        left_sum, left_count = dfs(node.left)
        right_sum, right_count = dfs(node.right)

        total_sum = node.val + left_sum + right_sum
        size = 1 + left_count + right_count

        if node.val == total_sum // size:
            count += 1

        return (total_sum, size)

    dfs(root)
    return count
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
    pub fn average_of_subtree(&self, root: Option<NodeIndex>) -> i32 {
        let mut count = 0;
        self.dfs(root, &mut count);
        count
    }

    fn dfs(&self, node: Option<NodeIndex>, count: &mut i32) -> (i32, i32) {
        let Some(idx) = node else {
            return (0, 0);
        };

        let n = &self.nodes[idx];
        let (ls, lc) = self.dfs(n.left, count);
        let (rs, rc) = self.dfs(n.right, count);

        let sum = n.val + ls + rs;
        let size = 1 + lc + rc;

        if n.val == sum / size {
            *count += 1;
        }
        (sum, size)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     count of nodes equal to their subtree average
    pub fn average_of_subtree(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, count: &mut i32) -> (i32, i32) {
            let Some(rc) = node else {
                return (0, 0);
            };

            let n = rc.borrow();
            let (ls, lc) = dfs(&n.left, count);
            let (rs, rc_count) = dfs(&n.right, count);

            let sum = n.val + ls + rs;
            let size = 1 + lc + rc_count;

            if n.val == sum / size {
                *count += 1;
            }
            (sum, size)
        }

        let mut count = 0;
        dfs(&root, &mut count);
        count
    }
}
```

## Dry Run

**Input:** `root = [4,8,5,0,1,null,6]` (root `4` has left child `8` with children `0, 1` and right child `5` with right child `6`).

```
dfs(0): (sum=0, size=1), avg = 0 / 1 = 0 == 0 -> match (count = 1)
dfs(1): (sum=1, size=1), avg = 1 / 1 = 1 == 1 -> match (count = 2)
dfs(8): (sum=8+0+1=9, size=3), avg = 9 / 3 = 3 != 8
dfs(6): (sum=6, size=1), avg = 6 / 1 = 6 == 6 -> match (count = 3)
dfs(5): (sum=5+0+6=11, size=2), avg = 11 / 2 = 5 == 5 -> match (count = 4)
dfs(4): (sum=4+9+11=24, size=6), avg = 24 / 6 = 4 == 4 -> match (count = 5)

Output: 5 (nodes 0, 1, 6, 5, 4)
```

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree. Each node is visited once:

$$
T(n) = O(n)
$$

Each post-order frame combines its two child pairs and performs one integer division in $O(1)$ time.

**Space.** Let $h$ denote the height of the tree (ranging from $\log n$ for a balanced tree to $n$ for a skewed chain). The recursion stack depth equals $h$:

$$
S(n) = O(h)
$$

At most $h$ post-order frames reside on the call stack simultaneously, each storing a constant-size `(sum, count)` pair.

## Variants and Follow-Ups

- **Pair-return discipline:** computing an average requires both the total sum and the cardinality of the subtree. Because a single scalar return cannot transmit both quantities, the post-order helper returns a `(sum, count)` pair while accumulating the match count in an outer variable, following the multi-value post-order pattern in [Section 5.4](binary-tree-maximum-path-sum.md).
