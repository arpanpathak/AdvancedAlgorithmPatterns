# Check If Two Line Segments Intersect

> **Source:** [`src/main/kotlin/math/geometry/CheckIfTwoLinesIntrsects.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/CheckIfTwoLinesIntrsects.kt)
> **Pattern:** cross-product orientation test and bounding-box check · **Core page**

## The Problem

Given two closed 2D line segments $\overline{AB}$ and $\overline{CD}$ specified by integer endpoints $A = (x_A, y_A)$, $B = (x_B, y_B)$, $C = (x_C, y_C)$, and $D = (x_D, y_D)$, determine whether $\overline{AB}$ and $\overline{CD}$ share at least one point in common.

Intersection includes:
1. Proper crossing at an interior point,
2. Touching at a shared endpoint or T-junction,
3. Collinear overlap (partial overlap or complete containment).

- Constraints: $-10^9 \le x, y \le 10^9$ (coordinates fit in 64-bit signed integers so cross products fit without overflow when coordinates stay within $\pm 10^9$).

## Examples

```
Example 1 (Proper Crossing)
Input:  AB = [(0, 0), (4, 4)], CD = [(0, 4), (4, 0)]
Output: true
Explanation: The segments cross at (2, 2). C and D lie on opposite sides of line AB,
  and A and B lie on opposite sides of line CD.

Example 2 (Collinear Disjoint)
Input:  AB = [(0, 0), (2, 2)], CD = [(3, 3), (5, 5)]
Output: false
Explanation: All four points are collinear (orientations are all 0),
  but neither endpoint of CD lies inside the bounding box of AB, and vice versa.

Example 3 (Endpoint Touching)
Input:  AB = [(0, 0), (4, 0)], CD = [(2, 0), (2, 3)]
Output: true
Explanation: Point C = (2, 0) is collinear with AB (orientation 0)
  and lies within [min(0, 4), max(0, 4)] x [0, 0].
```

<figure>
<img src="../figures/ch03_check_if_two_lines_intersect.svg" alt="Check If Two Line Segments Intersect diagram"/>
</figure>

## Intuition

Consider $\overline{AB}$ from $(0, 0)$ to $(4, 4)$ and $\overline{CD}$ from $(0, 4)$ to $(4, 0)$. Walk along $\overline{AB}$ from $A$ to $B$: point $C = (0, 4)$ lies strictly to the left (counterclockwise turn), while point $D = (4, 0)$ lies strictly to the right (clockwise turn). Therefore, segment $\overline{CD}$ straddles the infinite line through $AB$. Symmetrically, walking from $C$ to $D$, $A = (0, 0)$ lies to the right and $B = (4, 4)$ lies to the left, so $\overline{AB}$ also straddles the infinite line through $CD$. Because each segment straddles the other's supporting line, they must cross.

Computing slopes or solving linear equations introduces division by zero (vertical segments) and floating-point rounding errors. Computational geometry avoids division altogether by using the **2D vector cross product**. For an ordered triple of points $(P, Q, R)$, form $\vec{u} = Q - P = (x_Q - x_P, y_Q - y_P)$ and $\vec{v} = R - Q = (x_R - x_Q, y_R - y_Q)$, and compute:

$$
\vec{u} \times \vec{v} = (x_Q - x_P)(y_R - y_Q) - (y_Q - y_P)(x_R - x_Q)
$$

The sign of $\vec{u} \times \vec{v}$ classifies the orientation of $(P, Q, R)$ using exact integer arithmetic:
- $\vec{u} \times \vec{v} > 0$: counterclockwise (left turn), encoded as `-1`,
- $\vec{u} \times \vec{v} < 0$: clockwise (right turn), encoded as `+1`,
- $\vec{u} \times \vec{v} = 0$: collinear, encoded as `0`.

Compute the four orientations $o_1 = \mathrm{ori}(A, B, C)$, $o_2 = \mathrm{ori}(A, B, D)$, $o_3 = \mathrm{ori}(C, D, A)$, and $o_4 = \mathrm{ori}(C, D, B)$:

1. **General straddling case:** If $o_1 \neq o_2$ and $o_3 \neq o_4$, the segments intersect. (Note that this also captures a T-junction where one endpoint lies strictly on the other segment's interior, because one orientation is `0` while the opposite endpoint is non-zero, and the other pair has opposite signs.)
2. **Collinear boundary cases:** If all four orientations are `0` (or one endpoint is collinear with the other segment while the other pair does not straddle), the infinite lines coincide or touch, so segment intersection reduces to checking whether at least one endpoint lies on the opposite segment. Since the three points are already known to be collinear, point $P$ lies on closed segment $\overline{ST}$ if and only if $P$ lies inside the axis-aligned bounding box of $\overline{ST}$:
   $$
   \min(x_S, x_T) \le x_P \le \max(x_S, x_T) \quad \text{and} \quad \min(y_S, y_T) \le y_P \le \max(y_S, y_T)
   $$

<div class="callout keyidea">
<span class="label">Key idea</span>

Two closed segments <code>AB</code> and <code>CD</code> intersect if and only if either their endpoint orientations straddle mutually (<code>ori(A,B,C) != ori(A,B,D)</code> and <code>ori(C,D,A) != ori(C,D,B)</code>), or a collinear endpoint lies within the other segment's axis-aligned bounding box. Pure integer cross products eliminate division by zero and floating-point precision drift.

</div>

The table below contrasts the four orientation values and outcomes across representative geometric configurations:

| Configuration | `AB`, `CD` | `(abc, abd)` | `(cda, cdb)` | Straddle? | Collinear box hit? | Result |
|---|---|---|---|---|---|---|
| Proper cross | `(0,0)-(4,4)`, `(0,4)-(4,0)` | `(-1, 1)` | `(1, -1)` | `true` | `-` | `true` |
| Non-crossing T-miss | `(0,0)-(4,0)`, `(2,1)-(2,3)` | `(-1, -1)` | `(1, -1)` | `false` | `false` | `false` |
| T-junction touch | `(0,0)-(4,0)`, `(2,0)-(2,3)` | `(0, -1)` | `(1, -1)` | `true` | `C on AB` | `true` |
| Collinear overlap | `(0,0)-(3,3)`, `(2,2)-(5,5)` | `(0, 0)` | `(0, 0)` | `false` | `C on AB` | `true` |
| Collinear disjoint | `(0,0)-(2,2)`, `(3,3)-(5,5)` | `(0, 0)` | `(0, 0)` | `false` | `false` | `false` |

<div class="callout warn">
<span class="label">Integer Overflow in Cross Products</span>

Each coordinate difference <code>dx</code> or <code>dy</code> can reach <code>2 * 10^9</code>, so the product <code>dx * dy</code> can reach <code>4 * 10^18</code>, which overflows 32-bit integers and comes close to signed 64-bit limits (<code>9.22 * 10^18</code>). Using 64-bit signed integers (<code>Long</code> / <code>long</code> / <code>i64</code>) suffices for coordinates up to <code>10^9</code>; for larger coordinate ranges, 128-bit integers (<code>i128</code> / <code>__int128</code>) prevent overflow in the subtraction <code>dx1 * dy2 - dy1 * dx2</code>.

</div>

## Approach 1: Baseline (Parametric Linear Equation Solver)

Expressing the two segments parametrically as $A + t(B - A)$ and $C + u(D - C)$ with $t, u \in [0, 1]$ and solving the $2 \times 2$ linear system computes $(t, u)$ directly when the determinant is non-zero. However, floating-point division introduces epsilon-sensitivity near $t \in \{0, 1\}$, and the zero-determinant branch (parallel or collinear segments) still requires separate projection checks. The orientation predicate avoids division entirely and executes with exact integer arithmetic.

## Approach 2: Cross-Product Orientation and Bounding-Box Check (Optimal)

```kotlin
data class Coordinate2D(val x: Long, val y: Long) {
    operator fun minus(other: Coordinate2D) = Vector(this.x - other.x, this.y - other.y)
}

data class Vector(val dx: Long, val dy: Long) {
    infix fun cross(other: Vector): Long = this.dx * other.dy - this.dy * other.dx
}

data class LineSegment(val start: Coordinate2D, val end: Coordinate2D) {
    infix fun intersects(other: LineSegment): Boolean {
        val a = this.start
        val b = this.end
        val c = other.start
        val d = other.end

        // Orientation of points of segment CD relative to segment AB
        val abc = getOrientation(a, b, c)
        val abd = getOrientation(a, b, d)

        // Orientation of points of segment AB relative to segment CD
        val cda = getOrientation(c, d, a)
        val cdb = getOrientation(c, d, b)

        /**
         * 1. GENERAL CASE: "Straddling"
         * Two segments intersect if the endpoints of one segment lie on opposite
         * sides of the other segment's line.
         * * Logic: (abc != abd) means C and D are on opposite sides of line AB.
         * (cda != cdb) means A and B are on opposite sides of line CD.
         * If both are true, the segments MUST cross.
         */
        if (abc != abd && cda != cdb) return true

        /**
         * 2. SPECIAL COLLINEAR CASES:
         * If any orientation is 0, the three points are collinear (on the same infinite line).
         * Being on the same line doesn't guarantee an intersection of the segments.
         * * We must verify if the "floating" point (e.g., C) lies within the 1D
         * projection of the other segment (e.g., AB). We check this using a
         * Bounding Box: the point is on the segment if its X and Y coordinates
         * are between the min and max coordinates of the segment's endpoints.
         *
         * Cases covered:
         * - Overlapping: Segments share a common sub-segment.
         * - Touching: One endpoint lies exactly on the other segment.
         * - Containment: One segment is completely inside the other.
         */
        return when {
            abc == 0 && onSegment(c, a, b) -> true // Is C on segment AB?
            abd == 0 && onSegment(d, a, b) -> true // Is D on segment AB?
            cda == 0 && onSegment(a, c, d) -> true // Is A on segment CD?
            cdb == 0 && onSegment(b, c, d) -> true // Is B on segment CD?
            else -> false
        }
    }

    companion object {
        fun getOrientation(p: Coordinate2D, q: Coordinate2D, r: Coordinate2D): Int {
            val pq = q - p
            val qr = r - q
            val cross = pq cross qr
            return when {
                cross > 0 -> -1 // CCW (Left Turn)
                cross < 0 -> 1  // CW (Right Turn)
                else -> 0       // Collinear
            }
        }

        private fun onSegment(p: Coordinate2D, start: Coordinate2D, end: Coordinate2D) =
            // Bounding box check: Is p between start and end?
            p.x <= maxOf(start.x, end.x) && p.x >= minOf(start.x, end.x) &&
                    p.y <= maxOf(start.y, end.y) && p.y >= minOf(start.y, end.y)

    }
}
```

```java
public class LineSegmentIntersection {
    public record Point(long x, long y) {}

    public boolean intersects(Point a, Point b, Point c, Point d) {
        int abc = orientation(a, b, c);
        int abd = orientation(a, b, d);
        int cda = orientation(c, d, a);
        int cdb = orientation(c, d, b);

        if (abc != abd && cda != cdb) {
            return true;
        }

        return (abc == 0 && onSegment(c, a, b))
            || (abd == 0 && onSegment(d, a, b))
            || (cda == 0 && onSegment(a, c, d))
            || (cdb == 0 && onSegment(b, c, d));
    }

    private int orientation(Point p, Point q, Point r) {
        long cross = (q.x() - p.x()) * (r.y() - q.y())
                   - (q.y() - p.y()) * (r.x() - q.x());
        if (cross > 0) return -1;
        if (cross < 0) return 1;
        return 0;
    }

    private boolean onSegment(Point p, Point start, Point end) {
        return p.x() >= Math.min(start.x(), end.x())
            && p.x() <= Math.max(start.x(), end.x())
            && p.y() >= Math.min(start.y(), end.y())
            && p.y() <= Math.max(start.y(), end.y());
    }
}
```

```cpp
#include <algorithm>
#include <cstdint>

struct Point {
    std::int64_t x;
    std::int64_t y;
};

class LineSegmentIntersection {
public:
    bool intersects(Point a, Point b, Point c, Point d) const {
        int abc = orientation(a, b, c);
        int abd = orientation(a, b, d);
        int cda = orientation(c, d, a);
        int cdb = orientation(c, d, b);

        if (abc != abd && cda != cdb) {
            return true;
        }

        return (abc == 0 && onSegment(c, a, b))
            || (abd == 0 && onSegment(d, a, b))
            || (cda == 0 && onSegment(a, c, d))
            || (cdb == 0 && onSegment(b, c, d));
    }

private:
    int orientation(Point p, Point q, Point r) const {
        __int128 cross = static_cast<__int128>(q.x - p.x) * (r.y - q.y)
                       - static_cast<__int128>(q.y - p.y) * (r.x - q.x);
        if (cross > 0) return -1;
        if (cross < 0) return 1;
        return 0;
    }

    bool onSegment(Point p, Point start, Point end) const {
        return p.x >= std::min(start.x, end.x)
            && p.x <= std::max(start.x, end.x)
            && p.y >= std::min(start.y, end.y)
            && p.y <= std::max(start.y, end.y);
    }
};
```

```python
def segments_intersect(
    a: tuple[int, int],
    b: tuple[int, int],
    c: tuple[int, int],
    d: tuple[int, int],
) -> bool:
    def orientation(p: tuple[int, int], q: tuple[int, int], r: tuple[int, int]) -> int:
        cross = (q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])
        if cross > 0:
            return -1
        if cross < 0:
            return 1

        return 0

    def on_segment(p: tuple[int, int], start: tuple[int, int], end: tuple[int, int]) -> bool:
        return (
            min(start[0], end[0]) <= p[0] <= max(start[0], end[0])
            and min(start[1], end[1]) <= p[1] <= max(start[1], end[1])
        )

    abc = orientation(a, b, c)
    abd = orientation(a, b, d)
    cda = orientation(c, d, a)
    cdb = orientation(c, d, b)

    if abc != abd and cda != cdb:
        return True

    return (
        (abc == 0 and on_segment(c, a, b))
        or (abd == 0 and on_segment(d, a, b))
        or (cda == 0 and on_segment(a, c, d))
        or (cdb == 0 and on_segment(b, c, d))
    )
```

```rust
#[derive(Clone, Copy)]
pub struct Point {
    pub x: i64,
    pub y: i64,
}

impl Solution {
    pub fn segments_intersect(a: Point, b: Point, c: Point, d: Point) -> bool {
        let abc = Self::orientation(a, b, c);
        let abd = Self::orientation(a, b, d);
        let cda = Self::orientation(c, d, a);
        let cdb = Self::orientation(c, d, b);

        if abc != abd && cda != cdb {
            return true;
        }

        (abc == 0 && Self::on_segment(c, a, b))
            || (abd == 0 && Self::on_segment(d, a, b))
            || (cda == 0 && Self::on_segment(a, c, d))
            || (cdb == 0 && Self::on_segment(b, c, d))
    }

    fn orientation(p: Point, q: Point, r: Point) -> i8 {
        let dx1 = (q.x - p.x) as i128;
        let dy1 = (q.y - p.y) as i128;
        let dx2 = (r.x - q.x) as i128;
        let dy2 = (r.y - q.y) as i128;
        let cross = dx1 * dy2 - dy1 * dx2;

        if cross > 0 {
            -1
        } else if cross < 0 {
            1
        } else {
            0
        }
    }

    fn on_segment(p: Point, start: Point, end: Point) -> bool {
        p.x >= start.x.min(end.x)
            && p.x <= start.x.max(end.x)
            && p.y >= start.y.min(end.y)
            && p.y <= start.y.max(end.y)
    }
}
```

## Dry Run

**Input:** `A = (0, 0)`, `B = (4, 4)`, `C = (0, 4)`, `D = (4, 0)`.

```
ori(A, B, C): pq = (4, 4),  qr = (-4, 0) -> cross = 4*0 - 4*(-4) = +16 -> abc = -1 (CCW)
ori(A, B, D): pq = (4, 4),  qr = (0, -4) -> cross = 4*(-4) - 4*0 = -16 -> abd = +1 (CW)
ori(C, D, A): pq = (4, -4), qr = (-4, 0) -> cross = 4*0 - (-4)*(-4) = -16 -> cda = +1 (CW)
ori(C, D, B): pq = (4, -4), qr = (0, 4)  -> cross = 4*4 - (-4)*0 = +16 -> cdb = -1 (CCW)
check: abc != abd (-1 != 1) AND cda != cdb (1 != -1) -> return true
```

## Complexity

**Time.** The algorithm computes at most four cross products and four bounding-box comparisons, executing a fixed number of arithmetic operations:

$$
T = O(1)
$$

**Space.** $O(1)$ auxiliary space for the four orientation integers and intermediate vectors.

## Variants and Follow-Ups

- **Bentley-Ottmann Sweep Line ($n$ Segments):** Testing whether *any* pair among $n$ line segments intersects reduces from $O(n^2)$ pairwise orientation checks to $O(n \log n)$ time by sweeping a vertical line across sorted endpoints and checking intersections only between vertically adjacent segments in a balanced binary search tree.
- **Exact Intersection Point:** Once intersection is confirmed for non-collinear segments, the exact rational coordinates of the intersection point follow from Cramer's rule using the same cross products without loss of precision.
- **Strict Interior Crossing Only:** If touching at endpoints or collinear overlap should return `false`, require strict opposite signs (`abc * abd < 0 && cda * cdb < 0`) and omit the collinear bounding-box branches.
