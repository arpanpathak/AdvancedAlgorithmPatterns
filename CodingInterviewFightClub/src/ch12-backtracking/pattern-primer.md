# 12.0 Pattern Primer: Depth-First Search with State Restoration

Consider generating all subsets of `[1, 2, 3]` with one shared list `current`: the algorithm appends `1`, recurses to explore every subset starting with `[1]`, pops `1` when that call returns, and then appends `2` to explore subsets starting with `[2]`. Because `1` is removed before `2` is added, every branch reuses the same list without copying the prefix on each step.

More generally, backtracking addresses a specific class of combinatorial problems: enumerating all valid ways to construct a target structure. The algorithm performs a depth-first search over the space of partial constructions. At each node, it applies a legal extension, recurses to explore further extensions, and reverses the extension upon return before evaluating the next candidate. Reversing the mutation allows a single mutable state to be shared across the search tree rather than copied at every branch.

<figure>
<img src="../figures/ch12_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Backtracking shares one mutable state across an entire search tree by enforcing a strict symmetry: every mutation applied before a recursive call is undone immediately after that call returns. Combined with early constraint pruning, this structure keeps memory proportional to recursion depth and eliminates infeasible subtrees before full enumeration.

</div>

## The General Template

```kotlin
fun backtrack(state) {
    if (isComplete(state)) { result.add(snapshot(state)); return }
    for (choice in legalChoices(state)) {
        apply(state, choice)          // choose
        backtrack(state)              // explore
        undo(state, choice)           // un-choose  <-- the backtrack
    }
}
```

Three design decisions characterize each backtracking problem:

1. **State representation:** A partial subset, a partial permutation, a queen configuration, or a partially filled grid.
2. **Completion condition:** `start == n` for subsets, `row == n` for N-Queens, or all cells filled for Sudoku.
3. **Legal choices (pruning):** The include/exclude boundary, the parenthesis balance invariant, or constraint checks such as `isSafe` and `isValid`.

## Structural Categories

**Positional (choose or skip at each index):** Examples include [Subsets](subsets.md), [Generate Parentheses](generate-parentheses.md), [Palindrome Partitioning](palindrome-partitioning.md), and [Restore IP Addresses](restore-ip-addresses.md). The recursion advances a position index (`start`). At each position, the algorithm iterates over candidate lengths or values, and completion occurs when the index reaches the end of the input.

**Swap-based:** Illustrated by [Permutations](permutations.md). Rather than appending to a separate path buffer, the algorithm permutes the input array in place by fixing a position with a swap, recursing on the remaining suffix, and restoring the array with a second swap.

**Placement:** Illustrated by [N-Queens](n-queens.md) and [Sudoku Solver](sudoku-solver.md). The recursion advances row by row or cell by cell. Candidate choices correspond to placements, and pruning enforces structural constraints that can be evaluated in $O(1)$ time using the hash sets introduced in [10.4](../ch10-hash-tables/valid-sudoku.md).

## Pruning

Backtracking without pruning reduces to exhaustive depth-first search over an exponential tree. Effective algorithms discard invalid branches as early as possible:

- Subsets prune duplicate orderings by restricting selections to indices strictly after `start`.
- Parenthesis generation prunes invalid prefixes using the invariant `close > open`, ensuring a closing parenthesis is placed only when unmatched opening parentheses remain.
- N-Queens prunes invalid placements by verifying column and diagonal occupancy before placing a queen.
- Sudoku prunes invalid assignments by checking row, column, and box constraints before placing a digit.

Earlier and less expensive validity checks reduce the number of explored nodes. Identifying the pruning invariant is the central analytical step in designing a tractable backtracking algorithm.

## Complexity Analysis

Let $n$ denote the input size (the number of array elements, board rows, or parenthesis pairs). Because the output size is exponential in $n$, time complexity is governed by the output and search tree size: $2^n$ subsets, $n!$ permutations, or the $n$-th Catalan number $C_n = \frac{1}{n+1}\binom{2n}{n}$ balanced parenthesis strings. Physically, total time equals the sum of work performed across all visited tree nodes, and copying a completed path of length $O(n)$ at each leaf often dominates (yielding $O(n \cdot 2^n)$ for subsets and $O(n \cdot n!)$ for permutations). Analysis therefore focuses on the shape of the search tree rather than the input length alone. When the output itself is large, backtracking is inherently exponential, and pruning aims to keep the visited tree close to the output size.
