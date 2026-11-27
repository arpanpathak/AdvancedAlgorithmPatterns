# 8.28 Minimum Operations To Convert All Elements To Zero

> **Source:** [`src/main/kotlin/stack/MinimumOperationstoConvertAllElementstoZero.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/MinimumOperationstoConvertAllElementstoZero.kt)
> **Pattern:** Monotonic-stack difference · **Core page**

## The Problem

Given a non-negative integer array `nums`, return the minimum number of operations required to reduce all elements to zero, where each operation decrements every element in a contiguous subarray by 1.

- Constraints: $1 \le n \le 10^5$.

## Examples

```
Input:  nums = [1, 2, 3, 2, 1]
Output: 3
Explanation:
  Op 1: decrement [0..4] -> [0, 1, 2, 1, 0].
  Op 2: decrement [1..3] -> [0, 0, 1, 0, 0].
  Op 3: decrement [2..2] -> [0, 0, 0, 0, 0].
  3 operations suffice, matching the positive-rise sum 1 + (2 - 1) + (3 - 2) = 3.

Input:  nums = [3, 2, 1, 2, 3]
Output: 5
Explanation:
  Op 1: decrement [0..4] -> [2, 1, 0, 1, 2] (the zero at index 2 splits the array).
  Op 2: decrement [0..1] -> [1, 0, 0, 1, 2].
  Op 3: decrement [0..0] -> [0, 0, 0, 1, 2].
  Op 4: decrement [3..4] -> [0, 0, 0, 0, 1].
  Op 5: decrement [4..4] -> [0, 0, 0, 0, 0].
  Total = 5 operations, matching 3 + 0 + 0 + (2 - 1) + (3 - 2) = 5.
```

<figure>
<img src="../figures/ch08_minimum_operations_to_convert_all_elements_to_zero.svg" alt="Minimum Operations To Convert All Elements To Zero diagram"/>
</figure>

## Intuition: Each Upward Step Starts a New Interval of That Height

Consider `nums = [3, 2, 1, 2, 3]` pictured as a skyline of column heights. Reducing index `0` (height `3`) to zero requires `3` horizontal decrement layers. Stepping down to index `1` (height `2`) and index `2` (height `1`) costs `0` extra operations because existing layers from the left can extend rightward across lower columns. Stepping up from `1` to `2` at index `3` opens `2 - 1 = 1` new layer that could not cross the valley at `1`, and stepping up from `2` to `3` at index `4` opens `3 - 2 = 1` more layer, totaling `3 + 0 + 0 + 1 + 1 = 5` operations. By contrast, simulating operations by repeatedly locating the longest non-zero contiguous subarray of an $n$-element array and decrementing it by its minimum value requires up to $O(n)$ passes ($O(n^2)$ total time when heights alternate or form nested valleys at $n = 10^5$).

Viewing the array as a skyline transforms the problem into counting horizontal interval starts. Any operation covering column `i - 1` can be extended rightward across column `i` at zero extra cost whenever `nums[i] <= nums[i - 1]`. Conversely, every upward step from `nums[i - 1]` to `nums[i]` opens `nums[i] - nums[i - 1]` new horizontal layers that cannot be inherited from the left. Maintaining a strictly increasing monotonic stack of active height levels accounts for those exact same layers as they close: whenever an incoming height `a` drops below the stack top, popping `top` closes a vertical band of height `top - prev` (where `prev` is the new stack top underneath, or `0` if empty), and flushing the stack at the end closes all remaining bands:

```kotlin
var result = 0
for (a in nums) {
    // the repo uses a monotonic stack; the closed form is the same:
}
// closed form:
var ops = nums[0]
for (i in 1 until n) ops += maxOf(0, nums[i] - nums[i - 1])
return ops
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Every horizontal unit-decrement interval begins at a unique upward elevation change and ends at a downward drop or the array boundary. Summing positive rises (`nums[0] + sum(max(0, nums[i] - nums[i-1]))`) or equivalently accumulating `top - prev` on every pop of a strictly increasing monotonic stack computes the exact minimum number of operations in $O(n)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

In the monotonic-stack formulation, popping a level `top` when `a < top` only closes the vertical band between `top` and the *next lower level* (`max(prev, a)` or sequentially `top - prev` as levels pop down to `a`), and duplicate heights (`s.last() == a`) must not be pushed twice. Any active height levels remaining on the stack after the scan must also be flushed to `0`.

</div>

Tracing `nums = [3, 2, 1, 2, 3]` under both the monotonic-stack view and positive-delta view:

| Index `i` | `nums[i]` | Positive Delta `max(0, a - prev)` | Monotonic Stack Pops (`top - under`) | Stack After Step |
|---|---|---|---|---|
| 0 | `3` | `+3` (initial) | None | `[3]` |
| 1 | `2` | `0` | Pop `3` (`+3 - 0 = +3`), push `2` | `[2]` |
| 2 | `1` | `0` | Pop `2` (`+2 - 0 = +2`), push `1` | `[1]` |
| 3 | `2` | `+1` (`2 - 1`) | None (`1 < 2`) | `[1, 2]` |
| 4 | `3` | `+1` (`3 - 2`) | None (`2 < 3`) | `[1, 2, 3]` |
| Flush | `-` | Total `= 5` | Pop `3` (`+1`), `2` (`+1`), `1` (`+1`) | `[]` |

Note that on `[3, 2, 1, 2, 3]`, the positive-delta sum gives `3 + 0 + 0 + 1 + 1 = 5`, matching the skyline minimum of five unit-decrement subarray operations.

## Approach 1: Positive-Delta Sum (Canonical, Optimal)

Sum `nums[0]` and every positive rise `max(0, nums[i] - nums[i - 1])` across the array in $O(n)$ time and $O(1)$ space.

## Approach 2: Monotonic Stack (Reference Implementation)

The monotonic stack maintains the sequence of currently active height levels in strictly increasing order. Whenever the height drops below the stack top, the closed interval height `top - prev` is accumulated into the operation count, and any remaining levels are flushed after the scan.

```kotlin
class MinimumOperationstoConvertAllElementstoZero {
    /**
     * @param nums input array
     * @return     min operations (each decrements a subarray by 1)
     */
    fun minimumOperations(nums: IntArray): Int {
        val s = ArrayDeque<Int>()
        var result = 0

        for (a in nums) {
            while (s.isNotEmpty() && s.last() > a) {
                result += s.last() - (if (s.size >= 2) s[s.size - 2] else 0)
                s.removeLast()
            }
            if (s.isEmpty() || s.last() < a) s.add(a)
        }

        while (s.isNotEmpty()) {
            result += s.last() - (if (s.size >= 2) s[s.size - 2] else 0)
            s.removeLast()
        }
        return result
    }
}
```

```java
import java.util.*;

public class MinimumOperationsToConvertAllElementsToZero {
    /**
     * @param nums input array
     * @return     min operations (each decrements a subarray by 1)
     */
    public int minimumOperations(int[] nums) {
        Deque<Integer> stack = new ArrayDeque<>();
        int result = 0;

        for (int a : nums) {
            while (!stack.isEmpty() && stack.peek() > a) {
                int top = stack.pop();
                int prev = stack.isEmpty() ? 0 : stack.peek();
                result += top - prev;
            }
            if (stack.isEmpty() || stack.peek() < a) stack.push(a);
        }

        while (!stack.isEmpty()) {
            int top = stack.pop();
            int prev = stack.isEmpty() ? 0 : stack.peek();
            result += top - prev;
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <stack>

class MinimumOperationsToConvertAllElementsToZero {
public:
    /**
     * @param nums input array
     * @return     min operations (each decrements a subarray by 1)
     */
    int minimumOperations(std::vector<int>& nums) {
        std::stack<int> st;
        int result = 0;

        for (int a : nums) {
            while (!st.empty() && st.top() > a) {
                int top = st.top(); st.pop();
                int prev = st.empty() ? 0 : st.top();
                result += top - prev;
            }
            if (st.empty() || st.top() < a) st.push(a);
        }

        while (!st.empty()) {
            int top = st.top(); st.pop();
            int prev = st.empty() ? 0 : st.top();
            result += top - prev;
        }

        return result;
    }
};
```

```python
def minimum_operations(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     min operations (each decrements a subarray by 1)
    """
    stack = []
    result = 0

    for a in nums:
        while stack and stack[-1] > a:
            top = stack.pop()
            prev = stack[-1] if stack else 0
            result += top - prev

        if not stack or stack[-1] < a:
            stack.append(a)

    while stack:
        top = stack.pop()
        prev = stack[-1] if stack else 0
        result += top - prev

    return result
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     min operations (each decrements a subarray by 1)
    pub fn minimum_operations(nums: Vec<i32>) -> i32 {
        let mut stack: Vec<i32> = Vec::new();
        let mut result = 0;

        for a in nums {
            while let Some(&top) = stack.last() {
                if top <= a {
                    break;
                }
                stack.pop();
                let prev = stack.last().map_or(0, |&v| v);
                result += top - prev;
            }
            if stack.last().map_or(true, |&top| top < a) {
                stack.push(a);
            }
        }

        while let Some(top) = stack.pop() {
            let prev = stack.last().map_or(0, |&v| v);
            result += top - prev;
        }

        result
    }
}
```

## Dry Run

**Input:** `nums = [1, 2, 3, 2, 1]`.

```
a=1: stack=[1]
a=2: 2 > 1 -> push -> stack=[1, 2]
a=3: 3 > 2 -> push -> stack=[1, 2, 3]
a=2: pop 3 (prev 2): result += 1; top == 2 -> stack=[1, 2]
a=1: pop 2 (prev 1): result += 1; top == 1 -> stack=[1]
flush: pop 1 (prev 0): result += 1 -> stack=[]
result = 3 ✓
```

## Complexity

**Time.** Each element is pushed and popped at most once, giving amortized $O(n)$ time:

$$
T(n) = O(n)
$$

**Space.** The monotonic stack stores at most $n$ elements:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Min Increments To Form Target Array** ([2.42](minimum-number-of-increments...)): The symmetric problem of building `nums` from an all-zero array by incrementing subarrays.
- **Interview follow-up:** "Why does the stack account for upward rises?" Each stack level represents an active horizontal band. When a higher level is popped, the difference `top - prev` equals the height of the band closed at that boundary, so summing all closures equals the total number of operations.
