# 14.3 K Closest Points To Origin

> **Source:** [`src/main/kotlin/quicksort/KClosestPointsToOrigin.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/quicksort/KClosestPointsToOrigin.kt)
> **Pattern:** quickselect on distance · **Core page**

## The Problem

Given an array `points` of length `n` where `points[i] = [x_i, y_i]` represents a point on the 2-D Cartesian plane, and an integer `k`, return the `k` points closest to the origin `(0, 0)`. Distance to the origin is measured by the Euclidean metric $\sqrt{x_i^2 + y_i^2}$. The returned `k` points may appear in any order, and the set of `k` closest points is guaranteed to be unique.

- Constraints: $1 \le k \le n \le 10^4$; $-10^4 \le x_i, y_i \le 10^4$.

## Examples

```
Input:  points = [[1, 3], [-2, 2]], k = 1
Output: [[-2, 2]]
Explanation: The Euclidean distance from [1, 3] to (0, 0) is sqrt(1^2 + 3^2) = sqrt(10) ≈ 3.162.
             The Euclidean distance from [-2, 2] to (0, 0) is sqrt((-2)^2 + 2^2) = sqrt(8) ≈ 2.828.
             Because sqrt(8) < sqrt(10), [-2, 2] is the single closest point to the origin.
```

```
Input:  points = [[3, 3], [5, -1], [-2, 4]], k = 2
Output: [[3, 3], [-2, 4]]
Explanation: Squared Euclidean distances to (0, 0) are:
               [3, 3]  -> 3^2 + 3^2 = 18     (distance sqrt(18) ≈ 4.243)
               [5, -1] -> 5^2 + (-1)^2 = 26  (distance sqrt(26) ≈ 5.099)
               [-2, 4] -> (-2)^2 + 4^2 = 20  (distance sqrt(20) ≈ 4.472)
             The two smallest distances belong to [3, 3] and [-2, 4], returned in any order.
```

<figure>
<img src="../figures/ch14_k_closest_points_to_origin.svg" alt="K Closest Points To Origin diagram"/>
</figure>

## Intuition: Quickselect Keyed by Squared Distance

Consider `points = [[3, 3], [5, -1], [-2, 4]]` with `k = 2`. Their squared distances from the origin `(0, 0)` are $3^2 + 3^2 = 18$, $5^2 + (-1)^2 = 26$, and $(-2)^2 + 4^2 = 20$. Because the problem accepts the two closest points in any order, partitioning around `[5, -1]` (squared distance `26`) pushes `[3, 3]` (`18`) and `[-2, 4]` (`20`) into the first two slots `[0..1]`, identifying the answer without ever sorting `[3, 3]` relative to `[-2, 4]`.

Formally, let $n$ be the number of points, $k$ be the count of closest points requested, and $d = \sqrt{x^2 + y^2} \ge 0$ be the Euclidean distance of point $(x, y)$ from the origin. Sorting all $n$ points by distance and returning the first $k$ requires $O(n \log n)$ time, performing unnecessary ordering work inside both the top-$k$ set and the discarded $n - k$ tail. Establishing only the 0-based boundary index `k - 1` suffices.

Two invariants unlock an $O(n)$ expected-time, $O(1)$ auxiliary-space solution:
1. **Monotonicity of squaring:** Because $f(d) = d^2$ is strictly increasing for non-negative distances $d \in [0, \infty)$, comparing two points $(x_1, y_1)$ and $(x_2, y_2)$ satisfies $\sqrt{x_1^2 + y_1^2} < \sqrt{x_2^2 + y_2^2} \iff x_1^2 + y_1^2 < x_2^2 + y_2^2$. In the partition loop, evaluating exact integers $x^2 + y^2$ produces the exact same swap decisions as Euclidean distance while eliminating floating-point square roots and rounding error.
2. **Prefix partition invariant:** Applying the randomized Lomuto partition from [14.2](kth-largest-element.md) over `[start..end]` with target index `k - 1` terminates once every point in `[0..k - 1]` has squared distance $\le$ the boundary pivot and every point in `[k..n - 1]` has squared distance $\ge$ it. Each step updates either `start = pivotIndex + 1` or `end = pivotIndex - 1`, discarding the half that cannot contain index `k - 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Selecting the $k$ smallest points is equivalent to placing the $k$-th smallest point at index `k - 1` via one-sided randomized partitioning on $x^2 + y^2$. Once `pivotIndex == k - 1` (or `start == end`), the unsorted prefix `points[0..k)` is guaranteed to contain exactly the $k$ closest points.

</div>

For `points = [[3, 3], [5, -1], [-2, 4]]` (squared distances `18, 26, 20`) and `k = 2` (`target = k - 1 = 1`):

| Iteration | Active Range `[start, end]` | Pivot (`d²`) | Partitioned Points (`d²`) | `pivotIndex` | Action vs. `k - 1 = 1` |
|-----------|-----------------------------|--------------|---------------------------|--------------|------------------------|
| `1` | `[0, 2]` | `[5, -1]` (`26`) | `[3,3](18), [-2,4](20), [5,-1](26)` | `2` | `2 > 1` -> `end = 1` |
| `2` | `[0, 1]` | `[3, 3]` (`18`) | `[3,3](18), [-2,4](20), [5,-1](26)` | `0` | `0 < 1` -> `start = 1` |
| `3` | `[1, 1]` | `start == end` | Loop ends | `1` | Return `points[0..2)` |

<div class="callout warn">
<span class="label">Overflow and target-index boundary</span>

With 32-bit signed coordinates bounded by $10^4$, $x^2 + y^2 \le 2 \times 10^8$ fits safely in `Int` / `i32`. If coordinate bounds exceed $4.6 \times 10^4$, compute $x^2 + y^2$ in 64-bit integers (`Long` / `i64`) to prevent signed overflow. Note also that the target index for the $k$ *smallest* elements is `k - 1`, whereas [14.2](kth-largest-element.md) targets `n - k` for the $k$-th *largest*.

</div>

**Comparison with heaps.** A size-$k$ max-heap ([Chapter 7](../ch07-heaps/index.md)) provides a deterministic $O(n \log k)$ worst-case bound and supports streaming inputs, whereas randomized quickselect achieves $O(n)$ expected time in place with $O(1)$ extra space.

## Approach 1: Sort by Distance and Take Prefix ($O(n \log n)$)

Sorting all points by $x^2 + y^2$ and returning the first `k` elements runs in $O(n \log n)$ time. This provides a direct baseline that quickselect improves to $O(n)$ expected time.

## Approach 2: Quickselect on Squared Distance (Optimal)

```kotlin
import kotlin.random.Random

class KClosestPointsToOrigin {
    /**
     * @param points points[i] = [x, y]
     * @param k      how many closest to return
     * @return       the k closest points to the origin (any order)
     */
    fun kClosest(points: Array<IntArray>, K: Int): Array<IntArray> {
        var (start, end) = Pair(0, points.size - 1)

        // Partition until the k-th point is in its final position
        while (start < end) {
            val pivotIndex = quickSort(points, start, end)
            when {
                pivotIndex < K - 1 -> start = pivotIndex + 1     // answer to the right
                pivotIndex > K - 1 -> end = pivotIndex - 1       // answer to the left
                else -> break                                    // k-th is final
            }
        }
        return points.copyOfRange(0, K)                          // the k closest
    }

    private fun quickSort(points: Array<IntArray>, start: Int, end: Int): Int {
        var partitionIndex = start
        val randomIndex = Random.nextInt(start, end + 1)
        swap(points, end, randomIndex)                           // random pivot to the end

        val pivotDistance = calculateDistance(points[end])

        for (i in start until end) {
            if (calculateDistance(points[i]) <= pivotDistance) {
                swap(points, i, partitionIndex++)
            }
        }
        swap(points, partitionIndex, end)
        return partitionIndex
    }

    private fun swap(points: Array<IntArray>, i: Int, j: Int) {
        points[j] = points[i].also { points[i] = points[j] }
    }

    private fun calculateDistance(point: IntArray): Int {
        return point[0] * point[0] + point[1] * point[1]         // squared: no sqrt needed
    }
}
```

```java
import java.util.*;

public class KClosestPointsToOrigin {
    /**
     * @param points points[i] = [x, y]
     * @param k      how many closest to return
     * @return       the k closest points to the origin (any order)
     */
    public int[][] kClosest(int[][] points, int k) {
        int start = 0, end = points.length - 1;

        while (start < end) {
            int pivotIndex = partition(points, start, end);
            if (pivotIndex < k - 1) start = pivotIndex + 1;
            else if (pivotIndex > k - 1) end = pivotIndex - 1;
            else break;
        }

        return Arrays.copyOf(points, k);                         // the k closest
    }

    private int partition(int[][] points, int start, int end) {
        int pivotIdx = start + new Random().nextInt(end - start + 1);
        swap(points, pivotIdx, end);                             // random pivot to the end
        int pivotDist = dist(points[end]);

        int i = start;

        for (int j = start; j < end; j++) {
            if (dist(points[j]) <= pivotDist) swap(points, i++, j);
        }
        swap(points, i, end);
        return i;
    }

    private int dist(int[] p) { return p[0] * p[0] + p[1] * p[1]; }   // squared: no sqrt

    private void swap(int[][] a, int i, int j) {
        int[] t = a[i]; a[i] = a[j]; a[j] = t;
    }
}
```

```cpp
#include <cstdlib>
#include <vector>

class KClosestPointsToOrigin {
    int dist(const std::vector<int>& p) { return p[0] * p[0] + p[1] * p[1]; }   // squared

    int partition(std::vector<std::vector<int>>& pts, int start, int end) {
        int pivotIdx = start + std::rand() % (end - start + 1);   // random pivot
        std::swap(pts[pivotIdx], pts[end]);
        int pivotDist = dist(pts[end]);

        int i = start;

        for (int j = start; j < end; j++) {
            if (dist(pts[j]) <= pivotDist) std::swap(pts[i++], pts[j]);
        }
        std::swap(pts[i], pts[end]);
        return i;
    }

public:
    /**
     * @param points points[i] = [x, y]
     * @param k      how many closest to return
     * @return       the k closest points to the origin (any order)
     */
    std::vector<std::vector<int>> kClosest(std::vector<std::vector<int>>& points, int k) {
        int start = 0, end = points.size() - 1;

        while (start < end) {
            int pivotIndex = partition(points, start, end);
            if (pivotIndex < k - 1) start = pivotIndex + 1;
            else if (pivotIndex > k - 1) end = pivotIndex - 1;
            else break;
        }

        return std::vector<std::vector<int>>(points.begin(), points.begin() + k);
    }
};
```

```python
import random

def k_closest(points: list[list[int]], k: int) -> list[list[int]]:
    """
    @param points: points[i] = [x, y]
    @param k:      how many closest to return
    @return:       the k closest points to the origin (any order)
    """
    def dist(p):
        return p[0] * p[0] + p[1] * p[1]        # squared: no sqrt needed

    def partition(start: int, end: int) -> int:
        pivot_idx = random.randint(start, end)   # random pivot
        points[pivot_idx], points[end] = points[end], points[pivot_idx]
        pivot_dist = dist(points[end])

        i = start

        for j in range(start, end):
            if dist(points[j]) <= pivot_dist:
                points[i], points[j] = points[j], points[i]
                i += 1
        points[i], points[end] = points[end], points[i]
        return i

    start, end = 0, len(points) - 1

    while start < end:
        pivot_index = partition(start, end)
        if pivot_index < k - 1:
            start = pivot_index + 1
        elif pivot_index > k - 1:
            end = pivot_index - 1
        else:
            break

    return points[:k]
```

```rust
use rand::Rng;
use std::cmp::Ordering;

impl Solution {
    /// @param points points[i] = [x, y]
    /// @param k      how many closest to return
    /// @return       the k closest points to the origin (any order)
    pub fn k_closest(mut points: Vec<Vec<i32>>, k: i32) -> Vec<Vec<i32>> {
        let dist = |p: &[i32]| p[0] * p[0] + p[1] * p[1];

        let partition = |pts: &mut [Vec<i32>], start: usize, end: usize| -> usize {
            let pivot_idx = rand::thread_rng().gen_range(start..=end);
            pts.swap(pivot_idx, end);
            let pivot_dist = dist(&pts[end]);

            let mut i = start;

            for j in start..end {
                if dist(&pts[j]) <= pivot_dist {
                    pts.swap(i, j);
                    i += 1;
                }
            }
            pts.swap(i, end);
            i
        };

        let k = k as usize;
        let (mut start, mut end) = (0, points.len() - 1);

        while start < end {
            let pivot_index = partition(&mut points, start, end);
            match pivot_index.cmp(&(k - 1)) {
                Ordering::Less => start = pivot_index + 1,
                Ordering::Greater => end = pivot_index - 1,
                Ordering::Equal => break,
            }
        }
        points.truncate(k);
        points
    }
}
```

## Dry Run

**Input:** `points = [[3,3],[5,-1],[-2,4]]`, `k = 2`.

```
distances: [3,3]->18, [5,-1]->26, [-2,4]->20.  target index = k-1 = 1.

partition(0,2): random pivot [5,-1] (26):
  [3,3] 18 <= 26 -> left region.  [-2,4] 20 <= 26 -> left region.
  -> [[3,3],[-2,4],[5,-1]], pivotIndex = 2 > target 1 -> end = 1
partition(0,1): subarray [[3,3],[-2,4]]; random pivot [3,3] (18):
  [-2,4] 20 <= 18? NO -> stays to the right of the pivot.
  -> [[3,3],[-2,4],[5,-1]], pivotIndex = 0 < target 1 -> start = 1
  (start=1, end=1: loop ends)

return points[0..2) = [[3,3],[-2,4]] ✓
```

In the second partition, `[-2, 4]` (squared distance 20) is greater than the pivot `[3, 3]` (squared distance 18), so it remains to the right of the pivot at index 1. When `start == end == 1`, the partition invariant guarantees that every point in `[0, k)` has squared distance less than or equal to every point in `[k, n)`.

## Complexity

**Time.** Expected one-sided partitions over $n$ points:

$$
T(n) = O(n) \text{ average}, \quad O(n^2) \text{ worst}
$$

**Space.** In-place partitioning:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Kth Largest Element** ([14.2](kth-largest-element.md)): Uses the same quickselect loop with scalar values and target index `n - k`.
- **Max-Heap Selection:** Maintaining a max-heap of size $k$ keyed by squared distance guarantees $O(n \log k)$ worst-case time and supports streaming inputs.
- **Full Sort Baseline:** Sorting by distance and slicing the first $k$ elements runs in $O(n \log n)$ time.
- **Integer Overflow Consideration:** For coordinates exceeding $\approx 4.6 \times 10^4$, $x^2 + y^2$ exceeds 32-bit signed integer capacity and should be computed in 64-bit integers (`long` / `i64`).
