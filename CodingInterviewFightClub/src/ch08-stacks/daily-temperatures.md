# 8.3 Daily Temperatures

> **Source:** [`src/main/kotlin/stack/DailyTemperatures.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/DailyTemperatures.kt)
> **Pattern:** monotonic stack · **Core page**

## The Problem

Given an integer array `temperatures` representing daily high temperatures, return an integer array `answer` such that `answer[i]` equals the number of days after day `i` until a strictly warmer temperature occurs. If no future day has a strictly higher temperature, `answer[i]` is `0`.

- Constraints: $1 \le n \le 10^5$; $30 \le \text{temperatures}[i] \le 100$.

## Examples

```
Input:  temperatures = [73, 74, 75, 71, 69, 72, 76, 73]
Output: [1, 1, 4, 2, 1, 1, 0, 0]
Explanation:
  Day 0 (73) -> Day 1 (74): wait 1 - 0 = 1 day.
  Day 1 (74) -> Day 2 (75): wait 2 - 1 = 1 day.
  Day 2 (75) -> Day 6 (76): wait 6 - 2 = 4 days.
  Day 3 (71) -> Day 5 (72): wait 5 - 3 = 2 days.
  Day 4 (69) -> Day 5 (72): wait 5 - 4 = 1 day.
  Day 5 (72) -> Day 6 (76): wait 6 - 5 = 1 day.
  Days 6 (76) and 7 (73) have no strictly warmer future day -> 0.

Input:  temperatures = [30, 40, 50, 60]
Output: [1, 1, 1, 0]
Explanation: Days 0, 1, and 2 are each immediately followed by a warmer day (wait 1),
  while day 3 has no subsequent warmer day (0).
```

<figure>
<img src="../figures/ch08_daily_temperatures.svg" alt="Daily Temperatures diagram"/>
</figure>

## Intuition: Monotonic Stack of Unresolved Days

Consider `temperatures = [73, 74, 75, 71, 69, 72, 76, 73]`. On days `2`, `3`, and `4`, temperatures drop steadily (`75`, `71`, `69`), so none of those three days has seen a warmer day yet. When day `5` arrives with temperature `72`, it immediately answers both day `4` (`69`, wait `5 - 4 = 1`) and day `3` (`71`, wait `5 - 3 = 2`), while stopping before day `2` (`75`), which stays unresolved until day `6` (`76`, wait `6 - 2 = 4`). A nested forward scan that checks subsequent days for each index $i$ repeats this work and requires $O(n^2)$ time in the worst case: on a monotonically non-increasing sequence of $n = 10^5$ days, the inner loop performs $\frac{n(n-1)}{2} \approx 5 \times 10^9$ comparisons, exceeding execution budgets.

To eliminate those redundant comparisons, the algorithm maintains a stack of indices $s_0, s_1, \dots, s_k$ (ordered from bottom to top) representing all days still waiting for a warmer future day. Because any colder day is popped as soon as a warmer day arrives, the temperatures at those stored indices stay monotonically non-increasing from bottom to top:

$$
\text{temperatures}[s_0] \ge \text{temperatures}[s_1] \ge \dots \ge \text{temperatures}[s_k]
$$

In the algorithm, this invariant guarantees that when day `i` arrives, every unresolved day colder than `temperatures[i]` sits contiguously at the top of the stack: the `while` loop pops each index `top` satisfying `temperatures[i] > temperatures[top]`, records `answer[top] = i - top`, and then pushes `i` once the invariant is restored.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every day index is pushed onto the decreasing stack once and popped at most once. Because each inner `while`-loop iteration permanently pops one index, total stack work across all $n$ days is bounded by $2n$ operations, yielding amortized $O(n)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The pop condition must use strict inequality (`temperatures[i] > temperatures[stack.top]`). Using `>=` would erroneously resolve equal-temperature days as warmer. Furthermore, the stack must store *indices* rather than raw temperatures so that the elapsed wait distance `i - idx` can be computed upon popping.

</div>

Tracing `temperatures = [73, 74, 75, 71, 69, 72, 76, 73]` shows the stack invariant and deferred resolution at every index:

| Day `i` | `T[i]` | Popped Indices & Resolved Waits | Stack After Push (`idx(temp)`) |
|---|---|---|---|
| 0 | 73 | None | `[0(73)]` |
| 1 | 74 | Pop `0`: `res[0] = 1 - 0 = 1` | `[1(74)]` |
| 2 | 75 | Pop `1`: `res[1] = 2 - 1 = 1` | `[2(75)]` |
| 3 | 71 | None (`71 <= 75`) | `[2(75), 3(71)]` |
| 4 | 69 | None (`69 <= 71`) | `[2(75), 3(71), 4(69)]` |
| 5 | 72 | Pop `4` (`res[4]=1`), Pop `3` (`res[3]=2`) | `[2(75), 5(72)]` |
| 6 | 76 | Pop `5` (`res[5]=1`), Pop `2` (`res[2]=4`) | `[6(76)]` |
| 7 | 73 | None (`73 <= 76`) | `[6(76), 7(73)]` (remain `0`) |

<figure>
<img src="../figures/ch08_daily_temperatures_trace.svg" alt="Daily Temperatures Decreasing Index Stack Progression"/>
</figure>

Retaining indices provides both the position and, by array lookup, the temperature value (`temperatures[top]`), mirroring the index-storage convention used in [8.5](largest-rectangle-in-histogram.md). Any indices remaining on the stack after the sweep terminates have no warmer future day and therefore retain their default value of `0`.

## Approach 1: Brute-Force Forward Scan

For each day `i`, scanning forward until the first index `j > i` with `temperatures[j] > temperatures[i]` produces the correct answer in $O(1)$ auxiliary space. However, on a strictly decreasing temperature sequence, the scan inspects $n - 1, n - 2, \ldots, 1$ elements, resulting in $O(n^2)$ time complexity, which exceeds the time budget for $n = 10^5$.

## Approach 2: Monotonic Stack (Optimal Reference Implementation)

The reference implementation initializes the output array to zeros and performs a single left-to-right pass with a monotonic decreasing stack of day indices. Each warmer observation pops and resolves all strictly colder waiting days in LIFO order before pushing the current index.

```kotlin
class DailyTemperatures {
    /**
     * @param temperatures daily temperatures
     * @return            days until a warmer day, 0 if none
     */
    fun dailyTemperatures(temperatures: IntArray): IntArray {
        val result = IntArray(temperatures.size) { 0 }
        val stack = mutableListOf<Int>()           // indices of unresolved days, decreasing temps

        for (i in temperatures.indices) {
            // Day i resolves every unresolved colder day above it on the stack
            while (stack.isNotEmpty() && temperatures[i] > temperatures[stack.last()]) {
                val idx = stack.removeLast()
                result[idx] = i - idx              // first warmer day is i
            }
            stack.add(i)                           // i stays unresolved (for now)
        }
        return result                              // stack leftovers already 0
    }
}
```

```java
import java.util.*;

public class DailyTemperatures {
    /**
     * @param temperatures daily temperatures
     * @return            days until a warmer day, 0 if none
     */
    public int[] dailyTemperatures(int[] temperatures) {
        int[] result = new int[temperatures.length];
        Deque<Integer> stack = new ArrayDeque<>();   // indices of unresolved days

        for (int i = 0; i < temperatures.length; i++) {
            while (!stack.isEmpty() && temperatures[i] > temperatures[stack.peek()]) {
                int idx = stack.pop();
                result[idx] = i - idx;               // first warmer day is i
            }
            stack.push(i);
        }

        return result;                               // leftovers already 0
    }
}
```

```cpp
#include <stack>
#include <vector>

class DailyTemperatures {
public:
    /**
     * @param temperatures daily temperatures
     * @return            days until a warmer day, 0 if none
     */
    std::vector<int> dailyTemperatures(std::vector<int>& temperatures) {
        std::vector<int> result(temperatures.size(), 0);
        std::stack<int> st;                          // indices of unresolved days

        for (int i = 0; i < (int)temperatures.size(); i++) {
            while (!st.empty() && temperatures[i] > temperatures[st.top()]) {
                int idx = st.top(); st.pop();
                result[idx] = i - idx;               // first warmer day is i
            }
            st.push(i);
        }

        return result;                               // leftovers already 0
    }
};
```

```python
def daily_temperatures(temperatures: list[int]) -> list[int]:
    """
    @param temperatures: daily temperatures
    @return:             days until a warmer day, 0 if none
    """
    result = [0] * len(temperatures)
    stack = []                                  # indices of unresolved days

    for i, temp in enumerate(temperatures):
        while stack and temp > temperatures[stack[-1]]:
            idx = stack.pop()
            result[idx] = i - idx               # first warmer day is i
        stack.append(i)

    return result
```

```rust
impl Solution {
    /// @param temperatures daily temperatures
    /// @return            days until a warmer day, 0 if none
    pub fn daily_temperatures(temperatures: Vec<i32>) -> Vec<i32> {
        let mut result = vec![0; temperatures.len()];
        let mut stack: Vec<usize> = Vec::new();     // indices of unresolved days

        for i in 0..temperatures.len() {
            while let Some(&idx) = stack.last() {
                if temperatures[i] <= temperatures[idx] { break; }
                result[idx] = (i - idx) as i32;     // first warmer day is i
                stack.pop();
            }
            stack.push(i);
        }

        result
    }
}
```

## Dry run

**Input:** `temperatures = [73,74,75,71,69,72,76,73]`.

```
i=0 (73): stack empty -> push 0.                    stack=[0]
i=1 (74): 74 > 73 -> resolve 0: result[0]=1, pop.   stack=[]
          push 1.                                   stack=[1]
i=2 (75): 75 > 74 -> result[1]=1, pop.              stack=[]
          push 2.                                   stack=[2]
i=3 (71): 71 > 75? no -> push 3.                    stack=[2,3]
i=4 (69): 69 > 71? no -> push 4.                    stack=[2,3,4]
i=5 (72): 72 > 69 -> result[4]=1, pop.
          72 > 71 -> result[3]=2, pop.              stack=[2]
          72 > 75? no. push 5.                      stack=[2,5]
i=6 (76): 76 > 72 -> result[5]=1, pop.
          76 > 75 -> result[2]=4, pop.              stack=[]
          push 6.                                   stack=[6]
i=7 (73): 73 > 76? no -> push 7.                    stack=[6,7]
end: stack leftovers {6,7} keep result 0.

result = [1,1,4,2,1,1,0,0] ✓
```

The pivotal step occurs at `i = 5`: a single observation (`72`) resolves two waiting days in succession (`69` at distance `1` and `71` at distance `2`) while stopping before `75`. This cascade demonstrates the amortized efficiency of the monotonic stack, in which each element is resolved at most once by its unique nearest warmer successor.

## Complexity

**Time.** Each day index is pushed onto the stack once and popped at most once, bounding the total loop iterations across the entire execution:

$$
T(n) = O(n)
$$

**Space.** In the worst case (a monotonically non-increasing sequence), all $n$ indices reside on the stack simultaneously:

$$
S(n) = O(n)
$$

## Variants & follow-ups

Several classic problems share this exact monotonic-stack engine. **Next Greater Element I and II** ([8.4](next-greater-element-ii.md)) compute next-greater values rather than index distances, with the circular variant traversing the array twice modulo $n$. **Online Stock Span** ([`src/main/kotlin/stack/OnlineStockSpan.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/OnlineStockSpan.kt)) applies the symmetric left-facing query, computing the distance to the previous strictly greater price. **Sum Of Subarray Minimums** ([`src/main/kotlin/stack/SumOfSubArrayMinimum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/SumOfSubArrayMinimum.kt)) extends the pattern by finding both the previous and next smaller boundaries for each element and aggregating each element's contribution via combinatorics.

A frequent interview follow-up asks why the stack invariant guarantees a non-increasing temperature order. An index stays on the stack only while every subsequent day encountered so far has a temperature less than or equal to its own; whenever a warmer day arrives, the inner `while` loop pops all strictly colder entries before pushing the new index. Maintaining this invariant ensures that the first warmer day for every index is identified in a single pass.
