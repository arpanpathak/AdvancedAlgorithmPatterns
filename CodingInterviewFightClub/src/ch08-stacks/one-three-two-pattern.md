# 8.20 One Three Two Pattern

> **Source:** [`src/main/kotlin/stack/OneThreeTwoPattern.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/OneThreeTwoPattern.kt)
> **Pattern:** Decreasing stack with third-element memory · **Core page**

## The Problem

Given an integer array `nums` of length $n$, return `true` if there exists a **132 pattern** in `nums`, and `false` otherwise. A 132 pattern is a subsequence of three indices $0 \le i < j < k < n$ (not necessarily contiguous) whose values satisfy:

$$
\text{nums}[i] < \text{nums}[k] < \text{nums}[j]
$$

- Constraints: $1 \le n \le 2 \times 10^5$; $-10^9 \le \text{nums}[i] \le 10^9$.

## Examples

```
Input:  nums = [1, 2, 3, 4]
Output: false
Explanation: The array is strictly increasing, so every triple i < j < k satisfies
  nums[i] < nums[j] < nums[k]; no middle peak nums[j] > nums[k] exists.

Input:  nums = [3, 1, 4, 2]
Output: true
Explanation: Indices (i, j, k) = (1, 2, 3) give values (1, 4, 2), which satisfy
  1 < 2 < 4.

Input:  nums = [-1, 3, 2, 0]
Output: true
Explanation: Indices (i, j, k) = (0, 1, 2) give (-1, 3, 2) with -1 < 2 < 3
  (triples (-1, 3, 0) and (-1, 2, 0) also form valid 132 patterns).
```

<figure>
<img src="../figures/ch08_one_three_two_pattern.svg" alt="One Three Two Pattern diagram"/>
</figure>

## Intuition: Scan Right to Left With Candidate `j` Values and Best `k`

Consider `nums = [3, 1, 4, 2]`, scanning from right to left. Index `3` (`2`) enters the stack. At index `2` (`4`), because `4 > 2`, popping `2` records `thirdElement = 2`: this proves a valid `"32"` pair (`4` followed by `2`) already exists to the right. At index `1` (`1`), checking `1 < thirdElement` (`1 < 2`) succeeds immediately, confirming the `132` triple `(1, 4, 2)` at indices `(1, 2, 3)`. By contrast, checking all triples $i < j < k$ across $n$ elements takes $O(n^3)$ time, and tracking the running prefix minimum `minLeft[j]` while scanning $k > j$ still takes $O(n^2)$ time, both exceeding limits when $n = 2 \times 10^5$. Scanning left to right with a single stack also fails to retain the optimal upper-middle pair `(nums[j], nums[k])` because `nums[k]` arrives last.

Reversing the scan direction locks in a single-pass monotonic invariant. Let `nums[i]` play the role of `"1"`, `nums[j]` play the role of `"3"`, and `nums[k]` play the role of `"2"` with $i < j < k$ and $\text{nums}[i] < \text{nums}[k] < \text{nums}[j]$. Scanning right to left maximizes `thirdElement` (the best `"2"` candidate `nums[k]` that already has a strictly larger `"3"` candidate `nums[j]` to its left). The stack maintains a **monotonic decreasing** sequence of candidate `"3"` values; whenever the current `nums[i]` exceeds the stack top, every popped value is strictly smaller than `nums[i]` and lies to its right, so updating `thirdElement = stack.removeLast()` lifts `"2"` to the largest valid value seen so far. As soon as any later (further left) `nums[i]` satisfies `nums[i] < thirdElement`, the triple `(nums[i], matching_j, thirdElement)` completes a valid `132` pattern:

```kotlin
val stack = ArrayDeque<Int>()
var thirdElement = Int.MIN_VALUE

for (i in nums.size - 1 downTo 0) {
    if (nums[i] < thirdElement) return true

    while (stack.isNotEmpty() && nums[i] > stack.last()) {
        thirdElement = stack.removeLast()   // a smaller element follows nums[i]'s left side
    }
    stack.add(nums[i])
}
return false
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Scanning right to left with a monotonic decreasing stack guarantees that `thirdElement` always equals the largest valid `"2"` candidate seen so far with a strictly larger `"3"` to its left. Maximizing `"2"` makes the final condition `nums[i] < thirdElement` as permissive as possible, resolving the entire problem in $O(n)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Both inequalities must be strict (`nums[i] < thirdElement` and `nums[i] > stack.last()`). Using `>=` in the pop loop would promote an equal element to `thirdElement`, violating the strict `nums[k] < nums[j]` requirement. Note also that because the stack is decreasing from bottom to top, popped elements arrive in increasing order, so `thirdElement = stack.removeLast()` is automatically monotonically non-decreasing.

</div>

Tracing `nums = [3, 1, 4, 2]` right to left (`i = 3` down to `0`):

| Index `i` | `nums[i]` | Check `nums[i] < third` | Popped Values | `thirdElement` | Stack After Push |
|---|---|---|---|---|---|
| 3 | `2` | `2 < -inf` (false) | None | `-inf` | `[2]` |
| 2 | `4` | `4 < -inf` (false) | Pop `2` (`4 > 2`) | `2` | `[4]` |
| 1 | `1` | `1 < 2` (**true**) | Return `true` (`1 < 2 < 4`) | `2` | `[4]` |

This adapts the monotonic discipline from [8.3](daily-temperatures.md) by retaining the largest popped element as state.

## Approach 1: Exhaustive Triple Enumeration ($O(n^3)$)

Checking every triple $i < j < k$ directly is correct but cubic in $n$, exceeding time limits for $n \le 2 \times 10^5$.

## Approach 2: Decreasing Stack With Third-Element Memory (Reference Implementation, Optimal)

```kotlin
class OneThreeTwoPattern {
    /**
     * @param nums input array
     * @return     true iff a 132 pattern exists
     */
    fun find132pattern(nums: IntArray): Boolean {
        val stack = ArrayDeque<Int>()
        var thirdElement = Int.MIN_VALUE

        for (i in nums.size - 1 downTo 0) {
            if (nums[i] < thirdElement) return true

            while (stack.isNotEmpty() && nums[i] > stack.last()) {
                thirdElement = stack.removeLast()
            }

            stack.add(nums[i])
        }
        return false
    }
}
```

```java
import java.util.*;

public class OneThreeTwoPattern {
    /**
     * @param nums input array
     * @return     true iff a 132 pattern exists
     */
    public boolean find132pattern(int[] nums) {
        Deque<Integer> stack = new ArrayDeque<>();
        int third = Integer.MIN_VALUE;

        for (int i = nums.length - 1; i >= 0; i--) {
            if (nums[i] < third) return true;

            while (!stack.isEmpty() && nums[i] > stack.peek()) {
                third = stack.pop();
            }
            stack.push(nums[i]);
        }

        return false;
    }
}
```

```cpp
#include <vector>
#include <stack>

class OneThreeTwoPattern {
public:
    /**
     * @param nums input array
     * @return     true iff a 132 pattern exists
     */
    bool find132pattern(std::vector<int>& nums) {
        std::stack<int> stack;
        int third = INT_MIN;

        for (int i = nums.size() - 1; i >= 0; i--) {
            if (nums[i] < third) return true;

            while (!stack.empty() && nums[i] > stack.top()) {
                third = stack.top();
                stack.pop();
            }
            stack.push(nums[i]);
        }

        return false;
    }
};
```

```python
def find132pattern(nums: list[int]) -> bool:
    """
    @param nums: input array
    @return:     true iff a 132 pattern exists
    """
    stack = []
    third = float("-inf")

    for num in reversed(nums):
        if num < third:
            return True

        while stack and num > stack[-1]:
            third = stack.pop()

        stack.append(num)

    return False
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     true iff a 132 pattern exists
    pub fn find132pattern(nums: Vec<i32>) -> bool {
        let mut stack: Vec<i32> = Vec::new();
        let mut third = i32::MIN;

        for &num in nums.iter().rev() {
            if num < third {
                return true;
            }

            while let Some(&top) = stack.last() {
                if num <= top {
                    break;
                }
                third = top;
                stack.pop();
            }
            stack.push(num);
        }

        false
    }
}
```

## Dry Run

**Input:** `nums = [3, 1, 4, 2]`.

```
scan right: 2: stack [].  push 2.  third = MIN.
4: 4 < MIN? no.  while 4 > 2 -> third = 2, pop.  push 4.  stack [4].
1: 1 < 2? YES -> return true ✓   (1 < 2 < 4 at indices 1, 3, 2)
```

At value `4`, popping `2` establishes that `2` lies to the right of `4`, forming a valid `(j, k)` pair `(4, 2)`. When `1` arrives next, `1 < 2` confirms the 132 pattern `(1, 4, 2)`. Because the stack is strictly decreasing, every pop produces a valid `(j, k)` pair with the largest possible `k` value awaiting a smaller `i`.

## Complexity

**Time.** Each element is pushed and popped at most once:

$$
T(n) = O(n)
$$

**Space.** The stack stores at most $n$ elements:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Next Greater Element II** ([8.4](next-greater-element-ii.md)): Shares the monotonic-stack foundation.
- **Interview follow-up:** "Why scan right to left instead of left to right?" Scanning rightward requires tracking multiple open `(i, j)` intervals simultaneously because a future `k` must fall strictly between them. Scanning right to left allows the stack and `third` to encode the optimal `(j, k)` pair as it is discovered, so any smaller `nums[i]` immediately satisfies the pattern.
