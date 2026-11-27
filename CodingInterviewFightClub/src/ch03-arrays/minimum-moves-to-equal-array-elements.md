# Minimum Moves to Equal Array Elements

> **Source:** [`src/main/kotlin/math/MinimumMovesToEqualArrayElements.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/MinimumMovesToEqualArrayElements.kt)
> **Pattern:** relative-difference invariance · **Core page**

## The Problem

Given an integer array `nums` of length $n$, in a single move **increment $n - 1$ elements** of the array by $1$.

Return the minimum number of moves required to make all elements of `nums` equal.

- Constraints: $1 \le n \le 10^5$, $-10^9 \le \text{nums}[i] \le 10^9$, and the answer is guaranteed to fit in a 32-bit signed integer.

## Examples

```
Example 1
Input:  nums = [1, 2, 3]
Output: 3
Explanation:
  [1, 2, 3] -> [2, 3, 3] -> [3, 4, 3] -> [4, 4, 4]  (3 moves).

Example 2
Input:  nums = [1, 1, 1]
Output: 0
Explanation: All elements are already equal.
```

<figure>
<img src="../figures/ch03_minimum_moves_to_equal_array_elements.svg" alt="Minimum Moves to Equal Array Elements diagram"/>
</figure>

## Intuition

Consider `nums = [1, 2, 3]`. Incrementing two elements by `1` while leaving one element unchanged has the exact same effect on all **pairwise differences** as leaving those two elements unchanged and **decrementing** the single unchosen element by `1`:

- Forward move: `[1, 2, 3]` -> increment `1` and `2` -> `[2, 3, 3]`. Differences from the minimum are `(0, 1, 1)`.
- Equivalent reverse move: `[1, 2, 3]` -> decrement `3` -> `[1, 2, 2]`. Differences from the minimum are also `(0, 1, 1)`.

Because equality depends exclusively on all pairwise differences becoming zero, incrementing $n - 1$ elements by $1$ is mathematically isomorphic to decrementing $1$ element by $1$. Under the decrement view, the fastest way to make `[1, 2, 3]` equal is to reduce every element down to the minimum value `1`: `2` requires `2 - 1 = 1` decrement and `3` requires `3 - 1 = 2` decrements, giving `1 + 2 = 3` moves in total.

This duality can also be verified algebraically without switching frames. Let $m$ be the minimum number of moves, let $x$ be the common final value of every element, let $S = \sum_{i=0}^{n-1} \text{nums}[i]$ be the initial sum, and let $\mu = \min_i \text{nums}[i]$ be the initial minimum element:

1. **Sum conservation:** Each move adds $n - 1$ to the array sum, so after $m$ moves the total sum equals $n \cdot x$:
   $$
   S + m(n - 1) = n \cdot x
   $$
2. **Minimum element bound:** In an optimal sequence, the initial minimum element $\mu$ is incremented in every move (otherwise an extra move would be wasted widening the gap between $\mu$ and larger elements), so its final value satisfies $x = \mu + m$.
3. **Solving for $m$:** Substituting $x = \mu + m$ into the sum equation yields:
   $$
   S + m(n - 1) = n(\mu + m) \implies S - m = n \cdot \mu \implies m = S - n \cdot \mu = \sum_{i=0}^{n-1} (\text{nums}[i] - \mu)
   $$

<div class="callout keyidea">
<span class="label">Key idea</span>

Incrementing <code>n - 1</code> elements by <code>1</code> changes every pairwise difference identically to decrementing the single remaining element by <code>1</code>. Consequently, the minimum number of moves equals the sum of distances from every element down to the array minimum: <code>sum(nums[i] - min(nums))</code>.

</div>

The table below traces the difference accumulation on `nums = [1, 2, 3]` (`min = 1`):

| Index `i` | `nums[i]` | `nums[i] - min` | Running `moves` |
|---|---|---|---|
| `0` | `1` | `0` | `0` |
| `1` | `2` | `1` | `1` |
| `2` | `3` | `2` | `3` |

<div class="callout warn">
<span class="label">Avoiding Sum Overflow</span>

Computing <code>sum(nums) - n * min</code> directly in 32-bit arithmetic can overflow intermediate products even when the final answer fits in a 32-bit integer (for example, when <code>nums = [10^9, 10^9, 10^9]</code>, the answer is <code>0</code>, yet <code>sum(nums)</code> reaches <code>3 * 10^9</code>). Accumulating <code>nums[i] - min</code> directly after finding <code>min</code> keeps every partial sum non-negative and bounded by the final answer itself.

</div>

## Approach 1: Baseline (Repeated Simulation)

Repeatedly locating the maximum and minimum elements in `nums`, incrementing all $n - 1$ elements other than the maximum by `max - min` (or by `1`), and stopping when `max == min` directly simulates the process. Incrementing by `1` takes $O(n \cdot \sum (\text{nums}[i] - \mu))$ time, which exceeds $10^{14}$ operations for large values. Even sorting first and jumping by `max - min` requires $O(n \log n)$ time for sorting, whereas the closed-form difference sum runs in $O(n)$ time without modifying the array.

## Approach 2: Relative-Difference Sum (Optimal)

```kotlin
class MinimumMovesToEqualArrayElements {
    fun minMoves(nums: IntArray): Int {
        val min = nums.minOrNull() ?: 0
        return nums.sumOf { it - min }
    }
}
```

```java
public class MinimumMovesToEqualArrayElements {
    public int minMoves(int[] nums) {
        int min = Integer.MAX_VALUE;

        for (int num : nums) {
            min = Math.min(min, num);
        }

        int moves = 0;

        for (int num : nums) {
            moves += num - min;
        }

        return moves;
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class MinimumMovesToEqualArrayElements {
public:
    int minMoves(const std::vector<int>& nums) {
        if (nums.empty()) {
            return 0;
        }

        int minVal = *std::min_element(nums.begin(), nums.end());
        int moves = 0;

        for (int num : nums) {
            moves += num - minVal;
        }

        return moves;
    }
};
```

```python
def min_moves(nums: list[int]) -> int:
    min_val = min(nums)
    return sum(num - min_val for num in nums)
```

```rust
impl Solution {
    pub fn min_moves(nums: Vec<i32>) -> i32 {
        let Some(&min_val) = nums.iter().min() else {
            return 0;
        };

        nums.iter().map(|&num| num - min_val).sum()
    }
}
```

## Dry Run

**Input:** `nums = [4, 2, 7, 2]`.

```
pass 1 (find min): min_val = 2
pass 2 (accumulate):
  i=0: num=4 -> 4 - 2 = 2 -> moves = 2
  i=1: num=2 -> 2 - 2 = 0 -> moves = 2
  i=2: num=7 -> 7 - 2 = 5 -> moves = 7
  i=3: num=2 -> 2 - 2 = 0 -> moves = 7
return 7
```

## Complexity

**Time.** Two linear scans over `nums` (one to find the minimum, one to sum `nums[i] - min`):

$$
T(n) = O(n)
$$

**Space.** $O(1)$ auxiliary space, storing only scalar variables `min` and `moves`.

## Variants and Follow-Ups

- **Minimum Moves to Equal Array Elements II (LeetCode 462):** When a single move increments *or* decrements one chosen element by $1$, the optimal target value shifts from the minimum to the **median**, minimizing $\sum_{i=0}^{n-1} |\text{nums}[i] - \text{median}|$ in $O(n \log n)$ time (or $O(n)$ expected time via Quickselect).
- **Incrementing $k$ Elements per Move:** When each move increments $k$ distinct elements ($1 \le k < n$) instead of $n - 1$, feasibility requires that $\sum (\text{target} - \text{nums}[i])$ be divisible by $k$ and that every individual deficit $\text{target} - \text{nums}[i]$ not exceed the total number of moves.
- **Single-Pass Computation:** Computing both `min` and `sum` in a single loop with 64-bit accumulators (`long` / `i64`) evaluates `sum - n * min` in one pass while avoiding 32-bit overflow.
