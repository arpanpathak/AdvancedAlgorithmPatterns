# 14.0 Pattern Primer: Sorting as Preprocessing

Sorting acts as a preprocessing step that exposes latent structure in an input of $n$ elements. Consider a researcher's unsorted citation counts `[3, 0, 6, 1, 5]`: finding the largest $h$ such that at least $h$ papers have at least $h$ citations requires recounting across the whole array for each candidate $h$, whereas sorting descending to `[6, 5, 3, 1, 0]` turns the task into a single scan that stops at the first index where the count drops below its rank (`1 < 4` -> `h = 3`). Similarly, finding the 2nd largest element of `[3, 2, 1, 5, 6, 4]` does not require sorting all $6$ numbers; partitioning once around a pivot fixes that pivot's exact rank and discards the side that cannot hold index `4`.

Once an array of length $n$ is ordered, three properties become immediately accessible:

1. **Adjacency:** The next element in sorted order resides at `arr[i + 1]`, enabling linear scans over intervals (as in [11.3](../ch11-greedy/meeting-rooms.md)) and citation thresholds (as in [14.5](h-index.md)).
2. **Extremes:** Minimum, maximum, and order-statistic elements occupy known boundary indices, simplifying $k$-th largest and top-$k$ queries.
3. **Ordered subsequences:** Monotonic subsequence structure emerges along a sorted primary axis, as in [Russian Doll Envelopes](russian-doll-envelopes.md).

<figure>
<img src="../figures/ch14_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting converts global relational queries into local scans. When a post-sort pass runs in $O(n)$ time, the comparison sort establishes the overall $\Theta(n \log n)$ complexity bound unless bounded keys permit non-comparison counting or selection suffices in place of a full ordering.

</div>

After sorting $n$ elements, the subsequent pass typically executes in $O(n)$ time, so the sort itself dominates the asymptotic cost. General comparison-based sorting requires $\Omega(n \log n)$ comparisons in the worst case, establishing a lower bound for any algorithm that relies exclusively on pairwise ordering comparisons. Physically, this bound means that any algorithm restricted to pairwise `<` or `>` tests must distinguish among $n!$ possible input permutations, forcing a decision tree of height at least $\log_2(n!) = \Omega(n \log n)$.

## Pattern Selection Guide

| Problem Structure | Primary Mechanism | Expected / Worst Time | Representative Pages |
|---|---|---|---|
| Full stable ordering or inversion counting | Divide-and-conquer merge sort | $\Theta(n \log n)$ / $\Theta(n \log n)$ | [14.1](merge-sort.md), [14.9](count-of-smaller-numbers-after-self.md) |
| $k$-th order statistic or unordered top-$k$ | Randomized quickselect (one-sided partition) | $O(n)$ / $O(n^2)$ | [14.2](kth-largest-element.md), [14.3](k-closest-points-to-origin.md), [14.7](top-k-frequent-elements-quickselect.md) |
| Three-valued domain in one pass | Dutch National Flag three-way partition | $O(n)$ / $O(n)$ | [14.8](sort-colors.md) |
| Global optimality under pairwise exchange | Transitive custom comparator + sort | $O(n \log n)$ / $O(n \log n)$ | [14.4](largest-number.md), [14.6](russian-doll-envelopes.md) |
| Dynamic prefix/range aggregates or 2-D spatial queries | Fenwick tree, segment tree, or kd-tree | $O(\log n)$ per op | [14.8](segment-tree-and-fenwick.md), [14.10](kd-tree.md) |

## Primary Algorithmic Engines

**Merge sort** ([14.1](merge-sort.md)) exemplifies divide-and-conquer: partition the array into two halves, recursively sort each half, and merge the two sorted sequences. Its structure generalizes directly to inversion counting, $k$-way merging, and external sorting, and its recursion tree illustrates the $\Theta(n \log n)$ cost of balanced divide-and-conquer.

**Quickselect** ([14.2](kth-largest-element.md), [14.3](k-closest-points-to-origin.md), [14.7](top-k-frequent-elements-quickselect.md)) applies quicksort's partitioning procedure without sorting the entire array:

> Partition the active range around a uniformly random pivot. If the pivot lands at the target index $k$, terminate; otherwise, restrict the search to the single side containing $k$.

Quickselect runs in $O(n)$ expected time, improving upon $O(n \log n)$ full sorting whenever the task requires only the $k$-th order statistic or an unordered top-$k$ prefix. Compared with the heap-based approach in [Chapter 7](../ch07-heaps/index.md) ($O(n \log k)$ worst-case time, $O(k)$ auxiliary space), randomized quickselect trades a worst-case $O(n^2)$ bound for $O(n)$ expected time and $O(1)$ auxiliary space.

## Custom Comparators

In many problems, the required ordering differs from natural numeric or lexicographic order. [Largest Number](largest-number.md) orders strings by comparing concatenations `a + b` against `b + a`. [Russian Doll Envelopes](russian-doll-envelopes.md) orders pairs by width ascending and height descending on ties, reducing two-dimensional strict nesting to one-dimensional longest increasing subsequence (LIS). Identifying the ordering that exposes the answer reduces the problem to specifying a transitive comparator predicate.

## Complexity Summary

Let $n$ denote the number of input elements, $k$ the requested rank or top-$k$ count, and $\text{range}$ the span of integer key values:

- **Comparison sorts:** $\Theta(n \log n)$ time, matching the information-theoretic lower bound for comparison-based models; each level of balanced merging or partitioning performs $O(n)$ work across $O(\log n)$ levels.
- **Randomized quickselect:** $O(n)$ expected time and $O(n^2)$ worst-case time; random pivot selection prevents deterministic adversarial inputs from triggering quadratic partitions, because each balanced partition discards roughly half of the remaining window.
- **Post-sort linear scans:** $O(n)$ time, asymptotically dominated by an $O(n \log n)$ sort because a single index sweep visits each sorted element once.
- **Counting and bucket sorts:** $O(n + \text{range})$ time. When keys lie within a bounded integer domain (such as the bounded citation variant of H-Index), direct array indexing by key value bypasses pairwise comparisons and breaks the $\Omega(n \log n)$ comparison lower bound.
