# 18.11 My Calendar

> **Source:** [`src/main/kotlin/tree/bst/MyCalendar.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/MyCalendar.kt) (alongside `tree/segment/MyCalendar_II.kt`, the double-booking variant)
> **Pattern:** TreeMap floor/ceiling · **Core page**

## The Problem

Design a calendar `MyCalendar` that stores mutually disjoint half-open time intervals:

- `MyCalendar()`: initializes an empty calendar.
- `book(start, end)`: attempts to schedule the half-open interval $[start, end)$. Returns `true` and records the interval if it does **not overlap** any previously accepted booking; otherwise returns `false` and leaves the calendar unchanged. Two half-open intervals $[a, b)$ and $[c, d)$ overlap if and only if $a < d$ and $c < b$ (touching endpoints such as $[10, 20)$ and $[20, 30)$ do not overlap).

- Constraints: at most $10^3$ calls to `book`; $0 \le start < end \le 10^9$.

## Examples

### Example 1 (Overlap Rejection and Touching Endpoint Acceptance)

- **Input:**
  ```
  ["MyCalendar", "book", "book", "book"]
  [[], [10, 20], [15, 25], [20, 30]]
  ```
- **Output:** `[null, true, false, true]`
- **Explanation:** `book(10, 20)` has no predecessor or successor in the empty `TreeMap`, so it inserts `10 -> 20` and returns `true`. `book(15, 25)` checks predecessor `floorEntry(15) = (10, 20)`; since `15 < 20`, the intervals overlap on `[15, 20)` and the call returns `false`. `book(20, 30)` checks predecessor `(10, 20)`: `20 < 20` is false and there is no successor, so it inserts `20 -> 30` and returns `true`.

### Example 2 (Gap Insertion and Successor-Side Conflict)

- **Input:**
  ```
  ["MyCalendar", "book", "book", "book", "book"]
  [[], [30, 40], [10, 20], [20, 30], [5, 12]]
  ```
- **Output:** `[null, true, true, true, false]`
- **Explanation:** `book(30, 40)` inserts `{30: 40}` and returns `true`. `book(10, 20)` checks successor `ceilingEntry(10) = (30, 40)`; since `30 < 20` is false, it inserts `10 -> 20` and returns `true`. `book(20, 30)` sits cleanly between predecessor `(10, 20)` (`20 < 20` false) and successor `(30, 40)` (`30 < 30` false), inserting `20 -> 30` and returning `true`. Finally, `book(5, 12)` has no predecessor, but its successor `ceilingEntry(5) = (10, 20)` satisfies `10 < 12`, so it conflicts on `[10, 12)` and returns `false`.

<figure>
<img src="../figures/ch18_my_calendar.svg" alt="My Calendar diagram"/>
</figure>

## Intuition: Adjacency-Only Conflicts via Ordered Neighbors

Suppose the calendar already holds `[10, 20)`. When `[15, 25)` arrives, checking its immediate predecessor `[10, 20)` sees `15 < 20`, so `[15, 25)` overlaps and is rejected immediately. When `[20, 30)` arrives next, its immediate predecessor `[10, 20)` ends at `20`: because intervals are half-open, `20 < 20` is false, so `[20, 30)` touches cleanly without overlap and is inserted as `20 -> 30`.

Storing $n$ accepted bookings in an unsorted list forces every `book(start, end)` call to scan all $n$ prior intervals for intersections, degrading $n$ bookings to $O(n^2)$ time. Because accepted intervals never overlap, however, checking every existing booking is redundant.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintaining accepted bookings in a balanced BST (`TreeMap<start, end>`) imposes a strict total order on both start times and end times. For any candidate interval $[s, e)$, only two stored intervals can possibly intersect it: its immediate predecessor `floorEntry(s)` (latest start $\le s$) and its immediate successor `ceilingEntry(s)` (earliest start $\ge s$). Checking those two neighbors decides legality in $O(\log n)$ time.

</div>

The state table below traces `book` across three requests:

| Call | `TreeMap` Before | `prev = floorEntry(s)` | `next = ceilingEntry(s)` | Conflict Test | Result |
|---|---|---|---|---|---|
| `book(10, 20)` | `{}` | `null` | `null` | none | `true`, insert `10 -> 20` |
| `book(15, 25)` | `{10: 20}` | `10 -> 20` | `null` | `15 < 20` (overlap) | `false` |
| `book(20, 30)` | `{10: 20}` | `10 -> 20` | `null` | `20 < 20` is `false` | `true`, insert `20 -> 30` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Because intervals are half-open $[start, end)$, touching endpoints such as $[10, 20)$ and $[20, 30)$ do *not* overlap. The conflict predicates must therefore use strict inequalities (`startTime < prev.value` and `next.key < endTime`); using `<=` would erroneously reject adjacent bookings.

</div>

```kotlin
class MyCalendar() {
    private val calender = TreeMap<Int, Int>()      // start -> end

    fun book(startTime: Int, endTime: Int): Boolean {
        val prev = calender.floorEntry(startTime)    // latest start <= ours
        val next = calender.ceilingEntry(startTime)  // earliest start >= ours

        val hasAnOverlapWithPrev = prev?.let { startTime < it.value } ?: false
        val hasAnOverlapWithNext = next?.let { it.key < endTime } ?: false

        return when {
            hasAnOverlapWithPrev || hasAnOverlapWithNext -> false
            else -> {
                calender[startTime] = endTime
                true
            }
        }
    }
}
```

**Why only two neighbors need inspection?** Consider all existing disjoint bookings $[a, b)$ sorted by start time $a$, and a candidate interval $[s, e)$ with start $s$ and exclusive end $e$. The candidate can intersect $[a, b)$ only if $a < e$ and $s < b$. Among all stored intervals with $a \le s$, let $[a_{\text{prev}}, b_{\text{prev}})$ be the predecessor with maximum start $a_{\text{prev}}$ (`floorEntry(s)`); because stored intervals are disjoint, it also has the maximum end time $b_{\text{prev}}$, so if $s \ge b_{\text{prev}}$, no earlier interval can reach $s$. Symmetrically, among all stored intervals with $a \ge s$, let $[a_{\text{next}}, b_{\text{next}})$ be the successor with minimum start $a_{\text{next}}$ (`ceilingEntry(s)`); if $a_{\text{next}} \ge e$, no later interval can start before $e$. In the algorithm, those two inequalities correspond directly to testing `startTime < prev.value` and `next.key < endTime`, reflecting the adjacency-only conflict principle for intervals discussed in [11.x](../ch11-greedy/pattern-primer.md).

## Approach 1: Linear Scan Over All Bookings

Storing accepted bookings in an unsorted list and testing each candidate against every stored interval is straightforward and correct, but requires $O(n)$ time per `book` call ($O(n^2)$ total across $n$ bookings).

## Approach 2: Balanced BST Floor and Ceiling Lookups (Optimal)

```kotlin
import java.util.*

class MyCalendar() {
    private val calender = TreeMap<Int, Int>()      // start -> end

    /**
     * @param startTime interval start (inclusive)
     * @param endTime   interval end (exclusive)
     * @return          true iff booked without overlap
     */
    fun book(startTime: Int, endTime: Int): Boolean {
        val prev = calender.floorEntry(startTime)
        val next = calender.ceilingEntry(startTime)

        val hasAnOverlapWithPrev = prev?.let { startTime < it.value } ?: false
        val hasAnOverlapWithNext = next?.let { it.key < endTime } ?: false

        return when {
            hasAnOverlapWithPrev || hasAnOverlapWithNext -> false
            else -> {
                calender[startTime] = endTime
                true
            }
        }
    }
}
```

```java
import java.util.*;

public class MyCalendar {
    private final TreeMap<Integer, Integer> cal = new TreeMap<>();

    /**
     * @param startTime interval start (inclusive)
     * @param endTime   interval end (exclusive)
     * @return          true iff booked without overlap
     */
    public boolean book(int startTime, int endTime) {
        Map.Entry<Integer, Integer> prev = cal.floorEntry(startTime);
        Map.Entry<Integer, Integer> next = cal.ceilingEntry(startTime);

        if (prev != null && startTime < prev.getValue()) return false;
        if (next != null && next.getKey() < endTime) return false;

        cal.put(startTime, endTime);
        return true;
    }
}
```

```cpp
#include <map>

class MyCalendar {
    std::map<int, int> cal;

public:
    /**
     * @param startTime interval start (inclusive)
     * @param endTime   interval end (exclusive)
     * @return          true iff booked without overlap
     */
    bool book(int startTime, int endTime) {
        auto it = cal.upper_bound(startTime);       // first start > ours

        if (it != cal.end() && it->first < endTime) return false;   // next overlaps
        if (it != cal.begin()) {
            auto prev = std::prev(it);              // last start <= ours
            if (startTime < prev->second) return false;             // prev overlaps
        }

        cal[startTime] = endTime;
        return true;
    }
};
```

```python
from bisect import bisect_left

class MyCalendar:
    """start-time sorted list of (start, end)"""

    def __init__(self):
        self.bookings = []

    def book(self, start_time: int, end_time: int) -> bool:
        i = bisect_left(self.bookings, (start_time, end_time))

        if i > 0 and start_time < self.bookings[i - 1][1]:
            return False                       # prev overlaps
        if i < len(self.bookings) and self.bookings[i][0] < end_time:
            return False                       # next overlaps

        self.bookings.insert(i, (start_time, end_time))
        return True
```

```rust
use std::collections::BTreeMap;

struct MyCalendar {
    cal: BTreeMap<i32, i32>,
}

impl MyCalendar {
    fn new() -> Self { Self { cal: BTreeMap::new() } }

    /// @param start_time interval start (inclusive)
    /// @param end_time   interval end (exclusive)
    /// @return           true iff booked without overlap
    fn book(&mut self, start_time: i32, end_time: i32) -> bool {
        if let Some((_, &prev_end)) = self.cal.range(..=start_time).next_back() {
            if start_time < prev_end { return false; }      // prev overlaps
        }
        if let Some((&next_start, _)) = self.cal.range(start_time..).next() {
            if next_start < end_time { return false; }      // next overlaps
        }

        self.cal.insert(start_time, end_time);
        true
    }
}
```

## Dry run

**Input:** `book(10,20); book(15,25); book(20,30)`.

```
book(10,20): floor(10)=none.  ceiling(10)=none.  insert {10:20}.  -> true
book(15,25): floor(15)=(10,20): 15 < 20 -> OVERLAP.  -> false ✓
book(20,30): floor(20)=(10,20): 20 < 20? no (half-open!).  ceiling(20)=none.  insert.  -> true ✓
```

The two neighbor checks capture every possible conflict. The candidate $[15, 25)$ collides with its floor entry $[10, 20)$ because $15 < 20$, whereas $[20, 30)$ touches the floor boundary at $20$, which is valid under half-open $[start, end)$ semantics and is therefore admitted by the strict comparison `startTime < it.value`. Subsequent queries such as `book(12, 18)` are rejected by the floor entry $(10, 20)$, while `book(5, 8)` clears both neighbor checks and is inserted cleanly regardless of arrival order.

## Complexity

**Time.** Each booking performs two balanced binary search tree lookups (`floorEntry` and `ceilingEntry`) and at most one insertion:

$$
T(n) = O(\log n)
$$

**Space.** The tree stores one key-value pair per accepted booking:

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **My Calendar II ([18.21](my-calendar-ii.md)):** Permits double-bookings while rejecting triple-bookings, generalizing the binary conflict test to a range-maximum threshold via a lazy segment tree.
- **Non-Overlapping Intervals ([11.9](../ch11-greedy/non-overlapping-intervals.md)):** The offline greedy counterpart for static interval sets where all intervals are known in advance.
- **Meeting Rooms ([11.3](../ch11-greedy/meeting-rooms.md)):** The static feasibility problem of determining whether all intervals in a given batch are mutually disjoint.
- **Interview follow-up:** When asked why floor and ceiling lookups outperform linear scanning, the core argument is locality under sorted order. Any existing interval overlapping $[s, e)$ must either begin at or before $s$ and extend past $s$ (which must include the floor entry) or begin at or after $s$ and before $e$ (which must include the ceiling entry). All other intervals are provably disjoint by the sorted invariant, reducing each conflict check from $O(n)$ to two $O(\log n)$ tree operations.
