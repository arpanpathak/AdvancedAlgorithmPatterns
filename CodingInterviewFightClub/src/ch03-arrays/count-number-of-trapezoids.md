# Count Number of Trapezoids I

> **Source:** [`src/main/kotlin/math/geometry/CountNumberOfTrapizoids_I.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/geometry/CountNumberOfTrapizoids_I.kt)
> **Pattern:** combinatorial prefix-sum accumulation by y-coordinate · **Core page**

## The Problem

Given a 2D integer array `points` where `points[i] = [x_i, y_i]` represents a distinct point on the Cartesian plane, count the number of unique **horizontal trapezoids** that can be formed by choosing four distinct points from `points`.

A horizontal trapezoid is a convex quadrilateral with at least one pair of horizontal sides (parallel to the $x$-axis). Because all input points are distinct, any two points sharing the same $y$-coordinate form a non-degenerate horizontal segment, and any two such segments on **distinct** $y$-levels uniquely define one convex horizontal trapezoid. Return the count modulo $10^9 + 7$.

- Constraints: $4 \le n \le 10^5$, $-10^8 \le x_i, y_i \le 10^8$, all points are pairwise distinct.

## Examples

```
Example 1
Input:  points = [[1, 0], [2, 0], [3, 0], [2, 2], [3, 2]]
Output: 3
Explanation:
  Row y = 0 has 3 points -> C(3, 2) = 3 horizontal segments.
  Row y = 2 has 2 points -> C(2, 2) = 1 horizontal segment.
  Pairing one segment from y = 0 with one from y = 2 gives 3 * 1 = 3 trapezoids.

Example 2
Input:  points = [[0, 0], [1, 0], [0, 1], [2, 1]]
Output: 1
Explanation:
  Row y = 0 has 2 points -> C(2, 2) = 1 segment.
  Row y = 1 has 2 points -> C(2, 2) = 1 segment.
  Total: 1 * 1 = 1 horizontal trapezoid.
```

<figure>
<img src="../figures/ch03_count_number_of_trapezoids.svg" alt="Count Number of Trapezoids I diagram"/>
</figure>

## Intuition

Consider three horizontal levels: $y = 0$ has $3$ points (yielding $\binom{3}{2} = 3$ horizontal segments), $y = 2$ has $2$ points ($\binom{2}{2} = 1$ segment), and $y = 5$ has $4$ points ($\binom{4}{2} = 6$ segments). Every pair of horizontal segments taken from two *different* levels connects four non-collinear points whose convex hull has two parallel horizontal bases, forming a unique horizontal trapezoid. Thus the total number of trapezoids is the sum of pairwise products across distinct levels:

$$
3 \times 1 + 3 \times 6 + 1 \times 6 = 3 + 18 + 6 = 27
$$

Computing every pair of levels directly takes $O(k^2)$ time when there are $k$ distinct $y$-coordinates (up to $n / 2 \approx 5 \times 10^4$ levels, which would reach $2.5 \times 10^9$ pairs). Factoring the sum incrementally eliminates the quadratic loop. Let $c_1, c_2, \dots, c_k$ be the number of points on each distinct $y$-level, and let $e_r = \binom{c_r}{2} = \frac{c_r (c_r - 1)}{2}$ denote the number of horizontal segments on level $r$. As the algorithm visits level $r$ in any order, maintain the running prefix sum $P_{r - 1} = \sum_{j = 1}^{r - 1} e_j$ of all horizontal segments on previously visited levels. Level $r$ pairs each of its $e_r$ segments with every previous segment, contributing $e_r \cdot P_{r - 1}$ new trapezoids:

$$
\text{total} = \sum_{1 \le j < r \le k} e_j \cdot e_r = \sum_{r = 1}^{k} e_r \cdot \left(\sum_{j = 1}^{r - 1} e_j\right)
$$

Every unordered pair of distinct levels $\{j, r\}$ is counted exactly once, when the later level is processed, in $O(1)$ arithmetic per level.

<div class="callout keyidea">
<span class="label">Key idea</span>

Two horizontal segments on distinct <code>y</code>-levels always determine a unique horizontal trapezoid, regardless of their <code>x</code>-coordinates. Grouping points by <code>y</code>-coordinate, computing <code>comb = c * (c - 1) / 2</code> per level, and multiplying each <code>comb</code> by the running prefix sum of earlier levels evaluates the sum of all pairwise products in <code>O(n)</code> time.

</div>

The table below traces the prefix-sum accumulation on levels with counts `[3, 2, 4]`:

| Level `r` | Point count `c` | `comb = c*(c-1)/2` | `prefixSum` before | `prefixSum * comb` | `result` | `prefixSum` after |
|---|---|---|---|---|---|---|
| `1` (`y = 0`) | `3` | `3` | `0` | `0` | `0` | `3` |
| `2` (`y = 2`) | `2` | `1` | `3` | `3` | `3` | `4` |
| `3` (`y = 5`) | `4` | `6` | `4` | `24` | `27` | `10` |

<div class="callout warn">
<span class="label">Modular Reduction Before Multiplication</span>

When a single level contains up to <code>n = 10^5</code> points, <code>comb = n * (n - 1) / 2</code> can reach <code>5 * 10^9</code>, and multiplying <code>prefixSum * comb</code> without reducing <code>comb % MOD</code> first can approach <code>10^9 * 5 * 10^9 = 5 * 10^18</code> (or overflow 64-bit signed integers if <code>prefixSum</code> is unreduced). Taking <code>comb %= MOD</code> before multiplying with <code>prefixSum</code> keeps every product strictly below <code>10^{18}</code>, safely within signed 64-bit range.

</div>

## Approach 1: Baseline (All Level Pairs)

Grouping points by $y$-coordinate in a hash map and then running a double loop over all pairs of levels $(j, r)$ with $j < r$ to sum $e_j \cdot e_r \bmod (10^9 + 7)$ is straightforward, but requires $O(k^2)$ time where $k$ is the number of distinct $y$-coordinates. In the worst case where $n / 2$ horizontal lines each hold $2$ points, $k = n / 2 = 5 \times 10^4$ and the double loop executes over $1.25 \times 10^9$ iterations, exceeding standard time limits.

## Approach 2: Running Prefix-Sum Accumulation (Optimal)

```kotlin
fun countTrapezoids(points: Array<IntArray>): Int {
    val MOD = 1_000_000_007
    val yCounts = mutableMapOf<Int, Int>().apply {
        points.forEach { put(it[1], getOrDefault(it[1], 0) + 1) }
    }

    var result = 0L
    var prefixSum = 0L

    for (count in yCounts.values) {
        if (count >= 2) {
            val comb = count.toLong() * (count - 1) / 2
            result = (result + prefixSum * comb) % MOD
            prefixSum = (prefixSum + comb) % MOD
        }
    }

    return result.toInt()
}
```

```java
import java.util.HashMap;
import java.util.Map;

public class CountNumberOfTrapezoidsI {
    private static final long MOD = 1_000_000_007L;

    public int countTrapezoids(int[][] points) {
        Map<Integer, Integer> yCounts = new HashMap<>();

        for (int[] p : points) {
            yCounts.merge(p[1], 1, Integer::sum);
        }

        long result = 0L;
        long prefixSum = 0L;

        for (int count : yCounts.values()) {
            if (count >= 2) {
                long comb = ((long) count * (count - 1) / 2) % MOD;
                result = (result + prefixSum * comb) % MOD;
                prefixSum = (prefixSum + comb) % MOD;
            }
        }

        return (int) result;
    }
}
```

```cpp
#include <cstdint>
#include <unordered_map>
#include <vector>

class CountNumberOfTrapezoidsI {
public:
    int countTrapezoids(const std::vector<std::vector<int>>& points) {
        constexpr std::int64_t MOD = 1'000'000'007LL;
        std::unordered_map<int, int> yCounts;
        yCounts.reserve(points.size());

        for (const auto& p : points) {
            yCounts[p[1]]++;
        }

        std::int64_t result = 0;
        std::int64_t prefixSum = 0;

        for (const auto& [y, count] : yCounts) {
            if (count >= 2) {
                std::int64_t comb = (static_cast<std::int64_t>(count) * (count - 1) / 2) % MOD;
                result = (result + prefixSum * comb) % MOD;
                prefixSum = (prefixSum + comb) % MOD;
            }
        }

        return static_cast<int>(result);
    }
};
```

```python
from collections import Counter

def count_trapezoids(points: list[list[int]]) -> int:
    mod = 1_000_000_007
    y_counts = Counter(y for _, y in points)

    result = 0
    prefix_sum = 0

    for count in y_counts.values():
        if count >= 2:
            comb = (count * (count - 1) // 2) % mod
            result = (result + prefix_sum * comb) % mod
            prefix_sum = (prefix_sum + comb) % mod

    return result
```

```rust
use std::collections::HashMap;

impl Solution {
    pub fn count_trapezoids(points: Vec<Vec<i32>>) -> i32 {
        const MOD: i64 = 1_000_000_007;
        let mut y_counts: HashMap<i32, i64> = HashMap::with_capacity(points.len());

        for p in &points {
            *y_counts.entry(p[1]).or_insert(0) += 1;
        }

        let mut result: i64 = 0;
        let mut prefix_sum: i64 = 0;

        for &count in y_counts.values() {
            if count >= 2 {
                let comb = (count * (count - 1) / 2) % MOD;
                result = (result + prefix_sum * comb) % MOD;
                prefix_sum = (prefix_sum + comb) % MOD;
            }
        }

        result as i32
    }
}
```

## Dry Run

**Input:** `points = [[1, 0], [2, 0], [3, 0], [2, 2], [3, 2]]`.

```
group by y: yCounts = { 0 -> 3, 2 -> 2 }
init: result = 0, prefixSum = 0
level y=0 (count=3): comb = 3*2/2 = 3 -> result = 0 + 0*3 = 0, prefixSum = 3
level y=2 (count=2): comb = 2*1/2 = 1 -> result = 0 + 3*1 = 3, prefixSum = 4
return 3
```

## Complexity

**Time.** Counting points per $y$-coordinate takes $O(n)$ expected time, and iterating over the at most $n$ distinct $y$-levels performs $O(1)$ arithmetic per level:

$$
T(n) = O(n)
$$

**Space.** Storing frequencies for up to $n$ distinct $y$-coordinates requires $O(n)$ auxiliary space.

## Variants and Follow-Ups

- **Count Number of Trapezoids II (Arbitrary Parallel Slopes):** When parallel sides may have any slope (not restricted to horizontal), enumerate all $\binom{n}{2}$ point pairs, group segments by normalized slope `(dy / g, dx / g)` and line intercept, count parallel pairs across distinct lines using the same prefix-sum identity, and subtract parallelograms (grouped by midpoint) that would otherwise be double-counted for having two pairs of parallel sides.
- **Axis-Aligned Rectangles:** Requiring both horizontal *and* vertical parallel sides restricts valid pairs on level $y_2$ to share the exact same $x$-pair $(x_a, x_b)$ as level $y_1$; hashing `(x_a, x_b)` pairs across rows counts all axis-aligned rectangles.
- **Closed-Form Algebraic Equivalent:** The pairwise sum also equals $\frac{1}{2}\left(\left(\sum e_r\right)^2 - \sum e_r^2\right) \bmod M$, using the modular inverse of $2$ modulo $10^9 + 7$. The prefix-sum formulation avoids modular division altogether.
