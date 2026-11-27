# 3.17 Convex Hull (Erect The Fence)

> **Source:** [`src/main/kotlin/math/geometry/ConvexHull.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/ConvexHull.kt) (+ `ErectTheFence_ConvexHull.kt`)
> **Pattern:** Andrew's monotone chain · **Core page**

## The Problem

Given a set of 2D coordinates `trees`, return all points lying on the perimeter of the smallest convex polygon enclosing every point, including collinear boundary points.

- Constraints: $1 \le n \le 3000$; points may be collinear and must be retained when they lie on the hull boundary.

## Examples

```
Example 1
Input:  points = [[1, 1], [2, 2], [2, 0], [2, 4], [3, 3], [4, 2]]
Output: [[1, 1], [2, 0], [3, 3], [2, 4], [4, 2]]
Explanation: The outer fence passes through [1, 1], [2, 0], [4, 2], [3, 3], and [2, 4],
  enclosing [2, 2] strictly in the interior. Point [3, 3] is collinear with the upper-right
  edge from [2, 4] to [4, 2], so it is retained on the hull boundary.

Example 2
Input:  points = [[1, 2], [2, 2], [4, 2]]
Output: [[1, 2], [2, 2], [4, 2]]
Explanation: All three points lie on the horizontal line y = 2. The degenerate hull
  is the segment from [1, 2] to [4, 2], and collinear boundary point [2, 2] is included.
```

<figure>
<img src="../figures/ch03_convex_hull.svg" alt="Convex Hull diagram"/>
</figure>

## Intuition: Andrew's Monotone Chain

Imagine stretching a rubber band around the six posts `[(1,1), (2,2), (2,0), (2,4), (3,3), (4,2)]` and splitting that band into a bottom half and a top half at the leftmost post `(1,1)` and rightmost post `(4,2)`. Sorting the points from left to right gives `[(1,1), (2,0), (2,2), (2,4), (3,3), (4,2)]`. Walking along the bottom fence from `(1,1)` through `(2,0)`, `(2,2)`, and `(2,4)` keeps turning counter-clockwise or continuing straight. When the walk reaches `(3,3)`, the segment `(2,2) -> (2,4) -> (3,3)` bends clockwise inward, showing that `(2,4)` sits above the lower boundary; popping `(2,4)` and `(2,2)` pulls the lower string taut from `(1,1)` through `(2,0)` directly to `(3,3)`, and arriving at `(4,2)` similarly pops `(3,3)` to leave the lower boundary `[(1,1), (2,0), (4,2)]`. Sweeping the same sorted list in reverse builds the upper boundary `[(4,2), (3,3), (2,4), (1,1)]`, and combining both chains yields all five perimeter posts while excluding the interior post `(2,2)`.

Gift-wrapping algorithms such as Jarvis March locate hull vertices one edge at a time by scanning all $n$ input points to find the next extreme polar angle. When all $n$ points lie on the perimeter of a circle or polygon, the number of hull vertices $h$ equals $n$ and the running time degrades to $O(n^2)$. Graham Scan avoids this quadratic blowup by sorting points by polar angle around a pivot, yet polar-angle sorting requires careful tie-breaking for collinear rays and trigonometric or squared-distance comparisons.

Andrew's monotone chain algorithm replaces polar-angle sorting with a deterministic lexicographical sort by `(x, y)` and constructs the convex hull as the union of two monotone polygonal chains: a **lower hull** swept left to right and an **upper hull** swept right to left. Both sweeps reuse the exact same stack transition rule governed by the 2D signed cross product for three ordered points $a = (a_x, a_y)$, $b = (b_x, b_y)$, and $c = (c_x, c_y)$:

$$\text{cross}(a, b, c) = (b_x - a_x)(c_y - a_y) - (b_y - a_y)(c_x - a_x)$$

In the stack sweep, $a$ and $b$ are the top two vertices currently on the half-hull stack and $c$ is the next incoming candidate point; whenever this quantity is strictly negative, the algorithm pops $b$ from the stack and retests with the preceding vertex. Geometrically, $\text{cross}(a, b, c)$ equals twice the signed area of triangle $\triangle abc$. It is positive when the directed path $a \to b \to c$ makes a counter-clockwise (left) turn, zero when $a, b, c$ are collinear, and negative when $a \to b \to c$ makes a clockwise (right) turn. Tracing a convex polygon in counter-clockwise order allows only non-negative turns. Whenever appending a new candidate vertex `point` creates a strict clockwise turn (`cross < 0`) with the top two vertices on the stack, the previous top vertex lies strictly inside the triangle formed by its predecessor, the new candidate, and the opposite hull chain, so it is popped permanently.

<div class="callout keyidea">
<span class="label">Key idea</span> Sorting points lexicographically by <code>(x, y)</code> lets two identical stack-based linear sweeps build the lower and upper convex chains. Each point enters each half-hull stack once and is popped at most once, guaranteeing $O(n)$ sweep time after the $O(n \log n)$ sort.
</div>

<figure>
<img src="../figures/ch03_convex_hull_chains.svg" alt="Convex Hull lower and upper monotone chain construction diagram"/>
</figure>

```kotlin
fun cross(a: Point, b: Point, c: Point): Int =
    (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)   // >0 CCW, <0 CW, =0 collinear

fun buildHalfHull(points: List<Point>): List<Point> {
    val hull = ArrayDeque<Point>()
    for (point in points) {
        while (hull.size >= 2 && cross(hull[hull.size - 2], hull.last(), point) < 0) {
            hull.removeLast()          // clockwise turn: the middle point is inside
        }
        hull.addLast(point)
    }
    return hull.toList()
}
```

This single integer sign check serves as the core geometry primitive of [3.x](../ch03-arrays/pattern-primer.md). Taking the set union `(lower + upper).toSet()` merges the two half-hulls while deduplicating the shared leftmost and rightmost endpoints as well as all intermediate points when the entire input is collinear.

<div class="callout warn">
<span class="label">Boundary Condition</span> Two boundary details are essential for correctness. First, the eviction predicate must be strict (<code>cross &lt; 0</code> rather than <code>cross &lt;= 0</code>) so that collinear vertices lying on the outer perimeter are preserved on the stack. Second, inputs with $n \le 3$ points return immediately without running the sweeps, and deduplication via a set is mandatory because both chains share the extreme endpoints (and coincide completely when all points lie on a single line).
</div>

Tracing the lower-hull sweep on the sorted points `[(1,1), (2,0), (2,2), (2,4), (3,3), (4,2)]` shows how clockwise turns evict interior points while collinear points remain until proven interior:

| Incoming `point` | Top Pair Tested `(a, b)` | `cross(a, b, point)` | Turn | Stack Action | Lower Hull Stack After Step |
|---|---|---|---|---|---|
| `(1, 1)` | none | | | push `(1, 1)` | `[(1,1)]` |
| `(2, 0)` | none | | | push `(2, 0)` | `[(1,1), (2,0)]` |
| `(2, 2)` | `(1,1), (2,0)` | `+2` | CCW | push `(2, 2)` | `[(1,1), (2,0), (2,2)]` |
| `(2, 4)` | `(2,0), (2,2)` | `0` | Collinear | push `(2, 4)` | `[(1,1), (2,0), (2,2), (2,4)]` |
| `(3, 3)` | `(2,2), (2,4)` then `(2,0), (2,2)` then `(1,1), (2,0)` | `-2`, `-2`, `+4` | CW, CW, CCW | pop `(2,4)`, pop `(2,2)`, push `(3,3)` | `[(1,1), (2,0), (3,3)]` |
| `(4, 2)` | `(2,0), (3,3)` then `(1,1), (2,0)` | `-4`, `+4` | CW, CCW | pop `(3,3)`, push `(4,2)` | `[(1,1), (2,0), (4,2)]` |

The reverse sweep over `[(4,2), (3,3), (2,4), (2,2), (2,0), (1,1)]` yields the upper chain `[(4,2), (3,3), (2,4), (1,1)]`, and the set union produces the exact five perimeter posts `{(1,1), (2,0), (4,2), (3,3), (2,4)}`.

## Approach 1: Jarvis March (Gift Wrapping, $O(n \cdot h)$)

Repeatedly selecting the next point with the most counter-clockwise polar angle relative to the current vertex yields an output-sensitive $O(n \cdot h)$ algorithm, where $h$ is the number of hull vertices, which degrades to $O(n^2)$ when all points lie on the boundary.

## Approach 2: Andrew's Monotone Chain (Reference Implementation, Optimal)

```kotlin
import kotlin.collections.ArrayDeque

data class Point(val x: Int, val y: Int)

class ConvexHull {
    /**
     * @param trees point coordinates
     * @return      the convex hull (fence posts)
     */
    fun outerTrees(trees: Array<IntArray>): Array<IntArray> {
        if (trees.size <= 3) return trees

        val points = trees.map { Point(it[0], it[1]) }.sortedWith(compareBy({ it.x }, { it.y }))

        val lower = buildHalfHull(points)
        val upper = buildHalfHull(points.reversed())

        return (lower + upper).toSet().map { intArrayOf(it.x, it.y) }.toTypedArray()
    }

    private fun buildHalfHull(points: List<Point>): List<Point> {
        val hull = ArrayDeque<Point>()
        for (point in points) {
            while (hull.size >= 2 && cross(hull[hull.size - 2], hull.last(), point) < 0) {
                hull.removeLast()
            }
            hull.addLast(point)
        }
        return hull.toList()
    }

    private fun cross(a: Point, b: Point, c: Point): Int =
        (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
}
```

```java
import java.util.*;

public class ConvexHull {
    static class Point {
        int x, y;
        Point(int x, int y) { this.x = x; this.y = y; }
    }

    private static int cross(Point a, Point b, Point c) {
        return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    }

    private static List<Point> half(List<Point> points) {
        List<Point> hull = new ArrayList<>();

        for (Point p : points) {
            while (hull.size() >= 2 && cross(hull.get(hull.size() - 2), hull.get(hull.size() - 1), p) < 0) {
                hull.remove(hull.size() - 1);
            }
            hull.add(p);
        }

        return hull;
    }

    /**
     * @param trees point coordinates
     * @return      the convex hull (fence posts)
     */
    public int[][] outerTrees(int[][] trees) {
        if (trees.length <= 3) return trees;

        List<Point> points = new ArrayList<>();

        for (int[] t : trees) points.add(new Point(t[0], t[1]));
        points.sort((a, b) -> a.x != b.x ? a.x - b.x : a.y - b.y);

        List<Point> lower = half(points);
        Collections.reverse(points);
        List<Point> upper = half(points);

        Set<Point> seen = new HashSet<>(lower);
        seen.addAll(upper);

        int[][] result = new int[seen.size()][2];
        int i = 0;

        for (Point p : seen) { result[i][0] = p.x; result[i][1] = p.y; i++; }
        return result;
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <set>

class ConvexHull {
    struct Point { int x, y; };

    static long long cross(const Point& a, const Point& b, const Point& c) {
        return (long long)(b.x - a.x) * (c.y - a.y) - (long long)(b.y - a.y) * (c.x - a.x);
    }

    static std::vector<Point> half(std::vector<Point>& points) {
        std::vector<Point> hull;

        for (const auto& p : points) {
            while (hull.size() >= 2 && cross(hull[hull.size() - 2], hull.back(), p) < 0) {
                hull.pop_back();
            }
            hull.push_back(p);
        }

        return hull;
    }

public:
    /**
     * @param trees point coordinates
     * @return      the convex hull (fence posts)
     */
    std::vector<std::vector<int>> outerTrees(std::vector<std::vector<int>>& trees) {
        if (trees.size() <= 3) return trees;

        std::vector<Point> points;

        for (auto& t : trees) points.push_back({t[0], t[1]});
        std::sort(points.begin(), points.end(), [](const Point& a, const Point& b) {
            return a.x != b.x ? a.x < b.x : a.y < b.y;
        });

        auto lower = half(points);
        std::reverse(points.begin(), points.end());
        auto upper = half(points);

        std::set<std::pair<int, int>> seen;

        for (auto& p : lower) seen.insert({p.x, p.y});
        for (auto& p : upper) seen.insert({p.x, p.y});

        std::vector<std::vector<int>> result;

        for (auto& [x, y] : seen) result.push_back({x, y});
        return result;
    }
};
```

```python
def outer_trees(trees: list[list[int]]) -> list[list[int]]:
    """
    @param trees: point coordinates
    @return:      the convex hull (fence posts)
    """
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def half(points):
        hull = []

        for p in points:
            while len(hull) >= 2 and cross(hull[-2], hull[-1], p) < 0:
                hull.pop()              # clockwise turn: inside
            hull.append(p)

        return hull

    if len(trees) <= 3:
        return trees

    points = sorted(trees)              # by x, then y
    lower = half(points)
    upper = half(points[::-1])

    return list({tuple(p) for p in lower + upper})
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param trees point coordinates
    /// @return      the convex hull (fence posts)
    pub fn outer_trees(mut trees: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        if trees.len() <= 3 {
            return trees;
        }
        trees.sort_unstable();

        let cross = |a: &[i32], b: &[i32], c: &[i32]| {
            (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        };

        let build_half = |iter: Box<dyn Iterator<Item = &Vec<i32>>>| -> Vec<Vec<i32>> {
            let mut hull: Vec<Vec<i32>> = Vec::new();

            for p in iter {
                while hull.len() >= 2 && cross(&hull[hull.len() - 2], &hull[hull.len() - 1], p) < 0
                {
                    hull.pop();
                }
                hull.push(p.clone());
            }

            hull
        };

        let lower = build_half(Box::new(trees.iter()));
        let upper = build_half(Box::new(trees.iter().rev()));

        lower
            .into_iter()
            .chain(upper)
            .collect::<HashSet<_>>()
            .into_iter()
            .collect()
    }
}
```

## Dry Run

**Input:** `trees = [[1,1],[2,2],[2,0],[2,4],[3,3],[4,2]]`.

```
sorted: (1,1), (2,0), (2,2), (2,4), (3,3), (4,2)

LOWER (left->right):
(1,1),(2,0) push.  (2,2): cross((1,1),(2,0),(2,2)) = (1)(1)-(-1)(1) = 2 > 0 CCW -> push.  [(1,1),(2,0),(2,2)]
(2,4): cross((2,0),(2,2),(2,4)) = (0)(4)-(2)(0) = 0 -> not < 0 -> push.  [(1,1),(2,0),(2,2),(2,4)]
(3,3): cross((2,2),(2,4),(3,3)) = (0)(1)-(2)(1) = -2 < 0 CW -> pop (2,4).
       cross((2,0),(2,2),(3,3)) = (0)(3)-(2)(1) = -2 < 0 -> pop (2,2).  [(1,1),(2,0)]
       cross((1,1),(2,0),(3,3)) = (1)(2)-(-1)(2) = 4 > 0 -> push (3,3).  [(1,1),(2,0),(3,3)]
(4,2): cross((2,0),(3,3),(4,2)) = (1)(2)-(3)(2) = -4 < 0 -> pop (3,3).  [(1,1),(2,0)]
       cross((1,1),(2,0),(4,2)) = (1)(1)-(-1)(3) = 4 > 0 -> push.  [(1,1),(2,0),(4,2)]

lower = [(1,1),(2,0),(4,2)].   upper (reversed sweep) = [(4,2),(3,3),(2,4),(1,1)].

union = {(1,1),(2,0),(4,2),(3,3),(2,4)} = the 5 fence posts
```

The clockwise pops remove interior candidates: `(2,2)` and `(2,4)` lie strictly above the lower boundary segment from `(2,0)` to `(4,2)`, so negative cross products evict them during the lower sweep. Collinear boundary points (`cross == 0`) are retained because the eviction condition is `< 0` rather than `<= 0`.

## Complexity

**Time.** Sorting dominates; each point is pushed and popped at most once per half-hull sweep:

$$
T(n) = O(n \log n)
$$

**Space.** Storage for the sorted points, hull stacks, and deduplication set:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Max Points On A Line** ([10.15](../ch10-hash-tables/max-points-on-a-line.md)): applies the collinearity condition (`cross == 0`) to count collinear point sets.
- **Rectangle Overlap / Rectangle Area** (`math/geometry/`): axis-aligned computational geometry problems in the same package.
- **Interview follow-up:** "Why use `< 0` instead of `<= 0` when popping?" The specification requires all fence posts lying on the boundary, including collinear points. Using `<= 0` would discard collinear interior boundary vertices and leave only extreme corners.
