# 3.0 Pattern Primer: Two Pointers and Sorted-Array Scans

Contiguous arrays and two-dimensional grids store elements at fixed-stride offsets in memory, granting $O(1)$ random access by index. Despite this constant-time addressing, an exhaustive search over all pairs $(i, j)$ or all subarrays $[i, j]$ evaluates $\binom{n}{2} = \Theta(n^2)$ candidates. When the input satisfies a structural property such as sorted order, non-negativity, or interval ordering, most of those pairs are provably dominated and need never be inspected. A **two-pointer scan** exploits this structure by maintaining two index variables whose loop invariant shrinks the feasible search space monotonically inside a single $O(n)$ pass.

<figure>
<img src="../figures/ch03_pattern_primer.svg" alt="Two Pointers and Sorted-Array Scans diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Every two-pointer algorithm achieves linear time because each pointer advancement permanently eliminates a family of candidate states. Because neither pointer retraces discarded positions, the total number of pointer movements is bounded by $O(n)$, even though the underlying combinatorial search space has size $\Theta(n^2)$.

</div>

## Why Quadratic Baselines Stall

Consider searching an $n$-element sorted array for a pair $(i, j)$ satisfying a target predicate. Evaluating every pair in nested loops visits all $\frac{n(n - 1)}{2}$ cells above the main diagonal of the $n \times n$ index matrix. At $n = 10^5$, this requires roughly $5 \times 10^9$ comparisons, far exceeding standard latency budgets. The inefficiency stems from memoryless iteration: discovering that `arr[i] + arr[j]` is too small yields no guidance to the inner loop, which continues testing `arr[i]` against smaller values of `j`.

Introducing a monotone invariant converts that $n \times n$ grid into a staircase path of length at most $2n$. Starting at one corner of the candidate matrix, each comparison resolves an entire row or column at once.

<figure>
<img src="../figures/ch03_pattern_primer_elimination.svg" alt="Search-space elimination matrix and in-place partition invariant diagram"/>
</figure>

## Pattern 1: Converging Pointers (Opposite Ends)

Given a sorted array, locate a pair of indices satisfying a target relation or extremal objective. Initialize `left = 0` and `right = n - 1`, corresponding to the upper-right corner of the candidate matrix. Because the array is sorted in non-decreasing order, the sum `s = arr[left] + arr[right]` is monotone in both indices: incrementing `left` increases `s`, whereas decrementing `right` decreases `s`.

```
if s == target: found
if s < target:  left++      (eliminate row left; require a larger sum)
if s > target:  right--     (eliminate column right; require a smaller sum)
```

Each iteration discards an entire row or column of the candidate pair space. When `s < target`, every pair `(left, k)` with `left < k <= right` satisfies `arr[left] + arr[k] <= s < target`, so index `left` can never participate in a valid pair with any remaining index and is eliminated permanently. Symmetrically, when `s > target`, every pair `(k, right)` with `left <= k < right` exceeds `target`, eliminating column `right`. Because each step reduces `right - left` by $1$, the loop executes at most $n - 1$ iterations in $O(n)$ time and $O(1)$ auxiliary space. Representative problems include [3.1](two-sum-ii.md), [3.2](three-sum.md), [3.8](trapping-rain-water.md), and [3.9](container-with-most-water.md).

## Pattern 2: In-Place Partition (Read and Write Pointers)

To compact or filter elements satisfying a predicate `pred` into a contiguous prefix without allocating an auxiliary buffer, maintain a slow `write` index alongside a fast `read` index that scans left to right:

```
write = 0
for read in 0..n-1:
    if pred(arr[read]):
        arr[write] = arr[read]
        write++
```

At the start of every iteration, the array is partitioned into three disjoint regions:

1. **Committed prefix `[0, write)`:** contains every accepted element encountered in `[0, read)`, preserving their original relative order.
2. **Discarded gap `[write, read)`:** holds obsolete values that may be overwritten safely because `write <= read` always holds.
3. **Unexamined suffix `[read, n)`:** awaits inspection.

This single-pass scan runs in $O(n)$ time and $O(1)$ auxiliary space. Representative examples include [3.3](move-zeroes.md), [3.18](remove-duplicates-from-sorted-array.md), [3.35](remove-duplicates-from-sorted-array-ii.md), [3.36](remove-element.md), and the Lomuto partition step of quicksort.

## Pattern 3: Sliding Window (Same Direction)

A half-open interval `[lo, hi)` advances strictly forward across the array. The right boundary `hi` expands to incorporate new elements, and the left boundary `lo` contracts whenever the window violates the problem invariant (such as exceeding a sum budget or containing duplicate keys). Although the implementation typically nests a `while` loop inside a `for` loop, `lo` never decrements and `hi` never decrements. Each index enters the window once and leaves at most once, bounding the total number of boundary moves by $2n$ and yielding $O(n)$ total time. Extended applications appear in the `sliding_window/` directory and [Chapter 15](../ch15-sliding-window/index.md).

## Pattern 4: Linear Sweep and Prefix Accumulation

For interval collections, sorting intervals by start coordinate allows a single linear pass to merge overlapping ranges, insert a new interval, or track active event counts via a difference array. Sorted order ensures that the active frontier is summarized by a constant number of boundary variables (such as the maximum right endpoint seen so far). Similarly, two-pass prefix and suffix accumulations replace nested range recomputations with $O(n)$ running state. Representative examples include [3.4](merge-intervals.md), [3.5](insert-interval.md), [3.10](product-of-array-except-self.md), [3.24](interval-list-intersections.md), and [3.32](zero-array-transformation.md).

## Pattern Taxonomy and Invariant Reference

| Pattern | Pointer Movement | Loop Invariant | Elimination Mechanism | Complexity | Canonical Problems |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Converging** | `left++`, `right--` | Solution lies within `[left, right]` | Discards one row or column per step | $O(n)$ time, $O(1)$ space | [3.1](two-sum-ii.md), [3.8](trapping-rain-water.md), [3.9](container-with-most-water.md) |
| **In-Place Partition** | `read++`, conditional `write++` | `[0, write)` holds valid prefix; `write <= read` | Overwrites discarded slots in one pass | $O(n)$ time, $O(1)$ space | [3.3](move-zeroes.md), [3.18](remove-duplicates-from-sorted-array.md), [3.36](remove-element.md) |
| **Sliding Window** | `hi++`, monotone `lo++` | `[lo, hi)` satisfies window constraint | Each element enters and exits at most once | $O(n)$ time, $O(k)$ space | [Chapter 15](../ch15-sliding-window/index.md) |
| **Linear Sweep** | Single forward index over sorted events | Active state summarized by boundary extrema | Past events never reopen after sweep line passes | $O(n \log n)$ sort + $O(n)$ scan | [3.4](merge-intervals.md), [3.5](insert-interval.md), [3.32](zero-array-transformation.md) |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Distinguishing strict inequality (<code>left &lt; right</code>) from non-strict inequality (<code>left &lt;= right</code>) is essential to correctness. Pair-finding problems require two distinct indices and therefore terminate at <code>left == right</code>; single-element accumulation problems such as <a href="trapping-rain-water.md">3.8 Trapping Rain Water</a> and <a href="squares-of-a-sorted-array.md">3.14 Squares Of A Sorted Array</a> must process the final meeting index and therefore use <code>left &lt;= right</code>. In languages with unsigned array indices (such as Rust <code>usize</code>), decrementing a right pointer at index <code>0</code> causes integer underflow unless guarded or handled with wrapping/saturating checks.

</div>

## Diagnostic Criteria

1. **Is the input sorted or sortable?** Sorted order enables converging opposite-end pointers. When the input is unsorted and index preservation is unnecessary, sorting first in $O(n \log n)$ time unlocks a linear-time inner scan, as in [3.2](three-sum.md) and [3.37](4-sum.md).
2. **Does a monotone scan suffice?** When a single forward pass with a moving boundary resolves the invariant (Patterns 2 and 3), neither binary search nor auxiliary priority queues are required.
3. **Can two-dimensional grids be decomposed into independent layers or lines?** Matrix problems such as [3.6](rotate-image.md), [3.7](spiral-matrix.md), and [3.22](diagonal-traverse.md) reduce two-dimensional indexing to bounded boundary-contraction or coordinate-mapping loops.

## Complexity Analysis

The linear runtime of Pattern 1 follows from the amortized potential argument established in [Reference §3](../reference/complexity.md). Define the potential function $\Phi = \text{right} - \text{left}$, initialized to $n - 1$. Every loop iteration strictly decreases $\Phi$ by $1$, and the loop terminates when $\Phi \le 0$. Thus, at most $n - 1$ iterations occur even though the search space contains $\binom{n}{2}$ pairs. **Linear complexity holds because every eliminated candidate is excluded permanently.**
