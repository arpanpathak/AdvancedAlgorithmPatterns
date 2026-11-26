# 5.28 Unique Binary Search Trees II

> **Source:** [`src/main/kotlin/tree/bst/UniqueBinarySearchTrees_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/UniqueBinarySearchTrees_II.kt)
> **Pattern:** Cartesian tree generation · **Core page**

## The Problem

Given an integer `n`, generate and return all structurally unique binary search trees (BSTs) that store the values `1` through `n`.

- Constraints: $1 \le n \le 8$ (bounded by Catalan growth).

## Examples

```
Input:  n = 3   -> Output: 5 structurally unique BSTs
```

<figure>
<img src="../figures/ch05_unique_binary_search_trees_ii.svg" alt="Unique Binary Search Trees II diagram"/>
</figure>

## Intuition: Materializing the Catalan Recurrence

A brute-force baseline enumerates all $n!$ insertion permutations of $\{1, \dots, n\}$, inserts each permutation into an empty BST, and deduplicates structurally identical trees. That baseline performs $\Omega(n! \cdot n)$ work and generates massive redundancy: for $n = 8$, $8! = 40{,}320$ permutations collapse onto only $C_8 = 1{,}430$ distinct BSTs (for example, `[2, 1, 3]` and `[2, 3, 1]` build the exact same tree), wasting over 96% of all tree constructions.

This problem directly materializes the counting recurrence from [Unique Binary Search Trees (5.27)](unique-binary-search-trees.md). For any contiguous integer interval `[start, end]`, choosing a value `root` partitions the remaining keys into `[start, root - 1]` for the left subtree and `[root + 1, end]` for the right subtree. Taking the Cartesian product of all generated left subtrees and all generated right subtrees produces every valid BST rooted at `root`:

<div class="callout keyidea">
<span class="label">Key idea</span>

Every BST over a contiguous key range $[s, e]$ has a unique root $r \in [s, e]$, which partitions the remaining keys into disjoint intervals $[s, r - 1]$ (left) and $[r + 1, e]$ (right). The set of all structurally unique BSTs over $[s, e]$ is the disjoint union of Cartesian products $\mathcal{T}(s, e) = \bigsqcup_{r=s}^{e} \{\text{Node}(r, L, R) \mid L \in \mathcal{T}(s, r - 1),\; R \in \mathcal{T}(r + 1, e)\}$, generating each unique tree exactly once with no hashing or deduplication.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When `start > end` inside `construct`, the base case must return `listOf(null)` (a list of length 1 containing the empty tree) rather than `emptyList()`. Returning an empty list would cause the nested Cartesian-product loops to execute zero iterations whenever a root has an absent left or right subtree, dropping every skewed tree. At the top level, `generateTrees(0)` returns `emptyList()` to indicate zero output trees. Note also that multiple generated trees share child-subtree object references; this structural sharing is valid for immutable read-only consumption, but mutating one returned tree would alter others sharing that subtree.

</div>

The table below traces the recursive subproblems and Cartesian products for `n = 3`:

| Step | Subproblem `construct(start, end)` | Chosen `root` | `leftTrees` | `rightTrees` | Produced Trees |
|---|---|---|---|---|---|
| 1 | `construct(2, 3)` | `2` | `[null]` | `[3]` | `2(null, 3)` |
| 2 | `construct(2, 3)` | `3` | `[2]` | `[null]` | `3(2, null)` |
| 3 | `construct(1, 2)` | `1` | `[null]` | `[2]` | `1(null, 2)` |
| 4 | `construct(1, 2)` | `2` | `[1]` | `[null]` | `2(1, null)` |
| 5 | `construct(1, 3)` | `1` | `[null]` | `[2(null,3), 3(2,null)]` | `1(null, 2(null,3))`, `1(null, 3(2,null))` |
| 6 | `construct(1, 3)` | `2` | `[1]` | `[3]` | `2(1, 3)` |
| 7 | `construct(1, 3)` | `3` | `[1(null,2), 2(1,null)]` | `[null]` | `3(1(null,2), null)`, `3(2(1,null), null)` |

```kotlin
fun construct(start: Int, end: Int): List<TreeNode?> {
    when {
        start > end -> return listOf(null)
        start == end -> return listOf(TreeNode(start))
    }

    val result = mutableListOf<TreeNode?>()

    for (root in start..end) {
        val leftTrees = construct(start, root - 1)
        val rightTrees = construct(root + 1, end)

        for (left in leftTrees) {
            for (right in rightTrees) {
                val node = TreeNode(root)
                node.left = left
                node.right = right
                result.add(node)
            }
        }
    }
    return result
}
```

Each left subtree structure is independent of each right subtree structure, so pairing every left candidate with every right candidate corresponds directly to the multiplicative term $C_{r-1} \cdot C_{n-r}$ in [5.27](unique-binary-search-trees.md).

## Approach 1: Recursive Interval Generation (Optimal)

```kotlin
class UniqueBinarySearchTrees_II {
    /**
     * @param n node count
     * @return  all BSTs with nodes 1..n
     */
    fun generateTrees(n: Int): List<TreeNode?> {
        if (n == 0) return emptyList()

        fun construct(start: Int, end: Int): List<TreeNode?> {
            when {
                start > end -> return listOf(null)
                start == end -> return listOf(TreeNode(start))
            }

            val result = mutableListOf<TreeNode?>()

            for (root in start..end) {
                val leftTrees = construct(start, root - 1)
                val rightTrees = construct(root + 1, end)

                for (left in leftTrees) {
                    for (right in rightTrees) {
                        val node = TreeNode(root)
                        node.left = left
                        node.right = right
                        result.add(node)
                    }
                }
            }
            return result
        }

        return construct(1, n)
    }
}
```

```java
import java.util.*;

public class UniqueBinarySearchTreesII {
    private List<TreeNode> construct(int start, int end) {
        List<TreeNode> result = new ArrayList<>();

        if (start > end) { result.add(null); return result; }

        for (int root = start; root <= end; root++) {
            for (TreeNode left : construct(start, root - 1)) {
                for (TreeNode right : construct(root + 1, end)) {
                    TreeNode node = new TreeNode(root);
                    node.left = left;
                    node.right = right;
                    result.add(node);
                }
            }
        }
        return result;
    }

    /**
     * @param n node count
     * @return  all BSTs with nodes 1..n
     */
    public List<TreeNode> generateTrees(int n) {
        if (n == 0) return Collections.emptyList();
        return construct(1, n);
    }
}
```

```cpp
#include <vector>

class UniqueBinarySearchTreesII {
    std::vector<TreeNode*> construct(int start, int end) {
        std::vector<TreeNode*> result;

        if (start > end) { result.push_back(nullptr); return result; }

        for (int root = start; root <= end; root++) {
            for (TreeNode* left : construct(start, root - 1)) {
                for (TreeNode* right : construct(root + 1, end)) {
                    TreeNode* node = new TreeNode(root);
                    node->left = left;
                    node->right = right;
                    result.push_back(node);
                }
            }
        }
        return result;
    }

public:
    /**
     * @param n node count
     * @return  all BSTs with nodes 1..n
     */
    std::vector<TreeNode*> generateTrees(int n) {
        if (n == 0) return {};
        return construct(1, n);
    }
};
```

```python
def generate_trees(n: int) -> list[Optional["TreeNode"]]:
    """
    @param n: node count
    @return:  all BSTs with nodes 1..n
    """
    def construct(start: int, end: int) -> list:
        if start > end:
            return [None]

        result = []
        for root in range(start, end + 1):
            for left in construct(start, root - 1):
                for right in construct(root + 1, end):
                    node = TreeNode(root)
                    node.left = left
                    node.right = right
                    result.append(node)

        return result

    return construct(1, n) if n else []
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
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32, left: Option<NodeIndex>, right: Option<NodeIndex>) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, left, right });
        idx
    }

    pub fn generate_trees(&mut self, n: i32) -> Vec<Option<NodeIndex>> {
        if n == 0 {
            return Vec::new();
        }
        self.construct(1, n)
    }

    fn construct(&mut self, start: i32, end: i32) -> Vec<Option<NodeIndex>> {
        if start > end {
            return vec![None];
        }

        let mut result = Vec::new();
        for root in start..=end {
            let left_trees = self.construct(start, root - 1);
            let right_trees = self.construct(root + 1, end);

            for &left in &left_trees {
                for &right in &right_trees {
                    let idx = self.alloc(root, left, right);
                    result.push(Some(idx));
                }
            }
        }
        result
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param n node count
    /// @return  all BSTs with nodes 1..n
    pub fn generate_trees(n: i32) -> Vec<Option<Rc<RefCell<TreeNode>>>> {
        fn construct(start: i32, end: i32) -> Vec<Option<Rc<RefCell<TreeNode>>>> {
            if start > end {
                return vec![None];
            }

            let mut result = Vec::new();
            for root in start..=end {
                let left_trees = construct(start, root - 1);
                let right_trees = construct(root + 1, end);

                for left in &left_trees {
                    for right in &right_trees {
                        let node = Rc::new(RefCell::new(TreeNode {
                            val: root,
                            left: left.clone(),
                            right: right.clone(),
                        }));
                        result.push(Some(node));
                    }
                }
            }
            result
        }

        if n == 0 { Vec::new() } else { construct(1, n) }
    }
}
```

## Dry Run

**Input:** `n = 3`.

```
construct(1, 3):
  root = 1: left = [null], right = construct(2, 3) -> [2(-,3), 3(2,-)]
            produces: 1(-, 2(-,3)), 1(-, 3(2,-))
  root = 2: left = [1], right = [3]
            produces: 2(1, 3)
  root = 3: left = construct(1, 2) -> [1(-,2), 2(1,-)], right = [null]
            produces: 3(1(-,2), -), 3(2(1,-), -)

Total: 5 structurally unique BSTs (C_3 = 5).
```

## Complexity

**Time.** Generating $C_n$ Catalan trees (where $C_n = \frac{1}{n+1}\binom{2n}{n}$):

$$
T(n) = O(C_n)
$$

**Space.** Storing the $C_n$ output trees (with shared subtrees across parents):

$$
S(n) = O(C_n)
$$

## Variants and Follow-Ups

- **Unique Binary Search Trees** ([5.27](unique-binary-search-trees.md)): the counting formulation solved in $O(n^2)$ time via dynamic programming.
- **Interview follow-up:** *Why does the base case `start > end` return `[null]` instead of an empty list?* An empty interval has exactly one valid BST structure: the empty tree (`null`). Returning an empty list would cause the nested Cartesian-product loops to execute zero times whenever a root has an empty left or right subtree.
