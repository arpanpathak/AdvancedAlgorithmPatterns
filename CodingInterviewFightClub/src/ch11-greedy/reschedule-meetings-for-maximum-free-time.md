# 11.28 Reschedule Meetings For Maximum Free Time

> **Source**: [`src/main/kotlin/greedy/RescheduleMeetingsforMaximumFreeTime_I.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/RescheduleMeetingsforMaximumFreeTime_I.kt)
> **Pattern**: gap window sum · **Core page**

## The Problem

Given an event horizon `[0, eventTime]` and `n` non-overlapping meetings sorted by start time, where meeting `i` occupies `[startTime[i], endTime[i]]` (`0 <= startTime[0] < endTime[0] <= startTime[1] < ... <= eventTime`), reschedule **at most `k`** meetings by shifting their start times while keeping each meeting's duration unchanged, keeping all meetings non-overlapping inside `[0, eventTime]`, and **preserving their original relative order**. Return the maximum length of a single **contiguous free time** interval achievable.

- Constraints: $1 \le n \le 10^5$; $1 \le k \le n$; $1 \le \text{eventTime} \le 10^9$.

## Examples

```
Example 1:
Input:  eventTime = 5, k = 1, startTime = [1, 3], endTime = [2, 5]
Output: 2
Explanation:
  The initial free-time gaps are [0, 1] (len 1), [2, 3] (len 1), and [5, 5] (len 0).
  Shifting meeting 0 from [1, 2] to [2, 3] merges the first two gaps into [0, 2] of length 2.

Example 2:
Input:  eventTime = 10, k = 1, startTime = [0, 2, 9], endTime = [1, 4, 10]
Output: 6
Explanation:
  The initial gaps are [0, 0] (0), [1, 2] (1), [4, 9] (5), and [10, 10] (0).
  Shifting meeting 1 from [2, 4] left to [1, 3] merges the middle two gaps (1 + 5 = 6)
  into the contiguous free interval [3, 9] of length 6.
```

<figure>
<img src="../figures/ch11_reschedule_meetings_for_maximum_free_time.svg" alt="Reschedule Meetings For Maximum Free Time diagram"/>
</figure>

## Intuition: Moving $k$ Meetings Merges $k + 1$ Consecutive Gaps

Consider the example `eventTime = 5`, `k = 1`, `startTime = [1, 3]`, `endTime = [2, 5]`. The two meetings `[1, 2]` and `[3, 5]` partition the day `[0, 5]` into three free-time gaps: `[0, 1]` of length `1`, `[2, 3]` of length `1`, and `[5, 5]` of length `0`. Shifting the single meeting `[1, 2]` right to `[2, 3]` presses it tightly against `[3, 5]` and merges the first two gaps into one uninterrupted free interval `[0, 2]` of length `1 + 1 = 2`. Moving `1` meeting coalesces `2` adjacent gaps; in general, sliding `k` consecutive meetings tightly to one side coalesces `k + 1` consecutive gaps.

Searching over continuous timestamp shifts or running dynamic programming over meeting placements wastes work because the exact coordinates of shifted meetings do not matter: only the total free space trapped between stationary barriers determines the answer. Let $n$ be the number of meetings. Those $n$ non-overlapping meetings partition `[0, eventTime]` into $n + 1$ free-time gaps: $g_0$ before the first meeting, $g_i$ between meeting $i - 1$ and meeting $i$ (for $1 \le i < n$), and $g_n$ after the last meeting:

$$
g_0 = \text{startTime}[0], \quad g_i = \text{startTime}[i] - \text{endTime}[i - 1] \; (1 \le i < n), \quad g_n = \text{eventTime} - \text{endTime}[n - 1].
$$

In the algorithm, materializing these $n + 1$ values into the `gaps` array converts the meeting schedule into a flat sequence of gap lengths so timestamps are no longer needed.

**Gap-coalescence invariant.** Because rescheduling must preserve the relative order of meetings and each meeting's duration is fixed, moving a meeting cannot pass over an adjacent stationary meeting. Instead, sliding a contiguous block of $k$ meetings starting after gap $j$ tightly against one boundary eliminates the $k$ separating barriers between them and merges the $k + 1$ surrounding gaps $g_j, g_{j+1}, \dots, g_{j+k}$ into a single uninterrupted free interval of length $\sum_{m=j}^{j+k} g_m$ (summing gap index $m$ from $j$ through $j + k$). Spending the $k$-move budget on non-consecutive meetings splits the merged free space across disconnected regions separated by unmoved meetings, so no non-contiguous choice can produce a longer single free interval than merging $k + 1$ consecutive gaps.

In code, this sum reduces directly to a fixed-length **sliding window sum** of width `k + 1` over `gaps`: after summing the first `k + 1` entries into `windowSum`, each step shifts the window right by one slot via `windowSum += gaps[i] - gaps[i - k - 1]` and updates `maxFree`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Each order-preserving meeting shift removes one barrier between two adjacent gaps. Shifting $k$ consecutive meetings tightly to one side coalesces $k + 1$ consecutive gaps into one contiguous free span, reducing the problem to a maximum sliding-window sum of length $k + 1$ over the $n + 1$ gaps.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Zero-length gaps (when `startTime[0] == 0`, two meetings sit back-to-back with `startTime[i] == endTime[i - 1]`, or `endTime[n - 1] == eventTime`) must *not* be filtered out of `gaps`. Retaining zero-length entries preserves the exact bijection between moving $k$ consecutive meetings and summing $k + 1$ consecutive gap slots. Because $k \le n$, `gaps.size == n + 1 >= k + 1` always holds.

</div>

### State Progression

Tracing `eventTime = 10`, `k = 2`, `startTime = [1, 3, 6, 9]`, `endTime = [2, 5, 7, 10]` produces `gaps = [1, 1, 1, 2, 0]` (length `5`, window width `k + 1 = 3`):

| Window Indices | Gaps Included | Leaving Gap | Entering Gap | `windowSum` | `maxFree` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `[0..2]` | `[1, 1, 1]` | none | init | `3` | `3` |
| `[1..3]` | `[1, 1, 2]` | `gaps[0] = 1` | `gaps[3] = 2` | `3 - 1 + 2 = 4` | `4` |
| `[2..4]` | `[1, 2, 0]` | `gaps[1] = 1` | `gaps[4] = 0` | `4 - 1 + 0 = 3` | `4` |

Shifting meetings `[3, 5]` and `[6, 7]` tightly against `[9, 10]` coalesces gaps `1`, `2`, and `3` into a contiguous free span of length `4`. The linear-time sliding window implements this reduction directly:

```kotlin
val gaps = mutableListOf<Int>()
gaps.add(startTime[0])
for (i in 1 until n) gaps.add(startTime[i] - endTime[i - 1])
gaps.add(eventTime - endTime[n - 1])

var windowSum = 0
for (i in 0..k) windowSum += gaps[i]

var maxFree = windowSum
for (i in k + 1 until gaps.size) {
    windowSum += gaps[i] - gaps[i - k - 1]
    maxFree = maxOf(maxFree, windowSum)
}
return maxFree
```

## Approach 1: Gap Window Sum (Optimal)

```kotlin
class RescheduleMeetingsforMaximumFreeTime_I {
    /**
     * @param eventTime day length
     * @param k         movable meetings
     * @param startTime meeting starts
     * @param endTime   meeting ends
     * @return          max contiguous free time
     */
    fun maxFreeTime(eventTime: Int, k: Int, startTime: IntArray, endTime: IntArray): Int {
        val n = startTime.size
        val gaps = mutableListOf<Int>()

        gaps.add(startTime[0])
        for (i in 1 until n) {
            gaps.add(startTime[i] - endTime[i - 1])
        }
        gaps.add(eventTime - endTime[n - 1])

        var windowSum = 0
        for (i in 0..k) windowSum += gaps[i]

        var maxFree = windowSum
        for (i in k + 1 until gaps.size) {
            windowSum += gaps[i] - gaps[i - k - 1]
            maxFree = maxOf(maxFree, windowSum)
        }
        return maxFree
    }
}
```

```java
public class RescheduleMeetingsForMaximumFreeTime {
    /**
     * @param eventTime day length
     * @param k         movable meetings
     * @param startTime meeting starts
     * @param endTime   meeting ends
     * @return          max contiguous free time
     */
    public int maxFreeTime(int eventTime, int k, int[] startTime, int[] endTime) {
        int n = startTime.length;
        int[] gaps = new int[n + 1];

        gaps[0] = startTime[0];

        for (int i = 1; i < n; i++) gaps[i] = startTime[i] - endTime[i - 1];
        gaps[n] = eventTime - endTime[n - 1];

        int window = 0;

        for (int i = 0; i <= k; i++) window += gaps[i];

        int best = window;

        for (int i = k + 1; i < gaps.length; i++) {
            window += gaps[i] - gaps[i - k - 1];
            best = Math.max(best, window);
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class RescheduleMeetingsForMaximumFreeTime {
public:
    /**
     * @param eventTime day length
     * @param k         movable meetings
     * @param startTime meeting starts
     * @param endTime   meeting ends
     * @return          max contiguous free time
     */
    int maxFreeTime(int eventTime, int k, std::vector<int>& startTime, std::vector<int>& endTime) {
        int n = startTime.size();
        std::vector<int> gaps(n + 1);

        gaps[0] = startTime[0];

        for (int i = 1; i < n; i++) gaps[i] = startTime[i] - endTime[i - 1];
        gaps[n] = eventTime - endTime[n - 1];

        int window = 0;

        for (int i = 0; i <= k; i++) window += gaps[i];

        int best = window;

        for (int i = k + 1; i < (int)gaps.size(); i++) {
            window += gaps[i] - gaps[i - k - 1];
            best = std::max(best, window);
        }

        return best;
    }
};
```

```python
def max_free_time(event_time: int, k: int, start_time: list[int], end_time: list[int]) -> int:
    """
    @param event_time: day length
    @param k:          movable meetings
    @param start_time: meeting starts
    @param end_time:   meeting ends
    @return:           max contiguous free time
    """
    gaps = [start_time[0]]

    for i in range(1, len(start_time)):
        gaps.append(start_time[i] - end_time[i - 1])
    gaps.append(event_time - end_time[-1])

    window = sum(gaps[:k + 1])
    best = window

    for i in range(k + 1, len(gaps)):
        window += gaps[i] - gaps[i - k - 1]
        best = max(best, window)

    return best
```

```rust
impl Solution {
    /// @param event_time day length
    /// @param k          movable meetings
    /// @param start_time meeting starts
    /// @param end_time   meeting ends
    /// @return           max contiguous free time
    pub fn max_free_time(event_time: i32, k: usize, start_time: Vec<i32>, end_time: Vec<i32>) -> i32 {
        let n = start_time.len();
        let mut gaps = Vec::with_capacity(n + 1);

        gaps.push(start_time[0]);

        for i in 1..n {
            gaps.push(start_time[i] - end_time[i - 1]);
        }
        gaps.push(event_time - end_time[n - 1]);

        let mut window: i32 = gaps[..=k].iter().sum();
        let mut best = window;

        for i in (k + 1)..gaps.len() {
            window += gaps[i] - gaps[i - k - 1];
            best = best.max(window);
        }

        best
    }
}
```

## Dry Run

**Input:** `eventTime = 5, k = 1, startTime = [1,3], endTime = [2,4]`.

```
gaps: [1, 1, 1]  (before [1,2], between 2-3, after 4-5).
window of k+1=2: 1+1 = 2.  slide: 1+1 = 2.  best 2
(shift either meeting to merge two adjacent gaps into a 2-unit span)
```

## Complexity

Let $n$ be the number of meetings (`startTime.size`).

**Time.** Building the $n + 1$ gaps and sliding a window of width $k + 1$ across them each take linear time:

$$
T(n) = O(n)
$$

**Space.** Storing the auxiliary `gaps` array of length $n + 1$ requires linear space:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why are there $k + 1$ gaps per window?" Moving $k$ consecutive meetings removes $k$ separating boundaries, uniting the $k + 1$ adjacent free-time intervals into one contiguous block. This applies the fixed-size sliding-window sum pattern from [15.x](../ch15-sliding-window/pattern-primer.md) directly to the gap sequence.
