# 5.0 Pattern Primer: The Recursive Data Structure

A binary tree is defined recursively in terms of its own structure:

```
tree(node) = node + tree(node.left) + tree(node.right)
```

<figure>
<img src="../figures/ch05_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

Because of this self-referential definition, recursion maps directly onto tree traversal, and most tree algorithms share the same structural template:

```kotlin
fun solve(node: TreeNode?): Something {
    if (node == null) return baseCase           // 1. base case
    val left = solve(node.left)                  // 2. recurse left
    val right = solve(node.right)                // 3. recurse right
    return combine(node, left, right)            // 4. combine at the root
}
```

The algorithmic design reduces to specifying the `combine` operation and selecting the appropriate **traversal order**.

<div class="callout keyidea"><span class="label">Key idea</span> Select the traversal order according to data dependencies: use post-order when a node depends on results from its children, pass state downward in pre-order when a node depends on its ancestors, and use in-order when exploiting the sorted sequence of a binary search tree.</div>

## The four traversals and their applications

| Order | Visit sequence | Primary use cases |
|---|---|---|
| Pre-order | node, left, right | Tree construction, serialization, copying |
| In-order | left, node, right | Binary search trees (yields sorted order), BST validation |
| Post-order | left, right, node | Bottom-up aggregation: depth, LCA, path sums, where child results must precede parent evaluation |
| Level-order (BFS) | by depth | Shortest paths in unweighted trees, per-level outputs, completeness verification |

**Selection heuristic:** If the value at a node depends on the results of its children, use **post-order** (maximum depth, diameter, maximum path sum, and lowest common ancestor). If the value depends on *ancestors*, propagate state downward from the root (prefix path sums, BST value bounds). If it depends on neither, any traversal order is valid; choose the one with the simplest implementation.

## Recursive versus iterative implementations

**Recursion** mirrors the mathematical definition of a tree, but the call stack consumes $O(h)$ memory, where $h$ is the tree height. On a skewed tree with $10^5$ nodes, call-stack depth can cause a stack overflow. **Iteration** with an explicit heap-allocated stack or queue also requires $O(h)$ memory for depth-first traversal (or $O(w)$ memory for breadth-first traversal, where $w$ is the maximum level width) while avoiding call-stack limits. A standard engineering progression is to establish correctness with a recursive solution first, then provide an iterative version when stack depth is a constraint.

## The global-optimum idiom

Many tree optimization problems (such as diameter, maximum path sum, and longest univalue path) maintain a running global optimum *while* the recursion computes per-node values. Two standard mechanisms express this pattern:

1. A mutable variable (`var ans`) captured by a nested recursive function.
2. A dedicated holder object or a tuple (`Pair`) returned alongside the partial result.

The recursive function returns the *partial* value that can be extended by the parent, whereas the global accumulator records the *complete* candidate path that may bend through the current node. Distinguishing between **"the value handed to the parent"** and **"the optimal answer observed so far"** is a central requirement in tree dynamic programming and is examined in detail in [5.4](binary-tree-maximum-path-sum.md).

## Complexity bounds

Every standard tree traversal visits each node $O(1)$ times, yielding $O(n)$ time complexity. Auxiliary space is $O(h)$ for depth-first traversals (call stack or explicit stack) and $O(w)$ for breadth-first traversals (queue holding at most one level of width $w$, up to $n/2$). Because the height $h$ ranges from $\log n$ for a balanced tree to $n$ for a completely skewed tree, both bounds should be stated explicitly.
