# 7.0 Pattern Primer: The Partially Ordered Structure

A **binary heap** is a complete binary tree represented in a contiguous array that maintains a single structural invariant: every node is less than or equal to its children (a min-heap) or greater than or equal to its children (a max-heap). This invariant supports two core operations without imposing a full total order on the remaining elements:

- `peek`: inspects the extreme element in $O(1)$ time;
- `push` and `pop`: inserts an element or extracts the extreme element in $O(\log n)$ time.

<figure>
<img src="../figures/ch07_pattern_primer.svg" alt="Pattern Primer: The Partially Ordered Structure diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

A heap maintains partial order sufficient to expose the current minimum or maximum in $O(1)$ time while accommodating insertions and removals in $O(\log n)$ time. Whenever an algorithm repeatedly queries the current extreme over a mutating collection, a heap replaces $O(n \log n)$ full sorting with $O(\log n)$ incremental updates.

</div>

## The three primary mechanisms

Most heap-based algorithms instantiate one of three structural patterns:

**1. Retaining the top $k$ elements.** Maintain a *min-heap of bounded size $k$*. For each incoming element, insert it into the heap; if the heap size exceeds $k$, extract the minimum. The remaining elements are the $k$ largest seen so far, and the root is the $k$-th largest. Inverting the heap polarity is essential: a min-heap retains the $k$ largest elements because it evicts the smallest candidate whenever capacity is exceeded. This mechanism is applied in [7.1](top-k-frequent-elements.md).

**2. Partitioning into two balanced halves.** Maintain a *max-heap* for the lower half of the data and a *min-heap* for the upper half, enforcing a size invariant within $\pm 1$ element. The roots of the two heaps directly yield the median in $O(1)$ time, while every insertion completes in $O(\log n)$ time without recomputing the full order. This mechanism is applied in [7.2](find-median-from-data-stream.md) and [7.3](sliding-window-median.md).

**3. Processing in priority order.** Use a priority queue as a scheduler or frontier expander that always selects the highest-priority available item: a CPU selects the shortest ready task ([7.7](single-threaded-cpu.md)), a two-dimensional rain-water boundary expands from its lowest perimeter cell ([7.4](trapping-rain-water-ii.md)), and a capital-maximization scheduler selects the most profitable affordable project ([7.5](ipo.md)). Each iteration extracts the optimal candidate in $O(\log n)$ time.

## Two implementation considerations

- **Default ordering in standard libraries.** In Kotlin and Java, `PriorityQueue` implements a min-heap by default. Obtaining a max-heap requires reversing the comparator (for example, `compareByDescending { it }` or `compareBy { -it }`), as demonstrated in [7.2](find-median-from-data-stream.md).
- **Arbitrary deletion via lazy invalidation.** A binary heap extracts only its root in $O(\log n)$ time; locating and deleting an arbitrary interior element requires an $O(n)$ scan. When a sliding window expires an interior value ([7.3](sliding-window-median.md)), the standard remedy is **lazy deletion**: record the expired value in an auxiliary frequency map (such as a `HashMap` or `TreeMap`) and discard it only when it reaches the heap root. Logical invariants remain exact while physical cleanup is amortized across future extractions.

## Complexity trade-offs

A binary heap of size $n$ requires $O(\log n)$ time per `push` or `pop` and $O(n)$ time for bottom-up construction (`heapify`). Consequently:

- Retaining the top $k$ among $n$ items runs in $O(n \log k)$ time, which outperforms $O(n \log n)$ sorting whenever $k \ll n$.
- Two-heap streaming median runs in $O(\log n)$ time per update, whereas re-sorting on each query costs $O(n \log n)$ per update.
- Priority-order processing loops perform one extraction and $O(1)$ insertions per iteration, yielding $O((\text{iterations}) \log n)$ total time.

When evaluating whether to sort upfront or use a heap, the decisive factor is mutability: when the candidate set changes dynamically during execution, a heap adapts in $O(\log n)$ time per change rather than requiring $O(n \log n)$ re-sorting.
