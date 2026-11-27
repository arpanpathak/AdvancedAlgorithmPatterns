# 3.23 Find The Highest Altitude

> **Source:** [`src/main/kotlin/array/prefixsum/FIndTheHighestAltitute.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/FIndTheHighestAltitute.kt)
> **Pattern:** running prefix max · **Core page**

## The Problem

A cyclist begins a route at altitude $0$ and traverses $n$ consecutive segments, where `gain[i]` denotes the net elevation change between point $i$ and point $i + 1$. Return the highest altitude reached at any point along the route.

- Constraints: $1 \le n \le 100$; gains fit in 32-bit signed `Int`.

## Examples

```
Example 1
Input:  gain = [-5, 1, 5, 0, -7]
Output: 1
Explanation: Starting at altitude 0, adding each gain in order produces the altitude
  sequence [0, -5, -4, 1, 1, -6]. The maximum altitude reached is 1.

Example 2
Input:  gain = [-4, -3, -2, -1, 4, 3, 2]
Output: 0
Explanation: Starting at altitude 0, cumulative altitudes are
  [0, -4, -7, -9, -10, -6, -3, -1]. Because the route begins at 0 and never climbs
  above it, the highest altitude is 0.
```

<figure>
<img src="../figures/ch03_find_the_highest_altitude.svg" alt="Find The Highest Altitude diagram"/>
</figure>

## Intuition: Tracking the Running Prefix Maximum

Picture an altimeter initialized to `0` at the start of the ride. On the example `gain = [-5, 1, 5, 0, -7]`, adding each segment's elevation change to the current reading produces the sequence of heights `0 -> -5 -> -4 -> 1 -> 1 -> -6`, whose peak is `1`. On `gain = [-4, -3, -2, -1, 4, 3, 2]`, the altimeter descends through `-4, -7, -9, -10` and climbs back only to `-1`, so the highest elevation reached remains the starting height `0`.

Formally, for a route with $n$ segments indexed by $i \in \{0, \dots, n - 1\}$, let $a_i$ denote the cyclist's altitude at point $i$, starting from $a_0 = 0$. The altitude at point $i + 1$ obeys the recurrence $a_{i+1} = a_i + \text{gain}[i]$, which unrolls over summation index $k$ into the prefix sum $a_{i+1} = \sum_{k=0}^{i} \text{gain}[k]$. A baseline solution recomputes each prefix sum from index `0` to `i` in $O(n^2)$ time, or materializes an explicit altitude array of length $n + 1$ in $O(n)$ time and $O(n)$ auxiliary space before scanning for its maximum.

Because $a_{i+1}$ depends only on the immediately preceding altitude $a_i$ and the current elevation change `gain[i]`, storing the full array of intermediate altitudes is unnecessary. On each iteration, the algorithm overwrites the scalar `currentAltitude` ($a_i$) by adding `gain[i]` to form $a_{i+1}$ and immediately updates the second scalar `highestAltitude` ($\max_{0 \le k \le i} a_k$) via `maxOf(currentAltitude, highestAltitude)`, preserving the exact prefix-maximum invariant in a single pass with $O(1)$ auxiliary space.

<div class="callout keyidea">
<span class="label">Key idea</span> The elevation at point $i + 1$ is the running prefix sum $a_{i+1} = a_i + \text{gain}[i]$. Tracking the running sum alongside its running maximum folds prefix reconstruction and maximum selection into one $O(n)$-time, $O(1)$-space pass.
</div>

```kotlin
var (currentAltitude, highestAltitude) = Pair(0, 0)

for (i in 0 until gain.size) {
    currentAltitude += gain[i]
    highestAltitude = maxOf(currentAltitude, highestAltitude)
}
return highestAltitude
```

<div class="callout warn">
<span class="label">Boundary Condition</span> Both <code>currentAltitude</code> and <code>highestAltitude</code> must be initialized to <code>0</code> rather than <code>Int.MIN_VALUE</code> or <code>gain[0]</code>. The starting point $a_0 = 0$ is itself a visited point on the route. When every prefix sum is negative (as in <code>gain = [-4, -3, -2, -1, 4, 3, 2]</code>, whose altitudes are <code>0, -4, -7, -9, -10, -6, -3, -1</code>), the true maximum altitude is <code>0</code>.
</div>

Tracing `gain = [-5, 1, 5, 0, -7]` shows the evolution of both scalar accumulators from the initial point $a_0 = 0$:

| Step | Segment `i` | `gain[i]` | `currentAltitude` ($a_{i+1}$) | `highestAltitude` |
|---|---|---|---|---|
| Init | | | `0` | `0` |
| 1 | `0` | `-5` | `-5` | `0` |
| 2 | `1` | `+1` | `-4` | `0` |
| 3 | `2` | `+5` | `1` | `1` |
| 4 | `3` | `0` | `1` | `1` |
| 5 | `4` | `-7` | `-6` | `1` |

## Approach 1: Materialized Prefix Array ($O(n)$ Auxiliary Space)

Constructing an array of all $n + 1$ prefix altitudes starting from $0$ and then scanning for its maximum value solves the problem in $O(n)$ time, but requires $O(n)$ auxiliary memory that is unnecessary when the maximum can be updated incrementally.

## Approach 2: Running Prefix Maximum (Reference Implementation, Optimal)

```kotlin
class FIndTheHighestAltitute {
    /**
     * @param gain altitude changes
     * @return     highest altitude reached
     */
    fun largestAltitude(gain: IntArray): Int {
        var (currentAltitude, highestAltitude) = Pair(0, 0)

        for (i in 0 until gain.size) {
            currentAltitude += gain[i]
            highestAltitude = maxOf(currentAltitude, highestAltitude)
        }
        return highestAltitude
    }
}
```

```java
public class FindTheHighestAltitude {
    /**
     * @param gain altitude changes
     * @return     highest altitude reached
     */
    public int largestAltitude(int[] gain) {
        int current = 0, highest = 0;

        for (int g : gain) {
            current += g;
            highest = Math.max(highest, current);
        }

        return highest;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class FindTheHighestAltitude {
public:
    /**
     * @param gain altitude changes
     * @return     highest altitude reached
     */
    int largestAltitude(std::vector<int>& gain) {
        int current = 0, highest = 0;

        for (int g : gain) {
            current += g;
            highest = std::max(highest, current);
        }

        return highest;
    }
};
```

```python
def largest_altitude(gain: list[int]) -> int:
    """
    @param gain: altitude changes
    @return:     highest altitude reached
    """
    current = highest = 0

    for g in gain:
        current += g
        highest = max(highest, current)

    return highest
```

```rust
impl Solution {
    /// @param gain altitude changes
    /// @return     highest altitude reached
    pub fn largest_altitude(gain: Vec<i32>) -> i32 {
        let (mut current, mut highest) = (0, 0);

        for g in gain {
            current += g;
            highest = highest.max(current);
        }

        highest
    }
}
```

## Detailed Code Analysis

```kotlin
var (currentAltitude, highestAltitude) = Pair(0, 0)
for (i in 0 until gain.size) {
    currentAltitude += gain[i]
    highestAltitude = maxOf(currentAltitude, highestAltitude)
}
return highestAltitude
```

Determining the highest point on the route requires retaining only two scalar state variables rather than the entire elevation profile: the current elevation and the maximum elevation recorded across all visited points.

The variable `currentAltitude` maintains the running prefix sum. Starting at `0`, each iteration adds `gain[i]` so that after index `i`, `currentAltitude` equals $\sum_{k=0}^{i} \text{gain}[k]$. For `gain = [-5,1,5,0,-7]`, this accumulator evolves through the sequence `0, -5, -4, 1, 1, -6`.

The variable `highestAltitude` acts as an incremental optimum tracker, updating via `maxOf(currentAltitude, highestAltitude)` after each step. This dual-accumulator structure mirrors the running-aggregate pattern of Kadane's algorithm: one scalar tracks the current prefix state while a second scalar preserves the global best seen up to the current index. Initializing `highestAltitude` to `0` encodes the baseline starting elevation so that routes remaining below sea level (such as `[-4,-3,-2,-1,4,3,2]`) report `0` rather than a negative value. Because each altitude is needed at most once for comparison against the running maximum, maintaining two scalars achieves the exact same result as a materialized prefix array while reducing auxiliary space from $O(n)$ to $O(1)$.

For `gain = [-5,1,5,0,-7]`, the visited altitudes are `0, -5, -4, 1, 1, -6`, whose peak value is `1`.

## Dry Run

**Input:** `gain = [-5,1,5,0,-7]`.

```
current=0, highest=0
-5: current=-5, highest=0
+1: current=-4, highest=0
+5: current=1,  highest=1
+0: current=1,  highest=1
-7: current=-6, highest=1

Output: 1   (altitudes: 0,-5,-4,1,1,-6; peak is 1)
```

## Complexity

**Time.** The algorithm inspects each elevation gain exactly once in a single linear pass:

$$
T(n) = O(n)
$$

**Space.** Only two scalar integer variables (`currentAltitude` and `highestAltitude`) are allocated:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Find Pivot Index** ([3.15](find-pivot-index.md)): applies running prefix sums to evaluate a left-right equilibrium condition in $O(1)$ space.
- **Running Sum of 1D Array**: computes the full materialized prefix-sum array directly.
- **Interview follow-up:** "Why must the initial maximum be set to `0` rather than `Int.MIN_VALUE`?" The starting altitude of `0` is a valid point on the trajectory. For `gain = [-4,-3,-2,-1,4,3,2]`, every subsequent altitude is non-positive, so the highest altitude reached is the starting elevation `0`, whereas initializing to `Int.MIN_VALUE` would return the largest negative altitude if the starting point were omitted.
