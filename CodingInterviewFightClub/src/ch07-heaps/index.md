# Chapter 7: Heaps and Priority Queues

<img class="plate" src="../art/ch07-plate.svg" alt="Chapter 07 cover plate">

> **Source:** `src/main/kotlin/heap/`
>
> **Core principle:** A heap is a *partially ordered structure* that answers extreme-value queries (minimum or maximum) in $O(1)$ time and supports insertion and extraction in $O(\log n)$ time without maintaining a full total order. Most heap algorithms rely on one of three mechanisms: *retaining the top $k$ elements*, *partitioning a stream into two balanced halves*, or *processing events in priority order*.
>
> **Prerequisites:** Arrays, breadth-first traversal and level-order concepts from [Chapter 5](../ch05-trees/index.md), and familiarity with partial sorting trade-offs.

## Chapter overview

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 7.1 | Top K Frequent Elements | min-heap of size $k$ | $O(n \log k)$ | [→](top-k-frequent-elements.md) |
| 7.2 | Find Median From Data Stream | two heaps (max + min) | $O(\log n)$ / add | [→](find-median-from-data-stream.md) |
| 7.3 | Sliding Window Median | dual heap + lazy deletion | $O(n \log k)$ | [→](sliding-window-median.md) |
| 7.4 | Trapping Rain Water II | min-heap boundary expansion | $O(mn \log(mn))$ | [→](trapping-rain-water-ii.md) |
| 7.5 | IPO (Maximize Capital) | greedy + max-profit heap | $O((n+k) \log n)$ | [→](ipo.md) |
| 7.6 | Meeting Rooms III | busy/available heaps | $O(m \log n)$ | [→](meeting-rooms-iii.md) |
| 7.7 | Single Threaded CPU | event + ready queues | $O(n \log n)$ | [→](single-threaded-cpu.md) |
| 7.8 | The Skyline Problem | sweep line + height multiset | $O(n \log n)$ | [→](the-skyline-problem.md) |
| 7.9 | Design Hit Counter | FIFO queue with expiry pop | $O(1)$ amortized | [→](design-hit-counter.md) |
| 7.10 | Longest Happy String | max-heap with 2-cap | $O(n)$ | [→](longest-happy-string.md) |
| 7.11 | Merge K Sorted Lists | $k$-way heap merge | $O(n \log k)$ | [→](merge-k-sorted-lists.md) |
| 7.12 | Find Score After Marking | min-heap lazy skip | $O(n \log n)$ | [→](find-score-of-an-array-after-marking.md) |
| 7.13 | Finding MK Average | three-bucket heaps | $O(\log m)$ | [→](finding-mk-average.md) |

## Additional implementations in `heap/`

The [`src/main/kotlin/heap/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/heap/) directory also contains `DualBalancedHeap.kt` (an alternate sliding-window median implementation), `FindingMKAverage.kt` (three-heap window statistics), `FindKClosestElements.kt`, `FindScoreOfAnArrayAfterMarkingAllElements.kt`, `LongestHappyString.kt` (greedy scheduling with a max-heap of character counts), and `MedianFromRunningStream.kt` variants. Priority queue idioms appear across other packages in `src/main/kotlin/` as well, including `sliding_window/`, `quicksort/`, and `greedy/`, each reusing the same `PriorityQueue` interface.

Additional problem analyses are appended to the table above as they are completed.
