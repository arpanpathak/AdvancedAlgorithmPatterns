# 7.6 Meeting Rooms III

> **Source:** [`src/main/kotlin/heap/MeetingRoom_III.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/MeetingRoom_III.kt)
> **Pattern:** busy/available heaps · **Core page**

## The Problem

Given `n` rooms numbered `0` through `n - 1` and an array of half-open meeting intervals `meetings[i] = [start, end)` with distinct start times, assign each meeting according to the following rules:

1. If one or more rooms are free at `start`, assign the meeting to the **lowest-numbered** free room.
2. Otherwise, **delay** the meeting until the earliest time a room becomes free (breaking ties by lowest room number) and hold it for its original duration `end - start`.

Return the index of the room that hosted the most meetings (breaking ties by smallest room index).

- Constraints: $1 \le n \le 100$; $1 \le \text{meetings.length} \le 10^5$; $0 \le \text{start} < \text{end} \le 10^9$.

## Examples

**Example 1:**
```
Input:  n = 2, meetings = [[0, 10], [1, 5], [2, 7], [3, 4]]
Output: 0
```
**Explanation:** Meetings are processed in ascending order of `start`:
- `[0, 10)` (duration `10`): rooms `0` and `1` are free; assign lowest-indexed room `0`, occupied on `[0, 10)`.
- `[1, 5)` (duration `4`): room `1` is free; assign room `1`, occupied on `[1, 5)`.
- `[2, 7)` (duration `5`): both rooms are occupied; room `1` finishes earliest at `t = 5`, so the meeting is delayed to `[5, 10)` in room `1`.
- `[3, 4)` (duration `1`): both rooms are occupied until `t = 10`; breaking the tie by lowest index assigns it to room `0` on `[10, 11)`.

Room `0` hosts `2` meetings and room `1` hosts `2` meetings. Breaking the tie by smallest room index returns `0`.

**Example 2:**
```
Input:  n = 3, meetings = [[1, 20], [2, 10], [3, 5], [4, 9], [6, 8]]
Output: 1
```
**Explanation:**
- `[1, 20)` (duration `19`) takes room `0` on `[1, 20)`.
- `[2, 10)` (duration `8`) takes room `1` on `[2, 10)`.
- `[3, 5)` (duration `2`) takes room `2` on `[3, 5)`.
- `[4, 9)` (duration `5`): all rooms are occupied; room `2` finishes earliest at `t = 5`, so it runs `[5, 10)` in room `2`.
- `[6, 8)` (duration `2`): all rooms are occupied; rooms `1` and `2` both finish earliest at `t = 10`, so the lowest-index tie-breaker assigns it to room `1` on `[10, 12)`.

Final usage counts are `[1, 2, 2]` for rooms `0, 1, 2`. Rooms `1` and `2` tie at `2` meetings, so the smallest index `1` is returned.

<figure>
<img src="../figures/ch07_meeting_rooms_iii.svg" alt="Meeting Rooms III diagram"/>
</figure>

## Intuition: two heaps separating idle rooms from occupied rooms

Consider `n = 2` rooms and `meetings = [[0, 10], [1, 5], [2, 7], [3, 4]]`. Meeting `[0, 10)` takes room `0` (lowest free index) and `[1, 5)` takes room `1`. When `[2, 7)` (duration `5`) arrives at `t = 2`, no room is free, so it waits for room `1` (earliest end time `5`) and runs `[5, 10)`. When `[3, 4)` (duration `1`) arrives at `t = 3`, both rooms are busy until `t = 10`; breaking the tie by lowest index assigns it to room `0`, running `[10, 11)`. Notice the two distinct questions the scheduler asks at every arrival: if any room is idle, which idle room has the *lowest index*; if all rooms are occupied, which occupied room finishes *earliest*?

More formally, let $n$ be the number of rooms and $m$ be the number of meetings. Scanning all `n` rooms linearly for each of the $m$ meetings to find either the lowest-numbered free room or the earliest-finishing occupied room requires $O(m \cdot n)$ time. Even worse, maintaining a single heap ordered solely by end time fails when multiple rooms finish before `start`: among all already-free rooms, the specification demands the **lowest room index**, not the one that became free earliest.

Every room is in one of two disjoint states at any moment, and each state requires its own priority ordering:

- **`availableRooms` (min-heap of room indices):** stores idle rooms so that the lowest-numbered free room is extracted in $O(\log n)$ time.
- **`busyRooms` (min-heap of `(endTime, index)`):** stores occupied rooms ordered by earliest `endTime` (breaking ties by smallest `index`), exposing the earliest-releasing room in $O(\log n)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Two-state room partition invariant:** After sorting all $m$ meetings by ascending `start` time, every room resides in either `availableRooms` or `busyRooms`. Physically, before assigning `[start, end)`, the `while` loop pops every `busyRooms` entry with `endTime <= start` and pushes its index into `availableRooms`, guaranteeing that `availableRooms` holds the exact set of idle rooms at time `start`. If `availableRooms` is non-empty, its root is the lowest-numbered free room; otherwise, `busyRooms.poll()` returns the exact earliest-finishing room (with ties broken by smallest index), and the delayed meeting re-enters `busyRooms` with end time `earliestEnd + (end - start)`.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two overflow and semantics traps arise frequently: (1) accumulated delayed end times can exceed $2^{31} - 1$ when $10^5$ long meetings queue behind one another, so `endTime` must be stored in a 64-bit integer (`Long` / `long` / `i64`); and (2) half-open intervals `[start, end)` mean a room finishing at time `t` is free for a meeting starting at `t`, requiring `<=` (not `<`) in the release loop.

</div>

Tracing `n = 2`, `meetings = [[0, 10], [1, 5], [2, 7], [3, 4]]` shows how rooms transition between `availableRooms` and `busyRooms`:

| Meeting `[s, e)` | Duration | Released to `available` | Action | `availableRooms` | `busyRooms (end, id)` | `roomUsage` |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: |
| `[0, 10)` | `10` | None | Assign room `0` | `[1]` | `[(10, 0)]` | `[1, 0]` |
| `[1, 5)` | `4` | None | Assign room `1` | `[]` | `[(5, 1), (10, 0)]` | `[1, 1]` |
| `[2, 7)` | `5` | None | Delay on room `1` -> `[5, 10)` | `[]` | `[(10, 0), (10, 1)]` | `[1, 2]` |
| `[3, 4)` | `1` | None | Delay on room `0` (tie) -> `[10, 11)` | `[]` | `[(10, 1), (11, 0)]` | `[2, 2]` |

At completion, `roomUsage = [2, 2]`, and the tie-breaking scan selects room `0`. Processing meetings in chronological start-time order guarantees that simulation time advances monotonically across the release step.

## Approach 1: Linear room scan per meeting ($O(m \cdot n)$)

For each of the $m$ meetings, scanning all $n$ rooms to find either the first free room or the minimum end time runs in $O(m \cdot n)$ time. Although feasible for $n \le 100$, the dual-heap method scales logarithmically in $n$.

## Approach 2: Dual min-heaps (optimal)

```kotlin
import java.util.*

class MeetingRoom_III {
    data class Room(val endTime: Long, val index: Int)

    /**
     * @param n        number of rooms (0..n-1)
     * @param meetings meetings[i] = [start, end]
     * @return         the room that hosted the most meetings (smallest index on ties)
     */
    fun mostBooked(n: Int, meetings: Array<IntArray>): Int {
        // Sort meetings by start time
        meetings.sortWith(compareBy { it[0] })

        val roomUsage = IntArray(n)
        val busyRooms = PriorityQueue<Room>(compareBy({ it.endTime }, { it.index }))
        val availableRooms = PriorityQueue<Int>()

        // Initialize available rooms
        for (i in 0 until n) availableRooms.add(i)

        for ((start, end) in meetings.map { it[0].toLong() to it[1].toLong() }) {
            val duration = end - start

            // Free up any rooms that are now available
            while (busyRooms.isNotEmpty() && busyRooms.peek().endTime <= start) {
                availableRooms.add(busyRooms.poll().index)
            }

            if (availableRooms.isNotEmpty()) {
                // If a room is available, use it
                val room = availableRooms.poll()
                busyRooms.add(Room(start + duration, room))
                roomUsage[room]++
            } else {
                // If all rooms are busy, use the one that will become available first
                val earliestRoom = busyRooms.poll()
                // The new end time is the earliest available time plus the duration
                busyRooms.add(Room(earliestRoom.endTime + duration, earliestRoom.index))
                roomUsage[earliestRoom.index]++
            }
        }

        // Find the room with maximum usage (if tied, return the smallest index)
        var maxUsage = -1
        var result = -1
        for (i in 0 until n) {
            if (roomUsage[i] > maxUsage) {
                maxUsage = roomUsage[i]
                result = i
            }
        }
        return result
    }
}
```

```java
import java.util.*;

public class MeetingRoomsIII {
    private record Busy(long endTime, int index) {}

    /**
     * @param n        number of rooms (0..n-1)
     * @param meetings meetings[i] = [start, end]
     * @return         the room that hosted the most meetings (smallest index on ties)
     */
    public int mostBooked(int n, int[][] meetings) {
        Arrays.sort(meetings, Comparator.comparingInt(m -> m[0]));

        int[] usage = new int[n];
        PriorityQueue<Busy> busy = new PriorityQueue<>(
            Comparator.comparingLong(Busy::endTime).thenComparingInt(Busy::index));
        PriorityQueue<Integer> free = new PriorityQueue<>();

        for (int i = 0; i < n; i++) free.offer(i);

        for (int[] m : meetings) {
            long start = m[0], duration = m[1] - m[0];

            while (!busy.isEmpty() && busy.peek().endTime() <= start) {
                free.offer(busy.poll().index());            // release freed rooms
            }

            if (!free.isEmpty()) {
                int room = free.poll();                     // lowest-numbered free room
                busy.offer(new Busy(start + duration, room));
                usage[room]++;
            } else {
                Busy earliest = busy.poll();                // delay into earliest-freed room
                busy.offer(new Busy(earliest.endTime() + duration, earliest.index()));
                usage[earliest.index()]++;
            }
        }

        int max = -1, result = -1;

        for (int i = 0; i < n; i++) {
            if (usage[i] > max) { max = usage[i]; result = i; }
        }

        return result;
    }
}
```

```cpp
#include <algorithm>
#include <functional>
#include <queue>
#include <vector>

class MeetingRoomsIII {
    struct Busy { long long endTime; int index; };
    struct BusyCmp { bool operator()(const Busy& a, const Busy& b) const {
        return a.endTime > b.endTime || (a.endTime == b.endTime && a.index > b.index);
    }};

public:
    /**
     * @param n        number of rooms (0..n-1)
     * @param meetings meetings[i] = [start, end]
     * @return         the room that hosted the most meetings (smallest index on ties)
     */
    int mostBooked(int n, std::vector<std::vector<int>>& meetings) {
        std::sort(meetings.begin(), meetings.end());

        std::vector<int> usage(n, 0);
        std::priority_queue<Busy, std::vector<Busy>, BusyCmp> busy;
        std::priority_queue<int, std::vector<int>, std::greater<int>> free;

        for (int i = 0; i < n; i++) free.push(i);

        for (auto& m : meetings) {
            long long start = m[0], duration = m[1] - m[0];

            while (!busy.empty() && busy.top().endTime <= start) {
                free.push(busy.top().index);                // release freed rooms
                busy.pop();
            }

            if (!free.empty()) {
                int room = free.top(); free.pop();          // lowest-numbered free room
                busy.push({start + duration, room});
                usage[room]++;
            } else {
                Busy earliest = busy.top(); busy.pop();     // delay into earliest-freed room
                busy.push({earliest.endTime + duration, earliest.index});
                usage[earliest.index]++;
            }
        }

        int max = -1, result = -1;

        for (int i = 0; i < n; i++) {
            if (usage[i] > max) { max = usage[i]; result = i; }
        }

        return result;
    }
};
```

```python
import heapq

def most_booked(n: int, meetings: list[list[int]]) -> int:
    """
    @param n:        number of rooms (0..n-1)
    @param meetings: meetings[i] = [start, end]
    @return:         the room that hosted the most meetings (smallest index on ties)
    """
    meetings.sort()                                    # by start time
    usage = [0] * n
    busy = []                                          # (endTime, index)
    free = list(range(n))
    heapq.heapify(free)

    for start, end in meetings:
        duration = end - start

        while busy and busy[0][0] <= start:            # release freed rooms
            heapq.heappush(free, heapq.heappop(busy)[1])

        if free:
            room = heapq.heappop(free)                 # lowest-numbered free room
            heapq.heappush(busy, (start + duration, room))
            usage[room] += 1
        else:
            earliest_end, room = heapq.heappop(busy)   # delay into earliest-freed room
            heapq.heappush(busy, (earliest_end + duration, room))
            usage[room] += 1

    return usage.index(max(usage))
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param n        number of rooms (0..n-1)
    /// @param meetings meetings[i] = [start, end]
    /// @return         the room that hosted the most meetings (smallest index on ties)
    pub fn most_booked(n: i32, mut meetings: Vec<Vec<i32>>) -> i32 {
        meetings.sort_unstable();

        let n = n as usize;
        let mut usage = vec![0i32; n];
        let mut busy: BinaryHeap<Reverse<(i64, usize)>> = BinaryHeap::new();
        let mut free: BinaryHeap<Reverse<usize>> = (0..n).map(Reverse).collect();

        for m in meetings {
            let (start, duration) = (m[0] as i64, (m[1] - m[0]) as i64);

            while busy.peek().is_some_and(|&Reverse((end_time, _))| end_time <= start) {
                if let Some(Reverse((_, idx))) = busy.pop() {
                    free.push(Reverse(idx));
                }
            }

            if let Some(Reverse(room)) = free.pop() {
                busy.push(Reverse((start + duration, room)));
                usage[room] += 1;
            } else if let Some(Reverse((end_time, room))) = busy.pop() {
                busy.push(Reverse((end_time + duration, room)));
                usage[room] += 1;
            }
        }

        usage
            .iter()
            .enumerate()
            .max_by_key(|&(i, &count)| (count, Reverse(i)))
            .map_or(0, |(i, _)| i as i32)
    }
}
```

## Dry run

**Input:** `n = 2`, `meetings = [[0, 10], [1, 5], [2, 7], [3, 4]]`.

```
meetings sorted: [0, 10], [1, 5], [2, 7], [3, 4]
free = {0, 1}, busy = {}

[0, 10] dur = 10: release none; assign room 0 -> busy = {(10, 0)}, usage[0] = 1
[1, 5]  dur = 4:  release none; assign room 1 -> busy = {(5, 1), (10, 0)}, usage[1] = 1
[2, 7]  dur = 5:  release none; free empty -> delay into (5, 1), new end = 5 + 5 = 10
                  busy = {(10, 0), (10, 1)}, usage[1] = 2
[3, 4]  dur = 1:  release none; free empty -> delay into (10, 0) (tie broken by index 0), new end = 11
                  busy = {(10, 1), (11, 0)}, usage[0] = 2

usage = [2, 2] -> tie -> return 0
```

Two details govern the outcome: `[2, 7]` shifts to `[5, 10]` while preserving its duration of 5, and `[3, 4]` selects room `0` over room `1` at $t = 10$ because the `(endTime, index)` comparator breaks ties by lowest room index.

## Complexity

Let $m$ be the number of meetings and $n$ be the number of rooms.

**Time.** Sorting $m$ meetings requires $O(m \log m)$ time, and each meeting performs a constant number of amortized heap operations over heaps of size at most $n$:

$$
T(m, n) = O(m \log m + m \log n)
$$

In the algorithm, the $O(m \log m)$ term is the upfront sort by meeting start time, and the $O(m \log n)$ term accounts for every room moving between `busyRooms` and `availableRooms` at most once per meeting assignment.

**Space.** Both heaps and the usage counter array store at most $n$ entries:

$$
S(m, n) = O(n)
$$

Because every room sits in either `availableRooms` or `busyRooms` (never both), the combined size of both heaps is always exactly $n$.

## Variants and follow-ups

- **Single Threaded CPU** ([7.7](single-threaded-cpu.md)): applies an event-driven ready heap to non-preemptive task scheduling.
- **IPO** ([7.5](ipo.md)): uses the same sorted-gate plus priority-heap structure with capital as the gate.
- **Meeting Rooms II:** counts the peak number of concurrent meetings using a single min-heap of end times without delay logic.
- **Boundary condition (`<= start`):** Because meetings occupy half-open intervals `[start, end)`, a room whose previous meeting ends at `start` is immediately available. Using strict `<` would erroneously treat that room as occupied and cascade incorrect delays into subsequent assignments.
