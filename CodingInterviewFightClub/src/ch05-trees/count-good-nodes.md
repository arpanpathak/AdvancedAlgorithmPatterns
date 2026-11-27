# 5.14 Count Good Nodes In Binary Tree

> **Source:** [`src/main/kotlin/tree/CountGoodNodeInBInaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/CountGoodNodeInBInaryTree.kt)
> **Pattern:** top-down DFS carrying the path maximum · **Core page**

## The Problem

Given the root of a binary tree, count the number of **good** nodes. A node $X$ is considered good if no node on the path from the root to $X$ has a value strictly greater than $X.\text{val}$ (equivalently, $X.\text{val}$ is greater than or equal to every value on the root-to-$X$ path).

- Constraints: $1 \le n \le 10^5$; node values fit in a 32-bit signed integer.

## Examples

```
Example 1:
Input:  root = [3, 1, 4, 3, null, 1, 5]
Output: 4
Explanation:
- Root 3: path [3], max = 3 -> 3 >= 3 (good).
- Left child 1: path [3, 1], max = 3 -> 1 < 3 (not good); its left child 3: path [3, 1, 3], max = 3 -> 3 >= 3 (good).
- Right child 4: path [3, 4], max = 4 -> 4 >= 3 (good); its left child 1: 1 < 4 (not good); its right child 5: 5 >= 4 (good).
- Total good nodes = 4 (values 3, 3, 4, 5).

Example 2:
Input:  root = [3, 3, null, 4, 2]
Output: 3
Explanation:
- Root 3 (good); left child 3 has path [3, 3] with 3 >= 3 (good).
- Left grandchild 4 has path [3, 3, 4] with 4 >= 3 (good); right grandchild 2 has path [3, 3, 2] with 2 < 3 (not good).
- Total good nodes = 3.
```

<figure>
<img src="../figures/ch05_count_good_nodes.svg" alt="Count Good Nodes In Binary Tree diagram"/>
</figure>

## Intuition: Propagating the Path Maximum Top-Down

Walk down the example tree `[3, 1, 4, 3, null, 1, 5]` while carrying a single integer recording the largest value seen so far along the current root-to-node path. Starting at root `3`, no ancestor precedes it, so `3` is good and passes `3` downward. Moving left to `1`, `1 < 3` holds, so `1` is not good and still passes `3` downward; its child `3` satisfies `3 >= 3`, making that `3` good. On the right side, `4 >= 3` makes `4` good and raises the running maximum to `4`; its left child `1` fails (`1 < 4`), while its right child `5` passes (`5 >= 4`), yielding `4` good nodes (`3`, `3`, `4`, `5`).

**Why the baseline fails.** Recording the explicit root-to-node ancestor list and rescanning every ancestor to verify goodness takes $O(d)$ work for a node at depth $d$ (counting ancestors from the root). On a skewed tree of $n$ nodes and height $n$, total work sums to $\sum_{d=1}^{n} d = \Theta(n^2)$ time because shared root-to-parent prefixes are re-evaluated at every descendant.

**Mathematical invariant.** For any node $x$ in the tree, let $P(x)$ denote the set of nodes on the path from the root to $x$, and let $u$ represent an arbitrary node in $P(x)$. Node $x$ is good if and only if no ancestor along $P(x)$ exceeds $x.\text{val}$:

$$
\forall u \in P(x),\; u.\text{val} \le x.\text{val} \iff \max_{u \in P(x)} u.\text{val} \le x.\text{val}
$$

In the algorithm, this equivalence replaces an $O(d)$ ancestor scan with a single integer comparison `node.val >= maxSoFar` at each recursive call.

Because the maximum operator is associative and incremental ($\max(S \cup \{x\}) = \max(\max(S), x)$ for any prefix set $S$ and new value $x$), a single integer `maxSoFar` summarizes the entire ancestor path without loss of information. A node is good if and only if its value is at least `maxSoFar`:

```kotlin
fun dfs(node: TreeNode?, maxSoFar: Int): Int {
    node ?: return 0

    val newMax = maxOf(maxSoFar, node.`val`)
    val good = if (node.`val` >= maxSoFar) 1 else 0

    return good + dfs(node.left, newMax) + dfs(node.right, newMax)
}
// call: dfs(root, Int.MIN_VALUE)
```

**Why `maxSoFar` is sufficient state.** Goodness depends solely on whether the current node is at least as large as the maximum ancestor value, rather than on the full sequence of ancestors. Passing `maxSoFar` downward applies the top-down state propagation pattern, complementing the bottom-up accumulation in [Section 5.4](binary-tree-maximum-path-sum.md).

**Root sentinel.** Initializing `maxSoFar` to `Int.MIN_VALUE` guarantees that `root.val >= Int.MIN_VALUE` holds unconditionally, ensuring the root is counted as good without special-case logic.

<div class="callout keyidea">
<span class="label">Key idea</span>

The running maximum `maxSoFar` is a lossless $O(1)$ summary of the root-to-parent prefix. Propagating `newMax = max(maxSoFar, node.val)` top-down reduces per-node verification from $O(h)$ to $O(1)$ and total time from $O(n^2)$ to $O(n)$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two subtle traps arise at the root and on duplicate values. First, initializing `maxSoFar` to `0` fails on trees containing negative values (for example, `root = [-5, -3]` would misclassify both nodes); `Int.MIN_VALUE` (or `root.val`) is required. Second, the predicate must use non-strict comparison `>=` rather than `>`, because a node equal to the prior path maximum (such as the descendant `3` on path `3 -> 1 -> 3`) is good.

</div>

**Intermediate state progression** on `root = [3, 1, 4, 3, null, 1, 5]`:

| Step | Call `(node, maxSoFar)` | Condition (`val >= maxSoFar`) | Good? | `newMax` Passed Down |
| ---: | :--- | :--- | :--- | ---: |
| 1 | `dfs(3, MIN)` | `3 >= MIN` | Yes (`+1`) | `3` |
| 2 | `dfs(1, 3)` | `1 >= 3` | No (`+0`) | `3` |
| 3 | `dfs(3, 3)` | `3 >= 3` | Yes (`+1`) | `3` |
| 4 | `dfs(4, 3)` | `4 >= 3` | Yes (`+1`) | `4` |
| 5 | `dfs(1, 4)` | `1 >= 4` | No (`+0`) | `4` |
| 6 | `dfs(5, 4)` | `5 >= 4` | Yes (`+1`) | `5` |

## Approach 1: Explicit Path Enumeration

Recording the full root-to-node path for each node and scanning it to test goodness is correct, but requires $O(n \cdot h)$ time and redundant work on shared prefixes.

## Approach 2: Top-Down DFS with Running Maximum (Optimal)

```kotlin
class CountGoodNodeInBInaryTree {
    /**
     * @param root tree root
     * @return     number of good nodes
     */
    fun goodNodes(root: TreeNode?): Int {
        return dfs(root, Int.MIN_VALUE)
    }

    private fun dfs(node: TreeNode?, maxSoFar: Int): Int {
        node ?: return 0

        val newMax = maxOf(maxSoFar, node.`val`)
        val good = if (node.`val` >= maxSoFar) 1 else 0

        return good + dfs(node.left, newMax) + dfs(node.right, newMax)
    }
}
```

```java
public class CountGoodNodesInBinaryTree {
    /**
     * @param root tree root
     * @return     number of good nodes
     */
    public int goodNodes(TreeNode root) {
        return dfs(root, Integer.MIN_VALUE);
    }

    private int dfs(TreeNode node, int maxSoFar) {
        if (node == null) return 0;

        int newMax = Math.max(maxSoFar, node.val);
        int good = node.val >= maxSoFar ? 1 : 0;

        return good + dfs(node.left, newMax) + dfs(node.right, newMax);
    }
}
```

```cpp
#include <algorithm>
#include <climits>

class CountGoodNodesInBinaryTree {
    int dfs(TreeNode* node, int maxSoFar) {
        if (!node) return 0;

        int newMax = std::max(maxSoFar, node->val);
        int good = node->val >= maxSoFar ? 1 : 0;

        return good + dfs(node->left, newMax) + dfs(node->right, newMax);
    }

public:
    /**
     * @param root tree root
     * @return     number of good nodes
     */
    int goodNodes(TreeNode* root) {
        return dfs(root, INT_MIN);
    }
};
```

```python
def good_nodes(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     number of good nodes
    """
    def dfs(node, max_so_far):
        if not node:
            return 0
        new_max = max(max_so_far, node.val)
        good = 1 if node.val >= max_so_far else 0
        return good + dfs(node.left, new_max) + dfs(node.right, new_max)

    return dfs(root, float("-inf"))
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
    pub fn good_nodes(&self, root: Option<NodeIndex>) -> i32 {
        self.dfs(root, i32::MIN)
    }

    fn dfs(&self, node: Option<NodeIndex>, max_so_far: i32) -> i32 {
        let Some(idx) = node else {
            return 0;
        };

        let n = &self.nodes[idx];
        let new_max = max_so_far.max(n.val);
        let good = i32::from(n.val >= max_so_far);

        good + self.dfs(n.left, new_max) + self.dfs(n.right, new_max)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     number of good nodes
    pub fn good_nodes(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, max_so_far: i32) -> i32 {
            let Some(rc) = node else {
                return 0;
            };

            let n = rc.borrow();
            let new_max = max_so_far.max(n.val);
            let good = i32::from(n.val >= max_so_far);

            good + dfs(&n.left, new_max) + dfs(&n.right, new_max)
        }

        dfs(&root, i32::MIN)
    }
}
```

## Reading the Code

```kotlin
private fun dfs(node: TreeNode?, maxSoFar: Int): Int {
    node ?: return 0
    val newMax = maxOf(maxSoFar, node.`val`)
    val good = if (node.`val` >= maxSoFar) 1 else 0
    return good + dfs(node.left, newMax) + dfs(node.right, newMax)
}
```

The parameter `maxSoFar` records the largest value observed along the path from the root to the parent of `node`. Each line enforces one step of the invariant:

- **`node ?: return 0`:** a null child contributes `0` good nodes.
- **`newMax = maxOf(maxSoFar, node.val)`:** updates the running maximum before descending so both subtrees compare their nodes against the maximum that includes the current node.
- **`good = if (node.val >= maxSoFar) 1 else 0`:** evaluates the current node against the prior path maximum. Using `>=` counts ties as good.
- **`good + dfs(node.left, newMax) + dfs(node.right, newMax)`:** sums the indicator for the current node with the counts returned by both subtrees.

On `[3,1,4,3,null,1,5]`: root `3` is good (maximum becomes `3`); left child `1` is not good (`1 < 3`, maximum stays `3`), while its child `3` is good (`3 >= 3`); right child `4` is good (maximum becomes `4`), its left child `1` is not good (`1 < 4`), and its right child `5` is good (`5 >= 4`). The total is `4` good nodes (`3`, `3`, `4`, `5`).

## Dry Run

**Input:** `root = [3,1,4,3,null,1,5]`.

```
dfs(3, MIN): val 3 >= MIN -> good.  newMax=3.  1 + left + right
  dfs(1, 3): 1 >= 3? no.  newMax=3.  0 + dfs(3, 3)
    dfs(3, 3): 3 >= 3 -> good.  -> 1
  dfs(4, 3): 4 >= 3 -> good.  newMax=4.  1 + dfs(1, 4) + dfs(5, 4)
    dfs(1, 4): 1 >= 4? no.  newMax=4.  -> 0
    dfs(5, 4): 5 >= 4 -> good.  -> 1

Total: 1 + (0 + 1) + (1 + 0 + 1) = 4
```

The running maximum captures the exact path condition in $O(1)$ space per call: node `3` (left grandchild) is good because the path `3 -> 1 -> 3` has prior maximum `3`, and equality satisfies the threshold. Node `1` under `4` fails because the prior maximum is `4`.

## Complexity

**Time.** Let $n$ denote the number of nodes in the tree. Each node is visited once:

$$
T(n) = O(n)
$$

Each recursive call performs one maximum update and one threshold comparison in $O(1)$ time before descending into its two children.

**Space.** Let $h$ denote the height of the tree (ranging from $\log n$ for a balanced tree to $n$ for a skewed chain). The recursion stack depth equals $h$:

$$
S(n) = O(h)
$$

Each active frame on the recursion stack stores only the node reference and the running integer `maxSoFar`.

## Variants and Follow-Ups

- **Binary Tree Maximum Path Sum** ([Section 5.4](binary-tree-maximum-path-sum.md)): uses bottom-up post-order aggregation rather than top-down path state.
- **Path Sum III** ([Section 5.9](path-sum-iii.md)): propagates prefix sums down the tree with a frequency map to count target-sum paths.
- **Sufficiency of `maxSoFar`:** goodness is a threshold property over the root-to-node prefix. Because $\forall u \text{ on path}, u.\text{val} \le x.\text{val} \iff \max_{u \text{ on path}} u.\text{val} \le x.\text{val}$, a single running maximum is a lossless summary of the path.
