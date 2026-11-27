# 11.14 Employee Free Time

> **Source**: [`src/main/kotlin/sorting/EmployeeFreeTime.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sorting/EmployeeFreeTime.kt)
> **Pattern**: flatten, merge, and extract gaps · **Core page**

## The Problem

Given a list `schedule` where `schedule[i]` is a list of non-overlapping busy intervals `[start, end]` (with `start < end`, sorted by start time) representing employee `i`'s working hours, return all **finite** positive-length time intervals `[a, b]` (`a < b`) during which **every** employee is free, sorted in ascending order. Infinite intervals before the earliest start time (such as `(-inf, minStart]`) and after the latest end time (such as `[maxEnd, +inf)`) are excluded.

- Constraints: total number of intervals across all employees $N \le 10^5$; $0 \le \text{start} < \text{end} \le 10^8$.

## Examples

```
Example 1:
Input:  schedule = [[[1, 2], [5, 6]], [[1, 3]], [[4, 10]]]
Output: [[3, 4]]
Explanation:
  Flattening and sorting all busy intervals yields: [1, 2], [1, 3], [4, 10], [5, 6].
  Merging overlapping busy intervals produces [1, 3] and [4, 10].
  The only finite positive-length gap between merged busy blocks is [3, 4].

Example 2:
Input:  schedule = [[[1, 3], [6, 7]], [[2, 4]], [[2, 5], [9, 12]]]
Output: [[5, 6], [7, 9]]
Explanation:
  Flattening and sorting yields: [1, 3], [2, 4], [2, 5], [6, 7], [9, 12].
  Merging overlapping busy intervals produces [1, 5], [6, 7], and [9, 12].
  The finite gaps between consecutive busy blocks are [5, 6] and [7, 9].
```

<figure>
<img src="../figures/ch11_employee_free_time.svg" alt="Employee Free Time diagram"/>
</figure>

## Intuition: Merge All Intervals and Collect the Gaps

Consider the three employees in `schedule = [[[1, 2], [5, 6]], [[1, 3]], [[4, 10]]]`. Plotting every busy block on one shared timeline covers `[1, 2]` and `[1, 3]` (which merge into `[1, 3]`) alongside `[4, 10]` and `[5, 6]` (which merge into `[4, 10]`). Between the earliest and latest busy times, the single uncovered stretch is `[3, 4]`. Which employee owns which block has no effect on where those uncovered gaps fall.

Computing each employee's individual free intervals and intersecting $k$ separate free-time lists pairwise requires tracking $k$ boundaries simultaneously and wastes work on intermediate intersections that are later eliminated by another employee's busy block. De Morgan's law formalizes the timeline view: for $k$ employees, let $B_e$ denote the union of employee $e$'s busy intervals and let $\overline{B_e}$ denote employee $e$'s free time. A point in time is free for *all* $k$ employees if and only if it belongs to the complement of the union of all busy intervals:

$$
\bigcap_{e=1}^{k} \overline{B_e} = \overline{\bigcup_{e=1}^{k} B_e}.
$$

In the algorithm, this identity eliminates per-employee tracking: flattening all $N$ busy intervals into a single list and sorting by start time reduces the problem to computing one interval union (as in [3.4](../ch03-arrays/merge-intervals.md)) and emitting every gap between consecutive disjoint components.

**Running-frontier invariant.** Let `prevEnd` maintain the maximum end coordinate among all intervals processed so far in start-time order, and let `[start, end]` denote the current interval. Because every subsequent interval starts at or after `start`, the union of processed intervals ends at `prevEnd`. When `start > prevEnd`, no earlier interval reaches past `prevEnd` and no later interval begins before `start`, so `[prevEnd, start]` is guaranteed to be a maximal common free interval. Updating `prevEnd = max(prevEnd, end)` then absorbs overlapping or nested intervals in $O(1)$ time per interval.

<div class="callout keyidea">
<span class="label">Key idea</span>

By De Morgan's law, common free time is the complement of the union of all busy intervals. Flattening all schedules, sorting by start time, and maintaining the running maximum end time `prevEnd` extracts every positive-length common free gap in a single linear pass.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Touching busy intervals such as `[1, 2]` and `[2, 3]` leave a zero-length boundary rather than a positive-length free interval, so the gap condition must be strict (`start > prevEnd`, *not* `>=`). In addition, `prevEnd` must be updated via `max(prevEnd, end)` rather than `end`, because a short nested interval (such as `[5, 6]` inside `[4, 10]`) must not shrink the union's frontier. Guard against an empty flattened list before indexing `allIntervals[0]`.

</div>

### State Progression

Tracing `schedule = [[[1, 2], [5, 6]], [[1, 3]], [[4, 10]]]` after flattening and sorting to `[1, 2], [1, 3], [4, 10], [5, 6]`:

| Step | Interval `[start, end]` | `prevEnd` before | Condition `start > prevEnd` | Gap Emitted | `prevEnd` after |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `[1, 2]` | N/A | N/A | none | `2` |
| `1` | `[1, 3]` | `2` | `1 > 2` (false; overlap) | none | `max(2, 3) = 3` |
| `2` | `[4, 10]` | `3` | `4 > 3` (true; disjoint) | `[3, 4]` | `max(3, 10) = 10` |
| `3` | `[5, 6]` | `10` | `5 > 10` (false; nested) | none | `max(10, 6) = 10` |

The resulting single-pass scan implements this invariant directly:

```kotlin
val allIntervals = schedule.flatten().sortedBy { it.start }
val freeTime = arrayListOf<Interval>()
var prevEnd = allIntervals[0].end

for (i in 1 until allIntervals.size) {
    val (start, end) = allIntervals[i].start to allIntervals[i].end

    if (start > prevEnd) freeTime.add(Interval(prevEnd, start))   // a gap!
    prevEnd = maxOf(prevEnd, end)
}
```

## Approach 1: Sort, Merge, and Extract Gaps (Optimal)

```kotlin
class EmployeeFreeTime {
    class Interval(var start: Int, var end: Int)

    /**
     * @param schedule per-employee busy intervals
     * @return         common free intervals
     */
    fun employeeFreeTime(schedule: ArrayList<ArrayList<Interval>>): ArrayList<Interval> {
        val allIntervals = schedule.flatten().sortedBy { it.start }
        val freeTime = arrayListOf<Interval>()

        var prevEnd = allIntervals[0].end

        for (i in 1 until allIntervals.size) {
            val (start, end) = allIntervals[i].start to allIntervals[i].end

            if (start > prevEnd) freeTime.add(Interval(prevEnd, start))
            prevEnd = maxOf(prevEnd, end)
        }
        return freeTime
    }
}
```

```java
import java.util.*;

public class EmployeeFreeTime {
    /**
     * @param schedule per-employee busy intervals
     * @return         common free intervals
     */
    public List<int[]> employeeFreeTime(List<List<int[]>> schedule) {
        List<int[]> all = new ArrayList<>();

        for (List<int[]> emp : schedule) all.addAll(emp);
        all.sort((a, b) -> a[0] - b[0]);

        List<int[]> free = new ArrayList<>();
        int prevEnd = all.get(0)[1];

        for (int i = 1; i < all.size(); i++) {
            int start = all.get(i)[0], end = all.get(i)[1];

            if (start > prevEnd) free.add(new int[]{prevEnd, start});
            prevEnd = Math.max(prevEnd, end);
        }

        return free;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class EmployeeFreeTime {
public:
    /**
     * @param schedule per-employee busy intervals
     * @return         common free intervals
     */
    std::vector<std::vector<int>> employeeFreeTime(std::vector<std::vector<std::vector<int>>>& schedule) {
        std::vector<std::vector<int>> all;

        for (auto& emp : schedule)
            for (auto& iv : emp) all.push_back(iv);

        std::sort(all.begin(), all.end(), [](auto& a, auto& b) { return a[0] < b[0]; });

        std::vector<std::vector<int>> free;
        int prevEnd = all[0][1];

        for (int i = 1; i < (int)all.size(); i++) {
            int start = all[i][0], end = all[i][1];

            if (start > prevEnd) free.push_back({prevEnd, start});
            prevEnd = std::max(prevEnd, end);
        }

        return free;
    }
};
```

```python
def employee_free_time(schedule: list[list[list[int]]]) -> list[list[int]]:
    """
    @param schedule: per-employee busy intervals
    @return:         common free intervals
    """
    all_intervals = sorted(iv for emp in schedule for iv in emp)
    free = []

    prev_end = all_intervals[0][1]

    for start, end in all_intervals[1:]:
        if start > prev_end:
            free.append([prev_end, start])
        prev_end = max(prev_end, end)

    return free
```

```rust
impl Solution {
    /// @param schedule per-employee busy intervals
    /// @return         common free intervals
    pub fn employee_free_time(schedule: Vec<Vec<Vec<i32>>>) -> Vec<Vec<i32>> {
        let mut all: Vec<Vec<i32>> = schedule.into_iter().flatten().collect();
        all.sort_unstable_by_key(|iv| iv[0]);

        let mut free = Vec::new();
        let Some(first) = all.first() else {
            return free;
        };
        let mut prev_end = first[1];

        for iv in &all[1..] {
            if iv[0] > prev_end {
                free.push(vec![prev_end, iv[0]]);
            }
            prev_end = prev_end.max(iv[1]);
        }

        free
    }
}
```

## Dry Run

**Input:** `schedule = [[[1, 2], [5, 6]], [[1, 3]], [[4, 10]]]`.

```
flatten + sort: [1, 2], [1, 3], [4, 10], [5, 6]
prevEnd = 2
[1, 3]:  start 1 <= 2 (overlap).  prevEnd = 3.
[4, 10]: start 4 > 3  -> FREE [3, 4].  prevEnd = 10.
[5, 6]:  start 5 <= 10 (overlap). prevEnd = 10.

Output: [[3, 4]]
```

The merge absorbs overlapping intervals, and the condition `start > prevEnd` triggers precisely when a gap appears in the union. The per-employee sorted order is not required by this formulation because the global sort orders all intervals directly.

## Complexity

**Time.** Global sorting followed by a single linear scan over all $N$ intervals:

$$
T(N) = O(N \log N)
$$

**Space.** The flattened interval list stores all $N$ intervals:

$$
S(N) = O(N)
$$

## Variants and Follow-Ups

- **Meeting Rooms** ([11.3](meeting-rooms.md)) and **Non-Overlapping Intervals** ([11.9](non-overlapping-intervals.md)): related problems in the interval-sorting family.
- **Interview follow-up:** "Why flatten before sorting instead of exploiting the per-employee sorted order?" Merging $k$ sorted lists via a min-heap (as in [7.11](../ch07-heaps/merge-k-sorted-lists.md)) reduces the time complexity to $O(N \log k)$ with $O(k)$ auxiliary heap space, whereas flattening and sorting runs in $O(N \log N)$ with simpler control flow and better cache locality when $k$ is close to $N$.
