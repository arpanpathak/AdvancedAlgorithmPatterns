# 11.11 Minimum Number Of Arrows To Burst Balloons

> **Source:** [`src/main/kotlin/array/greedy/MInimumNumberOfArrowsRequiredToBurstBallons.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/MInimumNumberOfArrowsRequiredToBurstBallons.kt)
> **Pattern:** greedy by earliest end · **Core page**

## The Problem

Given an array of closed horizontal intervals `points[i] = [x_start, x_end]` representing balloon diameters, an arrow fired vertically at coordinate `x` bursts every balloon satisfying `x_start <= x <= x_end`. Return the **minimum number of arrows** required to burst all balloons.

- Constraints: $1 \le n \le 10^5$; coordinates fit in a 32-bit signed integer.

## Examples

```
Example 1:
Input:  points = [[10, 16], [2, 8], [1, 6], [7, 12]]
Output: 2
Explanation:
  - Firing an arrow at x = 6 bursts [1, 6] and [2, 8] (both contain 6).
  - Firing a second arrow at x = 12 bursts [7, 12] and [10, 16] (both contain 12).
  No single x-coordinate lies inside all four intervals, so 2 arrows are required.

Example 2:
Input:  points = [[1, 2], [3, 4], [5, 6], [7, 8]]
Output: 4
Explanation:
  All four intervals are pairwise disjoint, so no arrow can burst more than one balloon.
  Therefore, 4 arrows are required.
```

<figure>
<img src="../figures/ch11_minimum_number_of_arrows_to_burst_balloons.svg" alt="Minimum Number Of Arrows To Burst Balloons diagram"/>
</figure>

## Intuition: One Arrow per Overlap Cluster via Earliest-End Sorting

Consider `points = [[10, 16], [2, 8], [1, 6], [7, 12]]`. Sorting the balloons by right endpoint produces `[1, 6]`, `[2, 8]`, `[7, 12]`, `[10, 16]`. The first balloon `[1, 6]` ends at coordinate 6, so at least one arrow must be fired at or before 6. Firing that arrow right at its rightmost boundary `x = 6` bursts `[1, 6]` and reaches as far right as possible, catching `[2, 8]` as well. The next balloon `[7, 12]` starts at 7, strictly past 6, so a second arrow is fired at its right endpoint `x = 12`, which also bursts `[10, 16]`.

In general, any collection of balloons sharing a common coordinate $x$ is burst by a single vertical arrow at $x$, so the problem asks for the **minimum stabbing set** of a family of closed intervals. A brute-force approach that tests candidate coordinates or merges overlapping intervals into unions fails: merging intervals loses the distinction between pairwise overlap and common intersection (for example, `[1, 4]`, `[3, 7]`, and `[6, 9]` form one connected union `[1, 9]`, yet require two arrows because `[1, 4]` and `[6, 9]` do not intersect).

This problem is the direct combinatorial dual of [Section 11.9](non-overlapping-intervals.md): the minimum number of stabbing arrows equals the maximum number of pairwise disjoint balloons. Sorting balloons by their **right endpoint** `x_end` exposes the tightest active constraint immediately.

**Exchange argument (earliest-end stabbing dominance).** Let $I_0 = [s_0, e_0]$ be the balloon with the minimum right endpoint (start $s_0$ and end $e_0$). Every valid solution must fire at least one arrow at some coordinate $x \le e_0$ to burst $I_0$. Because every remaining balloon $I_k = [s_k, e_k]$ satisfies $e_k \ge e_0$, any balloon burst by an arrow at $x < e_0$ satisfies $s_k \le x < e_0 \le e_k$ and is therefore *also* burst by an arrow at $x = e_0$. Shifting the leftmost arrow rightward to $x = e_0$ never loses a covered balloon and maximizes coverage of balloons starting in $(x, e_0]$. In the algorithm, setting `clusterEnd = e_0` fires that arrow and skips every balloon with `point[0] <= clusterEnd`; only when `clusterEnd < point[0]` does the scan increment `arrows` and start a new cluster at the next balloon's right endpoint, yielding the global minimum number of arrows.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting balloons by right endpoint `x_end` and firing each arrow at the right endpoint `clusterEnd` of the earliest-ending uncovered balloon pierces a maximal subset of remaining balloons. A new arrow is needed if and only if the next balloon starts strictly to the right of `clusterEnd` (`clusterEnd < point[0]`).

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two classic traps cause silent failures on edge cases:
1. **32-bit integer subtraction overflow in comparators:** balloon coordinates span the full 32-bit signed integer range $[-2^{31}, 2^{31} - 1]$. Writing `(a, b) -> a[1] - b[1]` overflows on inputs such as `[[-2147483646, -2147483645], [2147483646, 2147483647]]` and corrupts the sort order. Always use `Comparator.comparingInt`, `Integer.compare`, or strict `<` comparisons.
2. **Closed-interval endpoints:** balloons `[1, 6]` and `[6, 9]` share `x = 6` and are burst by one arrow, so a new arrow is triggered only on strict inequality `clusterEnd < point[0]` (not `<=`). Guard against empty inputs before indexing `points[0]`.

</div>

### State Progression

Tracing `points = [[10, 16], [2, 8], [1, 6], [6, 9], [7, 12]]` after sorting by `x_end` to `[[1, 6], [2, 8], [6, 9], [7, 12], [10, 16]]`:

| Step | Balloon `[start, end]` | Current `clusterEnd` | Condition `clusterEnd < start` | Action | `arrows` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `[1, 6]` | `6` | N/A | Fire arrow 1 at `x = 6` | `1` |
| `1` | `[2, 8]` | `6` | `6 < 2` (false) | Burst by arrow at `x = 6` | `1` |
| `2` | `[6, 9]` | `6` | `6 < 6` (false; touching boundary) | Burst by arrow at `x = 6` | `1` |
| `3` | `[7, 12]` | `6` | `6 < 7` (true; strict gap) | Fire arrow 2 at `x = 12`, `clusterEnd = 12` | `2` |
| `4` | `[10, 16]` | `12` | `12 < 10` (false) | Burst by arrow at `x = 12` | `2` |

```
sort by end; arrows = 1; clusterEnd = points[0].end
for point in points:
    if clusterEnd < point.start:      # this balloon is beyond the current cluster
        arrows++
        clusterEnd = point.end        # new cluster starts here
return arrows
```

## Approach 1: Merge Intervals and Count Clusters

Explicitly intersecting or merging overlapping intervals before counting clusters yields the same answer, while performing unnecessary intermediate interval allocations that the single-pass greedy scan avoids.

## Approach 2: Sort by End and Linear Scan (Optimal)

```kotlin
class Solution {
    /**
     * @param points balloon spans [x_start, x_end]
     * @return       minimum arrows to burst all balloons
     */
    fun findMinArrowShots(points: Array<IntArray>): Int {
        if (points.isEmpty()) return 0

        points.sortBy { it[1] }                      // sort by end

        var arrows = 1                               // at least one arrow is required
        var clusterEnd = points[0][1]

        for (point in points) {
            // Check if there is no overlap with the current cluster
            if (clusterEnd < point[0]) {
                arrows++                             // this balloon starts a new cluster
                clusterEnd = point[1]
            }
        }
        return arrows
    }
}
```

```java
import java.util.*;

public class MinimumNumberOfArrowsToBurstBalloons {
    /**
     * @param points balloon spans [x_start, x_end]
     * @return       minimum arrows to burst all balloons
     */
    public int findMinArrowShots(int[][] points) {
        Arrays.sort(points, Comparator.comparingInt(a -> a[1]));   // sort by end

        int arrows = 1;                              // at least one arrow is required
        int clusterEnd = points[0][1];

        for (int[] p : points) {
            if (clusterEnd < p[0]) {                 // no overlap with the current cluster
                arrows++;
                clusterEnd = p[1];
            }
        }

        return arrows;
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class MinimumNumberOfArrowsToBurstBalloons {
public:
    /**
     * @param points balloon spans [x_start, x_end]
     * @return       minimum arrows to burst all balloons
     */
    int findMinArrowShots(std::vector<std::vector<int>>& points) {
        std::sort(points.begin(), points.end(), [](auto& a, auto& b) { return a[1] < b[1]; });

        int arrows = 1;                              // at least one arrow is required
        int clusterEnd = points[0][1];

        for (auto& p : points) {
            if (clusterEnd < p[0]) {                 // no overlap with the current cluster
                arrows++;
                clusterEnd = p[1];
            }
        }

        return arrows;
    }
};
```

```python
def find_min_arrow_shots(points: list[list[int]]) -> int:
    """
    @param points: balloon spans [x_start, x_end]
    @return:       minimum arrows to burst all balloons
    """
    if not points:
        return 0

    points.sort(key=lambda p: p[1])          # sort by end

    arrows = 1                               # at least one arrow is required
    cluster_end = points[0][1]

    for start, end in points:
        if cluster_end < start:              # no overlap with the current cluster
            arrows += 1
            cluster_end = end

    return arrows
```

```rust
impl Solution {
    /// @param points balloon spans [x_start, x_end]
    /// @return       minimum arrows to burst all balloons
    pub fn find_min_arrow_shots(mut points: Vec<Vec<i32>>) -> i32 {
        if points.is_empty() {
            return 0;
        }
        points.sort_unstable_by_key(|p| p[1]);

        let mut arrows = 1;
        let mut cluster_end = points[0][1];

        for p in &points[1..] {
            if cluster_end < p[0] {
                arrows += 1;
                cluster_end = p[1];
            }
        }

        arrows
    }
}
```

## Dry Run

**Input:** `points = [[10,16],[2,8],[1,6],[7,12]]`.

```
sorted by end: [[1,6],[2,8],[7,12],[10,16]].  arrows=1, clusterEnd=6

[1,6]:   6 < 1? no -> stays in the cluster.      (arrow at x=6 bursts it)
[2,8]:   6 < 2? no -> stays.                     (x=6 is inside [2,8])
[7,12]:  6 < 7? YES -> arrows=2.  clusterEnd=12. (new cluster: arrow at x=12)
[10,16]: 12 < 10? no -> stays.

Output: 2 ✓   (arrows at x=6 and x=12)
```

In this trace, the first arrow at `x = 6` bursts both `[1,6]` and `[2,8]`. Because `[7,12]` starts at `7 > 6`, the strict check `6 < 7` triggers a second arrow at `x = 12`, which bursts both `[7,12]` and `[10,16]`.

## Complexity

**Time.** For $n$ balloons, sorting by right endpoint takes $O(n \log n)$ time and dominates the subsequent $O(n)$ linear scan:

$$
T(n) = O(n \log n)
$$

**Space.** Constant auxiliary space beyond the in-place sort:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Non-Overlapping Intervals** ([Section 11.9](non-overlapping-intervals.md)): the dual formulation that counts removals needed to make all intervals disjoint, using the same earliest-end greedy order.
- **Merge Intervals** ([Section 3.4](../ch03-arrays/merge-intervals.md)): merges overlapping intervals rather than computing a minimum stabbing set.
- **Interview follow-up:** "Why is each arrow placed at the cluster's right endpoint?" The earliest-ending uncovered balloon requires an arrow at some $x \le \text{end}$; choosing $x = \text{end}$ covers a superset of the balloons covered by any smaller coordinate, establishing optimality by an exchange argument.
