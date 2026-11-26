# 2.0 Pattern Primer: Organized Recursion

Dynamic programming is recursion augmented with memoization so that each distinct subproblem is evaluated once. The primary design challenge lies in identifying a state representation that is both sufficient to determine future transitions and compact enough to evaluate within polynomial bounds. This section establishes the four-part formulation methodology applied throughout the chapter.

<figure>
<img src="../figures/ch02_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Every dynamic programming solution is fully specified by four components: the state definition, the recurrence relation over smaller subproblems, the base cases, and the answer extraction rule. Once these four components are stated precisely, both top-down memoization and bottom-up tabulation follow mechanically.

</div>

## The Four-Part Formulation

Every dynamic programming problem is specified by four explicit decisions:

1. **State:** Define what `dp[...]` represents. The dimensions of the table correspond directly to the parameters required to identify a subproblem uniquely.
2. **Recurrence:** Express `dp[i][j]` in terms of strictly smaller or previously resolved states.
3. **Base cases:** Identify boundary cells whose values are known directly without recursive decomposition.
4. **Answer extraction:** Specify which cell (or aggregation over cells, such as a maximum or sum) yields the final result.

Stating these four components explicitly before writing code ensures correctness of the transition graph and clarifies the exact time and space bounds.

## The Two Implementation Styles

**Top-down (memoized recursion).** The recurrence is written directly as a recursive function. On entry, the function queries a memoization table; on exit, it stores the computed value before returning.

```kotlin
fun solve(i: Int, j: Int): Int {
    memo[i][j]?.let { return it }          // already computed?
    // base cases, then:
    val result = ...                       // recurrence
    memo[i][j] = result
    return result
}
```

**Bottom-up (tabulation).** The table is populated iteratively in topological dependency order, ensuring that every prerequisite cell is computed before it is referenced.

Top-down memoization mirrors the mathematical recurrence directly and evaluates only reachable states. Bottom-up tabulation avoids recursive call overhead, improves spatial cache locality, eliminates call-stack overflow risks on deep dependency chains, and enables space compression via rolling arrays. In practice, deriving a top-down recurrence first establishes correctness, after which converting to bottom-up tabulation optimizes constant factors and memory usage.

## Complexity Analysis: Why Dynamic Programming Reduces Exponential Work

Exhaustive recursion solves every subproblem independently, so total running time is proportional to the number of leaves in the recursion tree. Greedy algorithms attempt to avoid this branching by committing to a locally optimal choice at each step, yet greedy strategies fail whenever a locally superior choice forecloses a globally optimal combination. For example, in coin change with denominations $\{1, 3, 4\}$ and target $6$, selecting the largest denomination $4$ first forces $4 + 1 + 1$ (three coins), whereas the globally optimal decomposition is $3 + 3$ (two coins). Dynamic programming resolves this tension by preserving all distinct subproblem results without committing prematurely.

Because each distinct state is evaluated once, if the state space contains $S$ states and each state combines $O(T)$ transitions, the total running time is:

$$
T_{\text{DP}} = O(S \cdot T) \quad \text{versus} \quad T_{\text{exhaustive}} = O(\text{number of leaves})
$$

For the Fibonacci sequence, exhaustive recursion satisfies $T(n) = T(n-1) + T(n-2) + O(1)$, yielding $O(\phi^n)$ time where $\phi = (1 + \sqrt{5})/2 \approx 1.618$. Tabulating the state space $\{0, \dots, n\}$ collapses the exponential recursion tree into a linear directed acyclic graph (DAG) of $n + 1$ vertices and $2n - 2$ directed edges, reducing total work to $O(n)$. Overlapping subproblems make memoization effective; see [Reference §4](../reference/complexity.md) for recurrence analysis and the Master Theorem.

<figure><img src="../figures/ch02_pattern_primer_dag.svg" alt="Subproblem Collapse: Recursion Tree to Topological DAG"/></figure>

The state progression below tracks how bottom-up tabulation evaluates the Fibonacci DAG in topological order while rolling variables (`prev2`, `prev1`) compress storage from $O(n)$ to $O(1)$:

| State $i$ | Exhaustive calls for $F(i)$ | Tabulated transition | `dp[i]` | Rolling `(prev2, prev1)` after step |
|---|---|---|---|---|
| 0 | 1 | Base case | 0 | `(0, 0)` |
| 1 | 1 | Base case | 1 | `(0, 1)` |
| 2 | 3 | `dp[1] + dp[0] = 1 + 0` | 1 | `(1, 1)` |
| 3 | 5 | `dp[2] + dp[1] = 1 + 1` | 2 | `(1, 2)` |
| 4 | 9 | `dp[3] + dp[2] = 2 + 1` | 3 | `(2, 3)` |
| 5 | 15 | `dp[4] + dp[3] = 3 + 2` | 5 | `(3, 5)` |
| 6 | 25 | `dp[5] + dp[4] = 5 + 3` | 8 | `(5, 8)` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Bottom-up tabulation is valid only when states are filled in a topological ordering of the dependency DAG. Initializing unreachable states to <code>0</code> instead of a sentinel such as $+\infty$ or $-\infty$ corrupts minimization and maximization recurrences. Similarly, when compressing a two-dimensional table into a one-dimensional rolling array, iterating in the wrong direction overwrites prior-row entries before they are read (for example, 0/1 knapsack requires descending capacity iteration, whereas unbounded knapsack requires ascending iteration).

</div>

## Necessary Structural Properties

- **Optimal substructure:** An optimal solution to a problem can be constructed from optimal solutions to its subproblems. Without this property, a recurrence over optimal subproblem values is invalid.
- **Overlapping subproblems:** The recursive decomposition revisits the same subproblems across multiple branches. Without overlap, storing results provides no asymptotic benefit over standard divide-and-conquer recursion.

Both properties are required. Knapsack, edit distance, and longest common subsequence exhibit both properties. Divide-and-conquer algorithms such as quicksort exhibit optimal substructure without overlapping subproblems, making standard recursion the appropriate paradigm.

## Common State Shapes

| State shape | Meaning | Sections |
|---|---|---|
| `dp[i]` on a sequence | optimal result over the first `i` elements | 2.7, 2.13 |
| `dp[i][j]` on two sequences | optimal result over prefixes of two strings | 2.1, 2.2, 2.3 |
| `dp[c]` on capacity | optimal value with remaining capacity `c` | 2.4, 2.5, 2.6 |
| `dp[i][j]` on an interval | optimal result over subarray or range `[i, j]` | 2.10, 2.11 |
| specialized states | sets of jump lengths, `(eggs, moves)` pairs | 2.8, 2.9 |

## The Optimization Progression

1. Formulate the exhaustive recursive relation.
2. Add a memoization table to obtain top-down dynamic programming.
3. Convert the recursion into bottom-up iterative tabulation in dependency order.
4. Compress memory when transitions reference only a fixed window of prior states (rolling array, reducing space to $O(1)$ or $O(\min(m, n))$).
5. Apply algebraic or structural optimizations (such as monotonic queues, binary search, or convex hull optimization) when tighter asymptotic bounds are required.

Each problem section in this chapter demonstrates at least the first two stages, with most progressing through tabulation and space optimization.

## Boundaries of Applicability

When subproblems do not overlap, or when the state space grows exponentially with input parameters (as in Closest Subsequence Sum in [1.22](../ch01-binary-search/../ch12-backtracking/closest-subsequence-sum.md)), dynamic programming is unsuitable. Meet-in-the-middle search, greedy exchange arguments, or divide-and-conquer algorithms are used instead.
