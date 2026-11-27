# 3.5 Insert Interval

> **Source:** [`src/main/kotlin/array/InsertInterval.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/InsertInterval.kt)
> **Pattern:** Three-phase sweep · **Core page (sorted counterpart to 3.4)**

## The Problem

Given a sorted, non-overlapping list of inclusive intervals and a `newInterval`, insert `newInterval` into the list, merging any overlapping intervals so that the returned list remains sorted and non-overlapping.

- Constraints: $1 \le n \le 10^4$, intervals sorted by start time, no overlaps.

## Examples

```
Example 1
Input:  intervals = [[1, 3], [6, 9]], newInterval = [2, 5]
Output: [[1, 5], [6, 9]]
Explanation: [2, 5] overlaps [1, 3] because 2 <= 3, merging into [min(1, 2), max(3, 5)] = [1, 5].
  The next interval [6, 9] starts strictly after 5 and remains unchanged.

Example 2
Input:  intervals = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], newInterval = [4, 8]
Output: [[1, 2], [3, 10], [12, 16]]
Explanation: [1, 2] ends before 4. [4, 8] overlaps [3, 5], [6, 7], and [8, 10]
  (touching at 8), merging all four into [min(3, 4), max(8, 10)] = [3, 10].
  [12, 16] begins after 10 and is appended as is.

Example 3
Input:  intervals = [], newInterval = [5, 7]
Output: [[5, 7]]
Explanation: Because intervals is empty, inserting [5, 7] produces the single-element list [[5, 7]].
```

<figure>
<img src="../figures/ch03_insert_interval.svg" alt="Insert Interval diagram"/>
</figure>

## Intuition: Three-Phase Timeline Partition

Place `intervals = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]]` on a number line and drop `newInterval = [4, 8]` onto it. Because the existing intervals are already sorted and disjoint, `[4, 8]` splits the timeline into three contiguous regions: `[1, 2]` ends strictly before `4` and passes into the output unchanged; the cluster `[3, 5]`, `[6, 7]`, and `[8, 10]` collides with the growing union and merges into a single span `[3, 10]`; and `[12, 16]` starts strictly after `10` and passes into the output unchanged.

Appending `newInterval` to an array of $n$ intervals and invoking the general sort-and-sweep algorithm from [3.4](merge-intervals.md) produces the same union, but sorting incurs $O(n \log n)$ time and discards the strongest precondition of the problem: `intervals` is already sorted by start coordinate and pairwise disjoint.

Formally, writing `newInterval = [s, e]` with start coordinate `s` and end coordinate `e`, and sweeping `intervals` with a single scan index `i` from `0` to `n - 1`, the input array partitions into three contiguous, mutually exclusive segments:

1. **Phase 1 (strictly before):** Every interval satisfying `intervals[i][1] < newInterval[0]` ends strictly before `s`. None of these intervals can intersect `newInterval`, so each is copied to the output unchanged as `i` advances.
2. **Phase 2 (overlapping run):** Every remaining interval ends at or after `s`, meaning `intervals[i][1] >= newInterval[0]`. Initializing the running union `merged` to a copy of `newInterval`, such an interval overlaps `merged` if and only if `intervals[i][0] <= merged[1]`. Absorbing `intervals[i]` updates the lower bound `merged[0] = min(merged[0], intervals[i][0])`, extends the upper bound `merged[1] = max(merged[1], intervals[i][1])`, and increments `i`. Once the loop terminates, `merged` is appended to the output.
3. **Phase 3 (strictly after):** Because the input is sorted by start coordinate, every interval remaining after Phase 2 begins strictly after `merged[1]`. These intervals are disjoint from `merged` and from one another, so the final loop copies them directly to the output as `i` advances to `n`.

<div class="callout keyidea">
<span class="label">Key idea</span>

A single index <code>i</code> advances monotonically from <code>0</code> to <code>n</code> across all three phases. Because each interval is inspected once and belongs to exactly one phase, the partition runs in $O(n)$ time with $O(1)$ auxiliary working state beyond the output list.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

The two loop predicates are intentionally asymmetric because the intervals are closed (inclusive). Phase 1 uses strict inequality (<code>intervals[i][1] &lt; newInterval[0]</code>) so that touching intervals such as <code>[1, 3]</code> and <code>[3, 5]</code> enter Phase 2 and merge. Phase 2 uses non-strict inequality against the <em>running</em> upper bound (<code>intervals[i][0] &lt;= merged[1]</code>) rather than the static <code>newInterval[1]</code>, because absorbing an interval can extend <code>merged[1]</code> and chain into subsequent overlaps. Edge cases where <code>intervals</code> is empty, or where <code>newInterval</code> falls entirely before or after all existing intervals, require no special branches: zero iterations execute in the unused phases and <code>merged</code> is emitted in its exact sorted position.

</div>

### State Progression Trace

Consider `intervals = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]]` and `newInterval = [4, 8]`:

| Step | `i` | `intervals[i]` | Phase | Predicate Evaluation | `merged` | `result` |
| :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| 1 | `0` | `[1, 2]` | 1 (Before) | `2 < 4` (true) | `[4, 8]` | `[[1, 2]]` |
| 2 | `1` | `[3, 5]` | 1 -> 2 | `5 < 4` (false); `3 <= 8` (true) | `[3, 8]` | `[[1, 2]]` |
| 3 | `2` | `[6, 7]` | 2 (Overlap) | `6 <= 8` (true) | `[3, 8]` | `[[1, 2]]` |
| 4 | `3` | `[8, 10]` | 2 (Overlap) | `8 <= 8` (true, extends end) | `[3, 10]` | `[[1, 2]]` |
| 5 | `4` | `[12, 16]` | 2 -> 3 | `12 <= 10` (false); emit `merged`, copy `[12, 16]` | `[3, 10]` | `[[1, 2], [3, 10], [12, 16]]` |

## Approach 1: Append, Sort, and Merge

Appending `newInterval` to `intervals` and running [3.4](merge-intervals.md) produces the correct result in $O(n \log n)$ time, but ignores the precondition that the input is already sorted.

## Approach 2: Three-Phase Sweep (Optimal)

```kotlin
/**
 * @param intervals   the sorted, non-overlapping intervals
 * @param newInterval the interval to insert
 * @return            the updated sorted, non-overlapping intervals
 */
fun insert(intervals: Array<IntArray>, newInterval: IntArray): Array<IntArray> {
    val result = mutableListOf<IntArray>()
    var i = 0
    val n = intervals.size

    // Phase 1: intervals ending before newInterval starts — no overlap, copy.
    while (i < n && intervals[i][1] < newInterval[0]) {
        result.add(intervals[i])
        i++
    }

    // Phase 2: absorb every overlapping interval into the merged one.
    val mergedInterval = newInterval.copyOf()
    while (i < n && intervals[i][0] <= mergedInterval[1]) {
        mergedInterval[0] = minOf(mergedInterval[0], intervals[i][0])
        mergedInterval[1] = maxOf(mergedInterval[1], intervals[i][1])
        i++
    }
    result.add(mergedInterval)

    // Phase 3: intervals starting after the merged one ends — copy the rest.
    while (i < n) {
        result.add(intervals[i])
        i++
    }
    return result.toTypedArray()
}
```

```java
import java.util.*;

public class InsertInterval {
    /**
     * @param intervals   the sorted, non-overlapping intervals
     * @param newInterval the interval to insert
     * @return            the updated sorted, non-overlapping intervals
     */
    public int[][] insert(int[][] intervals, int[] newInterval) {
        List<int[]> result = new ArrayList<>();
        int i = 0, n = intervals.length;

        while (i < n && intervals[i][1] < newInterval[0]) {   // phase 1: before
            result.add(intervals[i]);
            i++;
        }

        int[] merged = newInterval.clone();

        while (i < n && intervals[i][0] <= merged[1]) {       // phase 2: overlap
            merged[0] = Math.min(merged[0], intervals[i][0]);
            merged[1] = Math.max(merged[1], intervals[i][1]);
            i++;
        }
        result.add(merged);

        while (i < n) {                                       // phase 3: after
            result.add(intervals[i]);
            i++;
        }

        return result.toArray(new int[0][]);
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class InsertInterval {
public:
    /**
     * @param intervals   the sorted, non-overlapping intervals
     * @param newInterval the interval to insert
     * @return            the updated sorted, non-overlapping intervals
     */
    std::vector<std::vector<int>> insert(
        const std::vector<std::vector<int>>& intervals,
        const std::vector<int>& newInterval) {
        std::vector<std::vector<int>> result;
        int i = 0, n = (int)intervals.size();

        while (i < n && intervals[i][1] < newInterval[0]) {   // phase 1: before
            result.push_back(intervals[i]);
            i++;
        }

        std::vector<int> merged = newInterval;

        while (i < n && intervals[i][0] <= merged[1]) {       // phase 2: overlap
            merged[0] = std::min(merged[0], intervals[i][0]);
            merged[1] = std::max(merged[1], intervals[i][1]);
            i++;
        }
        result.push_back(merged);

        while (i < n) {                                       // phase 3: after
            result.push_back(intervals[i]);
            i++;
        }

        return result;
    }
};
```

```python
def insert(intervals: list[list[int]], new_interval: list[int]) -> list[list[int]]:
    """
    @param intervals:    the sorted, non-overlapping intervals
    @param new_interval: the interval to insert
    @return:             the updated sorted, non-overlapping intervals
    """
    result: list[list[int]] = []
    i, n = 0, len(intervals)

    while i < n and intervals[i][1] < new_interval[0]:        # phase 1: before
        result.append(intervals[i])
        i += 1

    merged = list(new_interval)

    while i < n and intervals[i][0] <= merged[1]:             # phase 2: overlap
        merged[0] = min(merged[0], intervals[i][0])
        merged[1] = max(merged[1], intervals[i][1])
        i += 1
    result.append(merged)

    result.extend(intervals[i:])                              # phase 3: after
    return result
```

```rust
impl Solution {
    /// @param intervals    the sorted, non-overlapping intervals
    /// @param new_interval the interval to insert
    /// @return             the updated sorted, non-overlapping intervals
    pub fn insert(intervals: Vec<Vec<i32>>, new_interval: Vec<i32>) -> Vec<Vec<i32>> {
        let mut result = Vec::with_capacity(intervals.len() + 1);
        let mut merged = new_interval;
        let mut it = intervals.into_iter().peekable();

        while let Some(iv) = it.next_if(|iv| iv[1] < merged[0]) {
            result.push(iv);
        }

        while let Some(iv) = it.next_if(|iv| iv[0] <= merged[1]) {
            merged[0] = merged[0].min(iv[0]);
            merged[1] = merged[1].max(iv[1]);
        }
        result.push(merged);

        result.extend(it);
        result
    }
}
```

## Dry Run

**Input:** `intervals = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]]`, `newInterval = [4, 8]`

```
Phase 1: intervals ending < 4:
  [1,2] ends 2 < 4 -> copy. i=1
  [3,5] ends 5 < 4? NO -> phase 1 ends.
Phase 2: absorb while start <= merged.end (merged starts [4,8]):
  [3,5]: 3 <= 8 -> merged = [min(4,3), max(8,5)] = [3,8]. i=2
  [6,7]: 6 <= 8 -> merged = [3, max(8,7)] = [3,8]. i=3
  [8,10]: 8 <= 8 -> merged = [3, max(8,10)] = [3,10]. i=4
  [12,16]: 12 <= 10? NO -> phase 2 ends.
  result += [3,10]
Phase 3: copy the rest:
  [12,16] -> copy.
Result: [[1,2], [3,10], [12,16]] ✓
```

During phase 2, `merged` expands from `[4, 8]` to `[3, 8]` and then to `[3, 10]`. Comparing against the updated `merged[1]` ensures that chained overlaps are absorbed completely rather than terminating prematurely.

**Boundary cases:** When `intervals` is empty, phases 1 and 3 do nothing and the output is `[newInterval]`. When `newInterval` precedes all existing intervals, phases 1 and 2 copy and absorb zero elements, `newInterval` is emitted first, and phase 3 copies the input. When `newInterval` follows all existing intervals, phase 1 copies the entire input and `newInterval` is appended last.

## Complexity

**Time.** For an input list of $n$ intervals, the single scan index `i` advances monotonically from `0` to `n` across all three phases:

$$
T(n) = O(n)
$$

Every interval is visited once and either copied directly to the output or merged into `merged`.

**Space.** $O(n)$ for the output list (plus $O(1)$ auxiliary space for the merged interval).

## Variants and Follow-Ups

- **[3.4](merge-intervals.md):** the unsorted counterpart requiring a sort followed by a linear sweep.
- **Follow-up question:** *What if the input intervals may already overlap?* In that case, a three-phase sweep is insufficient because an unmerged interval copied in phase 3 could overlap another interval; falling back to append and merge ([3.4](merge-intervals.md)) resolves all overlaps in $O(n \log n)$ time.
- **Follow-up question:** *What if `newInterval` is degenerate (`start > end`)?* Although precluded by the problem constraints, the phase-2 condition `intervals[i][0] <= merged[1]` would immediately evaluate to false and insert the degenerate interval unmodified, which is worth validating at API boundaries.
