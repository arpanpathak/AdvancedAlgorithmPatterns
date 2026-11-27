# Closest Binary Search Tree Value

> **Source:** [`src/main/kotlin/tree/bst/ClosestBinarySearchTreeValue.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/ClosestBinarySearchTreeValue.kt)
> **Pattern:** iterative BST binary search with tie-breaking distance update · **Core page**

## The Problem

Given the `root` of a Binary Search Tree (BST) and a floating-point `target` value, return the node value in the BST that is **closest** to `target`. If two values are equidistant from `target`, return the **smaller** value.

- Constraints: $1 \le n \le 10^4$, where $n$ is the number of nodes; $0 \le \text{node.val} \le 10^9$; $-10^9 \le \text{target} \le 10^9$.

## Examples

```
Example 1:
Input:  root = [4, 2, 5, 1, 3], target = 3.714286
Output: 4
Explanation:
- Distances along search path: |4 - 3.714| = 0.286, |2 - 3.714| = 1.714, |3 - 3.714| = 0.714.
- Minimum distance is achieved at node 4.

Example 2:
Input:  root = [4, 2, 5, 1, 3], target = 3.5
Output: 3
Explanation:
- Both 3 and 4 have distance 0.5 from 3.5; tie-breaking selects the smaller value, 3.
```

<figure>
<img src="../figures/ch05_closest_binary_search_tree_value.svg" alt="Closest Binary Search Tree Value diagram"/>
</figure>

## Intuition

Consider `root = [4, 2, 5, 1, 3]` and `target = 3.714286`. Starting at root `4`, record `closest = 4` (distance `0.286`). Because `target < 4`, every node in the right subtree (`5` and any larger keys) lies strictly farther away from `target` than `4` does, so the entire right subtree can be discarded immediately. Stepping left to `2` (distance `1.714`) keeps `closest = 4`; because `target > 2`, every node in the left subtree of `2` (`1`) is even farther from `target` than `2`, so the search steps right to `3` (distance `0.714`) and terminates at a null child. Only one root-to-leaf path is ever inspected.

**Why the baseline fails.** Performing a full inorder traversal of the BST to inspect all $n$ nodes ignores the BST ordering invariant and always costs $\Theta(n)$ time and $O(h)$ stack space, even when the tree is balanced ($h = O(\log n)$).

**Formal pruning invariant.** Let $u$ be the current node with key $k = u.\text{val}$, and let $t$ denote `target`:

- If $t < k$, then for every node $w$ in the right subtree of $u$, the BST property guarantees $w.\text{val} > k > t$, hence:
  $$
  |w.\text{val} - t| = w.\text{val} - t > k - t = |k - t|
  $$
  Therefore, no node in the right subtree can beat $k$ (or tie $k$ with a smaller value). Descending to $u.\text{left}$ is strictly lossless.
- Symmetrically, if $t \ge k$, every node $w$ in the left subtree satisfies $w.\text{val} < k \le t$, so:
  $$
  |w.\text{val} - t| = t - w.\text{val} > t - k = |k - t|
  $$
  Descending to $u.\text{right}$ is strictly lossless.

At each visited node $u$, update `closest` whenever $|k - t| < |\text{closest} - t|$ or ($|k - t| = |\text{closest} - t|$ and $k < \text{closest}$). Because each iteration advances one level deeper in the tree, the loop executes at most $h$ iterations with $O(1)$ space.

<div class="callout keyidea">
<span class="label">Key idea</span>

Follow the standard BST search path for `target` iteratively, pruning the opposite subtree at every node because all keys in that subtree are strictly farther from `target` than the current node. Update `closest` at each step in $O(h)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

When `target` sits at the exact midpoint between two integer keys (for example, `target = 3.5` between `3` and `4`), floating-point comparisons must explicitly check both strict improvement (`currDist < bestDist`) and equal-distance tie-breaking (`currDist == bestDist && currentValue < closest`). Furthermore, when `target == currentValue`, the distance is `0.0` and the search can stop immediately.

</div>

**Step-by-step state progression** on `root = [4, 2, 5, 1, 3]`, `target = 3.5`:

| Step | `current.val` | `|val - 3.5|` | `closest` (Before -> After) | Direction (`target < val`?) |
| ---: | ---: | ---: | :--- | :--- |
| 1 | `4` | `0.5` | `4 -> 4` | `3.5 < 4` -> step left to `2` |
| 2 | `2` | `1.5` | `4 -> 4` | `3.5 < 2` is false -> step right to `3` |
| 3 | `3` | `0.5` | `4 -> 3` (tie broken: `3 < 4`) | `3.5 < 3` is false -> step right to `null` |

## Approach 1: Full Inorder Traversal

Collect all node values in sorted order via inorder traversal and scan for the minimum distance to `target`. This visits all $n$ nodes and uses $O(n)$ time and $O(n)$ space, failing to exploit BST pruning.

## Approach 2: Iterative BST Guided Search (Optimal)

```kotlin
import kotlin.math.abs

class ClosestBinarySearchTreeValue {
    fun closestValue(root: TreeNode?, target: Double): Int {
        var closest = root?.`val` ?: 0
        var current = root

        while (current != null) {
            val currentValue = current.`val`

            // Update closest based on the given conditions:
            if (abs(currentValue - target) < abs(closest - target) ||
                (abs(currentValue - target) == abs(closest - target) && currentValue < closest))
                closest = currentValue

            // Move to the left or right subtree based on the target
            current = if (target < currentValue) current.left else current.right
        }

        return closest
    }
}
```

```java
public class ClosestBinarySearchTreeValue {
    public int closestValue(TreeNode root, double target) {
        int closest = root.val;
        TreeNode current = root;

        while (current != null) {
            int val = current.val;
            double currDist = Math.abs(val - target);
            double bestDist = Math.abs(closest - target);

            if (currDist < bestDist || (currDist == bestDist && val < closest)) {
                closest = val;
            }

            current = (target < val) ? current.left : current.right;
        }

        return closest;
    }
}
```

```cpp
#include <cmath>

class ClosestBinarySearchTreeValue {
public:
    int closestValue(TreeNode* root, double target) {
        int closest = root->val;
        TreeNode* current = root;

        while (current != nullptr) {
            int val = current->val;
            double currDist = std::abs(val - target);
            double bestDist = std::abs(closest - target);

            if (currDist < bestDist || (currDist == bestDist && val < closest)) {
                closest = val;
            }

            current = (target < val) ? current->left : current->right;
        }

        return closest;
    }
};
```

```python
from typing import Optional

def closest_value(root: Optional["TreeNode"], target: float) -> int:
    if root is None:
        return 0

    closest = root.val
    current = root

    while current is not None:
        curr_dist = abs(current.val - target)
        best_dist = abs(closest - target)

        if curr_dist < best_dist or (curr_dist == best_dist and current.val < closest):
            closest = current.val

        current = current.left if target < current.val else current.right

    return closest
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
    pub fn closest_value(&self, root: Option<NodeIndex>, target: f64) -> i32 {
        let Some(root_idx) = root else {
            return 0;
        };

        let mut closest = self.nodes[root_idx].val;
        let mut current = Some(root_idx);

        while let Some(idx) = current {
            let node = &self.nodes[idx];
            let curr_dist = (node.val as f64 - target).abs();
            let best_dist = (closest as f64 - target).abs();

            if curr_dist < best_dist || (curr_dist == best_dist && node.val < closest) {
                closest = node.val;
            }

            current = if target < node.val as f64 {
                node.left
            } else {
                node.right
            };
        }

        closest
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    pub fn closest_value(root: Option<Rc<RefCell<TreeNode>>>, target: f64) -> i32 {
        let Some(root_rc) = root else {
            return 0;
        };

        let mut closest = root_rc.borrow().val;
        let mut current = Some(root_rc);

        while let Some(node_rc) = current {
            let (val, next) = {
                let borrowed = node_rc.borrow();
                let next = if target < borrowed.val as f64 {
                    borrowed.left.clone()
                } else {
                    borrowed.right.clone()
                };
                (borrowed.val, next)
            };

            let curr_dist = (val as f64 - target).abs();
            let best_dist = (closest as f64 - target).abs();

            if curr_dist < best_dist || (curr_dist == best_dist && val < closest) {
                closest = val;
            }

            current = next;
        }

        closest
    }
}
```

## Dry Run

**Input:** `root = [4, 2, 5, 1, 3]`, `target = 3.714286`

```
Init: closest = 4, current = 4

Iter 1: current = 4
  |4 - 3.714286| = 0.285714 == best (0.285714), 4 < 4 is false -> closest = 4
  target (3.714286) < 4 -> current = node 2

Iter 2: current = 2
  |2 - 3.714286| = 1.714286 > best (0.285714) -> closest = 4
  target (3.714286) < 2 is false -> current = node 3

Iter 3: current = 3
  |3 - 3.714286| = 0.714286 > best (0.285714) -> closest = 4
  target (3.714286) < 3 is false -> current = null

Loop ends -> return 4
```

## Complexity

**Time.** Let $h$ denote the height of the BST ($h = O(\log n)$ for a balanced BST and $h = O(n)$ for a skewed BST). Each iteration descends one edge down a single root-to-leaf path:

$$
T(n) = O(h)
$$

**Space.** The iterative loop maintains only two scalar variables (`closest` and `current`):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Closest Binary Search Tree Value II ($k$ Closest Values):** maintain two stacks (a predecessor stack stepping backward in inorder and a successor stack stepping forward in inorder) initialized along the search path to `target`, yielding the $k$ closest values in $O(h + k)$ time.
- **Inorder Successor in BST** ([Inorder Successor](inorder-successor.md)): uses the identical $O(h)$ time, $O(1)$ space iterative BST descent, recording candidate ancestors only when stepping left.
- **Range Sum of BST** ([Range Sum Of BST](range-sum-of-bst.md)): extends single-value BST pruning to a closed interval `[low, high]`, skipping subtrees that lie strictly outside the interval.
