# 8.25 Sum Of Subarray Minimums

> **Source:** [`src/main/kotlin/stack/SumOfSubArrayMinimum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/SumOfSubArrayMinimum.kt)
> **Pattern:** Monotonic-stack contribution counting · **Core page**

## The Problem

Given an integer array `arr` of length $n$, compute the sum of $\min(b)$ over every non-empty contiguous subarray $b = \text{arr}[l..r]$ ($0 \le l \le r < n$). Because the total can be large, return the result modulo $10^9 + 7$.

- Constraints: $1 \le n \le 3 \times 10^4$; $1 \le \text{arr}[i] \le 3 \times 10^4$.

## Examples

```
Input:  arr = [3, 1, 2, 4]
Output: 17
Explanation: All 10 contiguous subarrays and their minimums are:
  Length 1: [3] -> 3, [1] -> 1, [2] -> 2, [4] -> 4         (sum = 10)
  Length 2: [3,1] -> 1, [1,2] -> 1, [2,4] -> 2             (sum = 4)
  Length 3: [3,1,2] -> 1, [1,2,4] -> 1                     (sum = 2)
  Length 4: [3,1,2,4] -> 1                                 (sum = 1)
  Total = 10 + 4 + 2 + 1 = 17.

Input:  arr = [2, 2, 1]
Output: 9
Explanation: The 6 contiguous subarrays and their minimums are:
  [2] -> 2, [2] -> 2, [1] -> 1, [2,2] -> 2, [2,1] -> 1, [2,2,1] -> 1.
  Total = 2 + 2 + 1 + 2 + 1 + 1 = 9.
```

<figure>
<img src="../figures/ch08_sum_of_subarray_minimums.svg" alt="Sum Of Subarray Minimums diagram"/>
</figure>

## Intuition: Contribution Counting by Left and Right Spans

Consider `arr = [3, 1, 2, 4]` and focus on element `1` at index `1`. No other element in the array is smaller than `1`, so every contiguous subarray containing index `1` has `1` as its minimum. Such a subarray can start at index `0` or `1` (`2` choices) and end at index `1`, `2`, or `3` (`3` choices), giving $2 \times 3 = 6$ subarrays and a total contribution of $1 \times 6 = 6$ from index `1` alone. By contrast, enumerating all $\frac{n(n+1)}{2}$ contiguous subarrays of an $n$-element array and tracking the running minimum for each starting index requires $\Theta(n^2)$ time ($\approx 4.5 \times 10^8$ iterations when $n = 3 \times 10^4$), exceeding strict time limits.

Inverting the summation order unlocks a linear-time solution: rather than asking *which element is the minimum of each subarray*, ask *for how many subarrays is `arr[i]` the minimum*. For each index `i`, let `left[i]` be the index of the nearest strictly smaller element to the left (or `-1` if none exists), and let `right[i]` be the index of the nearest smaller-or-equal element to the right (or `n` if none exists). Any subarray `[l, r]` with start index `l` and end index `r` satisfying `left[i] < l <= i <= r < right[i]` has `arr[i]` as its minimum. Because there are $(i - \text{left}[i])$ choices for `l` and $(\text{right}[i] - i)$ choices for `r`, index `i` contributes:

$$\text{arr}[i] \times (i - \text{left}[i]) \times (\text{right}[i] - i)$$

In the algorithm, two monotonic increasing stack passes populate `left[i]` and `right[i]` for every index in $O(n)$ time (popping larger-or-equal elements from the left and strictly larger elements from the right), after which a single summation loop evaluates this product for each `i`.

```kotlin
val stack = ArrayDeque<Int>()
var sum = 0L
val mod = 1_000_000_007

val left = IntArray(n)
val right = IntArray(n)

// left[i] = index of previous smaller
for (i in 0 until n) {
    while (stack.isNotEmpty() && arr[stack.last()] >= arr[i]) stack.removeLast()
    left[i] = if (stack.isEmpty()) -1 else stack.last()
    stack.add(i)
}

stack.clear()
// right[i] = index of next smaller-or-equal
for (i in n - 1 downTo 0) {
    while (stack.isNotEmpty() && arr[stack.last()] > arr[i]) stack.removeLast()
    right[i] = if (stack.isEmpty()) n else stack.last()
    stack.add(i)
}

for (i in 0 until n) {
    sum = (sum + arr[i].toLong() * (i - left[i]) * (right[i] - i)) % mod
}
return sum.toInt()
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Two monotonic increasing stack passes compute `left[i]` (previous strictly smaller) and `right[i]` (next smaller-or-equal) for all $n$ elements in $O(n)$ time, decomposing the quadratic sum over subarrays into a linear sum of per-element contributions.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Asymmetric tie-breaking is mandatory whenever duplicate values exist (such as `[3, 1, 2, 1]`): using strict `<` on both sides would double-count subarrays containing both copies of `1`, while using non-strict `<=` on both sides would omit them. Popping `>=` on the left and strictly `>` on the right assigns every tied subarray uniquely to its leftmost (or symmetrically rightmost) minimum. Also cast `arr[i]` to 64-bit `Long` before multiplying spans to avoid 32-bit integer overflow prior to taking modulo $10^9 + 7$.

</div>

Tracing `arr = [3, 1, 2, 4]` shows each element's span and total contribution:

| Index `i` | `arr[i]` | `left[i]` (prev `<`) | `right[i]` (next `<=`) | Left Span `i - left[i]` | Right Span `right[i] - i` | Contribution |
|---|---|---|---|---|---|---|
| 0 | `3` | `-1` | `1` | `1` | `1` | `3 * 1 * 1 = 3` |
| 1 | `1` | `-1` | `4` | `2` | `3` | `1 * 2 * 3 = 6` |
| 2 | `2` | `1` | `4` | `1` | `2` | `2 * 1 * 2 = 4` |
| 3 | `4` | `2` | `4` | `1` | `1` | `4 * 1 * 1 = 4` |

Summing the contributions gives `3 + 6 + 4 + 4 = 17`.

<figure>
<img src="../figures/ch08_sum_of_subarray_minimums_trace.svg" alt="Sum of Subarray Minimums Asymmetric Tie-Breaking Trace"/>
</figure>

This applies the monotonic stack boundary technique of [8.3](daily-temperatures.md) and [8.5](largest-rectangle-in-histogram.md) to exact subarray counting.

## Approach 1: Monotonic-Stack Contributions (Optimal)

Compute `left` and `right` boundary arrays in two monotonic-stack passes, then accumulate each element's weighted span contribution modulo $10^9 + 7$.

```kotlin
class SumOfSubArrayMinimum {
    /**
     * @param arr input array
     * @return    sum of subarray minimums mod 1e9+7
     */
    fun sumSubarrayMins(arr: IntArray): Int {
        val n = arr.size
        val stack = ArrayDeque<Int>()
        var sum = 0L
        val mod = 1_000_000_007

        val left = IntArray(n)
        for (i in 0 until n) {
            while (stack.isNotEmpty() && arr[stack.last()] >= arr[i]) stack.removeLast()
            left[i] = if (stack.isEmpty()) -1 else stack.last()
            stack.add(i)
        }

        stack.clear()
        val right = IntArray(n)
        for (i in n - 1 downTo 0) {
            while (stack.isNotEmpty() && arr[stack.last()] > arr[i]) stack.removeLast()
            right[i] = if (stack.isEmpty()) n else stack.last()
            stack.add(i)
        }

        for (i in 0 until n) {
            sum = (sum + arr[i].toLong() * (i - left[i]) * (right[i] - i)) % mod
        }
        return sum.toInt()
    }
}
```

```java
import java.util.*;

public class SumOfSubarrayMinimums {
    /**
     * @param arr input array
     * @return    sum of subarray minimums mod 1e9+7
     */
    public int sumSubarrayMins(int[] arr) {
        int n = arr.length;
        int mod = 1_000_000_007;
        Deque<Integer> stack = new ArrayDeque<>();
        int[] left = new int[n], right = new int[n];

        for (int i = 0; i < n; i++) {
            while (!stack.isEmpty() && arr[stack.peek()] >= arr[i]) stack.pop();
            left[i] = stack.isEmpty() ? -1 : stack.peek();
            stack.push(i);
        }

        stack.clear();

        for (int i = n - 1; i >= 0; i--) {
            while (!stack.isEmpty() && arr[stack.peek()] > arr[i]) stack.pop();
            right[i] = stack.isEmpty() ? n : stack.peek();
            stack.push(i);
        }

        long sum = 0;

        for (int i = 0; i < n; i++) {
            sum = (sum + (long) arr[i] * (i - left[i]) * (right[i] - i)) % mod;
        }

        return (int) sum;
    }
}
```

```cpp
#include <vector>
#include <stack>

class SumOfSubarrayMinimums {
public:
    /**
     * @param arr input array
     * @return    sum of subarray minimums mod 1e9+7
     */
    int sumSubarrayMins(std::vector<int>& arr) {
        int n = arr.size();
        long long mod = 1e9 + 7;
        std::stack<int> st;
        std::vector<int> left(n), right(n);

        for (int i = 0; i < n; i++) {
            while (!st.empty() && arr[st.top()] >= arr[i]) st.pop();
            left[i] = st.empty() ? -1 : st.top();
            st.push(i);
        }

        while (!st.empty()) st.pop();
        for (int i = n - 1; i >= 0; i--) {
            while (!st.empty() && arr[st.top()] > arr[i]) st.pop();
            right[i] = st.empty() ? n : st.top();
            st.push(i);
        }

        long long sum = 0;

        for (int i = 0; i < n; i++) {
            sum = (sum + (long long)arr[i] * (i - left[i]) * (right[i] - i)) % mod;
        }

        return (int)sum;
    }
};
```

```python
def sum_subarray_mins(arr: list[int]) -> int:
    """
    @param arr: input array
    @return:    sum of subarray minimums mod 1e9+7
    """
    n = len(arr)
    mod = 10**9 + 7

    left = [-1] * n
    stack = []

    for i in range(n):
        while stack and arr[stack[-1]] >= arr[i]:
            stack.pop()
        left[i] = stack[-1] if stack else -1
        stack.append(i)

    right = [n] * n
    stack = []

    for i in range(n - 1, -1, -1):
        while stack and arr[stack[-1]] > arr[i]:
            stack.pop()
        right[i] = stack[-1] if stack else n
        stack.append(i)

    return sum(arr[i] * (i - left[i]) * (right[i] - i) for i in range(n)) % mod
```

```rust
impl Solution {
    /// @param arr input array
    /// @return    sum of subarray minimums mod 1e9+7
    pub fn sum_subarray_mins(arr: Vec<i32>) -> i32 {
        const MOD: i64 = 1_000_000_007;
        let n = arr.len();
        let mut left = vec![0i64; n];
        let mut right = vec![0i64; n];
        let mut stack: Vec<usize> = Vec::with_capacity(n);

        for i in 0..n {
            while stack.last().is_some_and(|&j| arr[j] >= arr[i]) {
                stack.pop();
            }
            left[i] = stack.last().map_or(-1, |&j| j as i64);
            stack.push(i);
        }

        stack.clear();

        for i in (0..n).rev() {
            while stack.last().is_some_and(|&j| arr[j] > arr[i]) {
                stack.pop();
            }
            right[i] = stack.last().map_or(n as i64, |&j| j as i64);
            stack.push(i);
        }

        let sum = (0..n).fold(0i64, |acc, i| {
            (acc + arr[i] as i64 * (i as i64 - left[i]) * (right[i] - i as i64)) % MOD
        });
        sum as i32
    }
}
```

## Dry Run

**Input:** `arr = [3, 1, 2, 4]`.

```
Left pass (previous strictly smaller):
  i=0 (3): stack empty         -> left[0] = -1, stack=[0]
  i=1 (1): pop 0 (3 >= 1)      -> left[1] = -1, stack=[1]
  i=2 (2): 1 < 2               -> left[2] =  1, stack=[1, 2]
  i=3 (4): 2 < 4               -> left[3] =  2, stack=[1, 2, 3]

Right pass (next smaller-or-equal):
  i=3 (4): stack empty         -> right[3] = 4, stack=[3]
  i=2 (2): pop 3 (4 > 2)       -> right[2] = 4, stack=[2]
  i=1 (1): pop 2 (2 > 1)       -> right[1] = 4, stack=[1]
  i=0 (3): 1 <= 3              -> right[0] = 1, stack=[1, 0]

Contributions:
  i=0 (3): 3 * (0 - (-1)) * (1 - 0) = 3 * 1 * 1 = 3
  i=1 (1): 1 * (1 - (-1)) * (4 - 1) = 1 * 2 * 3 = 6
  i=2 (2): 2 * (2 - 1)    * (4 - 2) = 2 * 1 * 2 = 4
  i=3 (4): 4 * (3 - 2)    * (4 - 3) = 4 * 1 * 1 = 4

Total: 3 + 6 + 4 + 4 = 17
```

## Complexity

**Time.** Two linear monotonic-stack passes plus one summation pass:

$$
T(n) = O(n)
$$

**Space.** The `left`, `right`, and stack arrays:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Sum of Subarray Ranges** ([8.26](sum-of-subarray-ranges.md)): Computes $\sum (\max - \min)$ across all subarrays by pairing the minimum-contribution sum with its maximum-contribution counterpart.
- **Interview follow-up:** *Why must the inequality be strict on one side and non-strict on the other?* If both sides used strict inequalities, subarrays containing duplicate minimum values would be counted once for each occurrence. If both sides used non-strict inequalities, subarrays spanning two equal minima would be omitted. The asymmetric `<` / `<=` split assigns each subarray's minimum to exactly one index.
