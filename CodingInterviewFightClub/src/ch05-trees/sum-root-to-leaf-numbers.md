# 5.18 Sum Root To Leaf Numbers

> **Source:** [`src/main/kotlin/tree/SumRootToLeafNumbers.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/SumRootToLeafNumbers.kt)
> **Pattern:** Top-down state-carrying DFS · **Core page**

## The Problem

Given the root of a binary tree in which every node holds a single decimal digit from `0` to `9`, each root-to-leaf path represents a base-10 integer formed by concatenating the digits along the path. Compute the total sum of all root-to-leaf numbers.

- Constraints: $n \le 1000$; node values are digits in $[0, 9]$.

## Examples

```
Example 1:
Input:  root = [1, 2, 3]
Output: 25
Explanation:
- Root-to-leaf path 1 -> 2 forms the number 12.
- Root-to-leaf path 1 -> 3 forms the number 13.
- Total sum = 12 + 13 = 25.

Example 2:
Input:  root = [4, 9, 0, 5, 1]
Output: 1026
Explanation:
- Root-to-leaf paths are 4 -> 9 -> 5 (495), 4 -> 9 -> 1 (491), and 4 -> 0 (40).
- Total sum = 495 + 491 + 40 = 1026.
```

<figure>
<img src="../figures/ch05_sum_root_to_leaf_numbers.svg" alt="Sum Root To Leaf Numbers diagram"/>
</figure>

## Intuition: Carry the Running Number Downward

Trace `root = [4,9,0,5,1]` from top to bottom. Starting at the root `4`, the running prefix is `4`. Stepping down to child `9` shifts the existing prefix one decimal place to the left and appends `9`, yielding `4 * 10 + 9 = 49`. From `9`, stepping to leaf `5` completes `49 * 10 + 5 = 495` and stepping to leaf `1` completes `49 * 10 + 1 = 491`. Returning to `4` and stepping right to leaf `0` completes `4 * 10 + 0 = 40`. Summing the three completed leaves produces `495 + 491 + 40 = 1026`.

By contrast, a straightforward baseline collects every root-to-leaf path as a string or digit list and parses each path into a base-10 integer upon reaching a leaf. On a tree with $n$ nodes and height $h$, that approach allocates $O(h)$ storage per leaf and performs $O(n \cdot h)$ total character copying and parsing work (up to $O(n^2)$ on a broom-shaped tree where a long chain feeds many leaves). Conversely, a purely bottom-up recurrence cannot combine child sums directly, because leaves at different depths within the same subtree contribute distinct powers of $10$ to their ancestor digits.

Carrying the running base-10 prefix downward via `parentNumber * 10 + node.val` resolves both issues. This is a top-down state-carrying depth-first search related to the path-traversal family introduced in [5.4](binary-tree-maximum-path-sum.md):

<div class="callout keyidea">
<span class="label">Key idea</span>

Let $u$ be a node at depth $k$ whose root-to-node path carries digits $d_0, d_1, \dots, d_k$, and let $P(u)$ denote the base-10 integer formed by that digit sequence (with $P(\text{null}) = 0$). By Horner's rule, $P(u)$ obeys the top-down recurrence $P(u) = 10 \cdot P(\text{parent}(u)) + d_k$. Mechanically, each recursive call passes `newSum = sumSoFar * 10 + node.val` as a single integer parameter to its children, evaluating every root-to-leaf number in $O(1)$ arithmetic time per node with no heap allocations and banking the value into `sum` once a leaf is reached.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Accumulation must occur strictly when `node.left == null && node.right == null`. Adding `sumSoFar` upon hitting a `null` child instead would produce two errors: an internal node with a single child would erroneously emit its incomplete prefix through its absent child branch, and every true leaf would be counted twice (once for each `null` pointer). For a single-node tree `[0]`, the root satisfies the leaf predicate and returns `0`.

</div>

The table below traces the top-down state progression on `root = [4,9,0,5,1]`:

| Step | Call `dfs(node, sumSoFar)` | `newSum = sumSoFar * 10 + val` | Node Type | Running `sum` |
|---|---|---|---|---|
| 1 | `dfs(4, 0)` | `0 * 10 + 4 = 4` | Internal | `0` |
| 2 | `dfs(9, 4)` | `4 * 10 + 9 = 49` | Internal | `0` |
| 3 | `dfs(5, 49)` | `49 * 10 + 5 = 495` | Leaf | `495` |
| 4 | `dfs(1, 49)` | `49 * 10 + 1 = 491` | Leaf | `986` |
| 5 | `dfs(0, 4)` | `4 * 10 + 0 = 40` | Leaf | `1026` |

```kotlin
fun dfs(node: TreeNode?, sumSoFar: Int) {
    if (node == null) return
    val newSum = sumSoFar * 10 + node.`val`

    when {
        node.left == null && node.right == null -> sum += newSum   // a leaf: bank it
        else -> { dfs(node.left, newSum); dfs(node.right, newSum) }
    }
}
```

The explicit leaf test (`node.left == null && node.right == null`) ensures that only complete root-to-leaf paths contribute to the total. Internal nodes propagate the running prefix downward without adding to the accumulator.

## Approach 1: Collect Path Strings Then Parse ($O(n \cdot h)$)

Concatenating digits into strings for every root-to-leaf path, parsing each string into an integer, and summing the results is correct, but allocates $O(h)$ string storage per leaf and incurs unnecessary string-manipulation overhead.

## Approach 2: Carry-Down DFS (Optimal)

```kotlin
class SumRootToLeafNumbers {
    /**
     * @param root tree root
     * @return     sum of all root-to-leaf numbers
     */
    fun sumNumbers(root: TreeNode?): Int {
        var sum = 0

        fun dfs(node: TreeNode?, sumSoFar: Int) {
            if (node == null) return
            val newSum = sumSoFar * 10 + node.`val`

            when {
                node.left == null && node.right == null -> sum += newSum
                else -> {
                    dfs(node.left, newSum)
                    dfs(node.right, newSum)
                }
            }
        }

        dfs(root, 0)
        return sum
    }
}
```

```java
public class SumRootToLeafNumbers {
    private int sum = 0;

    private void dfs(TreeNode node, int soFar) {
        if (node == null) return;
        int next = soFar * 10 + node.val;

        if (node.left == null && node.right == null) sum += next;
        else {
            dfs(node.left, next);
            dfs(node.right, next);
        }
    }

    /**
     * @param root tree root
     * @return     sum of all root-to-leaf numbers
     */
    public int sumNumbers(TreeNode root) {
        sum = 0;
        dfs(root, 0);
        return sum;
    }
}
```

```cpp
class SumRootToLeafNumbers {
    int sum = 0;

    void dfs(TreeNode* node, int soFar) {
        if (!node) return;
        int next = soFar * 10 + node->val;

        if (!node->left && !node->right) sum += next;
        else {
            dfs(node->left, next);
            dfs(node->right, next);
        }
    }

public:
    /**
     * @param root tree root
     * @return     sum of all root-to-leaf numbers
     */
    int sumNumbers(TreeNode* root) {
        sum = 0;
        dfs(root, 0);
        return sum;
    }
};
```

```python
def sum_numbers(root: Optional["TreeNode"]) -> int:
    """
    @param root: tree root
    @return:     sum of all root-to-leaf numbers
    """
    total = 0

    def dfs(node, so_far):
        nonlocal total
        if not node:
            return
        nxt = so_far * 10 + node.val

        if not node.left and not node.right:
            total += nxt
        else:
            dfs(node.left, nxt)
            dfs(node.right, nxt)

    dfs(root, 0)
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
    pub fn sum_numbers(&self, root: Option<NodeIndex>) -> i32 {
        self.dfs(root, 0)
    }

    fn dfs(&self, node: Option<NodeIndex>, so_far: i32) -> i32 {
        let Some(idx) = node else {
            return 0;
        };

        let n = &self.nodes[idx];
        let next = so_far * 10 + n.val;

        if n.left.is_none() && n.right.is_none() {
            return next;
        }
        self.dfs(n.left, next) + self.dfs(n.right, next)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     sum of all root-to-leaf numbers
    pub fn sum_numbers(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, so_far: i32) -> i32 {
            let Some(n) = node.as_ref() else {
                return 0;
            };
            let borrowed = n.borrow();
            let next = so_far * 10 + borrowed.val;

            if borrowed.left.is_none() && borrowed.right.is_none() {
                return next;
            }
            dfs(&borrowed.left, next) + dfs(&borrowed.right, next)
        }

        dfs(&root, 0)
    }
}
```

## Dry Run

**Input:** `root = [4,9,0,5,1]`.

```
dfs(4, 0): next = 4.   internal -> dfs(9, 4), dfs(0, 4)
dfs(9, 4): next = 49.  internal -> dfs(5, 49), dfs(1, 49)
  dfs(5, 49): next = 495. leaf -> sum += 495
  dfs(1, 49): next = 491. leaf -> sum += 491
dfs(0, 4): next = 40.  leaf -> sum += 40

Output: 495 + 491 + 40 = 1026
```

## Complexity

**Time.** Let $n$ be the number of nodes in the tree. Each node is visited once with constant arithmetic work:

$$
T(n) = O(n)
$$

Every recursive frame executes one multiplication, one addition, and at most one addition to `sum` when the node is a leaf.

**Space.** Let $h$ be the height of the tree. Auxiliary space is determined solely by the recursion stack depth:

$$
S(n) = O(h)
$$

No path strings or digit buffers are allocated on the heap, so space is $O(\log n)$ for balanced trees and $O(n)$ for skewed chains.

## Variants and Follow-Ups

- **Path Sum III** ([5.9](path-sum-iii.md)): applies the same top-down prefix-carrying structure to additive path sums rather than base-10 concatenation.
- **Binary Tree Maximum Path Sum** ([5.4](binary-tree-maximum-path-sum.md)): extends path aggregation to arbitrary node-to-node paths using postorder return values.
- **Interview follow-up:** *Why compute `so_far * 10 + val` instead of building strings?* Maintaining the prefix arithmetically performs $O(1)$ work per node with zero heap allocations. Checking for leaves before accumulating guarantees that partial prefixes at internal nodes are never double-counted.
