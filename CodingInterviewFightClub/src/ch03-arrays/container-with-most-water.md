# 3.9 Container With Most Water

> **Source:** [`src/main/kotlin/array/greedy/ContainerWithMostWater.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/ContainerWithMostWater.kt)
> **Pattern:** two pointers, advance the shorter wall · **Core page**

## The Problem

Given an array `height` where `height[i]` denotes the height of a vertical line at index `i`, select two indices `a < b` that maximize the water area formed with the x-axis: `min(height[a], height[b]) * (b - a)`.

- Constraints: $2 \le n \le 10^5$; heights fit in 32-bit signed integers.

## Examples

```
Example 1
Input:  height = [1, 8, 6, 2, 5, 4, 8, 3, 7]
Output: 49
Explanation: Choosing indices a = 1 (height 8) and b = 8 (height 7) gives width
  b - a = 8 - 1 = 7 and water height min(8, 7) = 7, for an area of 7 * 7 = 49.
  No other pair produces a larger area (for example, a = 1 and b = 6 gives 8 * 5 = 40).

Example 2
Input:  height = [1, 1]
Output: 1
Explanation: The unique pair (a = 0, b = 1) has width 1 - 0 = 1 and water height
  min(1, 1) = 1, yielding area 1 * 1 = 1.
```

<figure>
<img src="../figures/ch03_container_with_most_water.svg" alt="Container With Most Water diagram"/>
</figure>

## Intuition: Advancing the Shorter Boundary

Consider `height = [1, 8, 6, 2, 5, 4, 8, 3, 7]` starting with the widest possible pair of walls: index `0` (height `1`) on the left and index `8` (height `7`) on the right. This container spans width `8 - 0 = 8`, but water spills over the shorter left wall, capping the area at `min(1, 7) * 8 = 8`. Keeping index `0` and sliding the right boundary inward shrinks the width below `8` while the water level remains capped at `1`, so every other pair using index `0` holds strictly less than `8` units of water. Discarding index `0` and advancing the left pointer to index `1` (height `8`) immediately reaches the optimal container between indices `1` and `8`, holding `min(8, 7) * (8 - 1) = 49` units.

In general, for an array `height` of length $n$, the water area formed by two vertical walls at left index $l$ and right index $r$ (with $0 \le l < r < n$) is the product of two competing factors: the horizontal width $r - l$ and the limiting vertical height $\min(\text{height}[l], \text{height}[r])$. A quadratic brute-force scan evaluates all $\binom{n}{2}$ pairs, which requires roughly $5 \times 10^9$ area computations when $n = 10^5$. To achieve linear time, the algorithm must discard entire families of suboptimal pairs at each step without missing any global optimum.

The two-pointer search begins at the widest possible interval, with left pointer `start = 0` and right pointer `end = n - 1`. Every subsequent step moves one pointer inward by one index, strictly decreasing the horizontal width `end - start`. Because the width strictly shrinks on every transition, a future container can exceed the current area only if its limiting height strictly exceeds $\min(\text{height}[\text{start}], \text{height}[\text{end}])$. Moving the taller wall inward cannot raise the minimum of the two heights while it reduces the width, so the algorithm always advances the pointer at the shorter wall.

<div class="callout keyidea">
<span class="label">Key idea</span> At any state <code>(start, end)</code> with <code>height[start] &lt;= height[end]</code>, the container formed by <code>(start, end)</code> achieves the maximum possible area among all containers whose left wall is <code>start</code> and whose right wall lies in <code>[start + 1, end]</code>. Advancing the shorter pointer permanently eliminates a fully explored boundary without discarding any optimal pair.
</div>

**Correctness by exchange argument.** Let $(a, b)$ with $0 \le a < b < n$ be an optimal pair of walls. Because `start` begins at $0 \le a$ and `end` begins at $n - 1 \ge b$, one of the two pointers must reach its optimal endpoint first. Assume without loss of generality that `start` reaches $a$ while `end` is still at some index $r > b$. If $\text{height}[a] \le \text{height}[r]$, then the container $(a, r)$ has height $\text{height}[a] \ge \min(\text{height}[a], \text{height}[b])$ and strictly greater width $r - a > b - a$, contradicting the optimality of $(a, b)$. Therefore, $\text{height}[a] > \text{height}[r]$ holds for every index $r > b$, which forces the comparison `height[start] <= height[end]` to evaluate to false and decrement `end` step by step until `end == b`. Thus the pair $(a, b)$ is guaranteed to be visited before the pointers meet, mirroring the pointer commitment invariant of [3.8](trapping-rain-water.md).

<div class="callout warn">
<span class="label">Boundary Condition</span> When <code>height[start] == height[end]</code>, advancing either pointer is sound because neither wall can form a larger container with any interior index: any interior partner has strictly smaller width and height bounded above by the shared value <code>height[start]</code>. The loop terminates strictly at <code>start == end</code> because a single vertical line encloses zero width and cannot form a valid container.
</div>

Tracing `height = [1, 8, 6, 2, 5, 4, 8, 3, 7]` demonstrates how the pointers converge while retaining taller walls:

| Step | `start` (`height[start]`) | `end` (`height[end]`) | Width (`end - start`) | Area `min * width` | `maxWater` | Pointer Update |
|---|---|---|---|---|---|---|
| 1 | `0` (`1`) | `8` (`7`) | `8` | `1 * 8 = 8` | `8` | `1 <= 7`, `start -> 1` |
| 2 | `1` (`8`) | `8` (`7`) | `7` | `7 * 7 = 49` | `49` | `8 > 7`, `end -> 7` |
| 3 | `1` (`8`) | `7` (`3`) | `6` | `3 * 6 = 18` | `49` | `8 > 3`, `end -> 6` |
| 4 | `1` (`8`) | `6` (`8`) | `5` | `8 * 5 = 40` | `49` | `8 <= 8`, `start -> 2` |
| 5 | `2` (`6`) | `6` (`8`) | `4` | `6 * 4 = 24` | `49` | `6 <= 8`, `start -> 3` |
| 6 | `3` (`2`) | `6` (`8`) | `3` | `2 * 3 = 6` | `49` | `2 <= 8`, `start -> 4` |
| 7 | `4` (`5`) | `6` (`8`) | `2` | `5 * 2 = 10` | `49` | `5 <= 8`, `start -> 5` |
| 8 | `5` (`4`) | `6` (`8`) | `1` | `4 * 1 = 4` | `49` | `4 <= 8`, `start -> 6` (stop) |

## Approach 1: All Pairs ($O(n^2)$)

Evaluating the area for every pair `(i, j)` with `i < j` is exact but requires quadratic time, which exceeds acceptable bounds for $n = 10^5$.

## Approach 2: Two Pointers (Reference Implementation, Optimal)

```kotlin
class ContainerWithMostWater {
    /**
     * @param height wall heights
     * @return      maximum water a pair of walls can hold
     */
    fun maxArea(height: IntArray): Int {
        var (start, end) = Pair(0, height.lastIndex)
        var maxWater = 0

        while (start < end) {
            maxWater = maxOf(maxWater, minOf(height[start], height[end]) * (end - start))

            if (height[start] <= height[end]) {
                start++                              // the shorter wall can't limit a better container
            } else {
                end--
            }
        }
        return maxWater
    }
}
```

```java
public class ContainerWithMostWater {
    /**
     * @param height wall heights
     * @return      maximum water a pair of walls can hold
     */
    public int maxArea(int[] height) {
        int start = 0, end = height.length - 1, best = 0;

        while (start < end) {
            best = Math.max(best, Math.min(height[start], height[end]) * (end - start));

            if (height[start] <= height[end]) start++;   // move the shorter wall
            else end--;
        }

        return best;
    }
}
```

```cpp
#include <vector>

class ContainerWithMostWater {
public:
    /**
     * @param height wall heights
     * @return      maximum water a pair of walls can hold
     */
    int maxArea(std::vector<int>& height) {
        int start = 0, end = height.size() - 1, best = 0;

        while (start < end) {
            best = std::max(best, std::min(height[start], height[end]) * (end - start));

            if (height[start] <= height[end]) start++;   // move the shorter wall
            else end--;
        }

        return best;
    }
};
```

```python
def max_area(height: list[int]) -> int:
    """
    @param height: wall heights
    @return:       maximum water a pair of walls can hold
    """
    start, end = 0, len(height) - 1
    best = 0

    while start < end:
        best = max(best, min(height[start], height[end]) * (end - start))

        if height[start] <= height[end]:
            start += 1                         # move the shorter wall
        else:
            end -= 1

    return best
```

```rust
impl Solution {
    /// @param height wall heights
    /// @return      maximum water a pair of walls can hold
    pub fn max_area(height: Vec<i32>) -> i32 {
        let (mut start, mut end) = (0usize, height.len() - 1);
        let mut best = 0;

        while start < end {
            best = best.max(height[start].min(height[end]) * (end - start) as i32);

            if height[start] <= height[end] {
                start += 1;
            } else {
                end -= 1;
            }
        }

        best
    }
}
```

## Dry Run

**Input:** `height = [1,8,6,2,5,4,8,3,7]`.

```
l=0 h=1, r=8 h=7: area = 1*8 = 8.   best=8.   1<=7 -> l=1
l=1 h=8, r=8 h=7: area = 7*7 = 49.  best=49.  8<=7? no -> r=7
l=1 h=8, r=7 h=3: area = 3*6 = 18.            r=6
l=1 h=8, r=6 h=8: area = 8*5 = 40.            8<=8 -> l=2
l=2 h=6, r=6 h=8: area = 6*4 = 24.            l=3
l=3 h=2, r=6 h=8: area = 2*3 = 6.             l=4
l=4 h=5, r=6 h=8: area = 5*2 = 10.            l=5
l=5 h=4, r=6 h=8: area = 4*1 = 4.             l=6
loop ends (l == r).

Output: 49   (the walls at indices 1 and 8)
```

At `l = 1, r = 8` (area 49), the left wall (`height[1] = 8`) remains stationary because it is taller than the right wall (`height[8] = 7`). Every subsequent container is narrower, and none achieves a sufficient height to exceed 49.

## Complexity

**Time.** Each iteration advances one pointer by one position:

$$
T(n) = O(n)
$$

**Space.** Constant auxiliary variables:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Trapping Rain Water** ([3.8](trapping-rain-water.md)): accumulates water per cell using an analogous two-pointer invariant.
- **Largest Rectangle in Histogram** ([8.5](../ch08-stacks/largest-rectangle-in-histogram.md)): maximizes contiguous rectangle area across all intermediate bars, replacing two pointers with a monotonic stack.
- **Interview follow-up:** "Why can the shorter wall be discarded permanently?" Any container formed between that shorter wall and an interior index has smaller width and height capped by the same shorter wall, making it strictly suboptimal compared to the current pair. By induction, the optimal pair `(a, b)` is never skipped.
