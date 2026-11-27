# 3.8 Trapping Rain Water

> **Source:** [`src/main/kotlin/array/twopointer/TrappingRainWater.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/TrappingRainWater.kt)
> **Pattern:** two pointers with running maxima · **Core page**

## The Problem

Given an array `height` of non-negative integers representing an elevation map where the width of each bar is $1$, compute the total volume of water trapped after rain. At every index $i$, the water level is bounded above by the minimum of the tallest bar to its left and the tallest bar to its right.

- Constraints: $1 \le n \le 2 \times 10^4$; heights fit in `Int`.

## Examples

```
Example 1
Input:  height = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]
Output: 6
Explanation: Trapped water at index i equals max(0, min(leftMax[i], rightMax[i]) - height[i]).
  Positive contributions occur at:
  i = 2: min(1, 3) - 0 = 1; i = 4: min(2, 3) - 1 = 1; i = 5: min(2, 3) - 0 = 2;
  i = 6: min(2, 3) - 1 = 1; i = 9: min(3, 2) - 1 = 1.
  Total trapped water = 1 + 1 + 2 + 1 + 1 = 6.

Example 2
Input:  height = [4, 2, 0, 3, 2, 5]
Output: 9
Explanation: The outer walls at indices 0 (height 4) and 5 (height 5) bound the water
  level at min(4, 5) = 4 across interior indices 1..4, trapping
  (4 - 2) + (4 - 0) + (4 - 3) + (4 - 2) = 2 + 4 + 1 + 2 = 9 units.
```

<figure>
<img src="../figures/ch03_trapping_rain_water.svg" alt="Trapping Rain Water diagram"/>
</figure>

## Intuition: Per-Cell Water Depth and Running Maxima

Consider the elevation map `height = [4, 2, 0, 3, 2, 5]`. Above index `2` (where `height[2] = 0`), the tallest wall to the left is `4` (at index `0`) and the tallest wall to the right is `5` (at index `5`). Water rises until it spills over the shorter of those two bounding walls, reaching level $\min(4, 5) = 4$ and trapping $4 - 0 = 4$ units above index `2`. At index `3` (`height[3] = 3`), the same enclosing walls hold water up to level `4`, trapping $4 - 3 = 1$ unit.

In general, let $n$ be the number of bars, and for each index $i \in [0, n - 1]$, let `leftMax[i]` denote the maximum bar height in the prefix $[0, i]$ and `rightMax[i]` denote the maximum bar height in the suffix $[i, n - 1]$. The trapped water volume decomposes independently across indices according to the per-cell recurrence:

$$
\text{water}[i] = \max(0,\; \min(\text{leftMax}[i], \text{rightMax}[i]) - \text{height}[i])
$$

Each bar's vertical column of water is therefore determined solely by the shorter of its prefix and suffix maxima, clamped at zero whenever the bar itself is at least as tall as that ceiling. A brute-force baseline scans left and right from every index $i$ to compute these two maxima from scratch, requiring $O(n^2)$ time. Precomputing `leftMax[0..n-1]` in a forward pass and `rightMax[0..n-1]` in a backward pass (`trap` in the reference repository) eliminates redundant scans and reaches $O(n)$ time, but it allocates $O(n)$ auxiliary memory for two full arrays. A third standard technique uses a monotonic stack to accumulate horizontal water layers as taller bars close valleys, also in $O(n)$ time and $O(n)$ space.

To reduce auxiliary space from $O(n)$ to $O(1)$, return to `height = [4, 2, 0, 3, 2, 5]` with two converging pointers at `left = 1` (`height[1] = 2`, having seen `leftMax = 4`) and `right = 5` (`height[5] = 5`). Because a wall of height `5` already stands on the right, the true suffix maximum to the right of `left` is at least `5`, regardless of what lies between indices `2` and `4`. Thus `leftMax = 4` is already the shorter bounding wall, so `4 - 2 = 2` units can be committed at index `1` immediately. More generally, evaluating $\min(\text{leftMax}[i], \text{rightMax}[i])$ does not require knowing both exact maxima simultaneously: it requires only knowing which side is the **bottleneck** and the exact height of that shorter side. The two-pointer algorithm (`trapConstantSpace` in the reference repository) maintains two converging indices `left = 0` and `right = n - 1` together with two scalar running maxima, `leftMax` (over `[0..left - 1]`) and `rightMax` (over `[right + 1..n - 1]`).

<figure>
<img src="../figures/ch03_trapping_rain_water_trace.svg" alt="Trapping Rain Water two-pointer bottleneck state progression diagram"/>
</figure>

**Correctness of committing the shorter side.** Suppose `height[left] <= height[right]` at a given step. Because `right` lies to the right of `left`, the true suffix maximum `rightMax[left]` is at least `height[right]`. Furthermore, because the algorithm advances only the pointer at the shorter bar, every bar previously scanned on the left was at most the opposing wall on the right, so the running scalar `leftMax` cannot exceed the true suffix maximum `rightMax[left]`. Consequently, $\min(\text{leftMax}[\text{left}], \text{rightMax}[\text{left}])$ is governed solely by the already known `leftMax`, allowing the algorithm to add `max(0, leftMax - height[left])`, update `leftMax`, and increment `left` without inspecting the unprocessed interior `(left, right)`. The symmetric argument governs the branch `height[left] > height[right]`, where `rightMax` is the guaranteed bottleneck for index `right`, allowing the algorithm to commit `water[right]`, update `rightMax`, and decrement `right`. This inward elimination principle mirrors the two-pointer invariant in [3.9](container-with-most-water.md).

<div class="callout keyidea">
<span class="label">Key idea</span>

Water depth at any bar is bounded by the shorter of its prefix and suffix maxima. Advancing the pointer at the shorter bar guarantees that the running maximum on that side is the true bottleneck, collapsing two O(n) precomputed arrays into two O(1) scalar variables.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Clamp each cell's contribution with <code>max(0, leftMax - height[left])</code> (or <code>coerceAtLeast(0)</code>) before updating <code>leftMax</code> so that a new tallest bar contributes zero rather than a negative depth. Arrays of length 1 or 2 naturally accumulate zero water without special-case branches. In languages with unsigned indices such as Rust, initializing <code>right = height.len() - 1</code> requires a non-empty input (guaranteed by the constraint n &gt;= 1).

</div>

### State Progression

Tracing `height = [4, 2, 0, 3, 2, 5]` shows how `left` and `right` converge while committing water on the bottleneck side:

| Step | `left` (`h[l]`) | `right` (`h[r]`) | Branch | `leftMax` | `rightMax` | Added Water | Total Water | Pointer Move |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` (`4`) | `5` (`5`) | `4 <= 5` (left) | `0 -> 4` | `0` | `max(0, 0 - 4) = 0` | `0` | `left -> 1` |
| 2 | `1` (`2`) | `5` (`5`) | `2 <= 5` (left) | `4` | `0` | `max(0, 4 - 2) = 2` | `2` | `left -> 2` |
| 3 | `2` (`0`) | `5` (`5`) | `0 <= 5` (left) | `4` | `0` | `max(0, 4 - 0) = 4` | `6` | `left -> 3` |
| 4 | `3` (`3`) | `5` (`5`) | `3 <= 5` (left) | `4` | `0` | `max(0, 4 - 3) = 1` | `7` | `left -> 4` |
| 5 | `4` (`2`) | `5` (`5`) | `2 <= 5` (left) | `4` | `0` | `max(0, 4 - 2) = 2` | `9` | `left -> 5` |
| 6 | `5` (`5`) | `5` (`5`) | `5 <= 5` (left) | `4 -> 5` | `0` | `max(0, 4 - 5) = 0` | `9` | `left -> 6` (exit) |

Because `height[5] = 5` dominates every bar to its left, `leftMax = 4` remains the exact bottleneck across indices `1..4`, yielding total water `9` in a single pass.

## Approach 1: Precomputed Prefix and Suffix Maxima ($O(n)$ Space)

Evaluating the recurrence directly requires two auxiliary arrays, `leftMax` and `rightMax`, populated by a left-to-right scan and a right-to-left scan respectively, followed by a third linear pass that accumulates $\max(0, \min(\text{leftMax}[i], \text{rightMax}[i]) - \text{height}[i])$. This formulation is straightforward to prove correct, but it allocates $O(n)$ auxiliary memory that can be eliminated.

## Approach 2: Two Pointers with Running Maxima (Reference Implementation, Optimal)

```kotlin
class TrappingRainWater {
    /**
     * @param height bar heights
     * @return      total water trapped
     */
    fun trapConstantSpace(height: IntArray): Int {
        var (left, right, leftMax, rightMax, waterTrapped) = listOf(0, height.lastIndex, 0, 0, 0)

        while (left <= right) {
            if (height[left] <= height[right]) {
                waterTrapped += (leftMax - height[left]).coerceAtLeast(0)  // decided by leftMax
                leftMax = maxOf(leftMax, height[left])
                left++
            } else {
                waterTrapped += (rightMax - height[right]).coerceAtLeast(0) // decided by rightMax
                rightMax = maxOf(rightMax, height[right])
                right--
            }
        }
        return waterTrapped
    }
}
```

```java
public class TrappingRainWater {
    /**
     * @param height bar heights
     * @return      total water trapped
     */
    public int trap(int[] height) {
        int left = 0, right = height.length - 1;
        int leftMax = 0, rightMax = 0, water = 0;

        while (left <= right) {
            if (height[left] <= height[right]) {
                water += Math.max(0, leftMax - height[left]);
                leftMax = Math.max(leftMax, height[left]);
                left++;
            } else {
                water += Math.max(0, rightMax - height[right]);
                rightMax = Math.max(rightMax, height[right]);
                right--;
            }
        }

        return water;
    }
}
```

```cpp
#include <vector>

class TrappingRainWater {
public:
    /**
     * @param height bar heights
     * @return      total water trapped
     */
    int trap(std::vector<int>& height) {
        int left = 0, right = height.size() - 1;
        int leftMax = 0, rightMax = 0, water = 0;

        while (left <= right) {
            if (height[left] <= height[right]) {
                water += std::max(0, leftMax - height[left]);
                leftMax = std::max(leftMax, height[left]);
                left++;
            } else {
                water += std::max(0, rightMax - height[right]);
                rightMax = std::max(rightMax, height[right]);
                right--;
            }
        }

        return water;
    }
};
```

```python
def trap(height: list[int]) -> int:
    """
    @param height: bar heights
    @return:       total water trapped
    """
    left, right = 0, len(height) - 1
    left_max = right_max = 0
    water = 0

    while left <= right:
        if height[left] <= height[right]:
            water += max(0, left_max - height[left])   # decided by leftMax
            left_max = max(left_max, height[left])
            left += 1
        else:
            water += max(0, right_max - height[right]) # decided by rightMax
            right_max = max(right_max, height[right])
            right -= 1

    return water
```

```rust
impl Solution {
    /// @param height bar heights
    /// @return      total water trapped
    pub fn trap(height: Vec<i32>) -> i32 {
        let (mut left, mut right) = (0usize, height.len() - 1);
        let (mut left_max, mut right_max, mut water) = (0, 0, 0);

        while left <= right {
            if height[left] <= height[right] {
                water += (left_max - height[left]).max(0);   // decided by leftMax
                left_max = left_max.max(height[left]);
                left += 1;
            } else {
                water += (right_max - height[right]).max(0); // decided by rightMax
                right_max = right_max.max(height[right]);
                right -= 1;
            }
        }

        water
    }
}
```

## Dry Run

**Input:** `height = [0,1,0,2,1,0,1,3,2,1,2,1]`.

```
left=0 right=11 leftMax=0 rightMax=0 water=0
l0: 0<=1 -> water+=max(0,0-0)=0.  leftMax=0.  left=1
l1: 1<=1 -> +=0.  leftMax=1.  left=2
l2: 0<=1 -> +=1-0=1.  water=1.  left=3
l3: 2<=1? NO -> +=max(0,0-1)=0.  rightMax=1.  right=10
l3: 2<=2 -> +=max(0,1-2)=0.  leftMax=2.  left=4
l4: 1<=2 -> +=2-1=1.  water=2.  left=5
l5: 0<=2 -> +=2-0=2.  water=4.  left=6
l6: 1<=2 -> +=2-1=1.  water=5.  left=7
l7: 3<=2? NO -> +=max(0,1-2)=0.  rightMax=2.  right=9
l7: 3<=1? NO -> +=max(0,2-1)=1.  water=6.  right=8
l7: 3<=2? NO -> +=max(0,2-2)=0.  right=7
l7: 3<=3 -> +=max(0,3-3)=0.  left=8.  loop ends (8 > 7).

Output: 6 ✓
```

In this trace, every `else` branch resolves the right cell against `rightMax` because the bar at `left` is strictly taller than the bar at `right`, ensuring that the water depth at `right` is already determined. Each index is visited exactly once, and the two running maxima replace the precomputed prefix and suffix arrays entirely.

## Complexity

**Time.** The pointers traverse the array in a single combined pass:

$$
T(n) = O(n)
$$

**Space.** The algorithm maintains four scalar variables (`left`, `right`, `leftMax`, `rightMax`) plus the accumulator:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Container With Most Water** ([3.9](container-with-most-water.md)): a closely related geometry problem that maximizes $\min(\text{height}[i], \text{height}[j]) \times (j - i)$ rather than summing per-cell depths, governed by the same shorter-wall elimination rule.
- **Trapping Rain Water II** ([7.4](../ch07-heaps/trapping-rain-water-ii.md)): the two-dimensional generalization on a grid, where a min-heap expands inward from the perimeter in place of the one-dimensional left and right pointers.
- **Precomputed maxima version** (`trap` in the repository): storing `leftMax` and `rightMax` arrays in $O(n)$ space provides a direct baseline proof before optimizing to constant space.
- **Interview follow-up:** "Why is the shorter side's water volume determined without knowing the full profile of the far side?" When `height[left] <= height[right]`, the bar at `right` guarantees that the true suffix maximum to the right of `left` is at least `height[right]`, and the invariant maintains that `leftMax` is bounded by the taller wall on the opposite side. Because the smaller of the two bounding walls dictates the water level, the exact elevation profile beyond `left` cannot alter the trapped water at `left`.
