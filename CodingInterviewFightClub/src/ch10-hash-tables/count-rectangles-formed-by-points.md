# 10.9 Count Rectangles Formed By Points

> **Source:** the *Coding Interview Fight Club* notes (`countRectangles` : Computational Geometry section); the `geo/` folder holds the quadtree/kd-tree extensions
> **Pattern:** diagonal pairing + set lookup · **Core page**

## The Problem

Given a list `points` of distinct 2-D integer coordinates `(x, y)`, return the number of distinct **axis-aligned rectangles** with strictly positive area whose four corner vertices all belong to `points`. A rectangle is axis-aligned if its horizontal edges are parallel to the $x$-axis and its vertical edges are parallel to the $y$-axis, so its four corners take the form $(x_1, y_1)$, $(x_1, y_2)$, $(x_2, y_1)$, and $(x_2, y_2)$ with $x_1 < x_2$ and $y_1 < y_2$. If fewer than four points are given or no valid rectangle exists, return `0`. (A generalization handles *tilted* rectangles using the midpoint technique.)

- Constraints: $1 \le n \le 1000$ distinct points; coordinates fit in a 32-bit signed integer.

## Examples

```
Example 1
Input:  points = [[0,0], [1,1], [1,0], [0,1]]
Output: 1
Explanation:
  The four points form the single axis-aligned unit square with
  x in {0, 1} and y in {0, 1}, having positive area 1 * 1 = 1.

Example 2
Input:  points = [[0,0], [2,2], [2,0], [0,2], [1,1]]
Output: 1
Explanation:
  The outer four points (0,0), (2,0), (2,2), and (0,2) form 1 axis-aligned
  rectangle. The interior point (1,1) shares neither an x-coordinate nor a
  y-coordinate with any other point, so it cannot complete another rectangle.
```

<figure>
<img src="../figures/ch10_count_rectangles_formed_by_points.svg" alt="Count Rectangles Formed By Points diagram"/>
</figure>

## Intuition: Diagonal Pairing Determines the Remaining Corners

Consider the unit square `points = [(0, 0), (1, 1), (1, 0), (0, 1)]`. Pick any two opposite corners that share neither a row nor a column, such as `(0, 0)` and `(1, 1)`. Those two diagonal endpoints immediately lock down the horizontal span (`x` in `{0, 1}`) and the vertical span (`y` in `{0, 1}`), forcing the remaining two corners to be `(0, 1)` and `(1, 0)`. Checking whether both forced corners exist in a hash set verifies the rectangle in two constant-time lookups.

Enumerating all 4-point subsets to test rectangle geometry examines $\binom{n}{4} = \Theta(n^4)$ quadruples, which becomes computationally infeasible even for a few hundred points. Even enumerating three corners and checking for the fourth requires $\Theta(n^3)$ time. The structural redundancy in both baselines arises from choosing more vertices than the degrees of freedom of an axis-aligned rectangle actually require.

Formally, an axis-aligned rectangle is completely determined by two distinct $x$-coordinates $\{x_1, x_2\}$ and two distinct $y$-coordinates $\{y_1, y_2\}$. Selecting any pair of candidate diagonal corners $p_1 = (x_1, y_1)$ and $p_2 = (x_2, y_2)$ from the input set $S$ with $x_1 \ne x_2$ and $y_1 \ne y_2$ uniquely determines the remaining two corners as $(x_1, y_2)$ and $(x_2, y_1)$. In the algorithm, pre-indexing all points into a hash set $S$ turns each pair $(p_1, p_2)$ into two $O(1)$ membership queries (`(x1, y2) in S` and `(x2, y1) in S`), applying the same pre-indexing strategy as [Section 10.1](two-sum.md) and collapsing the runtime from $\Theta(n^4)$ to $O(n^2)$. Dividing the final tally by $2$ removes the exact double-counting caused by each rectangle having two distinct diagonals.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every axis-aligned rectangle is uniquely specified by either of its two diagonals. For any unordered pair $\{(x_1, y_1), (x_2, y_2)\}$ with $x_1 \ne x_2$ and $y_1 \ne y_2$, the rectangle exists in the point set $S$ if and only if $(x_1, y_2) \in S$ and $(x_2, y_1) \in S$. Because each rectangle has exactly two diagonals, counting valid diagonal pairs and dividing by 2 yields the exact rectangle count without auxiliary deduplication.

</div>

<div class="callout warn">
<span class="label">Degenerate pairs and duplicate points</span>

The guard `x1 == x2 || y1 == y2` is mandatory. If two points share a row or column, the derived points `(x1, y2)` and `(x2, y1)` coincide with `(x1, y1)` and `(x2, y2)` themselves, which are guaranteed to lie in $S$ and would falsely register zero-area segments as rectangles. Additionally, this formulation assumes the input contains distinct points; if duplicates are possible, deduplicate the input list before running the pair loop.

</div>

**State progression on `points = [(0,0), (1,1), (1,0), (0,1)]`:**

| Pair `(i, j)` | `p1`, `p2` | Diagonal (`x1 != x2 && y1 != y2`) | Required corners | Both in `pointSet`? | `count` |
| :---: | :--- | :---: | :--- | :---: | :---: |
| `(0, 1)` | `(0,0)`, `(1,1)` | yes | `(0,1)`, `(1,0)` | yes | `1` |
| `(0, 2)` | `(0,0)`, `(1,0)` | no (same $y$) | skipped | N/A | `1` |
| `(0, 3)` | `(0,0)`, `(0,1)` | no (same $x$) | skipped | N/A | `1` |
| `(1, 2)` | `(1,1)`, `(1,0)` | no (same $x$) | skipped | N/A | `1` |
| `(1, 3)` | `(1,1)`, `(0,1)` | no (same $y$) | skipped | N/A | `1` |
| `(2, 3)` | `(1,0)`, `(0,1)` | yes | `(1,1)`, `(0,0)` | yes | `2` |

After the loop terminates, `count / 2 = 2 / 2 = 1` removes the two-diagonal symmetry factor.

```
for i < j:
    (x1, y1), (x2, y2) = points[i], points[j]
    if x1 == x2 or y1 == y2: continue            # same row/column: not a diagonal
    if (x1, y2) in set and (x2, y1) in set: count++
return count / 2                                 # each rectangle counted once per diagonal
```

**Tilted rectangles (midpoint technique):** Axis alignment is unnecessary for general rectangles. Two segments form the diagonals of a rectangle if and only if they share the **same midpoint and the same squared length**. Grouping all point pairs by `(x1 + x2, y1 + y2, (x1 - x2)^2 + (y1 - y2)^2)` yields $\binom{k}{2}$ rectangles for every group of size $k$.

## Approach 1: Exhaustive Quadruple Enumeration

Test every 4-point subset for rectangle geometry. This requires $O(n^4)$ time and is impractical even for $n = 100$.

## Approach 2: Diagonal Pairing with Set Lookup (Optimal)

```kotlin
/**
 * @param points list of (x, y)
 * @return       number of axis-aligned rectangles
 */
fun countRectangles(points: List<IntArray>): Int {
    val pointSet = points.map { (x, y) -> x to y }.toSet()
    var count = 0

    for (i in points.indices) {
        val (x1, y1) = points[i]
        for (j in i + 1 until points.size) {
            val (x2, y2) = points[j]

            if (x1 == x2 || y1 == y2) continue        // not a diagonal

            // The other two corners, formed by mixing the coordinates
            if ((x1 to y2) in pointSet && (x2 to y1) in pointSet) {
                count++
            }
        }
    }
    return count / 2                                  // each rectangle counted twice
}
```

```java
import java.util.*;

public class CountRectangles {
    /**
     * @param points list of (x, y)
     * @return       number of axis-aligned rectangles
     */
    public int countRectangles(int[][] points) {
        Set<String> set = new HashSet<>();

        for (int[] p : points) set.add(p[0] + "," + p[1]);

        int count = 0;

        for (int i = 0; i < points.length; i++) {
            for (int j = i + 1; j < points.length; j++) {
                int x1 = points[i][0], y1 = points[i][1];
                int x2 = points[j][0], y2 = points[j][1];

                if (x1 == x2 || y1 == y2) continue;   // not a diagonal

                if (set.contains(x1 + "," + y2) && set.contains(x2 + "," + y1)) {
                    count++;                           // the other two corners exist
                }
            }
        }

        return count / 2;                              // each rectangle counted twice
    }
}
```

```cpp
#include <set>
#include <utility>
#include <vector>

class CountRectangles {
public:
    /**
     * @param points list of (x, y)
     * @return       number of axis-aligned rectangles
     */
    int countRectangles(std::vector<std::vector<int>>& points) {
        std::set<std::pair<int, int>> set;

        for (auto& p : points) set.insert({p[0], p[1]});

        int count = 0;

        for (int i = 0; i < (int)points.size(); i++) {
            for (int j = i + 1; j < (int)points.size(); j++) {
                int x1 = points[i][0], y1 = points[i][1];
                int x2 = points[j][0], y2 = points[j][1];

                if (x1 == x2 || y1 == y2) continue;   // not a diagonal

                if (set.count({x1, y2}) && set.count({x2, y1})) {
                    count++;                           // the other two corners exist
                }
            }
        }

        return count / 2;                              // each rectangle counted twice
    }
};
```

```python
def count_rectangles(points: list[list[int]]) -> int:
    """
    @param points: list of (x, y)
    @return:       number of axis-aligned rectangles
    """
    point_set = {(x, y) for x, y in points}
    count = 0

    for i in range(len(points)):
        x1, y1 = points[i]

        for j in range(i + 1, len(points)):
            x2, y2 = points[j]

            if x1 == x2 or y1 == y2:
                continue                     # not a diagonal

            if (x1, y2) in point_set and (x2, y1) in point_set:
                count += 1                   # the other two corners exist

    return count // 2                        # each rectangle counted twice
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param points list of (x, y)
    /// @return       number of axis-aligned rectangles
    pub fn count_rectangles(points: Vec<Vec<i32>>) -> i32 {
        let set: HashSet<(i32, i32)> = points.iter().map(|p| (p[0], p[1])).collect();
        let mut count = 0;

        for i in 0..points.len() {
            for j in (i + 1)..points.len() {
                let (x1, y1) = (points[i][0], points[i][1]);
                let (x2, y2) = (points[j][0], points[j][1]);

                if x1 == x2 || y1 == y2 {
                    continue; // not a diagonal
                }

                if set.contains(&(x1, y2)) && set.contains(&(x2, y1)) {
                    count += 1; // the other two corners exist
                }
            }
        }
        count / 2 // each rectangle counted twice
    }
}
```

## Dry Run

**Input:** `points = [[0,0],[1,1],[1,0],[0,1]]`.

```
set = {(0,0),(1,1),(1,0),(0,1)}

(0,0) with (1,1): differ in both coords.  (0,1) in set? YES.  (1,0) in set? YES -> count=1
(0,0) with (1,0): same row -> skip.   (0,0) with (0,1): same col -> skip.
(1,1) with (1,0): same row -> skip.   (1,1) with (0,1): same col -> skip.
(1,0) with (0,1): differ.  (1,1) in set? YES.  (0,0) in set? YES -> count=2

Output: 2 / 2 = 1 ✓
```

The single rectangle is counted once via the `(0, 0)`–`(1, 1)` diagonal and once via the `(1, 0)`–`(0, 1)` diagonal. Dividing by 2 accounts for this two-diagonal symmetry, while axis-aligned pairs sharing a row or column are skipped by the diagonal guard.

## Complexity

**Time.** Pairwise iteration with $O(1)$ expected set lookups:

$$
T(n) = O(n^2)
$$

**Space.** The hash set of input points:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Tilted rectangles:** Hash `(midpoint, squared length)` for each pair of points; a bucket containing $k$ diagonals yields $k(k - 1) / 2$ rectangles.
- **Valid Sudoku and Longest Consecutive Sequence** ([10.7](valid-sudoku.md), [10.5](longest-consecutive-sequence.md)): Related problems based on populating a hash set and querying membership in $O(1)$ expected time.
- **Uniqueness of diagonal reconstruction:** An axis-aligned rectangle's four corners define two diagonals, and either diagonal uniquely specifies the remaining two corners via `(x1, y2)` and `(x2, y1)`. The factor of 2 is the sole redundancy.
