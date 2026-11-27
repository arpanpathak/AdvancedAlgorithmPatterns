# Chapter 11: Greedy

<img class="plate" src="../art/ch11-plate.svg" alt="Chapter 11 cover plate">

> **Source:** `src/main/kotlin/greedy/`
>
> **Master idea:** A greedy algorithm selects the **locally optimal choice at every step** and is *correct* only when that local choice can be proven globally optimal. The problems in this chapter organize around three techniques: *reach and frontier tracking*, *interval scheduling by sorting*, and *deferred decisions with a heap*.
>
> **Prerequisites:** Sorting, priority queues from [Chapter 7](../ch07-heaps/index.md), and the discipline of verifying whether a greedy choice actually yields a global optimum; correctness is established by proof rather than intuition.

## Problems at a glance (core set)

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 11.1 | Jump Game | reachable-frontier tracking | $O(n)$ | [→](jump-game.md) |
| 11.2 | Jump Game II | frontier + jump count | $O(n)$ | [→](jump-game-ii.md) |
| 11.3 | Meeting Rooms | sort + adjacency check | $O(n \log n)$ | [→](meeting-rooms.md) |
| 11.4 | Meeting Rooms II | sort + min-heap of end times | $O(n \log n)$ | [→](meeting-rooms-ii.md) |
| 11.5 | Car Fleet | sort by position + ETA sweep | $O(n \log n)$ | [→](car-fleet.md) |
| 11.6 | Task Scheduler | frequency math | $O(n)$ | [→](task-scheduler.md) |
| 11.7 | Minimum Number Of Refueling Stops | max-heap deferred selection | $O(n \log n)$ | [→](minimum-number-of-refueling-stops.md) |
| 11.8 | Best Time To Buy And Sell Stock II | greedy on price differences | $O(n)$ | [→](best-time-to-buy-and-sell-stock-ii.md) |
| 11.9 | Non-Overlapping Intervals | greedy by earliest finish | $O(n \log n)$ | [→](non-overlapping-intervals.md) |
| 11.10 | Reorganize String | max-heap + cooldown window | $O(n \log n)$ | [→](reorganize-string.md) |
| 11.11 | Minimum Number Of Arrows To Burst Balloons | greedy by earliest end | $O(n \log n)$ | [→](minimum-number-of-arrows-to-burst-balloons.md) |
| 11.12 | Can Place Flowers | greedy plant-and-mark | $O(n)$ | [→](can-place-flowers.md) |
| 11.13 | Destroying Asteroids | sort + accumulate | $O(n \log n)$ | [→](destroying-asteroids.md) |
| 11.14 | Employee Free Time | flatten + merge + gaps | $O(N \log N)$ | [→](employee-free-time.md) |
| 11.15 | Max Profit Assigning Work | sorted sweep | $O((T+W) \log)$ | [→](max-profit-assigning-work.md) |
| 11.21 | Car Pooling | sweep-line occupancy | $O(t+L)$ | [→](car-pooling.md) |
| 11.22 | Meeting Scheduler | two-pointer overlap | $O(s \log s)$ | [→](meeting-scheduler.md) |
| 11.23 | Count Collisions On A Road | boundary exclusion | $O(n)$ | [→](count-collisions-on-a-road.md) |
| 11.24 | Partition Labels | last-occurrence partition | $O(n)$ | [→](partition-labels.md) |
| 11.25 | Break A Palindrome | first-non-a flip | $O(n)$ | [→](break-a-palindrome.md) |
| 11.26 | Max Chunks To Make Sorted II | prefix-max/suffix-min | $O(n)$ | [→](max-chunks-to-make-sorted-ii.md) |
| 11.27 | Maximum Value Of An Ordered Triplet II | running max/diff | $O(n)$ | [→](maximum-value-of-an-ordered-triplet-ii.md) |
| 11.28 | Reschedule Meetings For Max Free Time | gap window sum | $O(n)$ | [→](reschedule-meetings-for-maximum-free-time.md) |
| 11.29 | Maximum Swap | last-index greedy | $O(d)$ | [→](maximum-swap.md) |
| 11.30 | Min Swaps To Make String Balanced | imbalance count | $O(n)$ | [→](minimum-number-of-swaps-to-make-the-string-balanced.md) |
| 11.31 | Minimum Time To Make Rope Colorful | run-max pruning | $O(n)$ | [→](minimum-time-to-make-rope-colorful.md) |
| 11.32 | Minimum Deletions To Make String Balanced | running b-count | $O(n)$ | [→](minimum-deletions-to-make-string-balanced.md) |
| 11.33 | Minimum Replacement To Sort The Array | right-to-left split | $O(n)$ | [→](minimum-replacement-to-sort-the-array.md) |
| 11.34 | Latest Time To Catch A Bus | greedy fitting | $O(b+p)$ | [→](latest-time-to-catch-a-bus.md) |
| 11.35 | Minimum Cost Homecoming of a Robot in a Grid | path-invariant greedy Manhattan walk | $O(n)$ | [→](minimum-cost-homecoming-of-a-robot.md) |

## Additional problems in the `greedy/` directory

[`src/main/kotlin/greedy/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/greedy/) also contains Destroying Asteroids (greedy by size), Jump Game variants, Maximum Profit Assigning Work (sorted pointers), Minimum Time To Make Rope Colorful (retaining the maximum per run), Minimum Deletions To Make String Balanced, Minimum Replacement To Sort The Array, Reschedule Meetings For Maximum Free Time, Maximum Value Of An Ordered Triplet II, Max Chunks To Make Sorted II, Minimum Cost Homecoming Of A Robot, and Task Scheduler variants. The interval-family problems connect to [`src/main/kotlin/interval/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/interval/), and the scheduling problems connect to [7.5](../ch07-heaps/ipo.md) and [7.6](../ch07-heaps/meeting-rooms-iii.md) in the heap chapter.

Additional pages are appended to the table above as they are completed.
