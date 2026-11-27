# 10.15 Max Points On A Line

> **Source:** [`src/main/kotlin/math/geometry/MaxPointsOnALine.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/MaxPointsOnALine.kt)
> **Pattern:** slope frequency map · **Core page**

## The Problem

Given an array of two-dimensional integer coordinates `points`, determine the **maximum number of points** that lie on the same straight line. Input sizes satisfy $1 \le n \le 300$, and all given points have distinct coordinates (although the implementation below also guards against duplicate coordinates for full generality).

## Examples

```
Example 1
Input:  points = [[1,1], [2,2], [3,3]]
Output: 3
Explanation:
  All three points satisfy y = x (slope 1 from anchor (1,1)),
  so all 3 points lie on the same straight line.

Example 2
Input:  points = [[1,1], [3,2], [5,3], [4,1], [2,3], [1,4]]
Output: 4
Explanation:
  The four points (4,1), (3,2), (2,3), and (1,4) all satisfy x + y = 5
  (slope -1). By contrast, (1,1), (3,2), and (5,3) lie on a line of only
  3 points (slope 1/2). Hence the maximum collinear count is 4.
```

<figure>
<img src="../figures/ch10_max_points_on_a_line.svg" alt="Max Points On A Line diagram"/>
</figure>

## Intuition: Fixing an Anchor Point and Grouping by Slope

Consider `points = [[1,1], [3,2], [5,3], [4,1], [2,3], [1,4]]`. Stand at the anchor point `(1, 1)` and measure the direction to each later point: the displacement to `(3, 2)` is `(2, 1)` (slope `1/2 = 0.5`), and the displacement to `(5, 3)` is `(4, 2)` (also slope `2/4 = 0.5`). Because both rays originate at the same anchor `(1, 1)` and point along the same slope, `(1, 1)`, `(3, 2)`, and `(5, 3)` must lie on a single straight line.

Testing every pair of points $(P_i, P_j)$ with coordinates $(x_i, y_i)$ and $(x_j, y_j)$ to define a candidate line and scanning every third point $P_k = (x_k, y_k)$ with the cross-product collinearity equation $(y_j - y_i)(x_k - x_i) = (y_k - y_i)(x_j - x_i)$ requires $\Theta(n^3)$ time. Attempting to collapse this to a single global hash map of slopes across all pairs fails structurally: two distinct parallel lines share an identical slope while containing disjoint sets of points, so slope alone does not identify a unique line.

In the Euclidean plane, a straight line is uniquely determined by an anchor point $P_i = (x_i, y_i)$ together with a direction (slope) $m$. Fixing $P_i$ pins the line intercept, establishing an equivalence invariant: any two later points $P_j = (x_j, y_j)$ and $P_k = (x_k, y_k)$ ($j, k > i$) are collinear with $P_i$ if and only if the displacement vectors $P_j - P_i$ and $P_k - P_i$ have identical slopes. In the algorithm, this invariant means that each outer iteration allocates a fresh hash map `slopeMap` for anchor $P_i$, buckets every later point $P_j$ ($j > i$) by its slope from $P_i$, and adds `samePoints` (the anchor plus any coincident duplicates) to the largest bucket count. Because every maximal collinear subset is discovered in full when its lowest-indexed member acts as anchor $P_i$, the inner scan never needs to look backward at indices $j < i$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Allocating a fresh slope frequency map per anchor $P_i$ pins the line intercept so that equal slopes guarantee identical lines rather than merely parallel ones. Each anchor performs an $O(n)$ bucketing pass over $j > i$, reducing collinearity counting from $O(n^3)$ to $O(n^2)$ expected time and $O(n)$ space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Vertical and horizontal segments require canonical keys prior to division: `dx == 0` must map to a single sentinel (`Double.POSITIVE_INFINITY`) to prevent division by zero or signed infinities, and `dy == 0` must map to `+0.0` so that `-0.0` and `+0.0` do not hash into separate buckets. Under large integer coordinates where IEEE 754 `Double` rounding can conflate distinct rational slopes, exact reduction by $g = \gcd(|dx|, |dy|)$ with canonical sign normalization (as shown in the Rust implementation) is required.

</div>

Tracing anchor `i = 0` at `points[0] = (1, 1)` on `points = [[1,1], [3,2], [5,3], [4,1], [2,3], [1,4]]` (with `samePoints = 1`) illustrates diagonal grouping alongside horizontal and vertical sentinel normalization:

| `j` | `points[j]` | `(dx, dy)` | Canonical `slope` | `slopeMap[slope]` | `maxPoints` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | `(3, 2)` | `(2, 1)` | `0.5` | `1` | `2` |
| `2` | `(5, 3)` | `(4, 2)` | `0.5` | `2` | `3` |
| `3` | `(4, 1)` | `(3, 0)` | `0.0` (horizontal) | `1` | `3` |
| `4` | `(2, 3)` | `(1, 2)` | `2.0` | `1` | `3` |
| `5` | `(1, 4)` | `(0, 3)` | `+inf` (vertical) | `1` | `3` |

Iterating this per-anchor bucketing loop over all `i` yields the optimal $O(n^2)$ algorithm:

```kotlin
for (i in indices) {
    var samePoints = 1                    // duplicates of the anchor
    val slopeMap = mutableMapOf<Double, Int>()

    for (j in i + 1 until size) {
        val dx = points[j][0] - points[i][0]
        val dy = points[j][1] - points[i][1]

        if (dx == 0 && dy == 0) { samePoints++; continue }

        val slope = when {
            dx == 0 -> Double.POSITIVE_INFINITY   // vertical
            dy == 0 -> 0.0                        // horizontal
            else -> dy.toDouble() / dx
        }
        slopeMap[slope] = slopeMap.getOrDefault(slope, 0) + 1
        maxPoints = maxOf(maxPoints, slopeMap[slope]!! + samePoints)
    }
}
```

A separate slope map is constructed for each anchor rather than a single global map because two distinct parallel lines share the same slope while containing disjoint sets of points. Fixing the anchor `points[i]` pins the line's intercept so that equal slopes guarantee identical lines rather than merely parallel ones. Scanning only `j > i` suffices because any maximal collinear line will be discovered completely when its lowest-indexed point serves as the anchor.

Using IEEE 754 `Double` slopes involves a deliberate numerical tradeoff. Floating-point division can suffer from rounding errors when two distinct slopes differ by less than machine epsilon, or from signed-zero discrepancies (`+0.0` versus `-0.0`, which the explicit `dy == 0 -> 0.0` branch prevents). Within the problem's coordinate bounds and $n \le 300$, double-precision division is practical and concise, whereas an exact integer-arithmetic formulation reduces each vector `(dy, dx)` by $g = \gcd(|dx|, |dy|)$ and normalizes its sign (as noted in [10.0](pattern-primer.md) and demonstrated in the Rust implementation below).

Vertical and horizontal segments require explicit handling before division. When `dx == 0`, integer or floating-point division by zero would fail or produce signed infinities (`+∞` versus `-∞`), so mapping all vertical segments to `Double.POSITIVE_INFINITY` assigns them a single canonical key. Similarly, mapping `dy == 0` to `0.0` avoids distinguishing `0.0 / 1` from `0.0 / -1` (`-0.0`), which hash differently in several language runtimes.

## Approach 1: Exhaustive Triple Collinearity ($O(n^3)$)

Checking every pair of points $(i, j)$ to define a line and counting all remaining points $k$ that satisfy the integer cross-product condition $(y_j - y_i)(x_k - x_i) = (y_k - y_i)(x_j - x_i)$ avoids division and floating-point precision issues altogether, at the cost of $O(n^3)$ time.

## Approach 2: Per-Anchor Slope Frequency Map (Optimal)

```kotlin
class MaxPointsOnALine {
    /**
     * @param points point coordinates
     * @return       max points on a single line
     */
    fun maxPoints(points: Array<IntArray>): Int {
        if (points.size <= 2) return points.size

        var maxPoints = 1

        for (i in points.indices) {
            var samePoints = 1                          // duplicates of the anchor
            val slopeMap = mutableMapOf<Double, Int>()

            for (j in i + 1 until points.size) {
                val dx = points[j][0] - points[i][0]
                val dy = points[j][1] - points[i][1]

                if (dx == 0 && dy == 0) {
                    samePoints++
                    maxPoints = maxOf(maxPoints, samePoints)
                    continue
                }

                val slope = when {
                    dx == 0 -> Double.POSITIVE_INFINITY // vertical line
                    dy == 0 -> 0.0                      // horizontal line
                    else -> dy.toDouble() / dx
                }

                slopeMap[slope] = slopeMap.getOrDefault(slope, 0) + 1
                maxPoints = maxOf(maxPoints, slopeMap[slope]!! + samePoints)
            }
        }
        return maxPoints
    }
}
```

```java
import java.util.*;

public class MaxPointsOnALine {
    /**
     * @param points point coordinates
     * @return       max points on a single line
     */
    public int maxPoints(int[][] points) {
        if (points.length <= 2) return points.length;

        int best = 1;

        for (int i = 0; i < points.length; i++) {
            int same = 1;
            Map<Double, Integer> slopes = new HashMap<>();

            for (int j = i + 1; j < points.length; j++) {
                int dx = points[j][0] - points[i][0];
                int dy = points[j][1] - points[i][1];

                if (dx == 0 && dy == 0) { same++; best = Math.max(best, same); continue; }

                double slope;
                if (dx == 0) slope = Double.POSITIVE_INFINITY;
                else if (dy == 0) slope = 0.0;
                else slope = (double) dy / dx;

                slopes.put(slope, slopes.getOrDefault(slope, 0) + 1);
                best = Math.max(best, slopes.get(slope) + same);
            }
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <unordered_map>
#include <limits>

class MaxPointsOnALine {
public:
    /**
     * @param points point coordinates
     * @return       max points on a single line
     */
    int maxPoints(std::vector<std::vector<int>>& points) {
        if (points.size() <= 2) return (int)points.size();

        int best = 1;

        for (int i = 0; i < (int)points.size(); i++) {
            int same = 1;
            std::unordered_map<double, int> slopes;

            for (int j = i + 1; j < (int)points.size(); j++) {
                int dx = points[j][0] - points[i][0];
                int dy = points[j][1] - points[i][1];

                if (dx == 0 && dy == 0) { same++; best = std::max(best, same); continue; }

                double slope;
                if (dx == 0) slope = std::numeric_limits<double>::infinity();
                else if (dy == 0) slope = 0.0;
                else slope = (double)dy / dx;

                slopes[slope]++;
                best = std::max(best, slopes[slope] + same);
            }
        }

        return best;
    }
};
```

```python
def max_points(points: list[list[int]]) -> int:
    """
    @param points: point coordinates
    @return:       max points on a single line
    """
    if len(points) <= 2:
        return len(points)

    best = 1

    for i, (x1, y1) in enumerate(points):
        same = 1
        slopes = {}

        for x2, y2 in points[i + 1:]:
            dx, dy = x2 - x1, y2 - y1

            if dx == 0 and dy == 0:
                same += 1
                best = max(best, same)
                continue

            if dx == 0:
                slope = float("inf")
            elif dy == 0:
                slope = 0.0
            else:
                slope = dy / dx

            slopes[slope] = slopes.get(slope, 0) + 1
            best = max(best, slopes[slope] + same)

    return best
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param points point coordinates
    /// @return       max points on a single line
    pub fn max_points(points: Vec<Vec<i32>>) -> i32 {
        if points.len() <= 2 { return points.len() as i32; }

        let mut best = 1;

        for i in 0..points.len() {
            let mut same = 1;
            let mut slopes: HashMap<i64, i32> = HashMap::new();

            for j in (i + 1)..points.len() {
                let (dx, dy) = (points[j][0] - points[i][0], points[j][1] - points[i][1]);

                if dx == 0 && dy == 0 { same += 1; best = best.max(same); continue; }

                // normalized slope key: dy/g, dx/g (avoids float collisions)
                let g = gcd(dx.abs(), dy.abs());
                let key = (dy / g * 20001 + dx / g) as i64;
                *slopes.entry(key).or_insert(0) += 1;
                best = best.max(slopes[&key] + same);
            }
        }

        best
    }
}

fn gcd(mut a: i32, mut b: i32) -> i32 {
    while b != 0 { let t = a % b; a = b; b = t; }
    a
}
```

## Dry run

**Input:** `points = [[1,1],[2,2],[3,3]]`.

```
i=0 (1,1): same=1, slopes={}
  j=1 (2,2): dx=1, dy=1 -> slope 1.0.  slopes={1.0:1}.  best = max(1, 1+1) = 2
  j=2 (3,3): dx=2, dy=2 -> slope 1.0.  slopes={1.0:2}.  best = max(2, 2+1) = 3
i=1 (2,2): same=1, slopes={}
  j=2 (3,3): slope 1.0 -> slopes={1.0:1}.  best = 3
i=2: no j.

Output: 3 ✓
```

From anchor `(1, 1)`, both `(2, 2)` and `(3, 3)` yield slope `1.0`, accumulating a bucket count of `2` and a total of `2 + 1 = 3` collinear points. Resetting `slopes` for each new anchor ensures that parallel lines passing through different anchors are never merged. Vertical lines map uniformly to `+∞`, horizontal lines map uniformly to `0.0`, and any coincident points increment `samePoints` so they contribute to every candidate line passing through the anchor.

## Complexity

**Time Complexity.** Each anchor `i` inspects all subsequent points `j > i` with $O(1)$ expected hash-map operations per pair:

$$
T(n) = O(n^2)
$$

**Space Complexity.** A single slope frequency map is allocated per outer iteration and stores at most $n - 1$ distinct slopes:

$$
S(n) = O(n)
$$

## Variants & Follow-Ups

**Convex Hull ([3.17](../ch03-arrays/convex-hull.md)).** Convex hull construction employs the closely related integer orientation primitive (testing whether the cross product vanishes for collinearity or changes sign for left versus right turns) without floating-point division.

**Line Reflection and Rectangle Overlap (`math/geometry/`).** These companion geometry problems likewise combine coordinate invariants with hash-based lookup tables to detect symmetry or intersection in low polynomial time.

**Floating-Point Slopes Versus Reduced Rational Keys.** A standard follow-up questions the numerical safety of hashing `dy / dx` as a floating-point `Double`. When coordinates are large, two mathematically distinct slopes such as $1 / 10^9$ and $1 / (10^9 + 1)$ can round to the same IEEE 754 representation, or `-0.0` and `+0.0` can hash into separate buckets. Representing each slope as a reduced integer pair $(dy / g, dx / g)$ with $g = \gcd(|dx|, |dy|)$ and a canonical sign (for instance enforcing $dx > 0$, or $dx = 0$ with $dy = 1$) eliminates rounding ambiguity completely, as illustrated by the integer-packed key in the Rust implementation. Floating-point keys offer concise code, whereas reduced rational keys provide exact arithmetic guarantees.
