# 3.30 Rectangle Area

> **Source:** [`src/main/kotlin/math/geometry/RectangleArea.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/RectangleArea.kt)
> **Pattern:** inclusion-exclusion of areas · **Core page**

## The Problem

Given two axis-aligned 2D rectangles, where rectangle A has bottom-left corner `(ax1, ay1)` and top-right corner `(ax2, ay2)`, and rectangle B has bottom-left corner `(bx1, by1)` and top-right corner `(bx2, by2)`, return the total area covered by their union. Any region covered by both rectangles is counted once (inclusion-exclusion: `area(A) + area(B) - area(A ∩ B)`).

- Constraints: $-10^4 \le \text{ax1} \le \text{ax2} \le 10^4$, $-10^4 \le \text{ay1} \le \text{ay2} \le 10^4$, and analogously for rectangle B.

## Examples

```
Example 1
Input:  ax1 = -3, ay1 = 0, ax2 = 3, ay2 = 4, bx1 = 0, by1 = -1, bx2 = 9, by2 = 2
Output: 45
Explanation: Area(A) = (3 - (-3)) * (4 - 0) = 6 * 4 = 24.
  Area(B) = (9 - 0) * (2 - (-1)) = 9 * 3 = 27.
  The overlap spans x in [max(-3, 0), min(3, 9)] = [0, 3] (width 3) and
  y in [max(0, -1), min(4, 2)] = [0, 2] (height 2), giving overlap area 3 * 2 = 6.
  Total union area = 24 + 27 - 6 = 45.

Example 2
Input:  ax1 = -2, ay1 = -2, ax2 = 2, ay2 = 2, bx1 = -2, by1 = -2, bx2 = 2, by2 = 2
Output: 16
Explanation: Both rectangles are identical 4 x 4 squares (area 16 each), and their
  overlap is also the full 4 x 4 square (area 16), yielding 16 + 16 - 16 = 16.
```

<figure>
<img src="../figures/ch03_rectangle_area.svg" alt="Rectangle Area diagram"/>
</figure>

## Intuition: Inclusion-Exclusion with Clamped Intersection

Take the two rectangles from the example: rectangle $A$ spans $x \in [-3, 3]$ and $y \in [0, 4]$ (width `6`, height `4`, area `24`), while rectangle $B$ spans $x \in [0, 9]$ and $y \in [-1, 2]$ (width `9`, height `3`, area `27`). Adding their areas gives `24 + 27 = 51`, which counts their shared overlap twice. Projecting both rectangles onto each coordinate axis isolates that overlap directly: horizontally, $[-3, 3]$ and $[0, 9]$ overlap on $[0, 3]$ (length `3`); vertically, $[0, 4]$ and $[-1, 2]$ overlap on $[0, 2]$ (length `2`). Subtracting the shared `3 * 2 = 6` region once yields the exact union area `24 + 27 - 6 = 45`.

A baseline attempt that enumerates all relative geometric placements of two rectangles (disjoint, partial corner overlap, cross-shaped overlap, edge-contained, or fully nested) produces a fragile cascade of conditional branches that is error-prone to verify. A grid-counting baseline also fails when coordinates span $[-10^4, 10^4]$, where the bounding region contains up to $4 \times 10^8$ unit cells.

By the principle of inclusion-exclusion for two planar regions $A$ and $B$, the area of their union satisfies a single universal identity regardless of relative position:

$$
\text{Area}(A \cup B) = \text{Area}(A) + \text{Area}(B) - \text{Area}(A \cap B).
$$

In the algorithm, this identity computes the two rectangle areas independently and subtracts the intersection area once, eliminating all geometric case analysis.

Because both rectangles are axis-aligned, their intersection $A \cap B$ is the Cartesian product of their one-dimensional projections onto the $x$-axis and $y$-axis:

- Along the $x$-axis, rectangle $A$'s horizontal interval $[ax_1, ax_2]$ and rectangle $B$'s horizontal interval $[bx_1, bx_2]$ intersect over $[\max(ax_1, bx_1), \min(ax_2, bx_2)]$, giving the signed horizontal overlap length $ox = \min(ax_2, bx_2) - \max(ax_1, bx_1)$.
- Along the $y$-axis, rectangle $A$'s vertical interval $[ay_1, ay_2]$ and rectangle $B$'s vertical interval $[by_1, by_2]$ intersect over $[\max(ay_1, by_1), \min(ay_2, by_2)]$, giving the signed vertical overlap length $oy = \min(ay_2, by_2) - \max(ay_1, by_1)$.

When the two projections overlap on an axis, the signed length is strictly positive; when they touch at an edge or are separated, the signed length is zero or negative. Clamping each axis independently via $\max(0, ox)$ and $\max(0, oy)$ computes the exact intersection area $\max(0, ox) \times \max(0, oy)$ in $O(1)$ time with zero positional case analysis.

<div class="callout keyidea">
<span class="label">Key idea</span>

An axis-aligned intersection decomposes independently across coordinates: $\text{Area}(A \cap B) = \max(0, \min(ax_2, bx_2) - \max(ax_1, bx_1)) \times \max(0, \min(ay_2, by_2) - \max(ay_1, by_1))$. Substituting this clamped product into $\text{Area}(A) + \text{Area}(B) - \text{Area}(A \cap B)$ handles nested, partial, touching, and disjoint rectangles uniformly.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Each axis difference must be clamped to zero independently before multiplying. If two rectangles are disjoint on both axes, both <code>ox</code> and <code>oy</code> are negative, so clamping only the product <code>max(0, ox * oy)</code> would compute a positive phantom overlap and subtract it from the union area. Under the constraint $[-10^4, 10^4]$, each rectangle has side length at most $2 \times 10^4$ and area at most $4 \times 10^8$, so the sum of both areas ($8 \times 10^8$) fits within a 32-bit signed integer.

</div>

The table below traces the worked example `A = (-3, 0, 3, 4)` and `B = (0, -1, 9, 2)`:

| Quantity | Formula | Evaluation | Value |
| :--- | :--- | :--- | :---: |
| Area of `A` | `(ax2 - ax1) * (ay2 - ay1)` | `(3 - (-3)) * (4 - 0) = 6 * 4` | `24` |
| Area of `B` | `(bx2 - bx1) * (by2 - by1)` | `(9 - 0) * (2 - (-1)) = 9 * 3` | `27` |
| Raw `x`-overlap (`h`) | `min(ax2, bx2) - max(ax1, bx1)` | `min(3, 9) - max(-3, 0) = 3 - 0` | `3` |
| Raw `y`-overlap (`w`) | `min(ay2, by2) - max(ay1, by1)` | `min(4, 2) - max(0, -1) = 2 - 0` | `2` |
| Clamped overlap area | `max(0, h) * max(0, w)` | `max(0, 3) * max(0, 2) = 3 * 2` | `6` |
| Total union area | `Area(A) + Area(B) - overlap` | `24 + 27 - 6` | `45` |

This clamped inclusion-exclusion formula maps directly to the constant-time computation below:

```kotlin
val h1 = abs(ax1 - ax2)
val w1 = abs(ay1 - ay2)
val h2 = abs(bx1 - bx2)
val w2 = abs(by1 - by2)

val h = minOf(ax2, bx2) - maxOf(ax1, bx1)
val w = minOf(ay2, by2) - maxOf(ay1, by1)

return h1 * w1 + h2 * w2 - maxOf(0, h) * maxOf(0, w)
```

**Why clamping with `maxOf(0, ...)` is required:** A non-positive difference along either axis indicates that the projections do not overlap on that axis. Clamping negative differences to `0` ensures the overlap product evaluates to `0` rather than a spurious positive value when both differences are negative. This is the quantitative counterpart to the overlap predicate in [Section 3.31](rectangle-overlap.md).

## Approach 1: Clamped Intersection (Optimal)

```kotlin
class RectangleArea {
    /**
     * @return total covered area
     */
    fun computeArea(ax1: Int, ay1: Int, ax2: Int, ay2: Int, bx1: Int, by1: Int, bx2: Int, by2: Int): Int {
        val h1 = abs(ax1 - ax2)
        val w1 = abs(ay1 - ay2)
        val h2 = abs(bx1 - bx2)
        val w2 = abs(by1 - by2)

        val h = minOf(ax2, bx2) - maxOf(ax1, bx1)
        val w = minOf(ay2, by2) - maxOf(ay1, by1)

        return h1 * w1 + h2 * w2 - maxOf(0, h) * maxOf(0, w)
    }
}
```

```java
public class RectangleArea {
    /**
     * @return total covered area
     */
    public int computeArea(int ax1, int ay1, int ax2, int ay2, int bx1, int by1, int bx2, int by2) {
        int a = (ax2 - ax1) * (ay2 - ay1);
        int b = (bx2 - bx1) * (by2 - by1);

        int ox = Math.min(ax2, bx2) - Math.max(ax1, bx1);
        int oy = Math.min(ay2, by2) - Math.max(ay1, by1);

        int overlap = (ox > 0 && oy > 0) ? ox * oy : 0;
        return a + b - overlap;
    }
}
```

```cpp
#include <algorithm>

class RectangleArea {
public:
    /**
     * @return total covered area
     */
    int computeArea(int ax1, int ay1, int ax2, int ay2, int bx1, int by1, int bx2, int by2) {
        int a = (ax2 - ax1) * (ay2 - ay1);
        int b = (bx2 - bx1) * (by2 - by1);

        int ox = std::min(ax2, bx2) - std::max(ax1, bx1);
        int oy = std::min(ay2, by2) - std::max(ay1, by1);

        int overlap = (ox > 0 && oy > 0) ? ox * oy : 0;
        return a + b - overlap;
    }
};
```

```python
def compute_area(ax1: int, ay1: int, ax2: int, ay2: int,
                 bx1: int, by1: int, bx2: int, by2: int) -> int:
    """
    @return: total covered area
    """
    a = (ax2 - ax1) * (ay2 - ay1)
    b = (bx2 - bx1) * (by2 - by1)

    ox = min(ax2, bx2) - max(ax1, bx1)
    oy = min(ay2, by2) - max(ay1, by1)

    return a + b - (ox * oy if ox > 0 and oy > 0 else 0)
```

```rust
impl Solution {
    /// @return total covered area
    pub fn compute_area(
        ax1: i32, ay1: i32, ax2: i32, ay2: i32,
        bx1: i32, by1: i32, bx2: i32, by2: i32,
    ) -> i32 {
        let a = (ax2 - ax1) * (ay2 - ay1);
        let b = (bx2 - bx1) * (by2 - by1);

        let ox = (ax2.min(bx2) - ax1.max(bx1)).max(0);
        let oy = (ay2.min(by2) - ay1.max(by1)).max(0);

        a + b - ox * oy
    }
}
```

## Dry Run

**Input:** `ax1=-3, ay1=0, ax2=3, ay2=4, bx1=0, by1=-1, bx2=9, by2=2`.

```
a = 6*4 = 24.  b = 9*3 = 27.
ox = min(3,9) - max(-3,0) = 3 - 0 = 3.  oy = min(4,2) - max(0,-1) = 2 - 0 = 2.
overlap = 6.  total = 24 + 27 - 6 = 45 ✓
```

## Complexity

**Time.** Constant number of arithmetic operations:

$$
T = O(1)
$$

**Space.** Constant auxiliary space:

$$
S = O(1)
$$

## Variants and Follow-Ups

- **Rectangle Overlap** ([Section 3.31](rectangle-overlap.md)): The boolean decision problem corresponding to whether the clamped intersection has positive area.
- **Interview follow-up:** "Why must each axis be clamped independently rather than clamping the product?" If two rectangles are disjoint on both axes, both `ox` and `oy` are negative, so their product `ox * oy` would be positive. Clamping each axis independently to at least `0` guarantees that any separation on either axis zeroes the overlap term.
