# 7.8 The Skyline Problem

> **Source:** [`src/main/kotlin/tree/bst/SkylineProblem.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/SkylineProblem.kt)
> **Pattern:** sweep line + multiset of heights · **Core page**

## The Problem

Given an array `buildings` where `buildings[i] = [left_i, right_i, height_i]` describes an axis-aligned rectangular building spanning horizontally from `left_i` to `right_i` with elevation `height_i` above ground level `0` (sorted in non-decreasing order of `left_i`), return the **skyline** formed by these buildings collectively. The skyline is represented as a list of `[x, y]` key points sorted by ascending `x`, where each key point is the left endpoint of a horizontal segment of height `y`. No two consecutive key points may share the same `y`-coordinate (adjacent segments of equal height must be merged into a single horizontal line), and the final key point terminates the rightmost building at ground level `[maxRight, 0]`.

- Constraints: $1 \le n \le 10^4$; $0 \le \text{left}_i < \text{right}_i \le 2^{31} - 1$; $1 \le \text{height}_i \le 2^{31} - 1$.

## Examples

**Example 1:**
```
Input:  buildings = [[2, 9, 10], [3, 7, 15], [5, 12, 12], [15, 20, 10], [19, 24, 8]]
Output: [[2, 10], [3, 15], [7, 12], [12, 0], [15, 10], [20, 8], [24, 0]]
```
**Explanation:** The first overlapping cluster spans `x` in `[2, 12]`: the outer contour rises from `0` to `10` at `x = 2` (`[2, 10]`), rises to `15` at `x = 3` (`[3, 15]`), drops to `12` when `[3, 7, 15]` ends at `x = 7` (`[7, 12]`; the end of `[2, 9, 10]` at `x = 9` is hidden beneath height `12`), and drops to ground `0` at `x = 12` (`[12, 0]`). The second cluster spans `[15, 24]`: the contour rises to `10` at `x = 15` (`[15, 10]`), drops to `8` when `[15, 20, 10]` ends at `x = 20` (`[20, 8]`), and returns to `0` at `x = 24` (`[24, 0]`).

**Example 2:**
```
Input:  buildings = [[0, 2, 3], [2, 5, 3]]
Output: [[0, 3], [5, 0]]
```
**Explanation:** The two buildings touch at `x = 2` with identical height `3`. Because the silhouette never drops to `0` between them and consecutive key points cannot share the same elevation, neither `[2, 0]` nor `[2, 3]` is emitted; the merged skyline is `[[0, 3], [5, 0]]`.

<figure>
<img src="../figures/ch07_the_skyline_problem.svg" alt="The Skyline Problem diagram"/>
</figure>

## Intuition: Event-Driven Sweep Line Over Active Heights

Trace a vertical scan line moving left to right across the first overlapping cluster of buildings `[[2,9,10], [3,7,15], [5,12,12]]` (each formatted as `[left, right, height]`). At `x = 2`, height `10` starts and raises the silhouette from ground `0` to `10`, emitting `[2, 10]`. At `x = 3`, height `15` starts and raises the peak to `15`, emitting `[3, 15]`. At `x = 5`, height `12` starts, yet `15` still towers above it, so the silhouette stays flat. At `x = 7`, height `15` ends, exposing `12` as the new maximum and emitting `[7, 12]`. At `x = 9`, height `10` ends underneath `12` (no change), and at `x = 12`, height `12` ends and returns the silhouette to ground `0`, emitting `[12, 0]`.

Let $n$ be the number of buildings. Evaluating the maximum building height at every integer $x$-coordinate is infeasible because coordinates span the entire 32-bit integer range. Grouping buildings by distinct height and merging horizontal intervals per height also degrades to $O(n^2 \log n)$ when all $n$ buildings have distinct elevations.

The outer silhouette can change elevation only at the left edge `l` or right edge `r` of some building `[l, r, h]`. Converting each building into two **critical events** (a start event `(l, -h)` and an end event `(r, +h)`) reduces the continuous coordinate axis to $2n$ discrete transitions. Sweeping a vertical scan line from left to right across the sorted events while maintaining all currently active heights in a **max-multiset** (`TreeMap` with reverse order, C++ `std::multiset`, or a max-heap with lazy deletion) computes the skyline in $O(n \log n)$ time:

<div class="callout keyidea">
<span class="label">Key idea</span>

**Signed-height tie-breaking invariant:** Encoding building starts as `(l, -h)` and ends as `(r, +h)` under ascending lexicographical sort resolves all three same-$x$ tie-breaking hazards automatically: (1) starts (`-h`) precede ends (`+h`), preventing false ground dips when adjacent buildings abut; (2) taller starts (`-15 < -10`) precede shorter starts, suppressing redundant intermediate step-ups; and (3) shorter ends (`+10 < +15`) precede taller ends, suppressing premature drops while a taller building terminates at the same coordinate. Physically, this single sort order guarantees that reading `heightMap.firstKey()` after each event emits a key point `[x, currentHeight]` if and only if the true silhouette elevation changes.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Using a unique-height `Set` instead of a multiplicity-preserving multiset fails whenever two overlapping buildings share the same height: removing the first building's end event would prematurely erase that height while the second building remains active. Likewise, omitting the permanent ground-level sentinel `{0: 1}` causes an empty-structure error when the final building of a cluster ends instead of emitting the ground-return point `[x, 0]`.

</div>

Tracing the first overlapping cluster `[[2,9,10], [3,7,15], [5,12,12]]` through the sorted critical events shows how the active max-multiset drives key-point emission:

| Step | Event `(x, signedH)` | Action | Active Heights Multiset | `currentMax` | `previousHeight` | Emitted Point |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: |
| Init | None | Seed ground | `{0: 1}` | `0` | `0` | None |
| 1 | `(2, -10)` | Insert `10` | `{10: 1, 0: 1}` | `10` | `0 -> 10` | `[2, 10]` |
| 2 | `(3, -15)` | Insert `15` | `{15: 1, 10: 1, 0: 1}` | `15` | `10 -> 15` | `[3, 15]` |
| 3 | `(5, -12)` | Insert `12` | `{15: 1, 12: 1, 10: 1, 0: 1}` | `15` | `15` | None |
| 4 | `(7, +15)` | Remove `15` | `{12: 1, 10: 1, 0: 1}` | `12` | `15 -> 12` | `[7, 12]` |
| 5 | `(9, +10)` | Remove `10` | `{12: 1, 0: 1}` | `12` | `12` | None |
| 6 | `(12, +12)` | Remove `12` | `{0: 1}` | `0` | `12 -> 0` | `[12, 0]` |

<figure>
<img src="../figures/ch07_the_skyline_problem_trace.svg" alt="The Skyline Problem Sweep-Line Event and Active Multiset Trace"/>
</figure>

The complete sweep loop follows directly from this state transition:

```
for (x, h) in sorted points:
    if h < 0: insert -h                      # a building starts here
    else:     remove h (one occurrence)      # a building ends here
    currentMax = max active height
    if currentMax != previousHeight:         # the outline changed
        emit [x, currentMax]
```

Checking `currentMax != previousHeight` suppresses consecutive key points of identical elevation, guaranteeing that the emitted sequence contains only true silhouette transitions.

## Approach 1: Per-Height Interval Merging (Baseline)

Grouping buildings by distinct height and merging their horizontal intervals requires $O(h \cdot n \log n)$ time, where $h$ is the number of distinct heights. Because $h$ can be as large as $n$, this degrades to $O(n^2 \log n)$ in the worst case.

## Approach 2: Sweep Line With Height Multiset (Optimal)

```kotlin
import java.util.*

class SkylineProblem {
    /**
     * @param buildings [left, right, height]
     * @return         skyline key points [[x, height], ...]
     */
    fun getSkyline(buildings: Array<IntArray>): List<List<Int>> {
        val points = buildings.flatMap {
            listOf(Pair(it[0], -it[2]), Pair(it[1], it[2]))   // start = negative, end = positive
        }.sortedWith(compareBy({ it.first }, { it.second }))

        val heightMap = TreeMap<Int, Int>(reverseOrder()).also { it[0] = 1 }  // max-multiset
        val result = mutableListOf<List<Int>>()
        var previousHeight = 0

        for ((x, height) in points) {
            // Start of a building
            if (height < 0) {
                heightMap[-height] = (heightMap[-height] ?: 0) + 1
            } else if (heightMap[height] == 1) {
                heightMap.remove(height)                    // last occurrence ends
            } else {
                heightMap[height] = heightMap[height]?.dec()
            }

            val currentHeight = heightMap.firstKey()        // max active height
            if (currentHeight != previousHeight) {          // the outline changed
                result.add(listOf(x, currentHeight))
                previousHeight = currentHeight
            }
        }
        return result
    }
}
```

```java
import java.util.*;

public class TheSkylineProblem {
    /**
     * @param buildings [left, right, height]
     * @return         skyline key points [[x, height], ...]
     */
    public List<List<Integer>> getSkyline(int[][] buildings) {
        List<int[]> points = new ArrayList<>();

        for (int[] b : buildings) {
            points.add(new int[]{b[0], -b[2]});             // start = negative
            points.add(new int[]{b[1], b[2]});              // end = positive
        }
        points.sort((a, b) -> a[0] != b[0] ? a[0] - b[0] : a[1] - b[1]);

        // Max-heap of active heights with lazy deletion via counts
        PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Collections.reverseOrder());
        Map<Integer, Integer> counts = new HashMap<>();
        maxHeap.add(0); counts.put(0, 1);

        List<List<Integer>> result = new ArrayList<>();
        int prev = 0;

        for (int[] p : points) {
            int x = p[0], h = p[1];
            if (h < 0) {                                    // start
                maxHeap.add(-h);
                counts.merge(-h, 1, Integer::sum);
            } else {                                        // end: lazy-delete one occurrence
                counts.merge(h, -1, Integer::sum);

                while (!maxHeap.isEmpty() && counts.getOrDefault(maxHeap.peek(), 0) == 0) {
                    maxHeap.poll();
                }
            }

            int current = maxHeap.peek();
            if (current != prev) {
                result.add(List.of(x, current));
                prev = current;
            }
        }

        return result;
    }
}
```

```cpp
#include <map>
#include <set>
#include <vector>

class TheSkylineProblem {
public:
    /**
     * @param buildings [left, right, height]
     * @return         skyline key points [[x, height], ...]
     */
    std::vector<std::vector<int>> getSkyline(std::vector<std::vector<int>>& buildings) {
        std::vector<std::pair<int, int>> points;

        for (auto& b : buildings) {
            points.push_back({b[0], -b[2]});                // start = negative
            points.push_back({b[1], b[2]});                 // end = positive
        }
        std::sort(points.begin(), points.end());

        std::multiset<int> heights = {0};                   // active heights (max at rbegin)
        std::vector<std::vector<int>> result;
        int prev = 0;

        for (auto [x, h] : points) {
            if (h < 0) heights.insert(-h);                  // start
            else heights.erase(heights.find(h));            // end: remove one occurrence

            int current = *heights.rbegin();
            if (current != prev) {
                result.push_back({x, current});
                prev = current;
            }
        }

        return result;
    }
};
```

```python
from collections import defaultdict
import heapq

def get_skyline(buildings: list[list[int]]) -> list[list[int]]:
    """
    @param buildings: [left, right, height]
    @return:          skyline key points [[x, height], ...]
    """
    points = []

    for l, r, h in buildings:
        points.append((l, -h))     # start = negative
        points.append((r, h))      # end = positive
    points.sort()

    max_heap = [0]                 # active heights (max at top); 0 = ground
    counts = defaultdict(int)      # height -> occurrences (lazy deletion)
    counts[0] = 1
    result = []
    prev = 0

    for x, h in points:
        if h < 0:                  # start
            heapq.heappush(max_heap, h)          # h is negative; Python's heap is min -> store -h
            counts[-h] += 1
        else:                      # end: lazy-delete one occurrence
            counts[h] -= 1

            while max_heap and counts[-max_heap[0]] == 0:
                heapq.heappop(max_heap)

        current = -max_heap[0]
        if current != prev:        # the outline changed
            result.append([x, current])
            prev = current

    return result
```

```rust
use std::collections::BTreeMap;

impl Solution {
    /// @param buildings [left, right, height]
    /// @return          skyline key points [[x, height], ...]
    pub fn get_skyline(buildings: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let mut points: Vec<(i32, i32)> = Vec::new();

        for b in &buildings {
            points.push((b[0], -b[2]));     // start = negative
            points.push((b[1], b[2]));      // end = positive
        }
        points.sort();

        let mut heights: BTreeMap<i32, i32> = BTreeMap::new();   // height -> count (max at last)
        heights.insert(0, 1);               // the ground
        let mut result = Vec::new();
        let mut prev = 0;

        for (x, h) in points {
            if h < 0 {
                *heights.entry(-h).or_insert(0) += 1;           // start
            } else {
                let entry = heights.entry(h).or_insert(0);
                *entry -= 1;                                    // end
                if *entry == 0 { heights.remove(&h); }
            }

            let current = *heights.last_key_value().unwrap().0; // max active height
            if current != prev {                                // the outline changed
                result.push(vec![x, current]);
                prev = current;
            }
        }

        result
    }
}
```

### Related Sweep-Line Pattern: Coordinate Compression (`RectangleArea_II.kt`)

Computing the total area of the union of axis-aligned rectangles extends the same sweep-line principle into two dimensions. Extracting, deduplicating, and sorting all vertical edge coordinates via `flatMap`, `distinct`, and `sorted` establishes the compressed X-axis in a single functional pipeline:

```kotlin
class RectangleArea_II {
    fun rectangleArea(rectangles: Array<IntArray>): Int {
        val MOD = 1_000_000_007L

        // 1. Collect all unique X coordinates to define the vertical strips
        val xCoords = rectangles.flatMap { listOf(it[0], it[2]) }.distinct().sorted()

        var totalArea = 0L

        // 2. Iterate each vertical strip [xCoords[i], xCoords[i+1]]
        for (i in 0 until xCoords.size - 1) {
            val width = (xCoords[i + 1] - xCoords[i]).toLong()
            if (width == 0L) continue

            // 3. Find the rectangles covering this strip
            val activeYIntervals = rectangles
                .filter { it[0] <= xCoords[i] && it[2] >= xCoords[i + 1] }
                .map { it[1] to it[3] }
                .sortedBy { it.first }

            // 4. Union the Y intervals (the 1-D sub-problem)
            var currentYHeight = 0L
            var lastY = -1
            for ((yStart, yEnd) in activeYIntervals) {
                // ... standard interval union: add only the uncovered part
            }
            totalArea = (totalArea + width * currentYHeight) % MOD
        }
        return totalArea.toInt()
    }
}
```

In this formulation, `flatMap { listOf(it[0], it[2]) }` projects every rectangle onto its left and right X-boundaries, and `distinct().sorted()` partitions the horizontal plane into elementary vertical strips. Within each strip `[xCoords[i], xCoords[i + 1]]`, filtering for covering rectangles reduces the slice to a one-dimensional interval union (the same sort-and-merge mechanism analyzed in [11.9](../ch11-greedy/non-overlapping-intervals.md)), illustrating how coordinate compression pairs with a sweep line.

## Dry Run

**Input:** `buildings = [[2,9,10],[3,7,15],[5,12,12],[15,20,10],[19,24,8]]`.

```
points (sorted): (2,-10),(3,-15),(5,-12),(7,15),(9,10),(12,12),(15,-10),(19,-8),(20,10),(24,8)
heights = {0:1}, prev = 0

(2,-10): add 10.        {15? no: {10:1, 0:1}}.  max=10 != 0 -> emit [2,10].  prev=10
(3,-15): add 15.        {15:1,10:1,0:1}.  max=15 != 10 -> emit [3,15].  prev=15
(5,-12): add 12.        max=15 == prev -> no emit.
(7,15):  end: remove 15.  {12:1,10:1,0:1}.  max=12 != 15 -> emit [7,12].  prev=12
(9,10):  end: remove 10.  {12:1,0:1}.  max=12 == prev -> no emit.
(12,12): end: remove 12.  {0:1}.  max=0 != 12 -> emit [12,0].  prev=0
(15,-10): add 10.       max=10 != 0 -> emit [15,10].  prev=10
(19,-8): add 8.         max=10 == prev -> no emit.
(20,10): end: remove 10.  {8:1,0:1}.  max=8 != 10 -> emit [20,8].  prev=8
(24,8):  end: remove 8.   {0:1}.  max=0 != 8 -> emit [24,0].

Output: [[2,10],[3,15],[7,12],[12,0],[15,10],[20,8],[24,0]] ✓
```

The guard `currentMax != prev` suppresses redundant points along flat segments: between $x = 5$ and $x = 7$, the building of height $12$ is occluded by the building of height $15$, so the maximum remains $15$ and no point is emitted. When the last active building in a cluster terminates at $x = 12$ and $x = 24$, the ground seed `{0: 1}` produces the closing points `[12, 0]` and `[24, 0]`.

## Complexity

Let $n$ be the number of input buildings.

**Time.** Sorting the $2n$ critical events requires $O(n \log n)$ time, and each event performs one $O(\log n)$ insertion or deletion on the balanced tree (or amortized $O(\log n)$ lazy-deletion heap update):

$$
T(n) = O(n \log n)
$$

In the algorithm, sorting the $2n$ edge pairs `(x, signedH)` dominates upfront work, and the single sweep loop executes one $O(\log n)$ multiset update and one $O(1)$ maximum query per event.

**Space.** Both the event list and the active-height structure store at most $O(n)$ entries:

$$
S(n) = O(n)
$$

The `points` list holds exactly $2n$ events and `heightMap` holds at most $n + 1$ active height entries (including the ground sentinel `0`).

## Variants and Follow-Ups

The **Meeting Rooms II** sweep-line algorithm ([11.4](../ch11-greedy/meeting-rooms-ii.md)) applies the identical event-flattening framework, substituting a scalar running count (`+1` at start, `-1` at end) for the active-height multiset. For dynamic order-statistic queries over sweep coordinates, **Count of Smaller Numbers After Self** (`tree/fenwick/CountOfSmallerNumberAfterSelf.kt`) demonstrates the Fenwick-tree counterpart.

In technical interviews, candidates are frequently asked why heights are sign-encoded rather than ordered with a separate event-type field and custom comparator. Encoding starts as `-h` and ends as `+h` embeds all three tie-breaking invariants (starts before ends, taller starts first, shorter ends first) directly into the natural ascending tuple order, allowing the algorithm to rely on a standard lexicographical sort with minimal comparator complexity.
