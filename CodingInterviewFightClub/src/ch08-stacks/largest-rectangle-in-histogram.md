# 8.5 Largest Rectangle In Histogram

> **Source:** [`src/main/kotlin/stack/LargestRectangleInHistogram.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/LargestRectangleInHistogram.kt)
> **Pattern:** Monotonic increasing stack with a trailing sentinel · **Core page**

## The Problem

Given an array `heights` of non-negative bar heights (each of width 1), return the area of the **largest rectangle** contained entirely within the histogram. A rectangle spans a contiguous range of bars, and its height is bounded by the shortest bar in that range.

- Constraints: $1 \le n \le 10^5$; $0 \le \text{heights}[i] \le 10^4$.

## Examples

```
Input:  heights = [2, 1, 5, 6, 2, 3]
Output: 10
Explanation: Bars at indices 2 and 3 have heights 5 and 6, forming a contiguous
  rectangle of width 2 and height min(5, 6) = 5, which gives area 5 * 2 = 10.
  Other ranges yield smaller areas (for example, indices 2..5 give 2 * 4 = 8).

Input:  heights = [2, 4]
Output: 4
Explanation: Bar 1 alone forms a rectangle of height 4 and width 1 (area 4), and
  bars 0..1 together form a rectangle of height 2 and width 2 (area 4). The
  maximum achievable area is 4.
```

<figure>
<img src="../figures/ch08_largest_rectangle_in_histogram.svg" alt="Largest Rectangle In Histogram diagram"/>
</figure>

## Intuition: Every Maximal Rectangle Is Anchored by Its Shortest Bar

Consider `heights = [2, 1, 5, 6, 2, 3]`. Focus on bar `2` (height `5`): it cannot extend left past bar `1` (height `1 < 5`), and it cannot extend right past bar `4` (height `2 < 5`), so the widest rectangle of height `5` spans indices `2` and `3` (`5` and `6`) with width $4 - 1 - 1 = 2$ and area $5 \times 2 = 10$. Checking every pair of endpoints $(l, r)$ and tracking the minimum bar height between them requires $\Theta(n^2)$ time (where $n$ is the number of bars), which exceeds time limits when $n = 10^5$. Expanding outward from each bar $i$ until hitting a shorter bar also degrades to $\Theta(n^2)$ on flat or strictly increasing histograms.

Every maximal rectangle in the histogram has a height equal to its shortest bar. Therefore, each maximal rectangle is anchored at some bar $i$ of height $h_i$ and stretches across the open interval between $\text{prevSmaller}(i)$ (the nearest index to the left with height strictly less than $h_i$, or $-1$ if none exists) and $\text{nextSmaller}(i)$ (the nearest index to the right with height strictly less than $h_i$, or $n$ if none exists):

$$
\text{area}(i) = h_i \cdot (\text{nextSmaller}(i) - \text{prevSmaller}(i) - 1)
$$

In the algorithm, a **monotonic increasing stack** of bar indices resolves both boundaries of a bar at the exact moment it is popped: when an incoming bar at index `i` is strictly shorter than the bar at the stack top, popping the top index `p` sets $\text{nextSmaller}(p) = i$ and exposes $\text{prevSmaller}(p)$ as the new stack top underneath (or `-1` if the stack is empty, yielding width `i`). Every maximal rectangle is therefore evaluated in $O(1)$ time upon pop without separate left and right scans.

<div class="callout keyidea">
<span class="label">Key idea</span>

Popping index `p` when `heights[i] < heights[p]` simultaneously reveals both boundaries of the maximal rectangle of height `heights[p]`: the right boundary is `i`, and the left boundary is the newly exposed stack top (or `-1` if the stack is empty).

</div>

<div class="callout warn">
<span class="label">Warning</span>

Bars that never encounter a shorter bar to their right remain on the stack after index `n - 1` is processed. Appending a trailing sentinel bar of height `0` at index `n` forces the main loop to pop every remaining bar with right boundary `n`, eliminating a separate post-loop cleanup pass and preventing missed right-aligned maximal rectangles.

</div>

Tracing `heights = [2, 1, 5, 6, 2, 3]` with trailing sentinel `0` at index `6`:

| Index `i` | `h[i]` | Popped Bar `(idx, h)` | Left Bound | Width | Area | Stack After Push |
|---|---|---|---|---|---|---|
| 0 | 2 | None | `-` | `-` | `-` | `[0]` |
| 1 | 1 | `(0, 2)` | `-1` | `1` | `2` | `[1]` |
| 2 | 5 | None | `-` | `-` | `-` | `[1, 2]` |
| 3 | 6 | None | `-` | `-` | `-` | `[1, 2, 3]` |
| 4 | 2 | `(3, 6)`, then `(2, 5)` | `2`, then `1` | `1`, then `2` | `6`, then `10` | `[1, 4]` |
| 5 | 3 | None | `-` | `-` | `-` | `[1, 4, 5]` |
| 6 | 0 | `(5, 3)`, `(4, 2)`, `(1, 1)` | `4`, `1`, `-1` | `1`, `4`, `6` | `3`, `8`, `6` | `[6]` |

<figure>
<img src="../figures/ch08_largest_rectangle_in_histogram_trace.svg" alt="Largest Rectangle in Histogram Pop-Time Boundary Resolution"/>
</figure>

Storing indices provides both horizontal position and bar height (`heights[top]`), extending the index-stack technique introduced in [8.3](daily-temperatures.md). Every bar enters and leaves the stack once, giving $O(n)$ total time.

## Approach 1: Outward Expansion per Bar (Quadratic)

For each bar, scanning left and right until encountering a shorter bar takes $O(n^2)$ time, which exceeds time limits for $n = 10^5$.

## Approach 2: Monotonic Stack with a Sentinel (Optimal)

```kotlin
class LargestRectangleInHistogram {
    /**
     * @param heights bar heights
     * @return        area of the largest rectangle in the histogram
     */
    fun largestRectangleArea(heights: IntArray): Int {
        val stack = mutableListOf<Int>()             // indices, increasing heights
        var maxArea = 0
        val heightsList = heights.toMutableList()
        heightsList.add(0)                           // sentinel: pops every bar at the end

        for (i in heightsList.indices) {
            // While the current bar is shorter than the one at the top of the stack
            while (stack.isNotEmpty() && heightsList[stack.last()] > heightsList[i]) {
                val h = heightsList[stack.removeLast()]   // popped bar = rectangle height
                val w = if (stack.isEmpty()) i else i - stack.last() - 1   // between smaller bars
                maxArea = maxOf(maxArea, h * w)
            }
            stack.add(i)                             // increasing-height invariant
        }
        return maxArea
    }
}
```

```java
import java.util.*;

public class LargestRectangleInHistogram {
    /**
     * @param heights bar heights
     * @return        area of the largest rectangle in the histogram
     */
    public int largestRectangleArea(int[] heights) {
        int n = heights.length;
        int[] h = Arrays.copyOf(heights, n + 1);     // sentinel 0 appended
        Deque<Integer> stack = new ArrayDeque<>();
        int maxArea = 0;

        for (int i = 0; i <= n; i++) {
            while (!stack.isEmpty() && h[stack.peek()] > h[i]) {
                int height = h[stack.pop()];
                int width = stack.isEmpty() ? i : i - stack.peek() - 1;
                maxArea = Math.max(maxArea, height * width);
            }
            stack.push(i);
        }

        return maxArea;
    }
}
```

```cpp
#include <algorithm>
#include <stack>
#include <vector>

class LargestRectangleInHistogram {
public:
    /**
     * @param heights bar heights
     * @return        area of the largest rectangle in the histogram
     */
    int largestRectangleArea(std::vector<int>& heights) {
        heights.push_back(0);                        // sentinel: pops every bar at the end
        std::stack<int> st;                          // indices, increasing heights
        int maxArea = 0;

        for (int i = 0; i < (int)heights.size(); i++) {
            while (!st.empty() && heights[st.top()] > heights[i]) {
                int h = heights[st.top()]; st.pop();
                int w = st.empty() ? i : i - st.top() - 1;
                maxArea = std::max(maxArea, h * w);
            }
            st.push(i);
        }

        return maxArea;
    }
};
```

```python
def largest_rectangle_area(heights: list[int]) -> int:
    """
    @param heights: bar heights
    @return:        area of the largest rectangle in the histogram
    """
    heights = heights + [0]                          # sentinel: pops every bar at the end
    stack = []                                       # indices, increasing heights
    max_area = 0

    for i, h in enumerate(heights):
        while stack and heights[stack[-1]] > h:
            height = heights[stack.pop()]
            width = i if not stack else i - stack[-1] - 1
            max_area = max(max_area, height * width)
        stack.append(i)

    return max_area
```

```rust
impl Solution {
    /// @param heights bar heights
    /// @return        area of the largest rectangle in the histogram
    pub fn largest_rectangle_area(mut heights: Vec<i32>) -> i32 {
        heights.push(0); // sentinel: flushes all remaining bars
        let mut stack: Vec<usize> = Vec::new();
        let mut max_area = 0;

        for (i, &curr) in heights.iter().enumerate() {
            while stack.last().is_some_and(|&top| heights[top] > curr) {
                let Some(top) = stack.pop() else { break };
                let width = stack.last().map_or(i, |&prev| i - prev - 1);
                max_area = max_area.max(heights[top] * width as i32);
            }
            stack.push(i);
        }

        max_area
    }
}
```

## Dry Run

**Input:** `heights = [2,1,5,6,2,3]` (with sentinel appended: `[2,1,5,6,2,3,0]`).

```
i=0 (2): stack empty -> push 0.                          stack=[0]
i=1 (1): 2 > 1 -> pop 0: h=2, w=1-0=1 (stack empty) -> area 2. push 1.  stack=[1]
i=2 (5): push 2.                                          stack=[1,2]
i=3 (6): push 3.                                          stack=[1,2,3]
i=4 (2): 6 > 2 -> pop 3: h=6, w=4-2-1=1 -> 6.            stack=[1,2]
         5 > 2 -> pop 2: h=5, w=4-1-1=2 -> 10.  max=10.  stack=[1]
         1 > 2? no. push 4.                               stack=[1,4]
i=5 (3): 2 > 3? no. push 5.                               stack=[1,4,5]
i=6 (0): 3 > 0 -> pop 5: h=3, w=6-4-1=1 -> 3.            stack=[1,4]
         2 > 0 -> pop 4: h=2, w=6-1-1=4 -> 8.             stack=[1]
         1 > 0 -> pop 1: h=1, w=6 (stack empty) -> 6.     stack=[]
         push 6.                                          stack=[6]

maxArea = 10 ✓   (the 5-high rectangle over bars 5,6 — width 2)
```

At `i = 6`, the sentinel `0` flushes all three remaining bars from the stack, evaluating each rectangle that extends to the right boundary of the histogram (including the bar of height 1 spanning the full width of 6).

## Complexity

**Time.** Each bar index (including the sentinel) is pushed once and popped at most once:

$$
T(n) = O(n)
$$

**Space.** The monotonic stack holds at most $n + 1$ indices:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Maximal Rectangle** ([8.21](maximal-rectangle.md)): reduces a 2-D binary matrix to $m$ independent 1-D histograms by accumulating consecutive column heights row by row and invoking this algorithm on each row.
- **Trapping Rain Water:** applies the same nearest-boundary geometry to sum bounded water volumes rather than maximizing rectangular area.
- **Sum Of Subarray Ranges / Minimums** ([`src/main/kotlin/stack/SumOfSubArrayRanges.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/SumOfSubArrayRanges.kt)): uses the same previous-smaller and next-smaller boundaries to count each element's contribution across all subarrays.
- **Interview follow-up:** *Why is the width `i - stack.top - 1` rather than `i - poppedIndex`?* Because the popped bar can extend leftward across any taller bars that were already popped before it. The bar remaining at the top of the stack is the nearest bar to the left that is strictly shorter (or equal), and `i` is the nearest shorter bar to the right; the open interval `(stack.top, i)` contains exactly `i - stack.top - 1` bars.
