# 2.27 Minimum Number Of Taps To Water The Garden

> **Source:** [`src/main/kotlin/array/greedy/MinimumNumberOfTapsToWaterGarden.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/MinimumNumberOfTapsToWaterGarden.kt)
> **Pattern:** interval covering via jump-game greedy · **Core page**

## The Problem

A one-dimensional garden spans the closed interval $[0, n]$ on the real line, with $n + 1$ taps positioned at integer coordinates $0, 1, \dots, n$. Given an integer array `ranges` of length $n + 1$, opening the tap at coordinate $i$ waters the closed subinterval $[i - \text{ranges}[i],\, i + \text{ranges}[i]]$. The objective is to determine the minimum number of taps that must be opened to water the entire garden $[0, n]$, or to return $-1$ if complete coverage is impossible.

- Constraints: $1 \le n \le 10^4$, $\text{ranges.length} = n + 1$, and $0 \le \text{ranges}[i] \le 100$.

## Examples

```
Example 1
Input:  n = 5, ranges = [3, 4, 1, 1, 0, 0]
Output: 1
Explanation:
  Opening tap 1 (coordinate 1, radius 4) covers [1 - 4, 1 + 4] = [-3, 5],
  which spans the entire garden [0, 5] using 1 tap.

Example 2
Input:  n = 3, ranges = [0, 0, 0, 0]
Output: -1
Explanation:
  Every tap has radius 0, watering only isolated points [0, 0], [1, 1],
  [2, 2], and [3, 3]. None of the open intervals (0, 1), (1, 2), or (2, 3)
  is covered, so the function returns -1.
```

<figure>
<img src="../figures/ch02_minimum_number_of_taps.svg" alt="Minimum Number Of Taps To Water The Garden diagram"/>
</figure>

## Intuition: Interval Covering via the Jump-Game Frontier

Consider the first example, `n = 5` and `ranges = [3, 4, 1, 1, 0, 0]`. Tap `0` (with range `3`) waters `[-3, 3]`, which clamps to `[0, 3]` inside the garden `[0, 5]`. Tap `1` (with range `4`) waters `[-3, 5]`, which clamps to `[0, 5]`. Both taps begin watering at coordinate `0`, so tap `1` completely dominates tap `0` and covers the entire garden `[0, 5]` on its own, yielding `1` tap. In contrast, for the second example `n = 3` and `ranges = [0, 0, 0, 0]`, every tap `i` covers only its single point `[i, i]`, leaving the open unit interval `(0, 1)` dry and forcing `-1`.

Formally, for a garden spanning $[0, n]$ with tap index $i \in \{0, 1, \dots, n\}$, each tap $i$ induces a clamped coverage interval $[\ell_i, r_i]$, where $\ell_i = \max(0, i - \text{ranges}[i])$ is its leftmost covered garden coordinate and $r_i = \min(n, i + \text{ranges}[i])$ is its rightmost covered garden coordinate. Because every interval beginning at the same left endpoint $\ell \in \{0, 1, \dots, n\}$ is completely dominated by the interval with the largest right endpoint, the entire collection of taps collapses into a single reach table `maxReach`, where `maxReach[l]` stores the maximum right endpoint $r$ achievable by any tap whose clamped left boundary is $\ell$.

Once transformed into `maxReach`, selecting the minimum number of intervals covering $[0, n]$ reduces directly to the breadth-first frontier sweep of [Jump Game II](../ch11-greedy/jump-game-ii.md):

```kotlin
val maxReach = IntArray(n + 1) { it }
for (i in 0..n) {
    val left = maxOf(0, i - ranges[i])
    val right = minOf(n, i + ranges[i])
    maxReach[left] = maxOf(maxReach[left], right)
}

var taps = 0
var currEnd = 0
var farthest = 0

for (i in 0 until n) {
    farthest = maxOf(farthest, maxReach[i])
    if (i == currEnd) {            // reached this frontier's end: must take a tap
        taps++
        currEnd = farthest
        if (currEnd >= n) return taps
        if (currEnd <= i) return -1   // stuck: a gap
    }
}
return -1
```

**Optimality via Exchange Argument.** During the left-to-right scan over coordinates $i \in \{0, 1, \dots, n - 1\}$, let `currEnd` denote the rightmost coordinate reachable using the currently committed `taps` intervals, and let `farthest` track $\max_{0 \le k \le i} \text{maxReach}[k]$ across all candidate starting coordinates $k$ up to $i$ as the sweep advances to `currEnd`. Whenever the scan reaches the frontier boundary $i = \text{currEnd}$, at least one additional tap starting at or before `currEnd` must be chosen to extend coverage beyond `currEnd`. By a standard greedy exchange argument, selecting the tap that attains `farthest` dominates every alternative choice: any optimal solution that selects a tap reaching some smaller right endpoint $r < \text{farthest}$ can substitute the tap reaching `farthest` without reducing covered coordinates or increasing the tap count. If `farthest <= i` at the boundary, no tap bridges past coordinate $i$, which certifies an unbridgeable dry gap and yields $-1$.

**Dominance Compression into `maxReach`.** Sorting intervals by left endpoint would require $O(n \log n)$ time. Because all clamped left endpoints $\ell_i$ lie in the bounded integer domain $\{0, 1, \dots, n\}$, bucket-collapsing intervals by $\ell_i$ and retaining only the largest right endpoint $\max r_i$ preserves optimality while reducing preprocessing to $O(n)$.

## Approach 1: Dynamic Programming over Coordinates ($O(n^2)$)

A dynamic programming formulation defines $\text{dp}[x]$ (for coordinate $0 \le x \le n$) as the minimum number of taps required to water the prefix $[0, x]$, initialized with $\text{dp}[0] = 0$ and $\text{dp}[x] = \infty$ for $x > 0$. For each tap $i$ with clamped interval $[\ell_i, r_i]$, every coordinate $x \in [\ell_i + 1, r_i]$ can be updated via $\text{dp}[x] = \min(\text{dp}[x], \text{dp}[\ell_i] + 1)$, which tests whether opening tap $i$ on top of an optimal cover of $[0, \ell_i]$ improves the tap count for $[0, x]$. Although straightforward, updating all coordinates inside each tap's span incurs $O(n \cdot R)$ time, where $R = \max_i \text{ranges}[i]$ denotes the maximum tap range, or $O(n^2)$ in the general unbounded-range setting.

## Approach 2: Frontier Greedy Sweep (Optimal)

```kotlin
class MinimumNumberOfTapsToWaterGarden {
    /**
     * @param n      garden length
     * @param ranges tap ranges
     * @return       min taps, or -1
     */
    fun minTaps(n: Int, ranges: IntArray): Int {
        val maxReach = IntArray(n + 1) { it }

        for (i in 0..n) {
            val left = maxOf(0, i - ranges[i])
            val right = minOf(n, i + ranges[i])
            maxReach[left] = maxOf(maxReach[left], right)
        }

        var taps = 0
        var currEnd = 0
        var farthest = 0

        for (i in 0 until n) {
            farthest = maxOf(farthest, maxReach[i])

            if (i == currEnd) {
                taps++
                currEnd = farthest
                if (currEnd >= n) return taps
                if (currEnd <= i) return -1
            }
        }
        return -1
    }
}
```

```java
public class MinimumNumberOfTapsToWaterGarden {
    /**
     * @param n      garden length
     * @param ranges tap ranges
     * @return       min taps, or -1
     */
    public int minTaps(int n, int[] ranges) {
        int[] maxReach = new int[n + 1];

        for (int i = 0; i <= n; i++) {
            int left = Math.max(0, i - ranges[i]);
            int right = Math.min(n, i + ranges[i]);
            maxReach[left] = Math.max(maxReach[left], right);
        }

        int taps = 0, currEnd = 0, farthest = 0;

        for (int i = 0; i < n; i++) {
            farthest = Math.max(farthest, maxReach[i]);

            if (i == currEnd) {
                taps++;
                currEnd = farthest;
                if (currEnd >= n) return taps;
                if (currEnd <= i) return -1;
            }
        }

        return -1;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MinimumNumberOfTapsToWaterGarden {
public:
    /**
     * @param n      garden length
     * @param ranges tap ranges
     * @return       min taps, or -1
     */
    int minTaps(int n, std::vector<int>& ranges) {
        std::vector<int> maxReach(n + 1);

        for (int i = 0; i <= n; i++) {
            int left = std::max(0, i - ranges[i]);
            int right = std::min(n, i + ranges[i]);
            maxReach[left] = std::max(maxReach[left], right);
        }

        int taps = 0, currEnd = 0, farthest = 0;

        for (int i = 0; i < n; i++) {
            farthest = std::max(farthest, maxReach[i]);

            if (i == currEnd) {
                taps++;
                currEnd = farthest;
                if (currEnd >= n) return taps;
                if (currEnd <= i) return -1;
            }
        }

        return -1;
    }
};
```

```python
def min_taps(n: int, ranges: list[int]) -> int:
    """
    @param n:      garden length
    @param ranges: tap ranges
    @return:       min taps, or -1
    """
    max_reach = [0] * (n + 1)

    for i, r in enumerate(ranges):
        left = max(0, i - r)
        right = min(n, i + r)
        max_reach[left] = max(max_reach[left], right)

    taps = curr_end = farthest = 0

    for i in range(n):
        farthest = max(farthest, max_reach[i])

        if i == curr_end:
            taps += 1
            curr_end = farthest
            if curr_end >= n:
                return taps
            if curr_end <= i:
                return -1

    return -1
```

```rust
impl Solution {
    /// @param n      garden length
    /// @param ranges tap ranges
    /// @return       min taps, or -1
    pub fn min_taps(n: i32, ranges: Vec<i32>) -> i32 {
        let n = n as usize;
        let mut max_reach = vec![0usize; n + 1];

        for i in 0..=n {
            let left = i.saturating_sub(ranges[i] as usize);
            let right = (i + ranges[i] as usize).min(n);
            max_reach[left] = max_reach[left].max(right);
        }

        let (mut taps, mut curr_end, mut farthest) = (0, 0, 0);

        for i in 0..n {
            farthest = farthest.max(max_reach[i]);

            if i == curr_end {
                taps += 1;
                curr_end = farthest;
                if curr_end >= n { return taps; }
                if curr_end <= i { return -1; }
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `n = 5, ranges = [3, 4, 1, 1, 0, 0]`.

```
Clamped intervals and maxReach updates:
  tap 0: [0, 3] -> maxReach[0] = 3
  tap 1: [0, 5] -> maxReach[0] = 5
  tap 2: [1, 3] -> maxReach[1] = 3
  tap 3: [2, 4] -> maxReach[2] = 4
  tap 4: [4, 4] -> maxReach[4] = 4
  tap 5: [5, 5] -> maxReach[5] = 5
Resulting array: maxReach = [5, 3, 4, 3, 4, 5]

Frontier sweep:
  i = 0: farthest = max(0, 5) = 5.
         i == currEnd (0) -> taps = 1, currEnd = 5 >= n -> return 1.
```

A single tap (tap 1, with range 4) covers the entire interval $[0, 5]$, and the frontier sweep terminates on the first iteration. For the degenerate input `n = 3, ranges = [0, 0, 0, 0]`, every tap covers only its own point, yielding `maxReach = [0, 1, 2, 3]`. At $i = 0$, `farthest` remains $0$, so after incrementing `taps` to $1$ and setting `currEnd = 0`, the condition `currEnd <= i` holds and the algorithm returns $-1$, proving that no tap can cover the open unit interval $(0, 1)$.

## Complexity

Let $n$ denote the length of the garden $[0, n]$ (with $n + 1$ taps).

**Time.** Constructing `maxReach` requires one linear pass over the $n + 1$ taps, and the frontier sweep requires at most $n$ iterations:

$$
T(n) = O(n)
$$

Each tap updates one bucket of `maxReach` in $O(1)$ time, and each coordinate $i$ in the sweep performs constant-time updates to `farthest`, `currEnd`, and `taps`.

**Space.** Storing the `maxReach` array of length $n + 1$ requires linear auxiliary memory:

$$
S(n) = O(n)
$$

The algorithm allocates only the single integer array `maxReach` of size $n + 1$ plus three scalar loop variables.

## Variants and Follow-Ups

- **Jump Game II ([11.2](../ch11-greedy/jump-game-ii.md)):** Shares the identical frontier-expansion greedy engine, where each index specifies a maximum jump distance rather than a clamped interval endpoint.
- **Video Stitching (`array/greedy/VideoStitching.kt`):** Applies the same interval-covering reduction to select the minimum number of overlapping video clips spanning $[0, T]$.
- **Follow-Up Analysis on Left-Endpoint Dominance:** Collapsing all taps sharing the same clamped left endpoint $\ell$ to a single maximum right endpoint $r^{\star}$ is lossless because any interval $[\ell, r]$ with $r \le r^{\star}$ is a subset of $[\ell, r^{\star}]$. Replacing $[\ell, r]$ with $[\ell, r^{\star}]$ in any valid cover preserves coverage of $[0, n]$ without increasing cardinality.
