# 3.4 Merge Intervals

> **Source:** [`src/main/kotlin/array/MergeIntervals.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/MergeIntervals.kt)
> **Pattern:** sort and linear sweep (Dance 4) · **Core page (interval template)**

## The Problem

Given an array `intervals` of $n$ closed intervals `[start_i, end_i]` (where `start_i <= end_i`), which may appear in arbitrary order, merge all overlapping intervals and return an array of mutually disjoint intervals sorted by start coordinate that covers the exact union of the input. Two closed intervals `[a, b]` and `[c, d]` overlap if and only if $\max(a, c) \le \min(b, d)$, so intervals that touch at a shared endpoint (such as `[1, 4]` and `[4, 5]`) count as overlapping.

- Constraints: $1 \le n \le 10^4$; $0 \le \text{start}_i \le \text{end}_i \le 10^4$.

## Examples

```
Example 1
Input:  intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]
Output: [[1, 6], [8, 10], [15, 18]]
Explanation: [1, 3] and [2, 6] overlap because 2 <= 3, merging into [1, 6].
  [8, 10] and [15, 18] are disjoint from [1, 6] and from each other, so they remain unchanged.

Example 2
Input:  intervals = [[1, 4], [4, 5]]
Output: [[1, 5]]
Explanation: Because intervals are closed, touching at endpoint 4 satisfies 4 <= 4,
  merging [1, 4] and [4, 5] into [1, 5].
```

<figure>
<img src="../figures/ch03_merge_intervals.svg" alt="Merge Intervals diagram"/>
</figure>

## Intuition: Sorting and Single-Pass Merging

Consider `intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]`. Because the intervals are ordered by their start coordinates, a single left-to-right scan can maintain one active merged interval and absorb every overlapping neighbor. Starting with `[1, 3]`, the next interval `[2, 6]` begins at `2 <= 3`, so it overlaps and extends the active right endpoint to `max(3, 6) = 6`, producing `[1, 6]`. The following interval `[8, 10]` begins at `8 > 6`, leaving a gap; since every remaining interval (`[15, 18]` onward) also starts at `8` or later, no later interval can reach back to `6`. Thus `[1, 6]` is permanently finalized and `[8, 10]` opens a new active interval. Touching closed endpoints merge under the same rule: for `[[1, 4], [4, 5]]`, `4 <= 4` merges the pair into `[1, 5]`.

Without ordering the $n$ input intervals first, determining which intervals belong to the same merged component requires comparing every pair for overlap in $O(n^2)$ time. Furthermore, merging two intervals can bridge a gap and create new overlaps with previously disjoint intervals, forcing cascading passes or connected-component traversal over an explicit overlap graph.

Sorting the collection in non-decreasing order of start coordinates eliminates this cascading complexity: every connected component of overlapping intervals becomes a contiguous run in the sorted sequence. Let `index` denote the write position of the current active merged interval `intervals[index]`, and let `i` sweep linearly across `1 .. n - 1`. At each step, exactly two mutually exclusive cases arise:

1. **Disjoint (`intervals[i][0] > intervals[index][1]`):** Because the array is sorted by start coordinate, every subsequent interval `intervals[k]` (for every later index `k >= i`) starts at or after `intervals[i][0]`, which is strictly greater than `intervals[index][1]`. No unprocessed interval can ever overlap the active interval, so the algorithm finalizes `intervals[index]`, advances `++index`, and starts a new active interval at `intervals[index] = intervals[i]`.
2. **Overlapping (`intervals[i][0] <= intervals[index][1]`):** The new interval overlaps or touches the active interval, so the algorithm keeps `index` fixed and extends the active upper bound to `max(intervals[index][1], intervals[i][1])`.

Because `index <= i` holds throughout the sweep, every finalized write targets a slot already read by `i`, allowing the reference implementation to compact finalized intervals in place at the front of `intervals` and truncate the array to `index + 1` elements at the end without an auxiliary output list.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting by start coordinate establishes a monotonic horizon: once an unprocessed interval begins strictly after the active merged interval ends, no later interval can ever overlap the active interval. A single greedy pass therefore produces the exact minimal union in $O(n \log n)$ time.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Extending the active interval must use <code>max(intervals[index][1], intervals[i][1])</code> rather than unconditionally assigning <code>intervals[i][1]</code>; otherwise a nested interval such as <code>[2, 3]</code> following <code>[1, 10]</code> would erroneously shrink the merged upper bound to <code>3</code>. Because intervals are closed, shared endpoints such as <code>[1, 4]</code> and <code>[4, 5]</code> satisfy <code>4 &lt;= 4</code> and merge into <code>[1, 5]</code>. When the input contains a single interval ($n = 1$), the loop performs zero iterations and returns that interval unchanged.

</div>

### State Progression Trace

Consider the unsorted input `[[1, 4], [0, 2], [3, 5], [7, 9], [8, 8]]`. Sorting by start coordinate yields `[[0, 2], [1, 4], [3, 5], [7, 9], [8, 8]]`, with `index = 0` and initial active interval `[0, 2]`:

| `i` | `intervals[i]` | Disjoint Test (`start > active.end`) | Action | `index` | Active Interval `intervals[index]` |
| :---: | :---: | :---: | :--- | :---: | :---: |
| `1` | `[1, 4]` | `1 > 2` (false) | Extend upper bound to `max(2, 4)` | `0` | `[0, 4]` |
| `2` | `[3, 5]` | `3 > 4` (false) | Extend upper bound to `max(4, 5)` | `0` | `[0, 5]` |
| `3` | `[7, 9]` | `7 > 5` (true) | Finalize `[0, 5]`; start new active interval | `1` | `[7, 9]` |
| `4` | `[8, 8]` | `8 > 9` (false) | Nested interval; keep `max(9, 8) = 9` | `1` | `[7, 9]` |

Truncating to `intervals[0..index]` returns `[[0, 5], [7, 9]]`.

## Approach 1: Brute Force

Comparing every pair of intervals for overlap and repeatedly replacing overlapping pairs with their union requires $O(n^2)$ time. Because merging two intervals can create new overlaps with previously disjoint intervals, this pairwise approach requires cascading passes or connected-component traversal on an overlap graph.

## Approach 2: Sort and Sweep (Reference Implementation, Optimal)

```kotlin
/**
 * @param intervals the intervals to merge, each [start, end] inclusive
 * @return          the merged non-overlapping intervals
 */
fun merge(intervals: Array<IntArray>): Array<IntArray> {
    intervals.sortWith(compareBy { it[0] })   // sort by start
    var index = 0

    for (i in 1..intervals.lastIndex) {
        if (intervals[i][0] > intervals[index][1]) {
            // No overlap: flush the current merged interval and start a new one.
            intervals[++index] = intervals[i]
        } else {
            // Overlap: extend the current interval's end.
            intervals[index][1] = maxOf(intervals[index][1], intervals[i][1])
        }
    }
    return intervals.copyOfRange(0, index + 1)
}
```

```java
import java.util.*;

public class MergeIntervals {
    /**
     * @param intervals the intervals to merge, each [start, end] inclusive
     * @return          the merged non-overlapping intervals
     */
    public int[][] merge(int[][] intervals) {
        Arrays.sort(intervals, (a, b) -> a[0] - b[0]);   // sort by start
        int index = 0;

        for (int i = 1; i < intervals.length; i++) {
            if (intervals[i][0] > intervals[index][1]) {
                intervals[++index] = intervals[i];       // flush + start new
            } else {
                intervals[index][1] = Math.max(intervals[index][1], intervals[i][1]);
            }
        }

        return Arrays.copyOf(intervals, index + 1);
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MergeIntervals {
public:
    /**
     * @param intervals the intervals to merge, each [start, end] inclusive
     * @return          the merged non-overlapping intervals
     */
    std::vector<std::vector<int>> merge(std::vector<std::vector<int>>& intervals) {
        std::sort(intervals.begin(), intervals.end());   // sorts by start
        int index = 0;

        for (int i = 1; i < (int)intervals.size(); i++) {
            if (intervals[i][0] > intervals[index][1]) {
                intervals[++index] = intervals[i];       // flush + start new
            } else {
                intervals[index][1] = std::max(intervals[index][1], intervals[i][1]);
            }
        }
        intervals.resize(index + 1);
        return intervals;
    }
};
```

```python
def merge(intervals: list[list[int]]) -> list[list[int]]:
    """
    @param intervals: the intervals to merge, each [start, end] inclusive
    @return:          the merged non-overlapping intervals
    """
    intervals.sort(key=lambda iv: iv[0])        # sort by start
    result: list[list[int]] = []

    for start, end in intervals:
        if not result or start > result[-1][1]:
            result.append([start, end])         # no overlap: flush + start new
        else:
            result[-1][1] = max(result[-1][1], end)   # overlap: extend

    return result
```

```rust
impl Solution {
    /// @param intervals the intervals to merge, each [start, end] inclusive
    /// @return          the merged non-overlapping intervals
    pub fn merge(mut intervals: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        intervals.sort_unstable_by_key(|interval| interval[0]);

        let mut merged = Vec::<Vec<i32>>::new();

        for interval in intervals {
            if let Some(last) = merged.last_mut()
                && interval[0] <= last[1]
            {
                last[1] = last[1].max(interval[1]);
                continue;
            }

            merged.push(interval);
        }

        merged
    }
}
```

## Dry Run

**Input:** `intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]`

```
sorted: same (already sorted)
index=0  current=[1,3]
i=1: [2,6] 2 > 3? NO -> extend -> current=[1,6]
i=2: [8,10] 8 > 6? YES -> flush [1,6], current=[8,10]
i=3: [15,18] 15 > 10? YES -> flush [8,10], current=[15,18]
result: [[1,6], [8,10], [15,18]] ✓
```

**Input:** `intervals = [[1, 4], [4, 5]]`

```
sorted: same
index=0  current=[1,4]
i=1: [4,5] 4 > 4? NO (inclusive bounds: touching counts as overlap) -> extend -> [1,5]
result: [[1,5]] ✓
```

**Input:** `intervals = [[1, 4], [0, 2], [3, 5]]` (unsorted)

```
sorted: [[0,2], [1,4], [3,5]]
index=0 current=[0,2]
i=1: [1,4] 1 > 2? NO -> extend -> [0,4]
i=2: [3,5] 3 > 4? NO -> extend -> [0,5]
result: [[0,5]] ✓   (the whole chain merges)
```

## Complexity

**Time.** Sorting the intervals dominates the subsequent linear scan:

$$
T(n) = O(n \log n)
$$

**Space.** Auxiliary space is $O(1)$ for the in-place compaction (excluding sorting stack space) or $O(n)$ when allocating a separate output list.

## Variants and Follow-Ups

- **Insert Interval** ([3.5](insert-interval.md)): inserts one new interval into an already sorted list using a three-phase linear sweep without re-sorting.
- **Interval List Intersections** ([`src/main/kotlin/array/twopointer/IntervalListIntersection.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/IntervalListIntersection.kt)): applies a two-pointer sweep across two sorted interval lists.
- **Non-Overlapping Intervals and Meeting Rooms**: counting variants that determine the minimum number of removals or rooms required using an earliest-finish greedy rule over a sorted sweep.
- **Skyline Problem** ([`src/main/kotlin/tree/bst/SkylineProblem.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/SkylineProblem.kt)): generalizes the sweep to start and end events paired with a multiset of active heights.
- **Interview follow-up:** "How does the condition change for half-open intervals `[start, end)`?" Only the overlap boundary predicate changes: two half-open intervals overlap if and only if `next.start < current.end`, so intervals sharing an endpoint no longer merge.
- **Interview follow-up:** "Why sort by start coordinate rather than end coordinate?" The single-pass finalize-or-extend invariant requires the active interval to have the earliest start among all unfinalized intervals; sorting by end coordinate breaks this invariant because a later interval with an earlier start could overlap an already finalized interval.
