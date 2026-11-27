# 3.31 Rectangle Overlap

> **Source:** [`src/main/kotlin/math/geometry/RectangleOverlap.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/RectangleOverlap.kt)
> **Pattern:** axis-separation test · **Core page**

## The Problem

Given two axis-aligned 2D rectangles `rec1 = [x1, y1, x2, y2]` and `rec2 = [x3, y3, x4, y4]`, where `(x1, y1)` is the bottom-left corner and `(x2, y2)` is the top-right corner, return `true` if the two rectangles overlap and `false` otherwise. Two rectangles overlap if and only if their intersection has strictly positive area; rectangles that touch along an edge or at a corner have zero intersection area and do not overlap.

- Constraints: integer coordinates with `x1 < x2`, `y1 < y2`, `x3 < x4`, and `y3 < y4`.

## Examples

```
Example 1
Input:  rec1 = [0, 0, 2, 2], rec2 = [1, 1, 3, 3]
Output: true
Explanation: The x-intervals [0, 2] and [1, 3] intersect on (1, 2) (width 1 > 0),
  and the y-intervals [0, 2] and [1, 3] intersect on (1, 2) (height 1 > 0),
  forming a 1 x 1 region of positive area 1.

Example 2
Input:  rec1 = [0, 0, 1, 1], rec2 = [1, 0, 2, 1]
Output: false
Explanation: The x-intervals [0, 1] and [1, 2] meet at the boundary line x = 1
  (width min(1, 2) - max(0, 1) = 0), so the intersection has area 0 and does not overlap.
```

<figure>
<img src="../figures/ch03_rectangle_overlap.svg" alt="Rectangle Overlap diagram"/>
</figure>

## Intuition: Non-Separation Along Both Axes

Compare the two worked examples directly. For `rec1 = [0, 0, 2, 2]` and `rec2 = [1, 1, 3, 3]`, no vertical or horizontal line can slip between them: their horizontal intervals `[0, 2]` and `[1, 3]` overlap over `(1, 2)`, and their vertical intervals `[0, 2]` and `[1, 3]` also overlap over `(1, 2)`, yielding positive overlap area (`true`). By contrast, for `rec1 = [0, 0, 1, 1]` and `rec2 = [1, 0, 2, 1]`, the vertical line `x = 1` separates them completely because `rec1` ends at `x = 1` where `rec2` begins, leaving only a zero-width shared edge (`false`).

A baseline approach that tests whether any corner of `rec1` lies strictly inside `rec2` (or vice versa) fails on cross-shaped intersections: if `rec1 = [1, 0, 2, 3]` and `rec2 = [0, 1, 3, 2]`, neither rectangle contains any corner of the other, yet their intersection is the unit square `[1, 1, 2, 2]` of area `1`. Testing corners directly is therefore incomplete unless supplemented by edge-intersection checks.

A complete and branch-free characterization follows from the separating axis theorem for axis-aligned boxes. Let rectangle $A = [aX_1, aY_1, aX_2, aY_2]$ have bottom-left corner $(aX_1, aY_1)$ and top-right corner $(aX_2, aY_2)$, and let rectangle $B = [bX_1, bY_1, bX_2, bY_2]$ have bottom-left corner $(bX_1, bY_1)$ and top-right corner $(bX_2, bY_2)$. Then $A$ and $B$ fail to intersect with positive area if and only if they can be separated by either a vertical line or a horizontal line. Exactly four mutually exhaustive separation conditions exist:

1. $A$ lies entirely to the left of $B$: $aX_2 \le bX_1$.
2. $B$ lies entirely to the left of $A$: $bX_2 \le aX_1$.
3. $A$ lies entirely below $B$: $aY_2 \le bY_1$.
4. $B$ lies entirely below $A$: $bY_2 \le aY_1$.

Applying De Morgan's law to negate the disjunction of these four separation conditions yields the exact overlap condition:

$$
(aX_1 < bX_2) \land (bX_1 < aX_2) \land (aY_1 < bY_2) \land (bY_1 < aY_2).
$$

In the algorithm, this conjunction executes directly as four strict scalar comparisons, returning `true` if and only if the one-dimensional projections onto both the $x$-axis and $y$-axis intersect with strictly positive length. Because the condition performs pure comparisons without subtraction, it also avoids any risk of signed integer overflow even when coordinates span the full 32-bit range.

<div class="callout keyidea">
<span class="label">Key idea</span>

Negating the four separating-axis inequalities via De Morgan's law produces four strict comparisons, <code>aX1 &lt; bX2 &amp;&amp; bX1 &lt; aX2 &amp;&amp; aY1 &lt; bY2 &amp;&amp; bY1 &lt; aY2</code>, which cover corner overlap, partial overlap, full containment, and cross-shaped intersections in $O(1)$ time with zero arithmetic.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Strict inequality (<code>&lt;</code>) is mandatory because touching along a shared edge (such as <code>aX2 == bX1</code>) or at a single corner produces an intersection of zero area, which must return <code>false</code>. Furthermore, the problem guarantees non-degenerate input rectangles (<code>x1 &lt; x2</code> and <code>y1 &lt; y2</code>); if a degenerate zero-area line segment were permitted, an explicit area check (<code>aX1 &lt; aX2 &amp;&amp; aY1 &lt; aY2 &amp;&amp; bX1 &lt; bX2 &amp;&amp; bY1 &lt; bY2</code>) would also be required.

</div>

The table below evaluates all four predicates across three representative test cases (overlapping, edge-touching, and cross-shaped):

| Case | `rec1` | `rec2` | `aX1 < bX2` | `bX1 < aX2` | `aY1 < bY2` | `bY1 < aY2` | Result |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Partial overlap | `[0,0,2,2]` | `[1,1,3,3]` | `0 < 3` (true) | `1 < 2` (true) | `0 < 3` (true) | `1 < 2` (true) | `true` |
| Shared vertical edge | `[0,0,1,1]` | `[1,0,2,1]` | `0 < 2` (true) | `1 < 1` (false) | `0 < 1` (true) | `0 < 1` (true) | `false` |
| Cross intersection | `[1,0,2,3]` | `[0,1,3,2]` | `1 < 3` (true) | `0 < 2` (true) | `0 < 2` (true) | `1 < 3` (true) | `true` |

Expressing these four comparisons directly yields the core predicate:

```kotlin
val xOverlap = aX1 < bX2 && bX1 < aX2    // A not fully left of B, B not fully left of A
val yOverlap = aY1 < bY2 && bY1 < aY2
return xOverlap && yOverlap
```

**Why strict inequality (`<`) is required:** Rectangles that touch only along an edge (for example, `aX2 == bX1`) or at a corner share zero area. Strict inequalities exclude boundary-only contact, matching the positive-area definition of overlap.

## Approach 1: Clamped Intersection Dimensions

Computing `ox = min(aX2, bX2) - max(aX1, bX1)` and `oy = min(aY2, bY2) - max(aY1, bY1)` as in [Section 3.30](rectangle-area.md) and testing `ox > 0 && oy > 0` yields the same result in $O(1)$ time with two additional arithmetic operations.

## Approach 2: Direct Axis-Separation Check (Optimal)

```kotlin
class RectangleOverlap {
    /**
     * @param rec1 [x1, y1, x2, y2]
     * @param rec2 [x1, y1, x2, y2]
     * @return     true iff positive-area overlap
     */
    fun isRectangleOverlap(rec1: IntArray, rec2: IntArray): Boolean {
        val (aX1, aY1, aX2, aY2) = rec1
        val (bX1, bY1, bX2, bY2) = rec2

        val xOverlap = aX1 < bX2 && bX1 < aX2
        val yOverlap = aY1 < bY2 && bY1 < aY2

        return xOverlap && yOverlap
    }
}
```

```java
public class RectangleOverlap {
    /**
     * @param rec1 [x1, y1, x2, y2]
     * @param rec2 [x1, y1, x2, y2]
     * @return     true iff positive-area overlap
     */
    public boolean isRectangleOverlap(int[] rec1, int[] rec2) {
        return rec1[0] < rec2[2] && rec2[0] < rec1[2] &&
               rec1[1] < rec2[3] && rec2[1] < rec1[3];
    }
}
```

```cpp
#include <vector>

class RectangleOverlap {
public:
    /**
     * @param rec1 [x1, y1, x2, y2]
     * @param rec2 [x1, y1, x2, y2]
     * @return     true iff positive-area overlap
     */
    bool isRectangleOverlap(std::vector<int>& rec1, std::vector<int>& rec2) {
        return rec1[0] < rec2[2] && rec2[0] < rec1[2] &&
               rec1[1] < rec2[3] && rec2[1] < rec1[3];
    }
};
```

```python
def is_rectangle_overlap(rec1: list[int], rec2: list[int]) -> bool:
    """
    @param rec1: [x1, y1, x2, y2]
    @param rec2: [x1, y1, x2, y2]
    @return:     true iff positive-area overlap
    """
    return rec1[0] < rec2[2] and rec2[0] < rec1[2] and \
           rec1[1] < rec2[3] and rec2[1] < rec1[3]
```

```rust
impl Solution {
    /// @param rec1 [x1, y1, x2, y2]
    /// @param rec2 [x1, y1, x2, y2]
    /// @return     true iff positive-area overlap
    pub fn is_rectangle_overlap(rec1: Vec<i32>, rec2: Vec<i32>) -> bool {
        rec1[0] < rec2[2] && rec2[0] < rec1[2] &&
        rec1[1] < rec2[3] && rec2[1] < rec1[3]
    }
}
```

## Execution Walkthrough

```kotlin
val xOverlap = aX1 < bX2 && bX1 < aX2
val yOverlap = aY1 < bY2 && bY1 < aY2
return xOverlap && yOverlap
```

Two rectangles overlap in the plane if and only if their 1-D projections overlap on both the $x$-axis and the $y$-axis:

- **`aX1 < bX2`:** Ensures rectangle A does not lie entirely to the right of rectangle B (otherwise `aX1 >= bX2` separates them along the $x$-axis).
- **`bX1 < aX2`:** Symmetrically ensures rectangle B does not lie entirely to the right of rectangle A.
- **Conjunction on both axes:** When neither rectangle lies strictly to one side of the other on the $x$-axis, their horizontal intervals share positive length. The identical pair of inequalities verifies vertical overlap on the $y$-axis.
- **Strict inequality for positive area:** When `aX2 == bX1`, the rectangles touch along a vertical segment of zero width, and the strict comparison evaluates to `false`.
- **Equivalence via De Morgan's law:** Two rectangles are separated if and only if at least one of four conditions holds: A is left of B (`aX2 <= bX1`), B is left of A (`bX2 <= aX1`), A is below B (`aY2 <= bY1`), or B is below A (`bY2 <= aY1`). Negating this disjunction yields the four strict comparisons directly, avoiding the subtraction and `min`/`max` calls of [Section 3.30](rectangle-area.md).

For `rec1 = [0,0,1,1]` and `rec2 = [1,0,2,1]`, `0 < 2` holds, whereas `1 < 1` is `false`, so `xOverlap` is `false` and the function returns `false` because the rectangles touch only along `x = 1`.

## Dry Run

**Input:** `rec1 = [0,0,2,2], rec2 = [1,1,3,3]`.

```
x: 0 < 3 ✓ && 1 < 2 ✓.  y: 0 < 3 ✓ && 1 < 2 ✓.
Output: true ✓

Input: [0,0,1,1] vs [1,0,2,1]: x: 0 < 2 ✓ && 1 < 1? false.  Output: false ✓
```

## Complexity

**Time.** Four scalar comparisons:

$$
T = O(1)
$$

**Space.** Constant auxiliary space:

$$
S = O(1)
$$

## Variants and Follow-Ups

- **Rectangle Area** ([Section 3.30](rectangle-area.md)): The quantitative counterpart that computes the area of the union.
- **Interview follow-up:** "Why does this condition cover all relative positions of the two rectangles?" By the separating axis theorem for axis-aligned boxes, two rectangles fail to intersect with positive area if and only if a vertical or horizontal line separates them. The four inequalities are the exact negation of the four possible axis separations.
