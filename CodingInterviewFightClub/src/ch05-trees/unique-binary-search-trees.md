# 5.27 Unique Binary Search Trees

> **Source:** [`src/main/kotlin/tree/bst/UniqueBinarySearchTrees.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/UniqueBinarySearchTrees.kt)
> **Pattern:** Catalan dynamic programming · **Core page**

## The Problem

Given an integer `n`, return the number of structurally unique **Binary Search Trees (BSTs)** that store the distinct integer values `1` through `n`. Two BSTs are structurally distinct if they differ in topology (shape) or in the placement of keys at any node position, while satisfying the BST invariant (left subtree keys strictly smaller, right subtree keys strictly larger).

- Constraints: $1 \le n \le 19$ (the result fits in a 32-bit signed integer).

## Examples

```
Example 1:
Input:  n = 3
Output: 5
Explanation:
- Root 1: 0 keys on left (1 way) and 2 keys {2, 3} on right (2 ways) -> 1 * 2 = 2 trees.
- Root 2: 1 key {1} on left (1 way) and 1 key {3} on right (1 way) -> 1 * 1 = 1 tree.
- Root 3: 2 keys {1, 2} on left (2 ways) and 0 keys on right (1 way) -> 2 * 1 = 2 trees.
- Summing across all root choices gives 2 + 1 + 2 = 5 unique BSTs.

Example 2:
Input:  n = 1
Output: 1
Explanation:
- A single key 1 can form only 1 BST (a single root node with empty left and right subtrees).
```

<figure>
<img src="../figures/ch05_unique_binary_search_trees.svg" alt="Unique Binary Search Trees diagram"/>
</figure>

## Intuition: Root Partitioning and Multiplicative Independence

Walk through `n = 3` with sorted keys `{1, 2, 3}`. The key observation is that the number of unique BST shapes depends on how many keys a subtree holds, rather than which specific integers they are: `{1, 2}` and `{2, 3}` both form exactly 2 distinct BST shapes. Choosing `1` as the root leaves 0 keys on the left (1 empty tree) and 2 keys `{2, 3}` on the right (2 shapes), contributing $1 \times 2 = 2$ trees. Choosing `2` as the root leaves 1 key on the left (1 shape) and 1 key on the right (1 shape), contributing $1 \times 1 = 1$ tree. Choosing `3` as the root leaves 2 keys `{1, 2}` on the left (2 shapes) and 0 keys on the right (1 empty tree), contributing $2 \times 1 = 2$ trees. Summing across all three root choices yields $2 + 1 + 2 = 5$ unique BSTs.

Explicitly constructing all unique BSTs (as in [5.28](unique-binary-search-trees-ii.md)) or evaluating the unmemoized recurrence $f(n) = \sum_{r=1}^{n} f(r - 1) \cdot f(n - r)$ (where $f(k)$ counts BSTs on $k$ keys and $r$ is the chosen root) incurs exponential time $\Omega(C_n) = \Omega(4^n / n^{3/2})$, where $C_n$ denotes the $n$-th Catalan number. At the upper constraint $n = 19$, $C_{19} = 1{,}767{,}263{,}190$, rendering explicit tree generation or uncached recursion computationally infeasible.

Let $dp[k]$ denote the number of structurally unique BSTs over any $k$ distinct sorted keys. When constructing a BST from $n$ keys $1 \dots n$, choosing value $r \in \{1, \dots, n\}$ as the root forces the $r - 1$ smaller keys into the left subtree and the $n - r$ larger keys into the right subtree. Summing the independent left-by-right combinations over every root $r$ yields the Catalan recurrence:

$$
dp[n] = \sum_{r=1}^{n} dp[r - 1] \cdot dp[n - r]
$$

Mechanically, the outer loop builds `dp[nodes]` bottom-up from `2` to `n`, while the inner loop sweeps `root` from `1` to `nodes` and accumulates the product of two already-cached table entries, `dp[root - 1]` and `dp[nodes - root]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Any two sets of $k$ distinct totally ordered keys are order-isomorphic and admit the exact same number of structurally unique BSTs. Consequently, the state collapses from a 2D interval `[start, end]` to a single integer cardinality `nodes` ($k$), reducing the problem to a 1D bottom-up convolution $dp[k] = \sum_{r=1}^{k} dp[r - 1] \cdot dp[k - r]$ over root positions $r \in \{1, \dots, k\}$, computable in $O(n^2)$ time and $O(n)$ space.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Both `dp[0] = 1` and `dp[1] = 1` are required base cases. Setting `dp[0] = 0` would collapse every product `dp[r - 1] * dp[nodes - r]` with an empty left or right subtree to zero; `dp[0] = 1` represents the single valid empty subtree and acts as the multiplicative identity. In addition, $C_{19} = 1{,}767{,}263{,}190$ fits inside a signed 32-bit integer (`Int.MAX_VALUE` $= 2{,}147{,}483{,}647$), whereas $C_{20} = 6{,}564{,}120{,}420$ overflows 32-bit signed arithmetic and requires 64-bit integers.

</div>

The table below traces the bottom-up dynamic programming table progression for `n = 3`:

| Step | `nodes` | Candidate `root` | Left Size `root - 1` | Right Size `nodes - root` | Term `dp[L] * dp[R]` | `dp[nodes]` |
|---|---|---|---|---|---|---|
| 1 | `0` | base case | 0 | 0 | 1 | `1` |
| 2 | `1` | base case | 0 | 0 | 1 | `1` |
| 3 | `2` | `1` | `0` (`dp[0]=1`) | `1` (`dp[1]=1`) | `1 * 1 = 1` | `1` |
| 4 | `2` | `2` | `1` (`dp[1]=1`) | `0` (`dp[0]=1`) | `1 * 1 = 1` | `2` |
| 5 | `3` | `1` | `0` (`dp[0]=1`) | `2` (`dp[2]=2`) | `1 * 2 = 2` | `2` |
| 6 | `3` | `2` | `1` (`dp[1]=1`) | `1` (`dp[1]=1`) | `1 * 1 = 1` | `3` |
| 7 | `3` | `3` | `2` (`dp[2]=2`) | `0` (`dp[0]=1`) | `2 * 1 = 2` | `5` |

```kotlin
val dp = IntArray(n + 1).apply { this[0] = 1; this[1] = 1 }

for (nodes in 2..n) {
    for (root in 1..nodes) {
        dp[nodes] += dp[root - 1] * dp[nodes - root]
    }
}
return dp[n]
```

For a fixed root $r$, any valid left subtree can be paired independently with any valid right subtree, so the subtree counts multiply. This is an instance of the partition dynamic programming pattern introduced in [2.0](../ch02-dynamic-programming/pattern-primer.md), partitioned over candidate root positions.

## Approach 1: Catalan Dynamic Programming (Optimal)

```kotlin
class UniqueBinarySearchTrees {
    /**
     * @param n node count
     * @return  number of BSTs
     */
    fun numTrees(n: Int): Int {
        val dp = IntArray(n + 1).apply { this[0] = 1; this[1] = 1 }

        for (nodes in 2..n) {
            for (root in 1..nodes) {
                dp[nodes] += dp[root - 1] * dp[nodes - root]
            }
        }
        return dp[n]
    }
}
```

```java
public class UniqueBinarySearchTrees {
    /**
     * @param n node count
     * @return  number of BSTs
     */
    public int numTrees(int n) {
        int[] dp = new int[n + 1];
        dp[0] = dp[1] = 1;

        for (int nodes = 2; nodes <= n; nodes++) {
            for (int root = 1; root <= nodes; root++) {
                dp[nodes] += dp[root - 1] * dp[nodes - root];
            }
        }

        return dp[n];
    }
}
```

```cpp
#include <vector>

class UniqueBinarySearchTrees {
public:
    /**
     * @param n node count
     * @return  number of BSTs
     */
    int numTrees(int n) {
        std::vector<long> dp(n + 1, 0);
        dp[0] = dp[1] = 1;

        for (int nodes = 2; nodes <= n; nodes++) {
            for (int root = 1; root <= nodes; root++) {
                dp[nodes] += dp[root - 1] * dp[nodes - root];
            }
        }

        return static_cast<int>(dp[n]);
    }
};
```

```python
def num_trees(n: int) -> int:
    """
    @param n: node count
    @return:  number of BSTs
    """
    dp = [0] * (n + 1)
    dp[0] = dp[1] = 1

    for nodes in range(2, n + 1):
        for root in range(1, nodes + 1):
            dp[nodes] += dp[root - 1] * dp[nodes - root]

    return dp[n]
```

```rust
impl Solution {
    /// @param n node count
    /// @return  number of BSTs
    pub fn num_trees(n: i32) -> i32 {
        let n = n as usize;
        let mut dp = vec![0i64; n + 1];
        dp[0] = 1;
        dp[1] = 1;

        for nodes in 2..=n {
            for root in 1..=nodes {
                dp[nodes] += dp[root - 1] * dp[nodes - root];
            }
        }
        dp[n] as i32
    }
}
```

## Reading the Code

```kotlin
val dp = IntArray(n + 1).apply { this[0] = 1; this[1] = 1 }
for (nodes in 2..n) {
    for (root in 1..nodes) {
        dp[nodes] += dp[root - 1] * dp[nodes - root]
    }
}
return dp[n]
```

When building a BST from `nodes` sorted values (`1` through `nodes`), every value is a candidate root. Fixing a root `r` determines the partition uniquely: the `r - 1` smaller values form the left subtree, and the `nodes - r` larger values form the right subtree.

- **Base cases (`dp[0] = 1` and `dp[1] = 1`):** An empty tree (0 nodes) has one valid structure, and a single-node tree has one valid structure. All larger subproblems build from these two values.
- **Inner summation over roots:** `dp[root - 1]` gives the number of structurally unique left subtrees, and `dp[nodes - root]` gives the number of structurally unique right subtrees. Because the two choices are independent, their product yields the count for a fixed root, and summing across all roots gives `dp[nodes]`.
- **Verification for `dp[2]`:** Choosing root `1` yields `dp[0] * dp[1] = 1`, and choosing root `2` yields `dp[1] * dp[0] = 1`, giving `dp[2] = 2`.
- **Verification for `dp[3]`:** Root `1` contributes `dp[0] * dp[2] = 2`, root `2` contributes `dp[1] * dp[1] = 1`, and root `3` contributes `dp[2] * dp[0] = 2`, summing to `5`. This recurrence $C_n = \sum_{i=0}^{n-1} C_i C_{n-1-i}$ defines the Catalan numbers, which also enumerate balanced parenthesis strings and convex polygon triangulations.

## Dry Run

**Input:** `n = 3`.

```
dp[0] = 1, dp[1] = 1.
nodes = 2: root 1 -> dp[0] * dp[1] = 1; root 2 -> dp[1] * dp[0] = 1; dp[2] = 2.
nodes = 3: root 1 -> dp[0] * dp[2] = 2; root 2 -> dp[1] * dp[1] = 1; root 3 -> dp[2] * dp[0] = 2; dp[3] = 5.
Output: 5
```

## Complexity

**Time.** Let $n$ be the number of keys. Two nested loops iterate over subtree sizes $2 \dots n$ and candidate roots $1 \dots \text{nodes}$:

$$
T(n) = O(n^2)
$$

For each subtree size `nodes`, the inner loop performs `nodes` constant-time table lookups and multiplications, totaling $\sum_{\text{nodes}=2}^{n} \text{nodes} = \Theta(n^2)$ operations.

**Space.** The algorithm allocates a single one-dimensional dynamic programming table `dp` of length $n + 1$:

$$
S(n) = O(n)
$$

Each index `k` stores the exact BST count for `k` keys, reusing prior entries without any recursion stack.

## Variants and Follow-Ups

- **Unique Binary Search Trees II** ([5.28](unique-binary-search-trees-ii.md)): constructs and returns all $C_n$ trees explicitly.
- **Closed-form $O(n)$ computation:** using the identity $C_{k+1} = C_k \cdot \frac{2(2k + 1)}{k + 2}$, the $n$-th Catalan number can be computed in $O(n)$ time and $O(1)$ space.
- **Interview follow-up:** *Why does this recurrence produce the Catalan numbers?* The convolution $C_n = \sum_{i=0}^{n-1} C_i C_{n-1-i}$ is the defining recurrence of the Catalan sequence, appearing across isomorphic combinatorial structures such as balanced parentheses ([12.4](../ch12-backtracking/generate-parentheses.md)) and polygon triangulations.
