# 11.22 Meeting Scheduler

> **Source**: [`src/main/kotlin/array/sorting/MeetingScheduler.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/sorting/MeetingScheduler.kt)
> **Pattern**: two-pointer interval overlap · **Core page**

## The Problem

Given two lists of available time intervals `slots1` and `slots2` representing the free schedules of two participants, together with a required meeting length `duration`, return the **earliest** common time slot of length at least `duration` as `[start, start + duration]`. If no such common slot exists, return an empty list.

- Constraints: within each schedule, intervals are pairwise disjoint; each list contains at most $10^5$ intervals.

## Examples

```
Example 1:
Input:  slots1 = [[10, 50], [60, 120], [140, 210]],
        slots2 = [[0, 15], [60, 70]],
        duration = 8
Output: [60, 68]
Explanation:
  - Overlap of [10, 50] and [0, 15] is [10, 15], length 5 (< 8, too short).
  - Overlap of [60, 120] and [60, 70] is [60, 70], length 10 (>= 8).
  Taking the earliest sub-interval of length 8 within [60, 70] yields [60, 68].

Example 2:
Input:  slots1 = [[10, 50], [60, 120], [140, 210]],
        slots2 = [[0, 15], [60, 70]],
        duration = 12
Output: []
Explanation:
  The common overlaps are [10, 15] (length 5) and [60, 70] (length 10).
  Neither is at least 12 units long, so return the empty list [].
```

<figure>
<img src="../figures/ch11_meeting_scheduler.svg" alt="Meeting Scheduler diagram"/>
</figure>

## Intuition: Two-Pointer Overlap with a Duration Filter

Consider `slots1 = [[10, 50], [60, 120], [140, 210]]`, `slots2 = [[0, 15], [60, 70]]`, and `duration = 8`. Comparing the first slots `[10, 50]` and `[0, 15]` yields a 5-unit overlap `[10, 15]`, which is shorter than 8. Because `[0, 15]` ends at time 15 while `[10, 50]` remains open until 50, `[0, 15]` cannot overlap any later slot in `slots1` (all of which start after 50). Advancing past `[0, 15]` to `[60, 70]` compares `[10, 50]` against `[60, 70]`; now `[10, 50]` ends first and is discarded, exposing the 10-unit overlap `[60, 70]` and the earliest valid window `[60, 68]`.

Let $s_1$ and $s_2$ denote the number of intervals in `slots1` and `slots2`, respectively. Evaluating every pair `(slots1[i], slots2[j])` requires $\Theta(s_1 s_2)$ comparisons, because it tests intervals from opposite ends of the timeline that cannot possibly intersect. Since each participant's availability intervals are pairwise disjoint, sorting both schedules by start time places both lists in strictly increasing order of both start and end coordinates.

With both schedules sorted, a two-pointer scan (as in [Section 3.24](../ch03-arrays/interval-list-intersections.md)) maintains indices `i` into `slots1` and `j` into `slots2` and visits every non-empty intersection in chronological order. For the current pair `(slots1[i], slots2[j])`, their candidate intersection is `[maxStart, minEnd]`, where:

$$
\text{maxStart} = \max(\text{slots1}[i][0],\; \text{slots2}[j][0]), \qquad \text{minEnd} = \min(\text{slots1}[i][1],\; \text{slots2}[j][1]).
$$

In the algorithm, `maxStart` is the earliest time both participants are simultaneously free and `minEnd` is the earliest time either participant becomes busy, so `minEnd - maxStart` gives the exact overlap length. If `minEnd - maxStart >= duration`, the prefix `[maxStart, maxStart + duration]` is a valid common slot and can be returned immediately. Otherwise, the pointer on the interval with the smaller end time advances.

**Pointer-advancement invariant.** Suppose `slots1[i][1] < slots2[j][1]`. Because `slots2` is sorted and pairwise disjoint, every subsequent index $k > j$ in `slots2` satisfies:

$$
\text{slots2}[k][0] \ge \text{slots2}[j][1] > \text{slots1}[i][1].
$$

This strict inequality means `slots1[i]` finishes before any later interval `slots2[k]` even begins, so incrementing pointer `i` discards an interval that can produce no further intersections without skipping any feasible overlap. By symmetry, incrementing pointer `j` when `slots2[j][1] <= slots1[i][1]` preserves all remaining intersections. Because intersections are enumerated in non-decreasing order of `maxStart`, the first intersection of length at least `duration` is guaranteed to yield the earliest feasible meeting window.

<div class="callout keyidea">
<span class="label">Key idea</span>

When the current pair fails to provide a `duration`-length overlap, the interval that ends earlier cannot intersect any future interval in the opposing sorted schedule. Advancing its pointer eliminates at least one interval per iteration in $O(s_1 + s_2)$ total scan time while visiting all overlaps in chronological order.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

When `slots1[i]` and `slots2[j]` are disjoint, `minEnd < maxStart`, so `minEnd - maxStart` is negative and safely fails `>= duration` for positive `duration`. In languages with custom sort comparators (such as Java), subtracting endpoints (`a[0] - b[0]`) can overflow 32-bit signed integers if timestamps span the full `int` range; prefer `Integer.compare(a[0], b[0])` in production code.

</div>

### State Progression

Tracing `slots1 = [[10, 50], [60, 120], [140, 210]]`, `slots2 = [[0, 15], [60, 70]]`, and `duration = 8` after sorting:

| Step | `slots1[i]` | `slots2[j]` | Overlap `[maxStart, minEnd]` | Length `minEnd - maxStart` | Decision |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | `i=0`: `[10, 50]` | `j=0`: `[0, 15]` | `[10, 15]` | `5 < 8` | `15 < 50`, so `j++` |
| `2` | `i=0`: `[10, 50]` | `j=1`: `[60, 70]` | `[60, 50]` (empty) | `-10 < 8` | `50 < 70`, so `i++` |
| `3` | `i=1`: `[60, 120]` | `j=1`: `[60, 70]` | `[60, 70]` | `10 >= 8` | Return `[60, 68]` |

The core two-pointer loop expresses this logic directly:

```kotlin
while (firstIdx < slots1.size && secondIdx < slots2.size) {
    val maxStart = maxOf(slots1[firstIdx][0], slots2[secondIdx][0])
    val minEnd = minOf(slots1[firstIdx][1], slots2[secondIdx][1])

    if (minEnd - maxStart >= duration) {
        return listOf(maxStart, maxStart + duration)
    }

    if (slots1[firstIdx][1] < slots2[secondIdx][1]) firstIdx++
    else secondIdx++
}
return emptyList()
```

## Approach 1: All Pairs and Sort ($O(s_1 s_2 \log(s_1 s_2))$)

Testing every pair of intervals across `slots1` and `slots2`, filtering for intersections of length at least `duration`, and selecting the minimum start time is correct, but its quadratic time complexity does not scale to $10^5$ intervals.

## Approach 2: Two-Pointer Overlap (Optimal)

```kotlin
class MeetingScheduler {
    /**
     * @param slots1   person 1's free slots
     * @param slots2   person 2's free slots
     * @param duration meeting length
     * @return         earliest common slot, or []
     */
    fun minAvailableDuration(slots1: Array<IntArray>, slots2: Array<IntArray>, duration: Int): List<Int> {
        slots1.sortBy { it[0] }
        slots2.sortBy { it[0] }

        var firstIdx = 0
        var secondIdx = 0

        while (firstIdx < slots1.size && secondIdx < slots2.size) {
            val maxStart = maxOf(slots1[firstIdx][0], slots2[secondIdx][0])
            val minEnd = minOf(slots1[firstIdx][1], slots2[secondIdx][1])

            if (minEnd - maxStart >= duration) {
                return listOf(maxStart, maxStart + duration)
            }

            when {
                slots1[firstIdx][1] < slots2[secondIdx][1] -> firstIdx++
                else -> secondIdx++
            }
        }
        return emptyList()
    }
}
```

```java
import java.util.*;

public class MeetingScheduler {
    /**
     * @param slots1   person 1's free slots
     * @param slots2   person 2's free slots
     * @param duration meeting length
     * @return         earliest common slot, or []
     */
    public List<Integer> minAvailableDuration(int[][] slots1, int[][] slots2, int duration) {
        Arrays.sort(slots1, (a, b) -> a[0] - b[0]);
        Arrays.sort(slots2, (a, b) -> a[0] - b[0]);

        int i = 0, j = 0;

        while (i < slots1.length && j < slots2.length) {
            int start = Math.max(slots1[i][0], slots2[j][0]);
            int end = Math.min(slots1[i][1], slots2[j][1]);

            if (end - start >= duration) return Arrays.asList(start, start + duration);

            if (slots1[i][1] < slots2[j][1]) i++;
            else j++;
        }

        return Collections.emptyList();
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MeetingScheduler {
public:
    /**
     * @param slots1   person 1's free slots
     * @param slots2   person 2's free slots
     * @param duration meeting length
     * @return         earliest common slot, or []
     */
    std::vector<int> minAvailableDuration(std::vector<std::vector<int>>& slots1,
                                          std::vector<std::vector<int>>& slots2, int duration) {
        std::sort(slots1.begin(), slots1.end());
        std::sort(slots2.begin(), slots2.end());

        int i = 0, j = 0;

        while (i < (int)slots1.size() && j < (int)slots2.size()) {
            int start = std::max(slots1[i][0], slots2[j][0]);
            int end = std::min(slots1[i][1], slots2[j][1]);

            if (end - start >= duration) return {start, start + duration};

            if (slots1[i][1] < slots2[j][1]) i++;
            else j++;
        }

        return {};
    }
};
```

```python
def min_available_duration(slots1: list[list[int]], slots2: list[list[int]], duration: int) -> list[int]:
    """
    @param slots1:   person 1's free slots
    @param slots2:   person 2's free slots
    @param duration: meeting length
    @return:         earliest common slot, or []
    """
    slots1.sort()
    slots2.sort()

    i = j = 0

    while i < len(slots1) and j < len(slots2):
        start = max(slots1[i][0], slots2[j][0])
        end = min(slots1[i][1], slots2[j][1])

        if end - start >= duration:
            return [start, start + duration]

        if slots1[i][1] < slots2[j][1]:
            i += 1
        else:
            j += 1

    return []
```

```rust
impl Solution {
    /// @param slots1   person 1's free slots
    /// @param slots2   person 2's free slots
    /// @param duration meeting length
    /// @return         earliest common slot, or []
    pub fn min_available_duration(
        mut slots1: Vec<Vec<i32>>,
        mut slots2: Vec<Vec<i32>>,
        duration: i32,
    ) -> Vec<i32> {
        slots1.sort_unstable();
        slots2.sort_unstable();

        let (mut i, mut j) = (0, 0);

        while i < slots1.len() && j < slots2.len() {
            let start = slots1[i][0].max(slots2[j][0]);
            let end = slots1[i][1].min(slots2[j][1]);

            if end - start >= duration {
                return vec![start, start + duration];
            }

            if slots1[i][1] < slots2[j][1] {
                i += 1;
            } else {
                j += 1;
            }
        }
        vec![]
    }
}
```

## Dry Run

**Input:** `slots1 = [[10,50],[60,120],[140,210]]`, `slots2 = [[0,15],[60,70]]`, `duration = 8`.

```
slots sorted.  [10,50] vs [0,15]: overlap [10,15] len 5 < 8.  50 > 15 -> j++.
[10,50] vs [60,70]: overlap [60,50] invalid.  50 < 70 -> i++.
[60,120] vs [60,70]: overlap [60,70] len 10 >= 8 -> return [60,68] ✓
```

## Complexity

**Time.** Let $s_1$ and $s_2$ denote the sizes of `slots1` and `slots2`. Sorting both interval lists dominates the $O(s_1 + s_2)$ two-pointer scan:

$$
T = O(s_1 \log s_1 + s_2 \log s_2)
$$

**Space.** Constant auxiliary space beyond the in-place sorting overhead:

$$
S = O(1)
$$

## Variants and Follow-Ups

- **Interval List Intersections** ([Section 3.24](../ch03-arrays/interval-list-intersections.md)): uses the same two-pointer overlap scan, collecting every intersection instead of terminating at the first interval of length at least `duration`.
- **Interview follow-up:** "Why does the first fit give the earliest valid meeting?" The two-pointer traversal examines candidate overlaps in chronological order; discarding an insufficient overlap and advancing the earlier-ending interval never omits an earlier feasible window, because any subsequent interval from that list starts at or after the discarded endpoint.
