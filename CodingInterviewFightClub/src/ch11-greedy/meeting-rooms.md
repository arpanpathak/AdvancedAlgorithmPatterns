# 11.3 Meeting Rooms

> **Source:** [`src/main/kotlin/greedy/MeetingRooms.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MeetingRooms.kt)
> **Pattern:** sort + adjacency check · **Core page**

## The Problem

Given an array of meeting time intervals `intervals[i] = [start, end]` representing half-open intervals `[start, end)` (so touching endpoints such as `[0, 5]` and `[5, 10]` do not conflict), return `true` if a single person can attend **all** meetings without any overlap, and `false` otherwise.

- Constraints: $0 \le n \le 10^4$; $0 \le \text{start} < \text{end} \le 10^6$.

## Examples

```
Example 1:
Input:  intervals = [[0, 30], [5, 10], [15, 20]]
Output: false
Explanation:
  Meeting [0, 30] runs while [5, 10] begins at time 5 (5 < 30).
  Because a single person cannot attend overlapping meetings, return false.

Example 2:
Input:  intervals = [[7, 10], [2, 4]]
Output: true
Explanation:
  Sorted by start time, the schedule is [2, 4] followed by [7, 10].
  Because 4 <= 7, no meetings overlap and one person can attend all of them.
```

<figure>
<img src="../figures/ch11_meeting_rooms.svg" alt="Meeting Rooms diagram"/>
</figure>

## Intuition: Overlaps Appear Between Adjacent Sorted Intervals

Place the meetings on a timeline ordered by start time. For `[[7, 10], [2, 4]]`, sorting yields `[2, 4]` followed by `[7, 10]`: the first meeting finishes at `4`, well before the next starts at `7`, so one person can attend both. For `[[0, 30], [5, 10], [15, 20]]`, the immediate neighbor `[5, 10]` begins at `5` while `[0, 30]` runs until `30`, immediately revealing a conflict without ever comparing `[0, 30]` against `[15, 20]`.

With $n$ unsorted intervals, testing every pair directly requires $\binom{n}{2} = \Theta(n^2)$ comparisons because any interval at index $i$ can conflict with any interval at index $j$. Most of those comparisons are wasted on meetings that lie far apart on the timeline.

Sorting the $n$ intervals in non-decreasing order of start time establishes a monotonicity invariant that collapses global pairwise conflict detection into a local adjacency scan. Let the sorted sequence be $I_0, I_1, \dots, I_{n-1}$ with $I_0.\text{start} \le I_1.\text{start} \le \dots \le I_{n-1}.\text{start}$. Suppose some non-adjacent pair $(I_a, I_c)$ with $0 \le a < c < n$ overlaps; then $I_c.\text{start} < I_a.\text{end}$. Because start times are non-decreasing, $I_{a+1}.\text{start} \le I_c.\text{start} < I_a.\text{end}$, so the adjacent pair $(I_a, I_{a+1})$ also overlaps. By contraposition:

$$
\text{No adjacent pair overlaps} \iff \text{no pair of intervals overlaps.}
$$

In code, this equivalence means a single forward pass checking `intervals[i + 1][0] < intervals[i][1]` across $0 \le i < n - 1$ can return `false` on the first adjacent conflict and `true` if the scan finishes without finding one.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting intervals by start time establishes the monotonicity invariant $I_a.\text{start} \le I_{a+1}.\text{start} \le I_c.\text{start}$ for all $a < c$. Any overlap between non-adjacent intervals forces an overlap between adjacent intervals, so a single linear adjacency pass is both necessary and sufficient.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Intervals are half-open (`[start, end)`), so touching endpoints such as `[0, 5]` and `[5, 10]` do *not* overlap: a meeting finishing at time `5` vacates the schedule before the next begins at time `5`. Using `<=` instead of strict `<` produces false negatives on back-to-back meetings. In addition, inputs with $n \le 1$ contain zero adjacent pairs and trivially return `true`.

</div>

### State Progression

Tracing `intervals = [[10, 15], [0, 5], [5, 10], [8, 12]]` after sorting by start time to `[[0, 5], [5, 10], [8, 12], [10, 15]]` illustrates both touching endpoints and an early conflict exit:

| Step (`i`) | Current `intervals[i]` | Next `intervals[i + 1]` | Condition `next.start < curr.end` | Action |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `[0, 5]` | `[5, 10]` | `5 < 5` (false; touching endpoints) | Continue scan |
| `1` | `[5, 10]` | `[8, 12]` | `8 < 10` (true; overlap on `[8, 10)`) | Return `false` immediately |

**Structural pattern.** Sorting once establishes an invariant that turns a global pairwise relation into a local adjacency check. This is the feasibility counterpart in the [interval family](pattern-primer.md); [11.4](meeting-rooms-ii.md) extends the same structure from a boolean test to counting the maximum simultaneous overlap.

## Approach 1: Pairwise Overlap Check

Compare every pair of intervals $(i, j)$ with $i < j$ for overlap. This requires $O(n^2)$ time and $O(1)$ auxiliary space.

## Approach 2: Sort and Adjacent Check (Optimal)

Sort the intervals by start time and verify that each interval starts no earlier than the previous interval ends.

```kotlin
class MeetingRooms {
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          true iff no two intervals overlap
     */
    fun canAttendMeetings(intervals: Array<IntArray>): Boolean {
        intervals.sortBy { it[0] }                     // sort by start time

        for (i in 0 until intervals.size - 1) {
            if (intervals[i + 1][0] < intervals[i][1]) {   // next starts before this ends
                return false
            }
        }
        return true
    }
}
```

```java
import java.util.*;

public class MeetingRooms {
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          true iff no two intervals overlap
     */
    public boolean canAttendMeetings(int[][] intervals) {
        Arrays.sort(intervals, Comparator.comparingInt(a -> a[0]));   // sort by start

        for (int i = 0; i < intervals.length - 1; i++) {
            if (intervals[i + 1][0] < intervals[i][1]) {   // next starts before this ends
                return false;
            }
        }

        return true;
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class MeetingRooms {
public:
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          true iff no two intervals overlap
     */
    bool canAttendMeetings(std::vector<std::vector<int>>& intervals) {
        std::sort(intervals.begin(), intervals.end());           // sort by start

        for (int i = 0; i < (int)intervals.size() - 1; i++) {
            if (intervals[i + 1][0] < intervals[i][1]) {         // next starts before this ends
                return false;
            }
        }

        return true;
    }
};
```

```python
def can_attend_meetings(intervals: list[list[int]]) -> bool:
    """
    @param intervals: intervals[i] = [start, end], half-open
    @return:          true iff no two intervals overlap
    """
    intervals.sort()                             # sort by start

    for i in range(len(intervals) - 1):
        if intervals[i + 1][0] < intervals[i][1]:   # next starts before this ends
            return False

    return True
```

```rust
impl Solution {
    /// @param intervals intervals[i] = [start, end], half-open
    /// @return          true iff no two intervals overlap
    pub fn can_attend_meetings(mut intervals: Vec<Vec<i32>>) -> bool {
        intervals.sort_unstable();
        intervals.windows(2).all(|w| w[1][0] >= w[0][1])
    }
}
```

## Dry Run

**Input:** `intervals = [[0,30],[5,10],[15,20]]`.

```
sorted: [[0,30],[5,10],[15,20]]
i=0: next.start 5 < current.end 30 -> OVERLAP -> return false ✓
```

**Input:** `intervals = [[7,10],[2,4]]`.

```
sorted: [[2,4],[7,10]]
i=0: next.start 7 < current.end 4? no -> continue
no overlap -> return true ✓
```

After sorting, `[0,30]` is immediately followed by `[5,10]`, so the conflict is detected at distance one without inspecting non-adjacent pairs.

## Complexity

Let $n$ denote the number of meeting intervals.

**Time.** Sorting the $n$ intervals ($O(n \log n)$) dominates the linear adjacency scan ($O(n)$):

$$
T(n) = O(n \log n)
$$

**Space.** In-place sorting uses constant auxiliary space (excluding stack frames of the sorting implementation):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Meeting Rooms II ([11.4](meeting-rooms-ii.md)):** Uses the same start-time ordering, counting the maximum concurrent overlap rather than returning a boolean.
- **Merge Intervals ([3.4](../ch03-arrays/merge-intervals.md)):** Applies the same sorted adjacency structure, merging overlapping neighbors instead of rejecting them.
- **Insert Interval ([3.5](../ch03-arrays/insert-interval.md)):** Inserts one interval into an already sorted list using the same adjacency test.
- **Why sorting collapses pairwise checks to adjacent checks:** If two non-adjacent intervals $I_a$ and $I_c$ ($a < c$) overlap, then $I_c.\text{start} < I_a.\text{end}$. Because start times are sorted, $I_{a+1}.\text{start} \le I_c.\text{start} < I_a.\text{end}$, so the adjacent pair $(I_a, I_{a+1})$ also overlaps.
