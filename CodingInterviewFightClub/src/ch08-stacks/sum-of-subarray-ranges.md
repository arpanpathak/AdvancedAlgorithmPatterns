# 8.26 Sum Of Subarray Ranges

> **Source:** [`src/main/kotlin/stack/SumOfSubArrayRanges.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/SumOfSubArrayRanges.kt)
> **Pattern:** Sum of subarray maximums minus sum of subarray minimums · **Core page**

## The Problem

Given an integer array `nums` of length $n$, define the **range** of a contiguous subarray $b = \text{nums}[l..r]$ ($0 \le l \le r < n$) as $\max(b) - \min(b)$, the difference between its largest and smallest elements. Return the sum of ranges over all non-empty contiguous subarrays of `nums` as a 64-bit integer.

- Constraints: $1 \le n \le 1000$; $-10^9 \le \text{nums}[i] \le 10^9$.

## Examples

```
Input:  nums = [1, 2, 3]
Output: 4
Explanation: All 6 contiguous subarrays and their ranges (max - min) are:
  Length 1: [1] -> 0, [2] -> 0, [3] -> 0
  Length 2: [1,2] -> 2 - 1 = 1, [2,3] -> 3 - 2 = 1
  Length 3: [1,2,3] -> 3 - 1 = 2
  Total = 0 + 0 + 0 + 1 + 1 + 2 = 4.

Input:  nums = [1, 3, 3]
Output: 4
Explanation: The 6 contiguous subarrays and their ranges are:
  [1] -> 0, [3] -> 0, [3] -> 0, [1,3] -> 3 - 1 = 2, [3,3] -> 3 - 3 = 0,
  [1,3,3] -> 3 - 1 = 2.
  Total = 0 + 0 + 0 + 2 + 0 + 2 = 4.
```

<figure>
<img src="../figures/ch08_sum_of_subarray_ranges.svg" alt="Sum Of Subarray Ranges diagram"/>
</figure>

## Intuition: Decomposing Range Sum into Maximums Minus Minimums

Consider `nums = [1, 2, 3]`, which has six contiguous subarrays: `[1]`, `[2]`, `[3]`, `[1, 2]`, `[2, 3]`, and `[1, 2, 3]`. Their maximums sum to `1 + 2 + 3 + 2 + 3 + 3 = 14`, and their minimums sum to `1 + 2 + 3 + 1 + 2 + 1 = 10`, so the sum of all subarray ranges is `14 - 10 = 4`. Evaluating $\max(b) - \min(b)$ across every contiguous subarray $b$ of an $n$-element array via nested loops takes $O(n^2)$ time, which scales poorly as $n$ grows. Because subtraction distributes linearly over finite sums, letting $b$ range over all contiguous subarrays of `nums` decouples the coupled range query into two independent single-extremum sums:

$$\sum_{b} \bigl(\max(b) - \min(b)\bigr) = \sum_{b} \max(b) - \sum_{b} \min(b)$$

In the algorithm, this identity splits the work into two independent sentinel-flushed monotonic-stack sweeps (mirroring [8.25](sum-of-subarray-minimums.md)): one pass accumulates each element's contribution as a subarray maximum, the other accumulates its contribution as a subarray minimum, and a sentinel at `i == n` flushes all remaining stack entries without allocating auxiliary `left[]` or `right[]` arrays:

```kotlin
fun calculateSum(comparator: (Int, Int) -> Boolean): Long {
    val stack = ArrayDeque<Int>()
    var total = 0L

    for (i in 0..n) {
        val curr = if (i < n) nums[i] else Int.MIN_VALUE   // sentinel flushes

        while (stack.isNotEmpty() && comparator(curr, nums[stack.last()])) {
            val mid = stack.removeLast()
            val left = if (stack.isEmpty()) -1 else stack.last()
            val right = i

            total += nums[mid].toLong() * (mid - left) * (right - mid)
        }
        stack.add(i)
    }
    return total
}

return calculateSum { curr, top -> curr < top } +     // sum of minimums
       calculateSum { curr, top -> curr > top }       // sum of maximums
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Linearity of summation splits the sum of subarray ranges into $\sum \max(b) - \sum \min(b)$. Two sentinel-flushed monotonic-stack sweeps resolve both boundaries `(left, right)` at pop time without allocating auxiliary `left[]` or `right[]` arrays, achieving $O(n)$ total time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two implementation invariants must be verified carefully: (1) the virtual sentinel at `i == n` must force every remaining element to pop (using $-\infty$ for the minimum pass and $+\infty$ for the maximum pass, or explicitly checking `i == n`), and (2) the result must be accumulated in 64-bit signed integers (`Long` / `i64`) because subarray range sums can exceed 32-bit `Int` bounds even for $n = 1000$.

</div>

Tracing `nums = [1, 2, 3]` shows each index's maximum contribution and minimum contribution before taking their difference:

| Index `i` | `nums[i]` | Max Count (`left * right`) | Max Contrib | Min Count (`left * right`) | Min Contrib | Net (`max - min`) |
|---|---|---|---|---|---|---|
| 0 | `1` | `1 * 1 = 1` | `1` | `1 * 3 = 3` | `3` | `-2` |
| 1 | `2` | `2 * 1 = 2` | `4` | `1 * 2 = 2` | `4` | `0` |
| 2 | `3` | `3 * 1 = 3` | `9` | `1 * 1 = 1` | `3` | `+6` |

Summing the net column yields `-2 + 0 + 6 = 4` (equivalently `14 - 10 = 4`), matching the brute-force sum of ranges over `[1, 2, 3]`.

## Approach 1: One-Pass Contribution per Extremum (Optimal)

Run the sentinel-flushed monotonic-stack pass once for subarray maximums and once for subarray minimums.

```kotlin
class SumOfSubArrayRanges {
    /**
     * @param nums input array
     * @return     sum of (max - min) over subarrays
     */
    fun subArrayRanges(nums: IntArray): Long {
        val n = nums.size

        fun calculateSum(comparator: (Int, Int) -> Boolean): Long {
            val stack = ArrayDeque<Int>()
            var total = 0L

            for (i in 0..n) {
                val curr = if (i < n) nums[i] else Int.MIN_VALUE

                while (stack.isNotEmpty() && comparator(curr, nums[stack.last()])) {
                    val mid = stack.removeLast()
                    val left = if (stack.isEmpty()) -1 else stack.last()
                    val right = i

                    total += nums[mid].toLong() * (mid - left) * (right - mid)
                }
                stack.add(i)
            }
            return total
        }

        return calculateSum { curr, top -> curr < top } +
               calculateSum { curr, top -> curr > top }
    }
}
```

```java
public class SumOfSubarrayRanges {
    private long calculate(long[] nums, boolean forMin) {
        int n = nums.length;
        Deque<Integer> stack = new ArrayDeque<>();
        long total = 0;

        for (int i = 0; i <= n; i++) {
            long curr = i < n ? nums[i] : (forMin ? Long.MIN_VALUE : Long.MAX_VALUE);

            while (!stack.isEmpty()) {
                int top = stack.peek();
                boolean pop = forMin ? curr < nums[top] : curr > nums[top];
                if (!pop) break;

                int mid = stack.pop();
                int left = stack.isEmpty() ? -1 : stack.peek();
                total += nums[mid] * (mid - left) * (i - mid);
            }
            stack.push(i);
        }

        return total;
    }

    /**
     * @param nums input array
     * @return     sum of (max - min) over subarrays
     */
    public long subArrayRanges(int[] nums) {
        long[] arr = new long[nums.length];

        for (int i = 0; i < nums.length; i++) arr[i] = nums[i];
        return calculate(arr, true) + calculate(arr, false);
    }
}
```

```cpp
#include <vector>
#include <stack>

class SumOfSubarrayRanges {
    long long calculate(std::vector<int>& nums, bool forMin) {
        int n = nums.size();
        std::stack<int> st;
        long long total = 0;

        for (int i = 0; i <= n; i++) {
            long long curr = i < n ? nums[i] : (forMin ? LLONG_MIN : LLONG_MAX);

            while (!st.empty()) {
                int top = st.top();
                bool pop = forMin ? curr < nums[top] : curr > nums[top];
                if (!pop) break;

                int mid = st.top(); st.pop();
                int left = st.empty() ? -1 : st.top();
                total += (long long)nums[mid] * (mid - left) * (i - mid);
            }
            st.push(i);
        }

        return total;
    }

public:
    /**
     * @param nums input array
     * @return     sum of (max - min) over subarrays
     */
    long long subArrayRanges(std::vector<int>& nums) {
        return calculate(nums, true) + calculate(nums, false);
    }
};
```

```python
def sub_array_ranges(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     sum of (max - min) over subarrays
    """
    n = len(nums)

    def calculate(for_min: bool) -> int:
        stack = []
        total = 0

        for i in range(n + 1):
            curr = nums[i] if i < n else (float("-inf") if for_min else float("inf"))

            while stack and (curr < nums[stack[-1]] if for_min else curr > nums[stack[-1]]):
                mid = stack.pop()
                left = stack[-1] if stack else -1
                right = i
                total += nums[mid] * (mid - left) * (right - mid)

            stack.append(i)

        return total

    return calculate(True) + calculate(False)
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     sum of (max - min) over subarrays
    pub fn sub_array_ranges(nums: Vec<i32>) -> i64 {
        fn contribution_sum(nums: &[i32], for_min: bool) -> i64 {
            let n = nums.len();
            let mut stack: Vec<usize> = Vec::with_capacity(n + 1);
            let mut total = 0i64;

            for i in 0..=n {
                let curr = if i < n {
                    nums[i] as i64
                } else if for_min {
                    i64::MIN
                } else {
                    i64::MAX
                };

                while stack.last().is_some_and(|&top| {
                    if for_min { curr < nums[top] as i64 } else { curr > nums[top] as i64 }
                }) {
                    if let Some(mid) = stack.pop() {
                        let left = stack.last().map_or(-1, |&j| j as i64);
                        total += nums[mid] as i64 * (mid as i64 - left) * (i as i64 - mid as i64);
                    }
                }
                stack.push(i);
            }

            total
        }

        contribution_sum(&nums, false) - contribution_sum(&nums, true)
    }
}
```

## Dry Run

**Input:** `nums = [1, 2, 3]`.

```
Minimum pass:
  i=0 (1): push 0.  i=1 (2): push 1.  i=2 (3): push 2.
  i=3 (sentinel -inf):
    pop mid=2 (3): left=1, right=3 -> 3 * (2 - 1) * (3 - 2) = 3 * 1 * 1 = 3
    pop mid=1 (2): left=0, right=3 -> 2 * (1 - 0) * (3 - 1) = 2 * 1 * 2 = 4
    pop mid=0 (1): left=-1, right=3 -> 1 * (0 - (-1)) * (3 - 0) = 1 * 1 * 3 = 3
  min_sum = 3 + 4 + 3 = 10

Maximum pass:
  i=0 (1): push 0.
  i=1 (2): pop mid=0 (1): left=-1, right=1 -> 1 * 1 * 1 = 1. push 1.
  i=2 (3): pop mid=1 (2): left=-1, right=2 -> 2 * 2 * 1 = 4. push 2.
  i=3 (sentinel +inf):
    pop mid=2 (3): left=-1, right=3 -> 3 * 3 * 1 = 9.
  max_sum = 1 + 4 + 9 = 14

Output: max_sum - min_sum = 14 - 10 = 4
```

## Complexity

**Time.** Two linear monotonic-stack passes:

$$
T(n) = O(n)
$$

**Space.** The index stack:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Sum of Subarray Minimums** ([8.25](sum-of-subarray-minimums.md)): Computes the minimum half of this decomposition.
- **Interview follow-up:** *Why can the range sum be decomposed as $\sum \max - \sum \min$?* Summation distributes over subtraction across all subarrays, so the maximum and minimum contributions can be evaluated independently using the same $O(n)$ monotonic-stack span-counting pattern.
