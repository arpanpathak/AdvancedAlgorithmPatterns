# 3.33 Rectangle Area II

> **Source:** [`src/main/kotlin/math/geometry/RectangleArea_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/RectangleArea_II.kt)
> **Pattern:** coordinate compression sweep · **Core page**

## The Problem

Given a list `rectangles` of axis-aligned 2D rectangles where each entry `[x1, y1, x2, y2]` specifies the bottom-left corner `(x1, y1)` and top-right corner `(x2, y2)` with `x1 < x2` and `y1 < y2`, compute the total area covered by the union of all rectangles. Overlapping regions shared by two or more rectangles are counted once. Because the exact area can be large, return the result modulo $10^9 + 7$.

- Constraints: $1 \le n \le 200$; $0 \le x_1 < x_2 \le 10^9$ and $0 \le y_1 < y_2 \le 10^9$.

## Examples

```
Example 1
Input:  rectangles = [[0, 0, 2, 2], [1, 0, 2, 3], [1, 0, 3, 1]]
Output: 6
Explanation: Partitioning the x-axis at unique x-coordinates 0, 1, 2, 3 gives three strips:
  x in [0, 1] (width 1): covered y-union is [0, 2] (height 2) -> area 1 * 2 = 2;
  x in [1, 2] (width 1): covered y-union is [0, 2] U [0, 3] U [0, 1] = [0, 3] (height 3) -> area 1 * 3 = 3;
  x in [2, 3] (width 1): covered y-union is [0, 1] (height 1) -> area 1 * 1 = 1.
  Summing the strips yields 2 + 3 + 1 = 6.

Example 2
Input:  rectangles = [[0, 0, 1000000000, 1000000000]]
Output: 49
Explanation: The single square has exact area 10^9 * 10^9 = 10^18.
  Since 10^9 == -7 (mod 10^9 + 7), 10^18 mod (10^9 + 7) = (-7)^2 = 49.
```

<figure>
<img src="../figures/ch03_rectangle_area_ii.svg" alt="Rectangle Area II diagram"/>
</figure>

## Intuition: Coordinate Compression and Vertical Strip Sweeping

Consider the three rectangles from the example: `[0, 0, 2, 2]`, `[1, 0, 2, 3]`, and `[1, 0, 3, 1]`. Slicing the plane vertically at every left or right edge (`x = 0, 1, 2, 3`) divides the horizontal span into three strips: `[0, 1]`, `[1, 2]`, and `[2, 3]`. Inside strip `[1, 2]`, all three rectangles cross the full width of `1`, covering vertical intervals `[0, 2]`, `[0, 3]`, and `[0, 1]`; merging those overlapping intervals gives a union height of `3` and strip area `1 * 3 = 3`. Adding strip `[0, 1]` (width `1`, height `2`, area `2`) and strip `[2, 3]` (width `1`, height `1`, area `1`) produces the exact union area `2 + 3 + 1 = 6` without double-counting any overlap.

Two natural baselines fail as the number of input rectangles $r$ grows. First, rasterizing the plane onto a unit grid requires up to $10^9 \times 10^9 = 10^{18}$ cells, which is impossible in both time and memory. Second, generalizing the two-rectangle inclusion-exclusion formula from [Section 3.30](rectangle-area.md) to $r$ rectangles requires summing over all $2^r - 1$ non-empty subsets of rectangles, taking $\Omega(2^r)$ exponential time for $r \le 200$.

The key geometric observation is that the vertical cross-section of the union changes only at the vertical edges (`x1` and `x2`) of the input rectangles. Collecting all $m$ distinct $x$-coordinates from the $r$ rectangles (where $m \le 2r$) and sorting them into $x_0 < x_1 < \dots < x_{m-1}$ partitions the horizontal domain into $m - 1$ elementary vertical strips $[x_i, x_{i+1}]$, indexed by $i \in \{0, \dots, m - 2\}$. Because no rectangle begins or ends strictly inside $(x_i, x_{i+1})$, every input rectangle either spans the entire width of strip $[x_i, x_{i+1}]$ (satisfying `rect[0] <= x[i] && x[i + 1] <= rect[2]`) or has zero interior intersection with it.

Within strip $i$, whose horizontal width is $w_i = x_{i+1} - x_i$, the set of active rectangles is constant across the strip. Projecting those active rectangles onto the $y$-axis produces a list of vertical intervals `[y1, y2]`. Sorting these $y$-intervals by lower endpoint `y1` and merging overlapping intervals computes the exact union height $H_i$ in $O(r \log r)$ time. In the algorithm's outer loop, strip $i$ therefore contributes `width * coveredHeight` $= w_i \cdot H_i$ to `totalArea`, and summing this product across all $m - 1$ strips modulo $10^9 + 7$ yields the exact union area without double-counting any overlap.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting all distinct $x$-boundaries into consecutive strips $[x_i, x_{i+1}]$ reduces a two-dimensional union area problem to at most $2r - 1$ independent one-dimensional interval-union problems. Inside each strip, vertical coverage is invariant across the strip width, so the strip area equals $(x_{i+1} - x_i) \times \text{mergedYHeight}$.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Both width and merged height can reach $10^9$, so their product $w_i \cdot H_i$ can reach $10^{18}$, overflowing 32-bit signed integers immediately. Perform all width, height, and product arithmetic in 64-bit signed integers (<code>Long</code> / <code>i64</code>), and apply modulo $10^9 + 7$ after adding each strip area. In addition, initializing the merge state with sentinel <code>currentBottom = -1, currentTop = -1</code> works because all coordinates are non-negative ($y \ge 0$), so the first interval always satisfies <code>y1 &gt; currentTop</code> and contributes <code>(-1) - (-1) = 0</code> before resetting the active span.

</div>

The table below traces `rectangles = [[0,0,2,2], [1,0,2,3], [1,0,3,1]]`, whose sorted distinct $x$-coordinates are `xCoords = [0, 1, 2, 3]`:

| Strip `[x_i, x_{i+1}]` | Width `w` | Active Rectangles | Sorted `y`-Intervals | Merged Union | `coveredHeight` | Strip Area | Cumulative `totalArea` |
| :---: | :---: | :--- | :--- | :--- | :---: | :---: | :---: |
| `[0, 1]` | `1` | `[0,0,2,2]` | `(0, 2)` | `[0, 2]` | `2` | `1 * 2 = 2` | `2` |
| `[1, 2]` | `1` | `[0,0,2,2]`, `[1,0,2,3]`, `[1,0,3,1]` | `(0, 1), (0, 2), (0, 3)` | `[0, 3]` | `3` | `1 * 3 = 3` | `5` |
| `[2, 3]` | `1` | `[1,0,3,1]` | `(0, 1)` | `[0, 1]` | `1` | `1 * 1 = 1` | `6` |

The strip-sweep loop translates this coordinate compression directly into code:

```kotlin
val xCoords = rectangles.flatMap { listOf(it[0], it[2]) }.distinct().sorted()

var totalArea = 0L

for (i in 0 until xCoords.size - 1) {
    val width = (xCoords[i + 1] - xCoords[i]).toLong()
    if (width == 0L) continue

    // collect the y-ranges of rectangles covering this strip
    val yIntervals = mutableListOf<Pair<Int, Int>>()
    for (rect in rectangles) {
        if (rect[0] <= xCoords[i] && xCoords[i + 1] <= rect[2]) {
            yIntervals.add(rect[1] to rect[3])
        }
    }

    val coveredHeight = mergeAndSumY(yIntervals)     // union of y intervals
    totalArea += width * coveredHeight
}
```

**Why coordinate compression is required:** Coordinates reach $10^9$, making unit-step iteration over $x$ infeasible. Sorting the at most $2r$ distinct $x$-boundaries yields strips within which vertical coverage is invariant, generalizing the overlap geometry of [Section 3.31](rectangle-overlap.md) to arbitrary unions.

**Why $y$-intervals are merged per strip:** Overlapping rectangles spanning the same strip must contribute their vertical union rather than their sum. Sorting and merging the active $y$-intervals follows the interval-merging procedure from [Section 11.3](../ch11-greedy/meeting-rooms.md).

## Approach 1: Coordinate Compression with Per-Strip Interval Merge (Optimal)

```kotlin
class RectangleArea_II {
    /**
     * @param rectangles [x1, y1, x2, y2] list
     * @return          union area mod 1e9+7
     */
    fun rectangleArea(rectangles: Array<IntArray>): Int {
        val MOD = 1_000_000_007L

        val xCoords = rectangles.flatMap { listOf(it[0], it[2]) }.distinct().sorted()

        var totalArea = 0L

        for (i in 0 until xCoords.size - 1) {
            val width = (xCoords[i + 1] - xCoords[i]).toLong()
            if (width == 0L) continue

            val yIntervals = mutableListOf<Pair<Int, Int>>()
            for (rect in rectangles) {
                if (rect[0] <= xCoords[i] && xCoords[i + 1] <= rect[2]) {
                    yIntervals.add(rect[1] to rect[3])
                }
            }

            if (yIntervals.isEmpty()) continue

            var coveredHeight = 0L
            var currentBottom = -1
            var currentTop = -1

            for ((y1, y2) in yIntervals.sortedBy { it.first }) {
                if (y1 > currentTop) {           // new disjoint interval
                    coveredHeight += (currentTop - currentBottom)
                    currentBottom = y1
                    currentTop = y2
                } else {
                    currentTop = maxOf(currentTop, y2)
                }
            }
            coveredHeight += (currentTop - currentBottom)

            totalArea = (totalArea + width * coveredHeight) % MOD
        }
        return totalArea.toInt()
    }
}
```

```java
import java.util.*;

public class RectangleAreaII {
    /**
     * @param rectangles [x1, y1, x2, y2] list
     * @return          union area mod 1e9+7
     */
    public int rectangleArea(int[][] rectangles) {
        long MOD = 1_000_000_007L;

        List<Integer> xs = new ArrayList<>();

        for (int[] r : rectangles) { xs.add(r[0]); xs.add(r[2]); }
        Collections.sort(xs);

        long total = 0;

        for (int i = 0; i < xs.size() - 1; i++) {
            int x1 = xs.get(i), x2 = xs.get(i + 1);
            if (x1 == x2) continue;

            List<int[]> ys = new ArrayList<>();

            for (int[] r : rectangles) {
                if (r[0] <= x1 && x2 <= r[2]) ys.add(new int[]{r[1], r[3]});
            }
            if (ys.isEmpty()) continue;

            ys.sort((a, b) -> a[0] - b[0]);
            long height = 0, bottom = -1, top = -1;

            for (int[] y : ys) {
                if (y[0] > top) {
                    height += top - bottom;
                    bottom = y[0];
                    top = y[1];
                } else {
                    top = Math.max(top, y[1]);
                }
            }
            height += top - bottom;

            total = (total + (long) (x2 - x1) * height) % MOD;
        }

        return (int) total;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class RectangleAreaII {
public:
    /**
     * @param rectangles [x1, y1, x2, y2] list
     * @return          union area mod 1e9+7
     */
    int rectangleArea(std::vector<std::vector<int>>& rectangles) {
        long long MOD = 1e9 + 7;

        std::vector<int> xs;

        for (auto& r : rectangles) { xs.push_back(r[0]); xs.push_back(r[2]); }
        std::sort(xs.begin(), xs.end());

        long long total = 0;

        for (int i = 0; i < (int)xs.size() - 1; i++) {
            if (xs[i] == xs[i + 1]) continue;

            std::vector<std::pair<int, int>> ys;

            for (auto& r : rectangles) {
                if (r[0] <= xs[i] && xs[i + 1] <= r[2]) ys.push_back({r[1], r[3]});
            }
            if (ys.empty()) continue;

            std::sort(ys.begin(), ys.end());
            long long height = 0, bottom = -1, top = -1;

            for (auto& [y1, y2] : ys) {
                if (y1 > top) { height += top - bottom; bottom = y1; top = y2; }
                else top = std::max(top, y2);
            }
            height += top - bottom;

            total = (total + (long long)(xs[i + 1] - xs[i]) * height) % MOD;
        }

        return (int)total;
    }
};
```

```python
def rectangle_area(rectangles: list[list[int]]) -> int:
    """
    @param rectangles: [x1, y1, x2, y2] list
    @return:           union area mod 1e9+7
    """
    MOD = 10**9 + 7

    xs = sorted({x for rect in rectangles for x in (rect[0], rect[2])})
    total = 0

    for i in range(len(xs) - 1):
        x1, x2 = xs[i], xs[i + 1]
        if x1 == x2:
            continue

        ys = sorted(
            (rect[1], rect[3]) for rect in rectangles
            if rect[0] <= x1 and x2 <= rect[2]
        )
        if not ys:
            continue

        height = 0
        bottom = top = -1

        for y1, y2 in ys:
            if y1 > top:
                height += top - bottom
                bottom, top = y1, y2
            else:
                top = max(top, y2)
        height += top - bottom

        total = (total + (x2 - x1) * height) % MOD

    return total
```

```rust
impl Solution {
    /// @param rectangles [x1, y1, x2, y2] list
    /// @return          union area mod 1e9+7
    pub fn rectangle_area(rectangles: Vec<Vec<i32>>) -> i32 {
        const MOD: i64 = 1_000_000_007;

        let mut xs: Vec<i32> = rectangles.iter().flat_map(|r| [r[0], r[2]]).collect();
        xs.sort_unstable();
        xs.dedup();

        let mut total: i64 = 0;

        for w in xs.windows(2) {
            let (x1, x2) = (w[0], w[1]);
            let mut ys: Vec<(i32, i32)> = rectangles
                .iter()
                .filter(|r| r[0] <= x1 && x2 <= r[2])
                .map(|r| (r[1], r[3]))
                .collect();
            if ys.is_empty() {
                continue;
            }
            ys.sort_unstable();

            let mut height: i64 = 0;
            let (mut bottom, mut top) = (-1, -1);

            for (y1, y2) in ys {
                if y1 > top {
                    height += (top - bottom) as i64;
                    bottom = y1;
                    top = y2;
                } else {
                    top = top.max(y2);
                }
            }
            height += (top - bottom) as i64;

            total = (total + (x2 - x1) as i64 * height) % MOD;
        }
        total as i32
    }
}
```

## Dry Run

**Input:** `rectangles = [[0,0,2,2],[1,0,2,3],[1,0,3,1]]`.

```
xs = [0,1,2,3].
strip [0,1]: rects covering: [0,0,2,2].  ys [(0,2)].  height 2.  area 1*2 = 2.
strip [1,2]: rects: all three.  ys [(0,2),(0,3),(0,1)] -> merge: [(0,3)].  height 3.  area 3.
strip [2,3]: rects: [1,0,3,1].  ys [(0,1)].  height 1.  area 1.
total = 2 + 3 + 1 = 6 ✓
```

Coordinate compression reduces the horizontal domain to three strips rather than $10^9$ integer coordinates. Within each strip, merging the active $y$-intervals collapses overlapping spans into their exact union height.

## Complexity

**Time.** For $r$ input rectangles, there are at most $2r$ strips, each collecting and sorting up to $r$ vertical intervals:

$$
T(r) = O(r^2 \log r)
$$

**Space.** Storing the compressed $x$-coordinates and per-strip $y$-intervals:

$$
S(r) = O(r)
$$

## Variants and Follow-Ups

- **Rectangle Area** ([Section 3.30](rectangle-area.md)): The two-rectangle special case solved in $O(1)$ time via inclusion-exclusion.
- **Interview follow-up:** "Why is vertical coverage constant across each strip?" Because the strip endpoints are consecutive distinct $x$-coordinates from the input, no vertical rectangle boundary intersects the interior of a strip. Every rectangle either covers the entire strip width or misses it completely, making the product of strip width and merged vertical length exact.
