# Chapter 18: Design and Caches

<img class="plate" src="../art/ch18-plate.svg" alt="Chapter 18 cover plate">

> **Source:** `src/main/kotlin/cache/`, `src/main/kotlin/design/`, and the `stack/` + `probability/` design files
>
> **Master idea:** Design problems evaluate *data-structure composition*: combining primitive structures so that every operation satisfies its stated complexity contract. Four compositions recur throughout this chapter: **hash map and doubly-linked list** (LRU), **three maps and a minimum-frequency counter** (LFU), **hash map and array swap-remove** ($O(1)$ random access), and **stateful iterators** (buffers and stacks that defer traversal).
>
> **Prerequisites:** Hash maps ([Chapter 10](../ch10-hash-tables/index.md)), linked lists ([Chapter 4](../ch04-linked-lists/index.md)), heaps and queues ([Chapter 7](../ch07-heaps/index.md)), and stacks ([Chapter 8](../ch08-stacks/index.md)). Every design in this chapter composes these building blocks.

## Problems at a Glance

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 18.1 | LRU Cache | LinkedHashMap, access-order | $O(1)$ per op | [→](lru-cache.md) |
| 18.2 | LFU Cache | 3 maps + min-frequency | $O(1)$ per op | [→](lfu-cache.md) |
| 18.3 | Thread-Safe Sharded LRU | sharding + locks | $O(1)$ amortized | [→](thread-safe-lru-cache.md) |
| 18.4 | Peeking Iterator | one-element buffer | $O(1)$ per op | [→](peeking-iterator.md) |
| 18.5 | Flatten Nested List Iterator | stack of nested lists | $O(1)$ amortized | [→](flatten-nested-list-iterator.md) |
| 18.6 | Design A Stack With Increment Operations | lazy increment array | $O(1)$ per op | [→](design-a-stack-with-increment-operations.md) |
| 18.7 | Insert Delete GetRandom O(1) | map + list swap-remove | $O(1)$ per op | [→](insert-delete-getrandom.md) |
| 18.8 | Weighted Reservoir Sampling | A-Res randomized keys | $O(N \log k)$ | [→](weighted-reservoir-sampling.md) |
| 18.9 | LRU Cache: Seven Implementations | variant consolidation | $O(1)$ | [→](lru-cache-variants.md) |
| 18.11 | My Calendar | TreeMap floor/ceiling | $O(\log n)$ | [→](my-calendar.md) |
| 18.12 | BST Iterator | left-spine stack | $O(1)$ amortized | [→](bst-iterator.md) |
| 18.13 | Moving Average | windowed queue + sum | $O(1)$ | [→](moving-average.md) |
| 18.14 | Number Of Recent Calls | expiry queue | $O(1)$ amortized | [→](number-of-recent-calls.md) |
| 18.15 | Product Of Last K Numbers | prefix products + zero-reset | $O(1)$ | [→](product-of-last-k-numbers.md) |
| 18.16 | Design Circular Queue | ring buffer | $O(1)$ | [→](design-circular-queue.md) |
| 18.17 | Maximum Frequency Stack | frequency stacks | $O(1)$ | [→](maximum-frequency-stack.md) |
| 18.18 | Range Sum Query 2D Immutable | 2-D prefix sums | $O(1)$ query | [→](range-sum-query-2d-immutable.md) |
| 18.19 | Convert BST To DLL | inorder threading | $O(n)$ | [→](convert-bst-to-sorted-doubly-linked-list.md) |
| 18.20 | Design TicTacToe | signed line counters | $O(1)$ | [→](design-tic-tac-toe.md) |
| 18.21 | My Calendar II | lazy segment tree | $O(\log U)$ | [→](my-calendar-ii.md) |
| 18.22 | Linked List Random Node | reservoir sampling | $O(n)$ | [→](linked-list-random-node.md) |
| 18.23 | Random Pick Index | index buckets | $O(1)$ | [→](random-pick-index.md) |
| 18.24 | Random Pick With Weight | prefix sums + bisect | $O(\log n)$ | [→](random-pick-with-weight.md) |
| 18.25 | Order Statistic Tree for Streamers | size-augmented BST (Order Statistic Tree) paired with a hash map | $O(1)$ | [→](order-statistic-tree-for-streamers.md) |

## Additional Design Directories

The `cache/` directory contains multiple LRU and LFU implementations (`LRUCacheLinkedList.kt`, `LRUCacheBetter.kt`, the `LruCacheNobodyDoesItBetter.kt` family, and `LFUCacheGigaCHAD.kt`); this chapter documents the canonical structures. The `design/` directory adds `SelfDoubtSimulation.kt`, `stack/` contains the nested-list iterator and increment stack, and `probability/` contains the $O(1)$ random-access set and reservoir samplers.

Additional pages are appended to the table above as they are completed.
