# 8.21 Maximal Rectangle

> **Source:** [`src/main/kotlin/grid/histogram/MaximalRectangle.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/grid/histogram/MaximalRectangle.kt)
> **Pattern:** Row-wise histogram reduction with a monotonic stack · **Core page**

## The Problem

Given an $m \times n$ binary character matrix filled with `'0'` and `'1'`, find the largest axis-aligned contiguous submatrix containing exclusively `'1'` characters and return its area (number of cells, `height * width`). If the matrix contains no `'1'`, return `0`.

- Constraints: $1 \le m, n \le 200$; `matrix[r][c]` is either `'0'` or `'1'`.

## Examples

```
Input:  matrix = [
          ["1","0","1","0","0"],
          ["1","0","1","1","1"],
          ["1","1","1","1","1"],
          ["1","0","0","1","0"]
        ]
Output: 6
Explanation: Rows 1..2 and columns 2..4 form a 2 x 3 contiguous block of '1's,
  giving area 2 * 3 = 6. No larger all-'1' rectangle exists in the matrix.

Input:  matrix = [["0"]]
Output: 0
Explanation: No cell contains '1', so the largest all-'1' rectangle has area 0.
```

<figure>
<img src="../figures/ch08_maximal_rectangle.svg" alt="Maximal Rectangle diagram"/>
</figure>

## Intuition: Build a Row Histogram and Invoke Largest Rectangle In Histogram

Consider rows `0` through `2` of the $4 \times 5$ example matrix. Standing on row `2` (`1 1 1 1 1`) and counting consecutive `'1'` cells upward in each column yields the 1-D bar heights `[3, 1, 3, 2, 2]`. Any all-`'1'` rectangle whose bottom edge rests on row `2` must fit inside those five bars, so the largest rectangle resting on row `2` is the height-`2` rectangle across columns `2..4` of area $2 \times 3 = 6$. By contrast, enumerating every submatrix `(top, bottom, left, right)` in an $m \times n$ grid inspects $O(m^2 n^2)$ candidate rectangles, and verifying each takes up to $O(mn)$ time ($O(m^3 n^3)$ by brute force, or $O(m^2 n^2)$ with 2-D prefix sums), which exceeds limits at $m = n = 200$.

Every valid all-`'1'` rectangle in the binary matrix has a unique bottom row $r$. Collapsing rows `0..r` into a 1-D array `heights[0..cols-1]`, where `heights[c]` counts the consecutive `'1'` cells extending upward from `(r, c)`, establishes a one-to-one correspondence between all-`'1'` rectangles resting on row $r$ and rectangles inside that 1-D histogram. Updating `heights` incrementally from row $r - 1$ to row $r$ takes $O(n)$ time, and invoking the monotonic-stack histogram solver from [8.5](largest-rectangle-in-histogram.md) finds the optimal area anchored at row $r$ in $O(n)$ time:

```kotlin
val heights = IntArray(cols)

for (r in 0 until rows) {
    for (c in 0 until cols) {
        heights[c] = if (matrix[r][c] == '1') heights[c] + 1 else 0
    }
    maxArea = maxOf(maxArea, largestRectangleArea(heights))
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Viewing each row $r$ as the floor of a 1-D histogram of upward `'1'` streaks reduces a 2-D geometric search into $m$ independent instances of Largest Rectangle in Histogram ([8.5](largest-rectangle-in-histogram.md)), achieving $O(mn)$ total time and $O(n)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Whenever `matrix[r][c] == '0'`, `heights[c]` must reset immediately to `0` rather than retaining the previous row's count, because a `'0'` breaks vertical continuity for any rectangle resting on row $r$. Inside `largestRectangleArea`, the virtual trailing sentinel `0` at `i == heights.size` is still mandatory to flush bars that extend to the rightmost column.

</div>

Tracing the example 4 x 5 matrix row by row shows how `heights` evolves and where the maximal area `6` emerges:

| Row `r` | Matrix Row | Updated `heights` | Histogram Max Area | Running `maxArea` |
|---|---|---|---|---|
| 0 | `1 0 1 0 0` | `[1, 0, 1, 0, 0]` | `1` | `1` |
| 1 | `1 0 1 1 1` | `[2, 0, 2, 1, 1]` | `3` (cols 2..4, h=1) | `3` |
| 2 | `1 1 1 1 1` | `[3, 1, 3, 2, 2]` | `6` (cols 2..4, h=2) | `6` |
| 3 | `1 0 0 1 0` | `[4, 0, 0, 3, 0]` | `4` (col 0, h=4) | `6` |

Because every row update and monotonic-stack pass runs in $O(n)$ time, the complete 2-D reduction finishes in $O(mn)$ time.

## Approach 1: Enumerate All Candidate Rectangles ($O(m^2 n^2)$)

Enumerating every `(top, bottom, left, right)` submatrix and checking whether all enclosed cells equal `'1'` is correct but requires polynomial time unsuitable for $m, n = 200$.

## Approach 2: Row Histograms with Monotonic Stack (Optimal)

```kotlin
class MaximalRectangle {
    /**
     * @param matrix binary matrix
     * @return       max all-1s rectangle area
     */
    fun maximalRectangle(matrix: Array<CharArray>): Int {
        if (matrix.isEmpty()) return 0

        val rows = matrix.size
        val cols = matrix[0].size
        val heights = IntArray(cols)
        var maxArea = 0

        for (r in 0 until rows) {
            for (c in 0 until cols) {
                heights[c] = if (matrix[r][c] == '1') heights[c] + 1 else 0
            }
            maxArea = maxOf(maxArea, largestRectangleArea(heights))
        }
        return maxArea
    }

    private fun largestRectangleArea(heights: IntArray): Int {
        val stack = ArrayDeque<Int>()
        var maxArea = 0

        for (i in 0..heights.size) {
            val currentHeight = if (i == heights.size) 0 else heights[i]

            while (stack.isNotEmpty() && heights[stack.last()] > currentHeight) {
                val height = heights[stack.removeLast()]
                val width = if (stack.isEmpty()) i else i - stack.last() - 1
                maxArea = maxOf(maxArea, height * width)
            }
            stack.add(i)
        }
        return maxArea
    }
}
```

```java
import java.util.*;

public class MaximalRectangle {
    private int largestRectangleArea(int[] heights) {
        Deque<Integer> stack = new ArrayDeque<>();
        int best = 0;

        for (int i = 0; i <= heights.length; i++) {
            int h = i == heights.length ? 0 : heights[i];

            while (!stack.isEmpty() && heights[stack.peek()] > h) {
                int height = heights[stack.pop()];
                int width = stack.isEmpty() ? i : i - stack.peek() - 1;
                best = Math.max(best, height * width);
            }
            stack.push(i);
        }

        return best;
    }

    /**
     * @param matrix binary matrix
     * @return       max all-1s rectangle area
     */
    public int maximalRectangle(char[][] matrix) {
        if (matrix.length == 0) return 0;

        int cols = matrix[0].length;
        int[] heights = new int[cols];
        int best = 0;

        for (char[] row : matrix) {
            for (int c = 0; c < cols; c++) {
                heights[c] = row[c] == '1' ? heights[c] + 1 : 0;
            }
            best = Math.max(best, largestRectangleArea(heights));
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <stack>

class MaximalRectangle {
    int largestRectangleArea(std::vector<int>& heights) {
        std::stack<int> stack;
        int best = 0;

        for (int i = 0; i <= (int)heights.size(); i++) {
            int h = i == (int)heights.size() ? 0 : heights[i];

            while (!stack.empty() && heights[stack.top()] > h) {
                int height = heights[stack.top()]; stack.pop();
                int width = stack.empty() ? i : i - stack.top() - 1;
                best = std::max(best, height * width);
            }
            stack.push(i);
        }

        return best;
    }

public:
    /**
     * @param matrix binary matrix
     * @return       max all-1s rectangle area
     */
    int maximalRectangle(std::vector<std::vector<char>>& matrix) {
        if (matrix.empty()) return 0;

        int cols = matrix[0].size();
        std::vector<int> heights(cols, 0);
        int best = 0;

        for (auto& row : matrix) {
            for (int c = 0; c < cols; c++) {
                heights[c] = row[c] == '1' ? heights[c] + 1 : 0;
            }
            best = std::max(best, largestRectangleArea(heights));
        }

        return best;
    }
};
```

```python
def maximal_rectangle(matrix: list[list[str]]) -> int:
    """
    @param matrix: binary matrix
    @return:       max all-1s rectangle area
    """
    def largest_rectangle_area(heights):
        stack = []
        best = 0

        for i, h in enumerate(heights + [0]):
            while stack and heights[stack[-1]] > h:
                height = heights[stack.pop()]
                width = i if not stack else i - stack[-1] - 1
                best = max(best, height * width)
            stack.append(i)

        return best

    if not matrix:
        return 0

    heights = [0] * len(matrix[0])
    best = 0

    for row in matrix:
        for c, cell in enumerate(row):
            heights[c] = heights[c] + 1 if cell == "1" else 0
        best = max(best, largest_rectangle_area(heights))

    return best
```

```rust
impl Solution {
    /// @param matrix binary matrix
    /// @return       max all-1s rectangle area
    pub fn maximal_rectangle(matrix: Vec<Vec<char>>) -> i32 {
        fn largest_rectangle_area(heights: &[i32]) -> i32 {
            let mut stack: Vec<usize> = Vec::new();
            let mut best = 0;

            for i in 0..=heights.len() {
                let curr = heights.get(i).map_or(0, |&v| v);

                while stack.last().is_some_and(|&top| heights[top] > curr) {
                    let Some(top) = stack.pop() else { break };
                    let width = stack.last().map_or(i, |&prev| i - prev - 1);
                    best = best.max(heights[top] * width as i32);
                }
                stack.push(i);
            }

            best
        }

        let Some(first_row) = matrix.first() else {
            return 0;
        };
        let mut heights = vec![0; first_row.len()];
        let mut best = 0;

        for row in &matrix {
            for (h, &cell) in heights.iter_mut().zip(row.iter()) {
                *h = if cell == '1' { *h + 1 } else { 0 };
            }
            best = best.max(largest_rectangle_area(&heights));
        }

        best
    }
}
```

## Dry Run

**Input:** the example matrix.

```
row 0: heights [1,0,1,0,0].  max area 1.
row 1: [2,0,2,1,1].  max: height 2 col 0 -> 2; col 2 -> 2.  best 2.
row 2: [3,1,3,2,2].  stack pass: height 3 cols 0,2... max = 3 (col 0 or 2 alone) or 2x3=6? 
  heights [3,1,3,2,2]: pop 3 (i=1): width 1 -> 3.  pop 1 (i=2): width 2 -> 2.  
  pop 3 (i=4): width 1 -> 3.  pop 2 (i=5): width 2 -> 4.  pop 2 (i=5): width 3 -> 6.
  best 6 ✓
row 3: [4,0,0,3,0].  max 4.
Output: 6 ✓
```

## Complexity

**Time.** Each of the $m$ rows updates $n$ column heights and runs an $O(n)$ monotonic stack pass:

$$
T(m, n) = O(m \cdot n)
$$

**Space.** Auxiliary storage consists of the `heights` array and the monotonic stack, each of size $O(n)$:

$$
S(m, n) = O(n)
$$

## Variants and Follow-Ups

- **Largest Rectangle In Histogram** ([8.5](largest-rectangle-in-histogram.md)): the 1-D subroutine invoked on each row's accumulated histogram.
- **Interview follow-up:** *Why must `heights[c]` reset to `0` upon encountering `'0'`?* A `'0'` cell breaks the vertical continuity of `'1'`s in column `c`, so no all-1s rectangle anchored at the current row can span across that cell. Resetting `heights[c] = 0` ensures the histogram accurately reflects the maximal contiguous column heights ending at the current row.
