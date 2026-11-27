# Chapter 14: Sorting and Quickselect

<img class="plate" src="../art/ch14-plate.svg" alt="Chapter 14 cover plate">

> **Source:** `src/main/kotlin/sorting/` and `src/main/kotlin/quicksort/`
>
> **Core principle:** Sorting serves as preprocessing that establishes structural order. Once elements are ordered, adjacency corresponds to immediate precedence, and comparison-based lower bounds govern the resulting complexity. This chapter pairs **merge sort** with **quickselect** (partial selection without a full sort) and examines **custom-comparator** formulations in which the ordering relation itself encodes the problem constraints.
>
> **Prerequisites:** Recursion, arrays, and the heap structures presented in [Chapter 7](../ch07-heaps/index.md), where top-k selection is solved with priority queues rather than partitioning.

## Core Problems in This Chapter

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 14.1 | Merge Sort | divide and merge | $O(n \log n)$ | [→](merge-sort.md) |
| 14.2 | Kth Largest Element | randomized quickselect | $O(n)$ avg | [→](kth-largest-element.md) |
| 14.3 | K Closest Points To Origin | quickselect on distance | $O(n)$ avg | [→](k-closest-points-to-origin.md) |
| 14.4 | Largest Number | custom comparator | $O(n \log n)$ | [→](largest-number.md) |
| 14.5 | H-Index | sort and scan | $O(n \log n)$ | [→](h-index.md) |
| 14.6 | Russian Doll Envelopes | sort and LIS | $O(n \log n)$ | [→](russian-doll-envelopes.md) |
| 14.7 | Top K Frequent (QuickSelect) | quickselect on frequency | $O(n)$ avg | [→](top-k-frequent-elements-quickselect.md) |
| 14.8 | Sort Colors | Dutch National Flag | $O(n)$ | [→](sort-colors.md) |
| 14.8 | Segment Tree & Fenwick | range-query engines | $O(\log n)$ | [→](segment-tree-and-fenwick.md) |
| 14.9 | Count Of Smaller Numbers After Self | compression and Fenwick | $O(n \log n)$ | [→](count-of-smaller-numbers-after-self.md) |
| 14.10 | Dual-Pivot Quickselect (Top $K$ Frequent Elements) | randomized three-way dual-pivot selection | $O(n)$ | [→](dual-pivot-quickselect.md) |

## Additional Repository Implementations

The `sorting/` directory also contains `EmployeeFreeTime.kt` and `RankTeamsByVote.kt`, while `quicksort/` includes `DualPivotQuickSelect.kt` and `GenericRanrmoizedQuickSelect.kt` (generalized quickselect). The quickselect problems in this chapter correspond directly to the heap-based formulations in [Chapter 7](../ch07-heaps/index.md), contrasting expected linear-time partitioning against worst-case $O(n \log k)$ priority-queue selection.

Additional problem pages are appended to the table above as they are completed.
