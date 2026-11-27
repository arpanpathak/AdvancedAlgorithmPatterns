# 8.4 Next Greater Element II

> **Source:** [`src/main/kotlin/stack/NextGreaterElement_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/NextGreaterElement_II.kt)
> **Pattern:** Circular monotonic stack · **Core page**

## The Problem

Given a circular integer array `nums` (where the successor of the last element is the first element), return an array where `answer[i]` is the **next greater element** for `nums[i]`: the first value strictly greater than `nums[i]` when scanning forward with wrap-around, or `-1` if no such value exists.

- Constraints: $1 \le n \le 10^4$; $-10^9 \le nums[i] \le 10^9$.

## Examples

```
Input:  nums = [1, 2, 1]
Output: [2, -1, 2]
Explanation:
  Index 0 (1): next element is 2 > 1 -> 2.
  Index 1 (2): no element in the circular array is strictly greater than 2 -> -1.
  Index 2 (1): wrapping around visits index 0 (1, not greater) then index 1 (2) -> 2.

Input:  nums = [1, 2, 3, 4, 3]
Output: [2, 3, 4, -1, 4]
Explanation:
  Indices 0, 1, 2 each find their next greater element immediately to the right (2, 3, 4).
  Index 3 (4) is the array maximum -> -1.
  Index 4 (3) wraps around past 1, 2, 3 to reach 4 at index 3 -> 4.
```

<figure>
<img src="../figures/ch08_next_greater_element_ii.svg" alt="Next Greater Element II diagram"/>
</figure>

## Intuition: Model the Circle as a Doubled Array Swept Once

Consider `nums = [1, 2, 1]` of length $n = 3$. In a linear left-to-right scan, index `0` (`1`) resolves immediately at index `1` (`2`), while index `2` (`1`) reaches the end of the array unresolved; wrapping around to the front lets index `2` see `2` at index `1`. Unrolling the array once into `[1, 2, 1, 1, 2, 1]` of length $2n = 6$ exposes that circular neighbor at virtual index `4` (which maps back to `4 % 3 = 1`). By contrast, scanning forward modulo $n$ from each index $i$ independently requires up to $n$ steps per element, yielding $O(n^2)$ time on strictly decreasing arrays.

Because any element's next greater value lies at most $n - 1$ steps ahead in circular order, sweeping virtual index `i` across `0` through `2 * n - 1` exposes every possible circular successor in a single monotonic-stack pass, extending [8.3](daily-temperatures.md) to circular arrays. Two equivalent formulations implement this wrap-around:

1. **Doubled array:** Conceptually concatenate `nums` with itself and sweep $2n$ positions, recording results only for the first $n$ indices.
2. **Modulo indexing:** Sweep `i` from `0` to `2 * n - 1`, read `nums[i % n]`, and push indices onto the stack only during the *first* pass (`i < n`).

<div class="callout keyidea">
<span class="label">Key idea</span>

Sweeping `i` across `0 until 2 * n` with modulo indexing `i % n` simulates a doubled array in $O(1)$ extra input space, while restricting pushes to `i < n` ensures every index enters the decreasing stack once and is resolved either on the first pass or during wrap-around.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two boundary rules are mandatory: first, the comparison must be strict (`nums[stack.last()] < cur`) so equal values do *not* resolve one another; second, pushing indices during the second pass (`i >= n`) must be omitted, because second-pass entries would duplicate first-pass indices and could overwrite or remain unresolved unnecessarily.

</div>

Tracing `nums = [1, 2, 1]` across `i = 0..5` ($2n = 6$ steps) demonstrates how index `2` resolves upon wrap-around:

| Step `i` | `idx = i % 3` | `nums[idx]` | Pops & Writes | Stack After Step | `result` |
|---|---|---|---|---|---|
| 0 | 0 | 1 | None | `[0]` (pushed) | `[-1, -1, -1]` |
| 1 | 1 | 2 | Pop `0`: `res[0] = 2` | `[1]` (pushed) | `[2, -1, -1]` |
| 2 | 2 | 1 | None (`2 >= 1`) | `[1, 2]` (pushed) | `[2, -1, -1]` |
| 3 | 0 | 1 | None (`1 >= 1`) | `[1, 2]` (no push) | `[2, -1, -1]` |
| 4 | 1 | 2 | Pop `2`: `res[2] = 2` | `[1]` (no push) | `[2, -1, 2]` |
| 5 | 2 | 1 | None (`2 >= 1`) | `[1]` (remains `-1`) | `[2, -1, 2]` |

The reference implementation uses modulo indexing to avoid allocating a doubled copy, preserving $O(n)$ time and $O(n)$ auxiliary space.

## Approach 1: Linear Scan With Wrap per Element

For each index `i`, scan up to $n$ positions forward modulo $n$ until a strictly greater value appears. This requires $O(n^2)$ time in the worst case, such as on a strictly decreasing array.

## Approach 2: Circular Monotonic Stack (Reference Implementation, Optimal)

```kotlin
class NextGreaterElement_II {
    /**
     * @param nums circular array
     * @return     next greater element for each index, -1 if none
     */
    fun nextGreaterElements(nums: IntArray): IntArray {
        val n = nums.size
        val result = IntArray(n) { -1 }              // default: no greater anywhere
        val stack = mutableListOf<Int>()             // indices of unresolved elements

        // Traverse the array twice (for circular behavior)
        for (i in 0 until 2 * n) {
            val currentIndex = i % n                 // modulo simulates the wrap

            while (stack.isNotEmpty() && nums[stack.last()] < nums[currentIndex]) {
                val index = stack.removeLast()
                result[index] = nums[currentIndex]   // currentIndex is the next greater
            }

            // Only add indices from the first traversal (i < n)
            if (i < n) {
                stack.add(currentIndex)              // each element pushed exactly once
            }
        }
        return result
    }
}
```

```java
import java.util.*;

public class NextGreaterElementII {
    /**
     * @param nums circular array
     * @return     next greater element for each index, -1 if none
     */
    public int[] nextGreaterElements(int[] nums) {
        int n = nums.length;
        int[] result = new int[n];
        Arrays.fill(result, -1);
        Deque<Integer> stack = new ArrayDeque<>();

        for (int i = 0; i < 2 * n; i++) {
            int cur = nums[i % n];

            while (!stack.isEmpty() && nums[stack.peek()] < cur) {
                result[stack.pop()] = cur;
            }
            if (i < n) stack.push(i);                // push only first-pass indices
        }

        return result;
    }
}
```

```cpp
#include <stack>
#include <vector>

class NextGreaterElementII {
public:
    /**
     * @param nums circular array
     * @return     next greater element for each index, -1 if none
     */
    std::vector<int> nextGreaterElements(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<int> result(n, -1);
        std::stack<int> st;

        for (int i = 0; i < 2 * n; i++) {
            int cur = nums[i % n];

            while (!st.empty() && nums[st.top()] < cur) {
                result[st.top()] = cur;
                st.pop();
            }
            if (i < n) st.push(i);                   // push only first-pass indices
        }

        return result;
    }
};
```

```python
def next_greater_elements(nums: list[int]) -> list[int]:
    """
    @param nums: circular array
    @return:     next greater element for each index, -1 if none
    """
    n = len(nums)
    result = [-1] * n
    stack = []                                   # indices of unresolved elements

    for i in range(2 * n):
        cur = nums[i % n]

        while stack and nums[stack[-1]] < cur:
            result[stack.pop()] = cur
        if i < n:
            stack.append(i)                      # push only first-pass indices

    return result
```

```rust
impl Solution {
    /// @param nums circular array
    /// @return     next greater element for each index, -1 if none
    pub fn next_greater_elements(nums: Vec<i32>) -> Vec<i32> {
        let n = nums.len();
        let mut result = vec![-1; n];
        let mut stack: Vec<usize> = Vec::new();

        for i in 0..2 * n {
            let cur = nums[i % n];

            while let Some(&idx) = stack.last() {
                if nums[idx] >= cur {
                    break;
                }
                result[idx] = cur;
                stack.pop();
            }
            if i < n {
                stack.push(i); // push only first-pass indices
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `nums = [1, 2, 3, 4, 3]`.

```
result = [-1,-1,-1,-1,-1], stack = []

i=0 (1): stack empty; push 0.                         stack=[0]
i=1 (2): 2 > 1 -> result[0]=2, pop. push 1.           stack=[1]
i=2 (3): 3 > 2 -> result[1]=3, pop. push 2.           stack=[2]
i=3 (4): 4 > 3 -> result[2]=4, pop. push 3.           stack=[3]
i=4 (3): 3 > 4? no. push 4 (i<5).                     stack=[3,4]
i=5 (1): 1 > 3? no. (i>=5: no push)                   stack=[3,4]
i=6 (2): 2 > 3? no.                                   stack=[3,4]
i=7 (3): 3 > 4? no.  (3 > 3? no — strictly greater)   stack=[3,4]
i=8 (4): 4 > 3 -> result[4]=4, pop. 4 > 4? no.        stack=[3]
i=9 (3): 3 > 4? no.                                   stack=[3]

result = [2,3,4,-1,4] ✓   (index 3 = 4 has no greater — even wrapped; the others resolved)
```

Wrap-around resolution occurs at `i = 8`: the element at index 4 (value `3`) encounters the `4` from the second pass, setting `result[4] = 4`. Index 3 (value `4`) remains on the stack because no element in the array is strictly greater than `4`, so it retains `-1`.

## Complexity

**Time.** Each index is pushed once and popped at most once across $2n$ iterations:

$$
T(n) = O(n)
$$

**Space.** The stack and output array each require linear space:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Next Greater Element I** ([`src/main/kotlin/stack/NextGreaterElement_I.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/NextGreaterElement_I.kt)): The *non-circular* variant with subset queries. A single sweep records each `value -> next greater` mapping in a hash table to answer the query list.
- **Daily Temperatures** ([8.3](daily-temperatures.md)): Records index distances rather than values and omits wrap-around, sharing the same while-pop structure.
- **Next Smaller Element:** Reversing the comparison operator (`>` instead of `<`) solves the symmetric problem without changing any other logic.
- **Interview follow-up:** "Why is one push per element sufficient during a doubled sweep?" The second pass exists *only* to resolve leftover indices from the first pass. Pushing second-pass indices would introduce entries that depend on a third pass, breaking termination or correctness. The `i < n` guard preserves linear time.
