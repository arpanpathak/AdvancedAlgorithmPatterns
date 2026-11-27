# Finding the Number of Visible Mountains

> **Source:** [`src/main/kotlin/math/geometry/interval/FindingNumberOfVisibleMountains.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/interval/FindingNumberOfVisibleMountains.kt)
> **Pattern:** 2D-to-1D interval projection and sweep-line sorting · **Core page**

## The Problem

Given a 2D integer array `peaks` where `peaks[i] = [x_i, y_i]` specifies the apex $(x_i, y_i)$ of the $i$-th mountain, each mountain is a right-angled isosceles triangle with $45^\circ$ slopes whose base lies on the $x$-axis.

A mountain is **visible** if its peak does not lie inside or on the boundary of any *other* mountain. Return the total number of visible mountains.

- Constraints: $1 \le n \le 10^5$, $1 \le x_i, y_i \le 10^5$. Duplicate peaks may appear in `peaks`.

## Examples

```
Example 1
Input:  peaks = [[2, 2], [6, 3], [5, 4]]
Output: 2
Explanation:
  Peak [2, 2] -> base interval [0, 4].
  Peak [6, 3] -> base interval [3, 9].
  Peak [5, 4] -> base interval [1, 9].
  Interval [3, 9] is completely contained inside [1, 9], so mountain [6, 3] is hidden.
  Mountains [2, 2] and [5, 4] are visible -> output 2.

Example 2
Input:  peaks = [[1, 3], [1, 3]]
Output: 0
Explanation: Both mountains have identical base interval [-2, 4] and hide each other's peak.
```

<figure>
<img src="../figures/ch03_finding_number_of_visible_mountains.svg" alt="Finding the Number of Visible Mountains diagram"/>
</figure>

## Intuition

Consider `peaks = [[2, 2], [6, 3], [5, 4]]`. Each mountain has slopes of $+1$ on the left and $-1$ on the right, forming a $45^\circ$-$45^\circ$-$90^\circ$ triangle resting on the $x$-axis. For a peak at $(x, y)$, moving down to $y = 0$ shifts the $x$-coordinate by $-y$ to the left corner and by $+y$ to the right corner, producing the 1D base interval:

$$
I_i = [x_i - y_i,\; x_i + y_i]
$$

For our three peaks, the base intervals are `[0, 4]`, `[3, 9]`, and `[1, 9]`. Notice that `[3, 9]` sits completely inside `[1, 9]`: $1 \le 3$ and $9 \le 9$. Geometrically, mountain $A$ hides peak $B$ (meaning peak $B$ lies inside or on the boundary of mountain $A$) if and only if $y_B \le y_A - |x_B - x_A|$. Expanding the absolute value splits this into two linear inequalities:

$$
y_B \le y_A - (x_B - x_A) \iff x_B + y_B \le x_A + y_A
$$
$$
y_B \le y_A - (x_A - x_B) \iff x_A - y_A \le x_B - y_B
$$

Together, these two inequalities state that $[x_B - y_B, x_B + y_B] \subseteq [x_A - y_A, x_A + y_A]$. Thus, 2D triangle visibility reduces *exactly* to 1D interval non-containment: mountain $B$ is visible if and only if no other mountain's base interval contains $I_B$ (including an identical copy of $I_B$).

Sorting the unique intervals by `start` ascending and breaking ties by `end` descending guarantees that whenever an interval $I_k = [s_k, e_k]$ is visited, every interval capable of containing $I_k$ has already been processed (since containment requires $s_j \le s_k$, and if $s_j = s_k$ then $e_j \ge e_k$ appears earlier). Tracking the single scalar `maxReach` (the largest `end` seen among all prior intervals) suffices:
- If `end <= maxReach`, some earlier interval has `start <= current.start` and `end >= current.end`, so the current mountain is completely hidden.
- If `end > maxReach`, no earlier interval contains the current one (and no later interval can, because later intervals have strictly larger `start` or equal `start` with smaller `end`). Update `maxReach = end`, and increment `visibleCount` if and only if the interval's multiplicity is `1` (identical duplicate mountains hide each other).

<div class="callout keyidea">
<span class="label">Key idea</span>

Because every mountain has <code>45</code>-degree slopes, peak <code>(x_B, y_B)</code> lies inside mountain <code>(x_A, y_A)</code> if and only if base interval <code>[x_B - y_B, x_B + y_B]</code> is a subset of <code>[x_A - y_A, x_A + y_A]</code>. Deduplicating intervals with a frequency map, sorting by <code>(start ASC, end DESC)</code>, and sweeping with a single <code>maxReach</code> variable solves the problem in <code>O(n log n)</code> time.

</div>

The table below traces the sorted sweep on `peaks = [[2, 2], [6, 3], [5, 4]]` (all multiplicities equal `1`):

| Step | Interval `[start, end]` | Multiplicity | `maxReach` before | `end > maxReach`? | `visibleCount` | `maxReach` after |
|---|---|---|---|---|---|---|
| 1 | `[0, 4]` (`[2, 2]`) | `1` | `-inf` | `true` | `1` | `4` |
| 2 | `[1, 9]` (`[5, 4]`) | `1` | `4` | `true` | `2` | `9` |
| 3 | `[3, 9]` (`[6, 3]`) | `1` | `9` | `false` (hidden) | `2` | `9` |

<div class="callout warn">
<span class="label">Duplicate Peaks Still Cast Shadows</span>

When two identical mountains share interval <code>[s, e]</code> with <code>e &gt; maxReach</code>, neither mountain is visible (so <code>visibleCount</code> must not increment), yet <code>maxReach</code> must still advance to <code>e</code>. Skipping the <code>maxReach = end</code> update for duplicate mountains would fail to hide smaller mountains nested beneath the duplicate pair.

</div>

## Approach 1: Baseline (Pairwise Containment Check)

Converting all $n$ peaks to intervals $[x_i - y_i, x_i + y_i]$ and checking for each mountain $i$ whether any other index $j \neq i$ satisfies $s_j \le s_i$ and $e_i \le e_j$ directly implements the definition. This takes $O(n^2)$ time and $O(n)$ space, reaching $10^{10}$ comparisons when $n = 10^5$.

## Approach 2: Interval Projection, Frequency Counting, and Sweep-Line Sort (Optimal)

```kotlin
class FindingNumberOfVisibleMountains {
    data class Mountain(val start: Int, val end: Int)

    fun visibleMountains(peaks: Array<IntArray>): Int {
        // 1. Convert 2D peaks to 1D ground intervals [start, end].
        // WHY (x-y, x+y): Because the mountain is a 45-45-90 triangle,
        // the horizontal distance from the peak center (x) to the base
        // corners is exactly equal to the height (y).
        // Left corner = center - height; Right corner = center + height.
        val counts = peaks
            .map { (x, y) -> Mountain(x - y, x + y) }
            .groupingBy { it }
            .eachCount()

        // 2. Sorting Strategy:
        // - PRIMARY SORT (start ASC): We move left-to-right so we only
        //   have to worry about the right edge (end) to check for coverage.
        // - SECONDARY SORT (end DESC): If two mountains start at the same
        //   point, the TALLER mountain MUST come first. This ensures
        //   the larger one 'shadows' the smaller ones immediately.
        val sortedIntervals = counts.keys
            .sortedWith(compareBy<Mountain> { it.start }.thenByDescending { it.end })

        var maxReach = Int.MIN_VALUE
        var visibleCount = 0

        for (mtn in sortedIntervals) {
            val (start, end) = mtn

            // 3. The Coverage Logic:
            // Since we sorted by start ASC, we know any previous mountain
            // started before or at the same position as the current one.
            // If the current mountain's 'end' is <= 'maxReach', it is
            // physically trapped inside the footprint of a previous mountain.
            if (end > maxReach) {
                // 4. The Duplicate Exception:
                // Per problem rules, if two mountains are identical, they
                // perfectly overlap and hide each other's peaks.
                if (counts[mtn] == 1) {
                    visibleCount++
                }
                // Update 'maxReach' to the furthest right edge seen so far.
                // This becomes the new "shadow" boundary.
                maxReach = end
            }
        }

        return visibleCount
    }
}
```

```java
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class FindingNumberOfVisibleMountains {
    private record Mountain(int start, int end) {}

    public int visibleMountains(int[][] peaks) {
        Map<Mountain, Integer> counts = new HashMap<>();

        for (int[] peak : peaks) {
            Mountain m = new Mountain(peak[0] - peak[1], peak[0] + peak[1]);
            counts.merge(m, 1, Integer::sum);
        }

        List<Mountain> sorted = new ArrayList<>(counts.keySet());
        sorted.sort(Comparator.comparingInt(Mountain::start)
            .thenComparing(Comparator.comparingInt(Mountain::end).reversed()));

        int maxReach = Integer.MIN_VALUE;
        int visibleCount = 0;

        for (Mountain m : sorted) {
            if (m.end() > maxReach) {
                if (counts.get(m) == 1) {
                    visibleCount++;
                }
                maxReach = m.end();
            }
        }

        return visibleCount;
    }
}
```

```cpp
#include <algorithm>
#include <limits>
#include <map>
#include <utility>
#include <vector>

class FindingNumberOfVisibleMountains {
public:
    int visibleMountains(const std::vector<std::vector<int>>& peaks) {
        std::map<std::pair<int, int>, int> counts;

        for (const auto& peak : peaks) {
            counts[{peak[0] - peak[1], peak[0] + peak[1]}]++;
        }

        std::vector<std::pair<int, int>> sorted;
        sorted.reserve(counts.size());

        for (const auto& [interval, _] : counts) {
            sorted.push_back(interval);
        }

        std::sort(sorted.begin(), sorted.end(), [](const auto& a, const auto& b) {
            if (a.first != b.first) {
                return a.first < b.first;
            }

            return a.second > b.second;
        });

        int maxReach = std::numeric_limits<int>::min();
        int visibleCount = 0;

        for (const auto& interval : sorted) {
            if (interval.second > maxReach) {
                if (counts[interval] == 1) {
                    visibleCount++;
                }
                maxReach = interval.second;
            }
        }

        return visibleCount;
    }
};
```

```python
from collections import Counter

def visible_mountains(peaks: list[list[int]]) -> int:
    counts = Counter((x - y, x + y) for x, y in peaks)
    sorted_intervals = sorted(counts.keys(), key=lambda m: (m[0], -m[1]))

    max_reach = float("-inf")
    visible_count = 0

    for start, end in sorted_intervals:
        if end > max_reach:
            if counts[(start, end)] == 1:
                visible_count += 1
            max_reach = end

    return visible_count
```

```rust
use std::collections::HashMap;

impl Solution {
    pub fn visible_mountains(peaks: Vec<Vec<i32>>) -> i32 {
        let mut counts: HashMap<(i32, i32), usize> = HashMap::with_capacity(peaks.len());

        for peak in &peaks {
            let interval = (peak[0] - peak[1], peak[0] + peak[1]);
            *counts.entry(interval).or_insert(0) += 1;
        }

        let mut sorted: Vec<(i32, i32)> = counts.keys().map(|&k| k).collect();
        sorted.sort_unstable_by(|a, b| a.0.cmp(&b.0).then_with(|| b.1.cmp(&a.1)));

        let mut max_reach = i32::MIN;
        let mut visible_count = 0;

        for interval in sorted {
            if interval.1 > max_reach {
                if counts.get(&interval) == Some(&1) {
                    visible_count += 1;
                }
                max_reach = interval.1;
            }
        }

        visible_count
    }
}
```

## Dry Run

**Input:** `peaks = [[2, 2], [6, 3], [5, 4], [2, 2]]` (note the duplicate `[2, 2]`).

```
project to intervals & count:
  [0, 4] -> count 2
  [3, 9] -> count 1
  [1, 9] -> count 1

sort by (start ASC, end DESC):
  [0, 4], [1, 9], [3, 9]

sweep (maxReach = -inf, visibleCount = 0):
  [0, 4]: end=4 > -inf -> count==2 (skip increment), maxReach = 4
  [1, 9]: end=9 >  4   -> count==1 (visibleCount = 1), maxReach = 9
  [3, 9]: end=9 <= 9   -> hidden by [1, 9]
return 1
```

## Complexity

**Time.** Building the interval frequency map takes $O(n)$ expected time, sorting at most $n$ unique intervals takes $O(n \log n)$ time, and the sweep takes $O(n)$ time:

$$
T(n) = O(n \log n)
$$

**Space.** Storing the frequency map and sorted interval list requires $O(n)$ auxiliary space.

## Variants and Follow-Ups

- **Remove Covered Intervals (LeetCode 1288):** Uses the identical `(start ASC, end DESC)` sorting order and `maxReach` sweep directly on given 1D intervals, except duplicate intervals keep one surviving copy instead of hiding both.
- **Arbitrary Slope Angle $\theta$:** If every mountain has symmetric slope $m = \tan \theta > 0$ instead of $1$, the base interval generalizes to $[x_i - y_i / m,\; x_i + y_i / m]$ (or integer-scaled $[m x_i - y_i,\; m x_i + y_i]$), preserving the exact 1D containment equivalence.
- **Asymmetric Slopes $(m_L, m_R)$:** Even when left and right slopes differ (provided all mountains share the same pair of slopes), the projected interval $[x_i - y_i / m_L,\; x_i + y_i / m_R]$ still characterizes containment exactly.
