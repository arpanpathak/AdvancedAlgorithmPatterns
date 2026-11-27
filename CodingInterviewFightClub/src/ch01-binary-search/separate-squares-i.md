# Separate Squares I

> **Source:** [`src/main/kotlin/math/geometry/binarysearch/SeperateSquares_I.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/binarysearch/SeperateSquares_I.kt)
> **Pattern:** binary search on floating-point answer · **Core page**

## The Problem

Given a 2D integer array `squares` where `squares[i] = [x_i, y_i, l_i]` specifies the bottom-left corner $(x_i, y_i)$ and side length $l_i$ of an axis-aligned square in the Cartesian plane, determine the minimum $y$-coordinate of a horizontal line $y = h$ such that the total area of all squares strictly above the line equals the total area of all squares strictly below the line.

Squares may overlap; overlapping regions are counted separately for each square that covers them. Answers within $10^{-5}$ of the exact value are accepted.

- Constraints: $1 \le n \le 5 \times 10^4$, $0 \le x_i, y_i \le 10^9$, $1 \le l_i \le 10^9$, and the sum of all square areas does not exceed $10^{12}$.

## Examples

```
Example 1
Input:  squares = [[0, 0, 1], [2, 2, 1]]
Output: 1.00000
Explanation: Each square has area 1, so the total area is 2 and the half-area target is 1.
  Any horizontal line y in [1, 2] places area 1 below and area 1 above.
  The minimum such y-coordinate is 1.00000.

Example 2
Input:  squares = [[0, 0, 2], [1, 1, 1]]
Output: 1.16667
Explanation: Total area is 2^2 + 1^2 = 5, so the target area below the line is 2.5.
  At y = 7/6 ≈ 1.16667:
    Square [0, 0, 2] contributes 2 * (7/6) = 14/6 below the line.
    Square [1, 1, 1] contributes 1 * (7/6 - 1) = 1/6 below the line.
    Total below = 15/6 = 2.5 = 5 / 2.
```

<figure>
<img src="../figures/ch01_separate_squares_i.svg" alt="Separate Squares I diagram"/>
</figure>

## Intuition

Consider `squares = [[0, 0, 2], [1, 1, 1]]`. The first square spans $y \in [0, 2]$ with width $2$ and area $4$; the second spans $y \in [1, 2]$ with width $1$ and area $1$. Together their total area is $A_{\text{total}} = 5$, so the balancing line must leave exactly $2.5$ units of area below it. At $y = 1$, only the bottom half of the first square lies below the line, yielding area $2 \times 1 = 2 < 2.5$, so the line must move upward. At $y = 1.5$, the first square contributes $2 \times 1.5 = 3$ and the second contributes $1 \times 0.5 = 0.5$, yielding $3.5 > 2.5$, so the line must move downward.

Because overlapping regions are counted independently per square, the $x$-coordinates never affect the horizontal cut. For any candidate horizontal line at height $h \in \mathbb{R}$, define the cumulative area below $h$ as:

$$
f(h) = \sum_{i=0}^{n-1} l_i \cdot \mathrm{clamp}(h - y_i, 0, l_i)
$$

where $l_i$ is the side length and $y_i$ is the bottom coordinate of square $i$, and $\mathrm{clamp}(v, 0, l_i) = \min(\max(v, 0), l_i)$ measures the vertical height of square $i$ lying below $y = h$.

Two structural properties make $f(h)$ amenable to continuous binary search:

1. **Monotonicity and continuity:** Each term $l_i \cdot \mathrm{clamp}(h - y_i, 0, l_i)$ is continuous and non-decreasing in $h$. Therefore, their sum $f(h)$ is continuous and non-decreasing over $[y_{\min}, y_{\max}]$, where $y_{\min} = \min_i y_i$ and $y_{\max} = \max_i (y_i + l_i)$.
2. **Minimum threshold selection:** At $h = y_{\min}$, $f(h) = 0$; at $h = y_{\max}$, $f(h) = A_{\text{total}}$. By the Intermediate Value Theorem, there exists at least one $h^{\star}$ such that $2 \cdot f(h^{\star}) = A_{\text{total}}$. When squares are vertically separated by an empty gap, $f(h)$ stays flat across the gap, so an entire interval of $y$-values achieves half the total area. Contracting `high = mid` whenever `2 * areaBelow(mid) >= totalArea` and advancing `low = mid` only when `2 * areaBelow(mid) < totalArea` drives the bracket to the leftmost (minimum) root $h^{\star}$.

<div class="callout keyidea">
<span class="label">Key idea</span>

The total area below a horizontal line <code>y = h</code> is a continuous, non-decreasing piecewise-linear function <code>f(h)</code> that depends only on each square's <code>(y_i, l_i)</code>. Binary searching on <code>h</code> with the predicate <code>2 * f(h) &lt; totalArea</code> converges to the smallest balancing height within <code>1e-5</code> precision in at most 50 iterations.

</div>

The table below traces the first six bisection steps on `squares = [[0, 0, 2], [1, 1, 1]]` (`totalArea = 5.0`, target `2.5`, initial bracket `[0.0, 2.0]`):

| Step | `low` | `high` | `mid` | `areaBelow(mid)` | `2 * area < 5.0`? | Next `[low, high]` |
|---|---|---|---|---|---|---|
| 1 | `0.00000` | `2.00000` | `1.00000` | `2.00000` | `true` | `[1.00000, 2.00000]` |
| 2 | `1.00000` | `2.00000` | `1.50000` | `3.50000` | `false` | `[1.00000, 1.50000]` |
| 3 | `1.00000` | `1.50000` | `1.25000` | `2.75000` | `false` | `[1.00000, 1.25000]` |
| 4 | `1.00000` | `1.25000` | `1.12500` | `2.37500` | `true` | `[1.12500, 1.25000]` |
| 5 | `1.12500` | `1.25000` | `1.18750` | `2.56250` | `false` | `[1.12500, 1.18750]` |
| 6 | `1.12500` | `1.18750` | `1.15625` | `2.46875` | `true` | `[1.15625, 1.18750]` |

<div class="callout warn">
<span class="label">Floating-Point Bounds and Termination</span>

The upper bound <code>high</code> must be initialized to the maximum top edge <code>max(y_i + l_i)</code> rather than <code>max(y_i)</code> or <code>Double.MAX_VALUE</code>; otherwise, the search either misses the upper portion of the tallest square or suffers catastrophic floating-point precision loss when averaging near <code>1e308</code>. In addition, using a fixed iteration count (such as 60 iterations) or checking <code>high - low &gt; 1e-6</code> avoids infinite loops when floating-point ULP spacing exceeds the tolerance near <code>1e9</code>.

</div>

## Approach 1: Baseline (Vertical Sweep-Line Events)

Because $f(h)$ is piecewise linear with slope changes occurring only at each square's bottom edge $y_i$ (adding $+l_i$ to the active width) and top edge $y_i + l_i$ (subtracting $-l_i$ from the active width), one can collect all $2n$ horizontal events, sort them by $y$-coordinate in $O(n \log n)$ time, and sweep upward accumulating area strip by strip. When a strip crosses $A_{\text{total}} / 2$, linear interpolation gives the exact rational coordinate $h^{\star}$. While sweep-line achieves exact arithmetic and $O(n \log n)$ time, it requires allocating and sorting $2n$ event tuples, whereas binary search operates in $O(1)$ auxiliary space with no sorting.

## Approach 2: Continuous Binary Search on the Answer (Optimal)

```kotlin
class SeperateSquares_I {
    fun separateSquares(squares: Array<IntArray>): Double {
        var (low, high, totalArea) = listOf(Double.MAX_VALUE, Double.MAX_VALUE, 0.0)

        for ((_, y, l) in squares) {
            val side = l.toDouble()
            low = minOf(low, y.toDouble())
            high = maxOf(high, y.toDouble())
            totalArea += side * side
        }

        fun areaBelow(yLine: Double): Double {
            var area = 0.0
            for ((_,y,l) in squares) {
                val side = l.toDouble()
                if (y + side <= yLine)
                    area += side * side
                else if(y < yLine)
                    area += side * (yLine - y)
            }

            return area
        }

        while (high - low > 1e-5) {
            val mid = (low + high) / 2
            when {
                areaBelow(mid) * 2 < totalArea -> low = mid
                else -> high = mid
            }
        }

        return low
    }
}
```

```java
public class SeparateSquaresI {
    public double separateSquares(int[][] squares) {
        double low = Double.POSITIVE_INFINITY;
        double high = Double.NEGATIVE_INFINITY;
        double totalArea = 0.0;

        for (int[] sq : squares) {
            double y = sq[1];
            double side = sq[2];
            low = Math.min(low, y);
            high = Math.max(high, y + side);
            totalArea += side * side;
        }

        double halfArea = totalArea / 2.0;

        for (int iter = 0; iter < 60 && high - low > 1e-6; iter++) {
            double mid = low + (high - low) / 2.0;
            if (areaBelow(squares, mid) < halfArea) {
                low = mid;
            } else {
                high = mid;
            }
        }

        return high;
    }

    private double areaBelow(int[][] squares, double yLine) {
        double area = 0.0;

        for (int[] sq : squares) {
            double y = sq[1];
            double side = sq[2];
            if (y + side <= yLine) {
                area += side * side;
            } else if (y < yLine) {
                area += side * (yLine - y);
            }
        }

        return area;
    }
}
```

```cpp
#include <algorithm>
#include <limits>
#include <vector>

class SeparateSquaresI {
public:
    double separateSquares(const std::vector<std::vector<int>>& squares) {
        double low = std::numeric_limits<double>::infinity();
        double high = -std::numeric_limits<double>::infinity();
        double totalArea = 0.0;

        for (const auto& sq : squares) {
            double y = static_cast<double>(sq[1]);
            double side = static_cast<double>(sq[2]);
            low = std::min(low, y);
            high = std::max(high, y + side);
            totalArea += side * side;
        }

        double halfArea = totalArea / 2.0;

        for (int iter = 0; iter < 60 && high - low > 1e-6; ++iter) {
            double mid = low + (high - low) / 2.0;
            if (areaBelow(squares, mid) < halfArea) {
                low = mid;
            } else {
                high = mid;
            }
        }

        return high;
    }

private:
    double areaBelow(const std::vector<std::vector<int>>& squares, double yLine) const {
        double area = 0.0;

        for (const auto& sq : squares) {
            double y = static_cast<double>(sq[1]);
            double side = static_cast<double>(sq[2]);
            if (y + side <= yLine) {
                area += side * side;
            } else if (y < yLine) {
                area += side * (yLine - y);
            }
        }

        return area;
    }
};
```

```python
def separate_squares(squares: list[list[int]]) -> float:
    low = float("inf")
    high = float("-inf")
    total_area = 0.0

    for _, y, side in squares:
        low = min(low, float(y))
        high = max(high, float(y + side))
        total_area += float(side) * float(side)

    half_area = total_area / 2.0

    def area_below(y_line: float) -> float:
        area = 0.0

        for _, y, side in squares:
            if y + side <= y_line:
                area += side * side
            elif y < y_line:
                area += side * (y_line - y)

        return area

    for _ in range(60):
        if high - low <= 1e-6:
            break
        mid = low + (high - low) / 2.0
        if area_below(mid) < half_area:
            low = mid
        else:
            high = mid

    return high
```

```rust
impl Solution {
    pub fn separate_squares(squares: Vec<Vec<i32>>) -> f64 {
        let mut low = f64::INFINITY;
        let mut high = f64::NEG_INFINITY;
        let mut total_area = 0.0_f64;

        for sq in &squares {
            let y = sq[1] as f64;
            let side = sq[2] as f64;
            low = low.min(y);
            high = high.max(y + side);
            total_area += side * side;
        }

        let half_area = total_area / 2.0;

        for _ in 0..60 {
            if high - low <= 1e-6 {
                break;
            }

            let mid = low + (high - low) / 2.0;
            if Self::area_below(&squares, mid) < half_area {
                low = mid;
            } else {
                high = mid;
            }
        }

        high
    }

    fn area_below(squares: &[Vec<i32>], y_line: f64) -> f64 {
        let mut area = 0.0_f64;

        for sq in squares {
            let y = sq[1] as f64;
            let side = sq[2] as f64;
            if y + side <= y_line {
                area += side * side;
            } else if y < y_line {
                area += side * (y_line - y);
            }
        }

        area
    }
}
```

## Dry Run

**Input:** `squares = [[0, 0, 2], [1, 1, 1]]`. Initial bounds: `low = 0.0`, `high = 2.0`, `totalArea = 5.0`, `halfArea = 2.5`.

```
iter 1: low=0.00000  high=2.00000  mid=1.00000  areaBelow=2.00000 < 2.5 -> low=1.00000
iter 2: low=1.00000  high=2.00000  mid=1.50000  areaBelow=3.50000 >=2.5 -> high=1.50000
iter 3: low=1.00000  high=1.50000  mid=1.25000  areaBelow=2.75000 >=2.5 -> high=1.25000
iter 4: low=1.00000  high=1.25000  mid=1.12500  areaBelow=2.37500 < 2.5 -> low=1.12500
iter 5: low=1.12500  high=1.25000  mid=1.18750  areaBelow=2.56250 >=2.5 -> high=1.18750
iter 6: low=1.12500  high=1.18750  mid=1.15625  areaBelow=2.46875 < 2.5 -> low=1.15625
...
iter 21: low=1.166666 high=1.166667 (high - low <= 1e-6) -> return 1.16667
```

## Complexity

**Time.** Let $R = \max_i (y_i + l_i) - \min_i y_i \le 2 \times 10^9$ be the vertical span of all squares, and let $\varepsilon = 10^{-6}$ be the stopping tolerance. Each bisection halves the interval width, requiring at most $\lceil \log_2(R / \varepsilon) \rceil \approx 51$ iterations. Every iteration scans all $n$ squares in $O(n)$ time:

$$
T(n) = O\!\left(n \log \frac{R}{\varepsilon}\right)
$$

**Space.** $O(1)$ auxiliary space, since only scalar floating-point accumulators are maintained without copying or sorting the input squares.

## Variants and Follow-Ups

- **Separate Squares II (Union Area):** Overlapping regions are counted only once instead of per square. Because $x$-intervals now interact, a simple per-square formula fails; solving it requires a vertical sweep line combined with a segment tree over compressed $x$-coordinates in $O(n \log n)$ time.
- **Weighted Axis-Aligned Rectangles:** Replacing squares with rectangles $[x_i, y_i, w_i, h_i]$ and non-negative density weights $\rho_i$ preserves continuity and monotonicity; the inner helper scales each term by $\rho_i w_i$.
- **Exact Rational Output:** When an exact fraction $p / q$ is required rather than a floating-point approximation, the $O(n \log n)$ vertical sweep-line approach locates the critical horizontal strip and computes $h^{\star} = y_k + (A_{\text{total}} / 2 - A_k) / W_k$ in exact integer arithmetic.
