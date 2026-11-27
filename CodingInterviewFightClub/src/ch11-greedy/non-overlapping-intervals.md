# 11.9 Non-Overlapping Intervals

> **Source:** [`src/main/kotlin/array/greedy/NonOverlappingIntervals.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/NonOverlappingIntervals.kt)
> **Pattern:** greedy by earliest finish · **Core page**

## The Problem

Given an array of intervals where `intervals[i] = [start, end]` represents a half-open interval `[start, end)` (so intervals that touch only at an endpoint, such as `[1, 2]` and `[2, 3]`, are considered **non-overlapping**), return the **minimum number of intervals to remove** so that the remaining intervals are pairwise non-overlapping.

- Constraints: $1 \le n \le 10^5$; $-5 \times 10^4 \le \text{start} < \text{end} \le 5 \times 10^4$.

## Examples

```
Example 1:
Input:  intervals = [[1, 2], [2, 3], [3, 4], [1, 3]]
Output: 1
Explanation:
  Removing [1, 3] leaves [[1, 2], [2, 3], [3, 4]], which are pairwise non-overlapping.
  Since [1, 3] overlaps both [1, 2] and [2, 3], at least 1 removal is required.

Example 2:
Input:  intervals = [[1, 2], [1, 2], [1, 2]]
Output: 2
Explanation:
  All three intervals are identical and mutually overlap, so at most 1 can be kept.
  Removing 2 of them leaves a single valid interval.
```

<figure>
<img src="../figures/ch11_non_overlapping_intervals.svg" alt="Non-Overlapping Intervals diagram"/>
</figure>

## Intuition: Sorted Adjacency with an Earliest-Finish Removal Rule

Consider the example `intervals = [[1, 2], [2, 3], [3, 4], [1, 3]]`. Sorting by start coordinate places `[1, 2]` next to `[1, 3]`, followed by `[2, 3]` and `[3, 4]`. Because `[1, 2]` and `[1, 3]` overlap, one of them must be removed. Dropping `[1, 3]` leaves the timeline free at coordinate `2`, so both `[2, 3]` and `[3, 4]` fit with no further removals (`1` removal total). Dropping `[1, 2]` instead keeps the timeline occupied until `3`, causing a second collision with `[2, 3]`. The same trap appears on `[[1, 10], [2, 3], [4, 5]]`: keeping the long interval `[1, 10]` forces two removals instead of one.

For $n$ input intervals, minimizing the number of removed intervals ($\text{minRemovals}$) is dual to maximizing the number of pairwise non-overlapping intervals retained ($\text{maxCompatible}$):

$$\text{minRemovals} = n - \text{maxCompatible}.$$

In the algorithm, this duality lets a single scan count removals directly whenever an overlap forces one of two intervals to be dropped, without constructing the retained subset. Exhaustive subset search takes exponential time, and dynamic programming over compatible predecessors takes $O(n^2)$ time (or $O(n \log n)$ with binary search and $O(n)$ extra state). Sorting by start coordinate alone without a tie-breaking rule also fails, as `[[1, 10], [2, 3], [4, 5]]` demonstrates.

The optimal algorithm sorts by start coordinate and scans adjacent entries, mirroring [11.3](meeting-rooms.md), while applying the **earliest-finish dominance rule** whenever two intervals collide (`interval.start < prevEnd`). Between the active retained interval (ending at `prevEnd`) and the incoming overlapping interval (ending at `interval.end`), one must be discarded. Retaining the interval that finishes earlier updates `prevEnd = min(prevEnd, interval.end)`.

**Exchange argument (earliest-finish dominance).** Let $A$ and $B$ be two overlapping intervals with end coordinates $A.\text{end} \le B.\text{end}$, and let $C$ be any future interval compatible with $B$ (meaning $C.\text{start} \ge B.\text{end}$). Because $C.\text{start} \ge B.\text{end} \ge A.\text{end}$, interval $C$ is also compatible with $A$, whereas intervals starting in the half-open range $[A.\text{end}, B.\text{end})$ are compatible *only* with $A$. Replacing $B$ with $A$ in any optimal non-overlapping subset therefore preserves feasibility and size. In the algorithm, this dominance rule maps directly to the overlap branch: whenever `interval.start < prevEnd`, the scan increments `removed` by `1` and sets `prevEnd = min(prevEnd, interval.end)` so the later-ending interval is discarded permanently. By induction across all detected conflicts, this greedy update achieves the global minimum removal count.

<div class="callout keyidea">
<span class="label">Key idea</span>

When two sorted intervals overlap, the interval with the smaller end coordinate strictly dominates the other in future scheduling capacity. Incrementing `removed` and setting `prevEnd = min(prevEnd, interval.end)` preserves maximum remaining room for every subsequent interval.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Touching endpoints such as `[1, 2]` and `[2, 3]` are *non-overlapping*, so the conflict test must be strict (`interval[0] < prevEnd`). A frequent implementation mistake is overwriting `prevEnd = interval[1]` unconditionally instead of taking `min(prevEnd, interval[1])` inside the overlap branch, which retains long enclosing intervals like `[1, 10]` and inflates the removal count.

</div>

### State Progression

Tracing `intervals = [[1, 10], [2, 3], [3, 5], [4, 6], [5, 8]]` (sorted by start time) highlights an enclosing interval, touching endpoints, and a partial overlap:

| Step (`i`) | Interval `[start, end]` | `prevEnd` before | Overlap `start < prevEnd` | Greedy Choice | `prevEnd` after | `removed` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `[1, 10]` | N/A | N/A | Retain `[1, 10]` initially | `10` | `0` |
| `1` | `[2, 3]` | `10` | `2 < 10` (yes) | Drop `[1, 10]`, keep `[2, 3]` | `min(10, 3) = 3` | `1` |
| `2` | `[3, 5]` | `3` | `3 < 3` (no; touching) | Keep `[3, 5]` | `5` | `1` |
| `3` | `[4, 6]` | `5` | `4 < 5` (yes) | Drop `[4, 6]`, keep `[3, 5]` | `min(5, 6) = 5` | `2` |
| `4` | `[5, 8]` | `5` | `5 < 5` (no; touching) | Keep `[5, 8]` | `8` | `2` |

<figure>
<img src="../figures/ch11_non_overlapping_intervals_trace.svg" alt="Non-Overlapping Intervals earliest-finish sweep trace"/>
</figure>

```
sort by start; prevEnd = intervals[0].end; removed = 0
for i in 1..n-1:
    if intervals[i].start < prevEnd:          # overlap: remove one
        removed++
        prevEnd = min(prevEnd, intervals[i].end)   # keep the earlier-ending interval
    else:
        prevEnd = intervals[i].end
return removed
```

## Approach 1: Longest Non-Overlapping Subset (Dynamic Programming)

Computing the maximum cardinality set of non-overlapping intervals via dynamic programming and subtracting its size from $n$ is correct, but requires additional state and $O(n^2)$ time (or binary search overhead) compared to a direct greedy scan.

## Approach 2: Greedy Earliest-End Retention (Optimal)

```kotlin
class NonOverlappingIntervals {
    /**
     * @param intervals [start, end] pairs
     * @return          minimum intervals to remove for a non-overlapping set
     */
    fun eraseOverlapIntervals(intervals: Array<IntArray>): Int {
        intervals.sortWith(compareBy { it[0] })           // sort by start

        var count = 0
        var prevEnd = intervals[0][1]

        for (i in 1 until intervals.size) {
            val interval = intervals[i]

            if (interval[0] < prevEnd) {                  // overlap
                count++
                prevEnd = minOf(prevEnd, interval[1])     // keep the earlier-ending one
            } else {
                prevEnd = interval[1]
            }
        }
        return count
    }
}
```

```java
import java.util.*;

public class NonOverlappingIntervals {
    /**
     * @param intervals [start, end] pairs
     * @return          minimum intervals to remove for a non-overlapping set
     */
    public int eraseOverlapIntervals(int[][] intervals) {
        Arrays.sort(intervals, Comparator.comparingInt(a -> a[0]));   // sort by start

        int removed = 0;
        int prevEnd = intervals[0][1];

        for (int i = 1; i < intervals.length; i++) {
            if (intervals[i][0] < prevEnd) {              // overlap
                removed++;
                prevEnd = Math.min(prevEnd, intervals[i][1]);   // keep the earlier-ending one
            } else {
                prevEnd = intervals[i][1];
            }
        }

        return removed;
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class NonOverlappingIntervals {
public:
    /**
     * @param intervals [start, end] pairs
     * @return          minimum intervals to remove for a non-overlapping set
     */
    int eraseOverlapIntervals(std::vector<std::vector<int>>& intervals) {
        std::sort(intervals.begin(), intervals.end());            // sort by start

        int removed = 0;
        int prevEnd = intervals[0][1];

        for (int i = 1; i < (int)intervals.size(); i++) {
            if (intervals[i][0] < prevEnd) {              // overlap
                removed++;
                prevEnd = std::min(prevEnd, intervals[i][1]);     // keep the earlier-ending one
            } else {
                prevEnd = intervals[i][1];
            }
        }

        return removed;
    }
};
```

```python
def erase_overlap_intervals(intervals: list[list[int]]) -> int:
    """
    @param intervals: [start, end] pairs
    @return:          minimum intervals to remove for a non-overlapping set
    """
    intervals.sort()                            # sort by start

    removed = 0
    prev_end = intervals[0][1]

    for i in range(1, len(intervals)):
        if intervals[i][0] < prev_end:          # overlap
            removed += 1
            prev_end = min(prev_end, intervals[i][1])   # keep the earlier-ending one
        else:
            prev_end = intervals[i][1]

    return removed
```

```rust
impl Solution {
    /// @param intervals [start, end] pairs
    /// @return          minimum intervals to remove for a non-overlapping set
    pub fn erase_overlap_intervals(mut intervals: Vec<Vec<i32>>) -> i32 {
        if intervals.is_empty() {
            return 0;
        }
        intervals.sort_unstable_by_key(|iv| iv[0]);

        let mut removed = 0;
        let mut prev_end = intervals[0][1];

        for iv in &intervals[1..] {
            if iv[0] < prev_end {
                removed += 1;
                prev_end = prev_end.min(iv[1]);
            } else {
                prev_end = iv[1];
            }
        }

        removed
    }
}
```

## Dry Run

**Input:** `intervals = [[1,2],[2,3],[3,4],[1,3]]`.

```
sorted by start: [[1,2],[1,3],[2,3],[3,4]].  prevEnd=2, removed=0

i=1 [1,3]: 1 < 2 -> overlap -> removed=1.  prevEnd = min(2, 3) = 2.   (keep [1,2], drop [1,3])
i=2 [2,3]: 2 < 2? no -> prevEnd = 3.
i=3 [3,4]: 3 < 3? no -> prevEnd = 4.

Output: 1   (drop [1,3]; {[1,2],[2,3],[3,4]} is non-overlapping)
```

The decisive step occurs at `i = 1`: `[1, 2]` and `[1, 3]` overlap, and retaining `[1, 2]` sets the boundary to `2`, allowing `[2, 3]` to follow without conflict. Retaining `[1, 3]` instead would cause a second collision with `[2, 3]`, increasing the removal count from one to two.

## Complexity

Let $n$ be the number of intervals (`intervals.size`).

**Time.** Sorting the $n$ intervals dominates the subsequent $O(n)$ linear scan:

$$
T(n) = O(n \log n)
$$

**Space.** In-place sorting plus two scalar trackers (`removed` and `prevEnd`), ignoring the sort routine's internal stack depth:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Meeting Rooms / II** ([11.3](meeting-rooms.md), [11.4](meeting-rooms-ii.md)): the feasibility and concurrency-count variants of the same sorted adjacency scan; this problem is the minimum-removal variant.
- **Weighted Interval Scheduling** ([2.13](../ch02-dynamic-programming/maximum-profit-in-job-scheduling.md)): once intervals carry distinct weights, the earliest-finish greedy choice fails and dynamic programming is required, marking the boundary discussed in [11.0](pattern-primer.md).
- **Interview follow-up:** "Why does retaining the earlier end never worsen the solution?" An earlier end coordinate strictly dominates a later one in scheduling freedom: every interval compatible with the later end is also compatible with the earlier end, while intervals starting between the two ends fit only after the earlier one. The exchange argument therefore replaces any optimal removal with the greedy choice without increasing the removal count.
