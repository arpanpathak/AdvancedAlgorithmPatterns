# 5.9 Path Sum III

> **Source:** [`src/main/kotlin/tree/PathSumIII.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/PathSumIII.kt)
> **Pattern:** prefix sums on a tree · **Core page**

## The Problem

Given the root of a binary tree and an integer `targetSum`, return the number of **downward paths** (directed from parent to child, starting and ending at any nodes) whose node values sum to `targetSum`.

- Constraints: $0 \le n \le 1000$; node values and `targetSum` fit in 32-bit signed integers (use 64-bit integers for running prefix sums to avoid overflow).

## Examples

```
Example 1:
Input:  root = [10, 5, -3, 3, 2, null, 11, 3, -2, null, 1], targetSum = 8
Output: 3
Explanation:
- Three downward paths sum to 8:
  1. 5 -> 3          (5 + 3 = 8)
  2. 5 -> 2 -> 1     (5 + 2 + 1 = 8)
  3. -3 -> 11        (-3 + 11 = 8)
- No other downward path sums to 8, so the count is 3.

Example 2:
Input:  root = [1, -2, -3], targetSum = -1
Output: 1
Explanation:
- All downward paths and their sums: [1] = 1, [1, -2] = -1, [-2] = -2, [1, -3] = -2, [-3] = -3.
- Only the path 1 -> -2 sums to -1, giving 1.
```

<figure>
<img src="../figures/ch05_path_sum_iii.svg" alt="Path Sum III diagram"/>
</figure>

## Intuition: Prefix-Sum Difference Along the Active Root-to-Node Branch

Trace the downward branch `10 -> 5 -> 3` in the example tree with `targetSum = 8`. As the traversal descends from the root, the cumulative sums are `10` at node `10`, `15` at node `5`, and `18` at node `3`. At node `3`, subtracting `targetSum` from the running sum gives `18 - 8 = 10`. Because ancestor `10` on this active branch already recorded a running sum of `10`, the downward segment immediately below it (`5 -> 3`) must sum to `18 - 10 = 8`. The same lookup at node `1` along `10 -> 5 -> 2 -> 1` (running sum `18`, looking up `10`) counts `5 -> 2 -> 1`, and at node `11` along `10 -> -3 -> 11` (running sum `18`, looking up `10`) counts `-3 -> 11`.

The brute-force baseline launches a secondary downward DFS from every node $u$ to count all paths starting at $u$ whose values sum to `targetSum`. On a skewed tree of $n$ nodes, a node at depth $d$ (with the root at depth `0`) is visited by all $d + 1$ of its ancestors. Summing the ancestor visits over node positions $i = 1, \dots, n$ yields:

$$
\sum_{i=1}^{n} i = \Theta(n^2)
$$

Physically, the quadratic work comes from re-traversing the same lower path segments from every ancestor above them. Because node values can be negative or zero, running path sums are non-monotonic along a branch, so early termination when the running sum exceeds `targetSum` is invalid.

Let $P(u)$ denote the cumulative sum of node values from the root to node $u$, with the empty prefix before the root defined as $P(\text{parent}(\text{root})) = 0$. For any downward path from `start` to `node`, the path sum equals the difference of two prefix sums:

$$
\text{sum}(\text{start} \to \text{node}) = P(\text{node}) - P(\text{parent}(\text{start}))
$$

In the algorithm, counting valid downward paths ending at `node` reduces to querying `prefixCount[newSum - targetSum]` for the number of strict ancestors on the active root-to-node branch whose prefix sum equals $P(\text{node}) - \text{targetSum}$. This is the same prefix-sum hash map technique used for 1-D arrays in [10.8](../ch10-hash-tables/subarray-sum-equals-k.md), adapted to a tree via DFS state carry and restore:

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain a hash map `prefixCount` containing the exact multiset of prefix sums along the active root-to-node branch, seeded with `{0: 1}` for the empty prefix. At each node with running sum `newSum`, add `prefixCount[newSum - targetSum]` to the answer, increment `prefixCount[newSum]` before recursing into children, and decrement `prefixCount[newSum]` upon exit to keep sibling branches isolated.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Three edge cases require strict discipline: (1) Querying `prefixCount[newSum - targetSum]` must happen before incrementing `prefixCount[newSum]`; when `targetSum == 0`, incrementing first would match `newSum` against itself and count an invalid empty path. (2) Omitting the initial seed `prefixCount[0] = 1` misses every valid path that starts at the root. (3) With up to $1000$ nodes carrying values up to $\pm 10^9$, running prefix sums can reach $\pm 10^{12}$ and overflow 32-bit signed integers, so 64-bit arithmetic (`Long` / `i64`) is required.

</div>

```
dfs(node, currentSum):
    newSum = currentSum + node.val
    count += prefixCount[newSum - target]     # paths ending here with sum == target
    prefixCount[newSum]++                     # expose this prefix to descendants
    count += dfs(left) + dfs(right)
    prefixCount[newSum]--                     # restore: siblings must not see this branch
    return count
```

**Why carry and restore is required:** A valid path must lie along a single root-to-node branch rather than crossing between sibling subtrees. Incrementing `prefixCount[newSum]` before descending and decrementing it upon returning ensures that the map contains only prefixes from strict ancestors of the current node, applying the backtracking restore contract from [12.0](../ch12-backtracking/pattern-primer.md) to a frequency map.

**Why `prefixCount[0] = 1` is seeded initially:** A valid path starting at the root has an empty prefix of sum `0` preceding it. Seeding `0 -> 1` ensures that any root-to-node path with `newSum == targetSum` is counted.

**Why 64-bit arithmetic is required:** Node values can be large in magnitude (positive or negative), so the running sum along a deep path can overflow a 32-bit signed integer.

For `root = [10,5,-3,3,2,null,11,3,-2,null,1]` and `targetSum = 8`, the active prefix map evolves across the DFS as follows:

| Step | Visit Node | `newSum` | Lookup `newSum - 8` | Matches Added | Active Non-Zero `prefixCount` (After Push) |
| --- | --- | --- | --- | --- | --- |
| 1 | `10` | `10` | `2` | `0` | `{0:1, 10:1}` |
| 2 | `5` | `15` | `7` | `0` | `{0:1, 10:1, 15:1}` |
| 3 | `3` (left of `5`) | `18` | `10` | `1` (`5 -> 3`) | `{0:1, 10:1, 15:1, 18:1}` |
| 4 | `3` (left of `3`) | `21` | `13` | `0` | `{0:1, 10:1, 15:1, 18:1, 21:1}` (then pop `21`) |
| 5 | `-2` (right of `3`) | `19` | `11` | `0` | `{0:1, 10:1, 15:1, 18:1, 19:1}` (then pop `19`, `18`) |
| 6 | `2` (right of `5`) | `17` | `9` | `0` | `{0:1, 10:1, 15:1, 17:1}` |
| 7 | `1` (right of `2`) | `18` | `10` | `1` (`5 -> 2 -> 1`) | `{0:1, 10:1, 15:1, 17:1, 18:1}` (then pop `18`, `17`, `15`) |
| 8 | `-3` (right of `10`) | `7` | `-1` | `0` | `{0:1, 10:1, 7:1}` |
| 9 | `11` (right of `-3`) | `18` | `10` | `1` (`-3 -> 11`) | `{0:1, 10:1, 7:1, 18:1}` (then pop `18`, `7`, `10`) |

## Approach 1: Nested DFS From Every Node ($O(n^2)$)

For every node in the tree, launch a secondary DFS to count all downward paths starting at that node with sum `targetSum`. This is straightforward to write, but runs in $O(n^2)$ time on skewed trees.

## Approach 2: DFS With Prefix-Sum Frequency Map (Optimal)

```kotlin
class PathSumIII {
    /**
     * @param root      tree root
     * @param targetSum target path sum
     * @return          number of downward paths summing to targetSum
     */
    fun pathSum(root: TreeNode?, targetSum: Int): Int {
        // Prefix sums seen on the current root-to-node branch, and their counts
        val prefixSumCount = HashMap<Long, Int>()
        prefixSumCount[0L] = 1                        // the empty prefix: paths starting at the root

        fun dfs(node: TreeNode?, currentSum: Long): Int {
            if (node == null) return 0

            val newSum = currentSum + node.`val`
            // Paths ending at this node with sum == target
            var pathCount = prefixSumCount.getOrDefault(newSum - targetSum.toLong(), 0)

            // This prefix becomes available to descendants
            prefixSumCount[newSum] = prefixSumCount.getOrDefault(newSum, 0) + 1

            pathCount += dfs(node.left, newSum) + dfs(node.right, newSum)

            // Undo: siblings must not see this branch's prefixes
            prefixSumCount[newSum] = prefixSumCount[newSum]!! - 1
            return pathCount
        }
        return dfs(root, 0L)
    }
}
```

```java
import java.util.*;

public class PathSumIII {
    /**
     * @param root      tree root
     * @param targetSum target path sum
     * @return          number of downward paths summing to targetSum
     */
    public int pathSum(TreeNode root, int targetSum) {
        Map<Long, Integer> prefix = new HashMap<>();
        prefix.put(0L, 1);                             // empty prefix

        return dfs(root, 0L, targetSum, prefix);
    }

    private int dfs(TreeNode node, long sum, int target, Map<Long, Integer> prefix) {
        if (node == null) return 0;

        sum += node.val;
        int count = prefix.getOrDefault(sum - target, 0);   // paths ending here with sum == target

        prefix.merge(sum, 1, Integer::sum);                // expose to descendants
        count += dfs(node.left, sum, target, prefix) + dfs(node.right, sum, target, prefix);
        prefix.merge(sum, -1, Integer::sum);               // restore for siblings
        return count;
    }
}
```

```cpp
#include <unordered_map>

class PathSumIII {
    int dfs(TreeNode* node, long sum, int target, std::unordered_map<long, int>& prefix) {
        if (!node) return 0;

        sum += node->val;
        int count = prefix[sum - target];                  // paths ending here with sum == target

        prefix[sum]++;
        count += dfs(node->left, sum, target, prefix) + dfs(node->right, sum, target, prefix);
        prefix[sum]--;                                     // restore for siblings
        return count;
    }

public:
    /**
     * @param root      tree root
     * @param targetSum target path sum
     * @return          number of downward paths summing to targetSum
     */
    int pathSum(TreeNode* root, int targetSum) {
        std::unordered_map<long, int> prefix{{0L, 1}};     // empty prefix
        return dfs(root, 0L, targetSum, prefix);
    }
};
```

```python
def path_sum(root: Optional["TreeNode"], target_sum: int) -> int:
    """
    @param root:       tree root
    @param target_sum: target path sum
    @return:           number of downward paths summing to target_sum
    """
    prefix = {0: 1}                        # empty prefix

    def dfs(node, cur: int) -> int:
        if node is None:
            return 0
        cur += node.val
        count = prefix.get(cur - target_sum, 0)   # paths ending here with sum == target
        prefix[cur] = prefix.get(cur, 0) + 1      # expose to descendants
        count += dfs(node.left, cur) + dfs(node.right, cur)
        prefix[cur] -= 1                          # restore for siblings
        return count

    return dfs(root, 0)
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;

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
    fn path_sum(&self, root: Option<NodeIndex>, target_sum: i32) -> i32 {
        let mut prefix = HashMap::from([(0_i64, 1_i32)]);
        self.dfs(root, 0, target_sum as i64, &mut prefix)
    }

    fn dfs(
        &self,
        node: Option<NodeIndex>,
        current_sum: i64,
        target: i64,
        prefix: &mut HashMap<i64, i32>,
    ) -> i32 {
        let Some(idx) = node else { return 0; };
        let current = &self.nodes[idx];

        let next_sum = current_sum + current.val as i64;
        let mut count = *prefix.get(&(next_sum - target)).unwrap_or(&0);

        *prefix.entry(next_sum).or_insert(0) += 1;
        count += self.dfs(current.left, next_sum, target, prefix);
        count += self.dfs(current.right, next_sum, target, prefix);
        if let Some(entry) = prefix.get_mut(&next_sum) {
            *entry -= 1;
        }

        count
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

impl Solution {
    /// @param root       tree root
    /// @param target_sum target path sum
    /// @return           number of downward paths summing to target_sum
    pub fn path_sum(root: Option<Rc<RefCell<TreeNode>>>, target_sum: i32) -> i32 {
        fn dfs(
            node: Option<Rc<RefCell<TreeNode>>>,
            cur: i64,
            target: i64,
            prefix: &mut HashMap<i64, i32>,
        ) -> i32 {
            let Some(n) = node else { return 0; };
            let n = n.borrow();

            let cur = cur + n.val as i64;
            let mut count = *prefix.get(&(cur - target)).unwrap_or(&0);

            *prefix.entry(cur).or_insert(0) += 1;
            count += dfs(n.left.clone(), cur, target, prefix);
            count += dfs(n.right.clone(), cur, target, prefix);
            if let Some(entry) = prefix.get_mut(&cur) {
                *entry -= 1;
            }

            count
        }

        let mut prefix = HashMap::from([(0_i64, 1_i32)]);
        dfs(root, 0, target_sum as i64, &mut prefix)
    }
}
```

## Dry Run

**Input:** `root = [10,5,-3,3,2,null,11,3,-2,null,1]`, `targetSum = 8`. Pre-order DFS with carry and restore:

```
prefix = {0:1}, cur = 0
10: cur=10, count += prefix[2]=0,  prefix={0:1, 10:1}
  5: cur=15, count += prefix[7]=0, prefix={0:1, 10:1, 15:1}
    3: cur=18, count += prefix[10]=1 -> count=1, prefix[18]=1   (path 5 -> 3)
      3: cur=21, count += prefix[13]=0, prefix[21]=1
     -2: cur=19, count += prefix[11]=0, prefix[19]=1
      restore 21, 19, 18
    2: cur=17, count += prefix[9]=0, prefix[17]=1
      1: cur=18, count += prefix[10]=1 -> count=2               (path 5 -> 2 -> 1)
      restore 18, 17
    restore 15
 -3: cur=7, count += prefix[-1]=0, prefix[7]=1
    11: cur=18, count += prefix[10]=1 -> count=3                (path -3 -> 11)
    restore 18, 7
restore 10

Output: 3
```

At every step, the map holds the exact multiset of prefix sums along the active root-to-node branch. When visiting `1` under `5 -> 2`, `prefix[10]` remains active so `5 -> 2 -> 1` is counted once; after leaving the left subtree of `10`, decrementing `prefix[15]` prevents the `-3` branch from combining with prefixes from the `5` branch.

## Complexity

**Time.** For a tree of $n$ nodes, each node is visited once with $O(1)$ expected hash-map operations:

$$
T(n) = O(n)
$$

Each recursive call performs one lookup for `newSum - targetSum`, one increment of `prefixCount[newSum]` before descending, and one decrement upon returning.

**Space.** The prefix-sum map and recursion stack are bounded by the tree height $h$ (up to $n$ on a skewed tree):

$$
S(n) = O(n)
$$

Along the deepest active root-to-node branch, at most $h$ stack frames and $h + 1$ active prefix sums reside in memory simultaneously.

## Variants and Follow-Ups

- **Path Sum / Path Sum II** (`tree/PathSum.kt`, `tree/PathSum_II.kt`): paths are fixed to start at the root and end at a leaf, requiring a boolean check or path enumeration without a prefix map.
- **Subarray Sum Equals K** ([10.8](../ch10-hash-tables/subarray-sum-equals-k.md)): the 1-D array counterpart of this prefix-sum counting algorithm.
- **Longest Path With Different Adjacent Characters** (`tree/LongestPathWithDifferentAdjacentCharacters.kt`): applies depth-first branch state tracking on a general tree.
- **Follow-up question:** "Why is the carry-and-restore step necessary instead of maintaining a single global map?" Valid paths must lie on a single root-to-node branch; a global map without rollback would match prefixes from previously visited sibling branches and count invalid cross-branch pairs. Incrementing before recursion and decrementing upon return preserves the invariant that the map reflects only current ancestors.
