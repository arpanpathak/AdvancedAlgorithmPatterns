# 8.27 Buildings With An Ocean View

> **Source:** [`src/main/kotlin/stack/BuildingsWithAnOceanView.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/BuildingsWithAnOceanView.kt)
> **Pattern:** right-to-left running max · **Core page**

## The Problem

Given an array `heights` of building heights facing an ocean to the right, return the sorted list of indices of buildings that have an ocean view (that is, no building to their right has a height greater than or equal to theirs).

- Constraints: $n \le 10^5$.

## Examples

```
Input:  heights = [4, 2, 3, 1]
Output: [0, 2, 3]
Explanation:
  Index 0 (height 4): taller than all buildings to its right (2, 3, 1) -> ocean view.
  Index 1 (height 2): blocked by index 2 (height 3 >= 2) -> no view.
  Index 2 (height 3): taller than index 3 (height 1) -> ocean view.
  Index 3 (height 1): rightmost building, nothing blocks it -> ocean view.

Input:  heights = [1, 3, 2, 4]
Output: [3]
Explanation: Building 3 (height 4) is taller than every building to its left,
  blocking indices 0, 1, and 2, so only index 3 has an ocean view.
```

<figure>
<img src="../figures/ch08_buildings_with_an_ocean_view.svg" alt="Buildings With An Ocean View diagram"/>
</figure>

## Intuition: Scan Right-to-Left for Strict Suffix Maxima

Consider `heights = [4, 2, 3, 1]` with the ocean to the right, scanning from right to left. Building `3` (height `1`) stands directly on the coast and sees the ocean (running maximum becomes `1`). Building `2` (height `3 > 1`) towers over building `3` and also has a view (running maximum becomes `3`). Building `1` (height `2 <= 3`) is blocked by building `2`, while building `0` (height `4 > 3`) sees over all three, giving `[0, 2, 3]`. By contrast, checking every building `i` in an $n$-building skyline by scanning all indices `j > i` to verify `heights[i] > heights[j]` requires $O(n^2)$ time on strictly decreasing skylines when $n = 10^5$.

A building at index `i` has an unobstructed ocean view if and only if its height is **strictly greater** than the maximum height among all buildings to its right: `heights[i] > max(heights[i+1..n-1])`. Scanning right to left reduces that entire suffix check to a single $O(1)$ comparison against the running suffix maximum (equivalently, the height of the most recently recorded building in `result`):

```kotlin
val result = mutableListOf<Int>()

for (i in heights.indices.reversed()) {
    if (result.isEmpty() || heights[i] > heights[result.last()]) {
        result.add(i)
    }
}
return result.reversed().toIntArray()
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Sweeping right to left maintains the exact suffix maximum in $O(1)$ extra state: every strict new maximum is guaranteed to see the ocean, eliminating both the $O(n^2)$ suffix scan and the pop loop of a left-to-right monotonic decreasing stack.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Equal-height buildings block one another, so the comparison must be strict (`heights[i] > maxRight`, not `>=`). Because the right-to-left scan collects visible indices in descending order, the result list must be reversed before returning.

</div>

Tracing `heights = [4, 2, 3, 1]` from right to left (`i = 3` down to `0`):

| Index `i` | `heights[i]` | Prior Suffix Max | Visible (`h > max`)? | Collected Indices |
|---|---|---|---|---|
| 3 | `1` | None (`0`) | Yes | `[3]` |
| 2 | `3` | `1` | Yes (`3 > 1`) | `[3, 2]` |
| 1 | `2` | `3` | No (`2 <= 3`) | `[3, 2]` |
| 0 | `4` | `3` | Yes (`4 > 3`) | `[3, 2, 0]` |

Reversing `[3, 2, 0]` returns `[0, 2, 3]` in $O(n)$ time.

## Approach 1: Right-to-Left Running Maximum (Repository Version, Optimal)

```kotlin
class BuildingsWithAnOceanView {
    /**
     * @param heights building heights
     * @return        indices with an ocean view
     */
    fun findBuildings(heights: IntArray): IntArray {
        val result = mutableListOf<Int>()

        for (i in heights.indices.reversed()) {
            if (result.isEmpty() || heights[i] > heights[result.last()]) {
                result.add(i)
            }
        }
        return result.reversed().toIntArray()
    }
}
```

```java
import java.util.*;

public class BuildingsWithAnOceanView {
    /**
     * @param heights building heights
     * @return        indices with an ocean view
     */
    public int[] findBuildings(int[] heights) {
        List<Integer> list = new ArrayList<>();
        int max = 0;

        for (int i = heights.length - 1; i >= 0; i--) {
            if (heights[i] > max) {
                list.add(i);
                max = heights[i];
            }
        }

        Collections.reverse(list);
        return list.stream().mapToInt(Integer::intValue).toArray();
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class BuildingsWithAnOceanView {
public:
    /**
     * @param heights building heights
     * @return        indices with an ocean view
     */
    std::vector<int> findBuildings(std::vector<int>& heights) {
        std::vector<int> result;
        int max = 0;

        for (int i = heights.size() - 1; i >= 0; i--) {
            if (heights[i] > max) {
                result.push_back(i);
                max = heights[i];
            }
        }

        std::reverse(result.begin(), result.end());
        return result;
    }
};
```

```python
def find_buildings(heights: list[int]) -> list[int]:
    """
    @param heights: building heights
    @return:        indices with an ocean view
    """
    result = []
    max_height = 0

    for i in range(len(heights) - 1, -1, -1):
        if heights[i] > max_height:
            result.append(i)
            max_height = heights[i]

    return result[::-1]
```

```rust
impl Solution {
    /// @param heights building heights
    /// @return        indices with an ocean view
    pub fn find_buildings(heights: Vec<i32>) -> Vec<i32> {
        let mut result = Vec::new();
        let mut max_height = 0;

        for (i, &h) in heights.iter().enumerate().rev() {
            if h > max_height {
                result.push(i as i32);
                max_height = h;
            }
        }

        result.reverse();
        result
    }
}
```

## Reading the Code: How the Scan Operates

```kotlin
val result = mutableListOf<Int>()
for (i in heights.indices.reversed()) {
    if (result.isEmpty() || heights[i] > heights[result.last()]) {
        result.add(i)
    }
}
return result.reversed().toIntArray()
```

The **rightmost** building always has an ocean view because no building stands to its right. Moving leftward, a building has an unobstructed view **if and only if it is strictly taller than every building already visited**, since those visited buildings are precisely the ones between it and the ocean.

- **`heights.indices.reversed()` scans from right to left.** Because the ocean lies to the right, evaluating buildings from the ocean side inward ensures that every building's visibility depends solely on elements already processed.
- **`result.last()` tracks the running maximum.** The list `result` collects qualifying indices in decreasing index order. Its final element is the leftmost qualifying building found so far, which is also the tallest building seen to the right (any taller building further right would have blocked it). Checking `heights[i] > heights[result.last()]` therefore verifies whether `heights[i]` exceeds the suffix maximum.
- **`result.isEmpty()` admits the rightmost building unconditionally.** With nothing to its right, the rightmost index is always recorded first.
- **`result.reversed()` restores ascending order.** The right-to-left scan produces indices in decreasing order (such as `[3, 2, 0]`); reversing once at the end yields the required ascending sequence (`[0, 2, 3]`).

Tracing `[4, 2, 3, 1]`: `i = 3` (height `1`) adds `3`; `i = 2` (height `3 > 1`) adds `2`; `i = 1` (height `2 <= 3`) is skipped; `i = 0` (height `4 > 3`) adds `0`. Reversing `[3, 2, 0]` produces `[0, 2, 3]`.

## Dry Run

**Input:** `heights = [4,2,3,1]`.

```
i=3 (1): > 0 -> add 3, max 1.  i=2 (3): > 1 -> add 2, max 3.  i=1 (2): not > 3.  i=0 (4): > 3 -> add 0.
result [3,2,0] reversed -> [0,2,3] ✓
```

## Complexity

**Time.** The algorithm performs one linear pass and one reversal:

$$
T(n) = O(n)
$$

**Space.** Storing the output indices requires linear space:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Daily Temperatures** ([8.3](daily-temperatures.md)): the next-greater-element counterpart using an explicit monotonic stack.
- **Interview follow-up:** "Why is tracking a single running maximum sufficient?" A building's view is obstructed if and only if at least one building to its right has height greater than or equal to its own; equivalently, it has a view if and only if its height strictly exceeds the suffix maximum.
