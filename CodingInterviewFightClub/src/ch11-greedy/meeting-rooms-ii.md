# 11.4 Meeting Rooms II

> **Source:** [`src/main/kotlin/greedy/MeetingRooms_II_greedy.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MeetingRooms_II_greedy.kt)
> **Pattern:** sort + min-heap of end times · **Core page**

## The Problem

Given an array of meeting time intervals `intervals[i] = [start, end]` representing half-open intervals `[start, end)` (so a meeting ending at time `t` vacates its room in time for a meeting starting at time `t`), return the **minimum number of conference rooms** required to host all meetings without any two overlapping meetings sharing a room. If `intervals` is empty, return `0`.

- Constraints: $0 \le n \le 10^4$; $0 \le \text{start} < \text{end} \le 10^6$.

## Examples

```
Example 1:
Input:  intervals = [[0, 30], [5, 10], [15, 20]]
Output: 2
Explanation:
  - Room 1 hosts [0, 30].
  - At time 5, Room 1 is still busy, so [5, 10] requires Room 2.
  - At time 15, Room 2 finished at time 10 and is free, so [15, 20] reuses Room 2.
  Peak simultaneous occupancy is 2, so 2 rooms are required.

Example 2:
Input:  intervals = [[7, 10], [2, 4]]
Output: 1
Explanation:
  Sorted by start time: [2, 4] then [7, 10]. Since 4 <= 7, the first meeting ends before
  the second begins, so a single conference room suffices.
```

<figure>
<img src="../figures/ch11_meeting_rooms_ii.svg" alt="Meeting Rooms II diagram"/>
</figure>

## Intuition: Peak Simultaneous Occupancy

Consider `intervals = [[0, 30], [5, 10], [15, 20]]`. Meeting `[0, 30]` occupies room 1 until time 30. When `[5, 10]` begins at time 5, room 1 is still busy, so `[5, 10]` opens room 2 (occupied until time 10). When `[15, 20]` begins at time 15, room 2 finished at time 10 and is already free, so `[15, 20]` reuses room 2 instead of opening a third room. Two rooms suffice for the entire schedule.

For $n$ meetings, a direct room-allocation baseline maintains a list of room end times and scans every active room for each incoming meeting to find one that has finished. In the worst case, all $n$ meetings overlap and the linear scan over $O(n)$ rooms requires $\Theta(n^2)$ time. That scan performs redundant work: to decide whether *any* room is available at time `start`, the algorithm needs to inspect only the single room with the **earliest** end time.

In graph-theoretic terms, intervals form an interval graph, which is chordal and therefore perfect: the minimum number of rooms (chromatic number) equals the maximum number of mutually overlapping intervals (clique number), which in turn equals the peak simultaneous occupancy at any timestamp. Two $O(n \log n)$ algorithms compute this peak:

1. **Min-heap of active end times** (implemented in `MeetingRooms_II_greedy.kt`): Sort intervals by start time and store the end time of each allocated room in a min-heap. For each meeting `[start, end]`, compare `start` against `heap.peek()`. If `start >= heap.peek()`, the earliest-ending room is free and is reused by popping its old end time before pushing `end`. Otherwise, *every* active room is still occupied, so a new room must be allocated by pushing `end` without popping.
2. **Sweep-line / event flattening**: Decompose each interval `[start, end]` into events `(start, +1)` and `(end, -1)`, sort all $2n$ events by timestamp (ordering `-1` before `+1` on ties), and track the maximum prefix sum of active rooms.

**Optimality of reusing the earliest-finishing room.** If the room ending earliest is still busy at `start`, every other occupied room finishes no earlier and is also busy, making a new room unavoidable. Conversely, if multiple rooms are free at `start`, reusing the earliest-finishing room leaves the exact same set of free rooms available for future meetings as reusing any other free room (all free rooms are interchangeable once their end times satisfy $\text{end} \le \text{start}$). In the min-heap algorithm, this equivalence means popping only the root `heap.peek()` and pushing the incoming meeting's `end` preserves optimality at every step. By induction over the sorted meetings, the min-heap allocation achieves the exact lower bound equal to peak simultaneous occupancy.

<div class="callout keyidea">
<span class="label">Key idea</span>

Checking only the min-heap root (`heap.peek()`) is both necessary and sufficient for room reuse. Because every `poll()` is paired with an immediate `offer(end)`, the heap size is monotonically non-decreasing and its final size equals the peak simultaneous occupancy across the entire schedule.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Because intervals are half-open (`[start, end)`), a meeting ending at time $t$ releases its room in time for a meeting starting at time $t$. The heap reuse condition must use `start >= heap.peek()` (not `>`), and the sweep-line alternative must sort `-1` (end) events before `+1` (start) events at equal timestamps. For an empty input, the loop executes zero times and `heap.size` returns `0`.

</div>

### State Progression

Tracing `intervals = [[0, 30], [5, 10], [10, 20], [15, 25]]` (already sorted by start time) demonstrates both touching-endpoint reuse and peak occupancy:

| Meeting `[start, end]` | `heap.peek()` before | Condition `start >= peek` | Operation | Min-Heap after | Active Rooms |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `[0, 30]` | empty | N/A | Push `30` (new room) | `[30]` | `1` |
| `[5, 10]` | `30` | `5 >= 30` (false) | Push `10` (new room) | `[10, 30]` | `2` |
| `[10, 20]` | `10` | `10 >= 10` (true; touching) | Pop `10`, push `20` (reuse) | `[20, 30]` | `2` |
| `[15, 25]` | `20` | `15 >= 20` (false) | Push `25` (new room) | `[20, 25, 30]` | `3` |

<figure>
<img src="../figures/ch11_meeting_rooms_ii_trace.svg" alt="Meeting Rooms II min-heap room reuse trace"/>
</figure>

## Approach 1: Linear Scan Over Occupied Rooms

Maintain a list of room end times and scan the entire list for each incoming interval to locate a free room. This requires $O(n^2)$ time in the worst case.

## Approach 2: Sort and Min-Heap of End Times (Optimal)

Sort intervals by start time and use a min-heap to track the earliest finishing room in $O(\log n)$ time per meeting.

```kotlin
import java.util.*

class MeetingRooms_II_greedy {
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          minimum number of rooms needed
     */
    fun minMeetingRooms(intervals: Array<IntArray>): Int {
        intervals.sortBy { it[0] }

        val heap = PriorityQueue<Int>()              // end times of ongoing meetings

        for ((start, end) in intervals) {
            // If the current meeting starts after the earliest ending meeting, reuse the room
            if (heap.isNotEmpty() && start >= heap.peek()) {
                heap.poll()                          // earliest-ending room is free: reuse
            }
            heap.offer(end)                          // this meeting occupies a room
        }
        return heap.size                             // peak occupancy = rooms needed
    }
}
```

```java
import java.util.*;

public class MeetingRoomsII {
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          minimum number of rooms needed
     */
    public int minMeetingRooms(int[][] intervals) {
        Arrays.sort(intervals, Comparator.comparingInt(a -> a[0]));

        PriorityQueue<Integer> heap = new PriorityQueue<>();   // end times of ongoing meetings

        for (int[] m : intervals) {
            if (!heap.isEmpty() && m[0] >= heap.peek()) {
                heap.poll();                        // earliest-ending room is free: reuse
            }
            heap.offer(m[1]);                       // this meeting occupies a room
        }

        return heap.size();                         // peak occupancy = rooms needed
    }
}
```

```cpp
#include <algorithm>
#include <functional>
#include <queue>
#include <vector>

class MeetingRoomsII {
public:
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          minimum number of rooms needed
     */
    int minMeetingRooms(std::vector<std::vector<int>>& intervals) {
        std::sort(intervals.begin(), intervals.end());

        std::priority_queue<int, std::vector<int>, std::greater<int>> heap;  // end times

        for (auto& m : intervals) {
            if (!heap.empty() && m[0] >= heap.top()) {
                heap.pop();                         // earliest-ending room is free: reuse
            }
            heap.push(m[1]);                        // this meeting occupies a room
        }

        return heap.size();                         // peak occupancy = rooms needed
    }
};
```

```python
import heapq

def min_meeting_rooms(intervals: list[list[int]]) -> int:
    """
    @param intervals: intervals[i] = [start, end], half-open
    @return:          minimum number of rooms needed
    """
    intervals.sort()                                 # by start
    heap = []                                        # end times of ongoing meetings

    for start, end in intervals:
        if heap and start >= heap[0]:                # earliest-ending room is free: reuse
            heapq.heappop(heap)
        heapq.heappush(heap, end)                    # this meeting occupies a room

    return len(heap)                                 # peak occupancy = rooms needed
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param intervals intervals[i] = [start, end], half-open
    /// @return          minimum number of rooms needed
    pub fn min_meeting_rooms(mut intervals: Vec<Vec<i32>>) -> i32 {
        intervals.sort_unstable();

        let mut heap: BinaryHeap<Reverse<i32>> = BinaryHeap::new();

        for m in intervals {
            if heap.peek().is_some_and(|&Reverse(earliest_end)| m[0] >= earliest_end) {
                heap.pop();
            }
            heap.push(Reverse(m[1]));
        }
        heap.len() as i32
    }
}
```

### Sweep-Line Alternative (Event Flattening)

An interval-partitioning formulation decomposes each interval into two events, `(start, +1)` and `(end, -1)`, sorts all events by timestamp (with `-1` ordered before `+1` at equal timestamps so rooms are released before being acquired), and tracks the peak running sum:

```kotlin
fun minRooms(intervals: Array<IntArray>): Int {
    // Flatten into events; the +1/-1 sign makes "end before start" at equal times automatic
    val events = intervals.flatMap { listOf(it[0] to 1, it[1] to -1) }
        .sortedWith(compareBy({ it.first }, { it.second }))

    var maxRooms = 0
    var current = 0
    for ((_, type) in events) {
        current += type
        maxRooms = maxOf(maxRooms, current)
    }
    return maxRooms
}
```

This achieves the same $O(n \log n)$ time and $O(n)$ space complexity as the min-heap in [Approach 2](#approach-2-sort-and-min-heap-of-end-times-optimal), replacing the heap of end times with a scalar running occupancy counter. The same event-sorting structure scales to [7.8](../ch07-heaps/the-skyline-problem.md).

## Dry Run

**Input:** `intervals = [[0,30],[5,10],[15,20]]`.

```
sorted: [[0,30],[5,10],[15,20]]
heap = []

[0,30]: heap empty -> push 30.        heap=[30]     (rooms in use: 1)
[5,10]: peek 30; 5 >= 30? no -> push 10.  heap=[10,30]   (2)
[15,20]: peek 10; 15 >= 10? yes -> pop 10 (room free!); push 20.  heap=[20,30]  (2)

heap.size = 2 -> Output: 2 ✓   (room 1 hosts [0,30]; room 2 hosts [5,10] then [15,20])
```

Room reuse occurs at `[15,20]`: the room ending at time 10 is popped and immediately reassigned to `[15,20]`. Because every pop is matched by a push, the heap size never decreases and terminates at the peak simultaneous occupancy.

## Complexity

**Time.** For $n$ meeting intervals, sorting takes $O(n \log n)$ time and each interval triggers at most one heap pop and one heap push at $O(\log n)$ cost:

$$
T(n) = O(n \log n)
$$

**Space.** In the worst case, all $n$ meetings overlap simultaneously and reside in the heap:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Meeting Rooms ([11.3](meeting-rooms.md)):** The boolean feasibility special case, equivalent to `minMeetingRooms <= 1`.
- **Meeting Rooms III ([7.6](../ch07-heaps/meeting-rooms-iii.md)):** Assigns explicit room identities and delays meetings when all rooms are occupied, requiring separate heaps for available and busy rooms.
- **Two-pointer sweep:** Separately sorting the start and end arrays yields the same $O(n \log n)$ complexity without a priority queue.
- **Why the final heap size equals the answer:** Each push represents allocating or reassigning a room, while each pop releases a room for immediate reuse. Because a room is popped only when another meeting immediately pushes its own end time, the heap size is non-decreasing and equals the maximum number of concurrently active meetings.
