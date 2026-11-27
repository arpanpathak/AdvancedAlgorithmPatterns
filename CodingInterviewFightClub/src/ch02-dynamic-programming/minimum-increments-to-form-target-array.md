# Minimum Increments to Form a Target Array

> **Source:** [`src/main/kotlin/array/dp/MinimumNumberofIncrementsSubarraysFormaTargetArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/MinimumNumberofIncrementsSubarraysFormaTargetArray.kt)
> **Pattern:** 1D DP / greedy difference accumulation · **Core page**

## The Problem

Given an integer array `target` of length $n$, start with an array `initial` of the same length filled with zeros. In a single operation, choose any contiguous subarray of `initial` and increment every element in that subarray by $1$.

Return the minimum number of operations required to transform `initial` into `target`.

- Constraints: $1 \le n \le 10^5$, $1 \le \text{target}[i] \le 10^5$.

## Examples

```
Example 1
Input:  target = [1, 2, 3, 2, 1]
Output: 3
Explanation:
  [0, 0, 0, 0, 0] -> increment [0..4] -> [1, 1, 1, 1, 1]
  [1, 1, 1, 1, 1] -> increment [1..3] -> [1, 2, 2, 2, 1]
  [1, 2, 2, 2, 1] -> increment [2..2] -> [1, 2, 3, 2, 1]
  Total: 3 operations.

Example 2
Input:  target = [3, 1, 5, 4, 2]
Output: 7
Explanation:
  Start with 3 operations for index 0 -> contributes 3.
  Index 1 drops to 1 (reuses 1 of the 3 active layers) -> +0.
  Index 2 rises from 1 to 5 (needs 4 new layers) -> +4.
  Index 3 drops to 4 -> +0.
  Index 4 drops to 2 -> +0.
  Total: 3 + 0 + 4 + 0 + 0 = 7 operations.
```

<figure>
<img src="../figures/ch02_minimum_increments_to_form_target_array.svg" alt="Minimum Increments to Form a Target Array diagram"/>
</figure>

## Intuition

Picture `target = [3, 1, 5, 4, 2]` as a skyline of vertical columns of heights `3, 1, 5, 4, 2`. Each subarray increment paints a horizontal unit-height brick across a contiguous range of columns. Building column `0` of height `3` requires starting `3` horizontal bricks at index `0`. Moving to column `1` of height `1`, two of those three bricks must terminate before index `1`, while one brick extends directly through column `1` at zero extra cost. Moving to column `2` of height `5`, only `1` active brick arrives from column `1`, so `5 - 1 = 4` new bricks must start at index `2`. Moving to column `3` (height `4`) and column `4` (height `2`), the height only decreases, so existing active bricks terminate early without starting any new brick. The total number of bricks started is `3 + 0 + 4 + 0 + 0 = 7`.

Formally, let $dp[i]$ denote the minimum number of subarray increment operations needed to build the prefix `target[0..i]`. At index $i = 0$, the prefix has a single element, so $dp[0] = \text{target}[0]$. When extending from prefix $i - 1$ to index $i$, exactly $\text{target}[i - 1]$ operations cover index $i - 1$, and any subset of them can be extended rightward to cover index $i$ at no additional cost:

- If $\text{target}[i] \le \text{target}[i - 1]$, extending $\text{target}[i]$ of the existing operations from $i - 1$ satisfies index $i$ completely, so $dp[i] = dp[i - 1]$.
- If $\text{target}[i] > \text{target}[i - 1]$, all $\text{target}[i - 1]$ operations covering $i - 1$ can be extended to $i$, leaving a deficit of $\text{target}[i] - \text{target}[i - 1]$ new operations that must begin at index $i$. Thus $dp[i] = dp[i - 1] + (\text{target}[i] - \text{target}[i - 1])$.

Combining both cases yields the closed-form recurrence and sum:

$$
dp[i] = dp[i - 1] + \max(0, \text{target}[i] - \text{target}[i - 1]), \qquad dp[n - 1] = \text{target}[0] + \sum_{i=1}^{n-1} \max(0, \text{target}[i] - \text{target}[i - 1])
$$

To verify optimality, observe that every operation covering index $i$ but not index $i - 1$ contributes $+1$ to the difference $\text{target}[i] - \text{target}[i - 1]$. Therefore, any valid sequence of operations must start at least $\max(0, \text{target}[i] - \text{target}[i - 1])$ operations at index $i$ (and at least $\text{target}[0]$ at index $0$). Summing this lower bound over all indices matches the greedy count exactly.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every upward step <code>target[i] - target[i - 1] &gt; 0</code> forces that exact number of new subarray operations to begin at index <code>i</code>, whereas every downward step reuses operations already active at index <code>i - 1</code>. Because each state <code>dp[i]</code> depends only on <code>dp[i - 1]</code> and the adjacent pair <code>(target[i - 1], target[i])</code>, the entire DP compresses to a single running accumulator.

</div>

The table below traces the running state on `target = [3, 1, 5, 4, 2]`:

| Index `i` | `target[i - 1]` | `target[i]` | `max(0, target[i] - target[i - 1])` | `operations` (`dp[i]`) | Active layers carried right |
|---|---|---|---|---|---|
| `0` | `0` (virtual) | `3` | `3` | `3` | `3` |
| `1` | `3` | `1` | `0` | `3` | `1` |
| `2` | `1` | `5` | `4` | `7` | `5` |
| `3` | `5` | `4` | `0` | `7` | `4` |
| `4` | `4` | `2` | `0` | `7` | `2` |

<div class="callout warn">
<span class="label">Overflow Consideration Under Generalized Constraints</span>

Under the standard constraints (<code>n &lt;= 10^5</code>, <code>target[i] &lt;= 10^5</code>), the maximum alternating sum is roughly <code>5 * 10^4 * 10^5 = 5 * 10^9</code> only if values oscillate between <code>0</code> and <code>10^5</code>; with <code>target[i] &gt;= 1</code>, worst-case alternating peaks <code>[10^5, 1, 10^5, 1, ...]</code> can reach approximately <code>5 * 10^9</code>, which exceeds signed 32-bit integer range (<code>2.14 * 10^9</code>) if the problem variant does not guarantee a 32-bit answer. Checking whether the output fits in 32-bit or 64-bit integers is essential in production code.

</div>

## Approach 1: Baseline (Divide and Conquer on Minimum Element)

A recursive divide-and-conquer algorithm finds the minimum value $m$ in the current subarray $[l, r]$, applies $m$ full-width operations across $[l, r]$, subtracts $m$ from every element, and recurses on each non-zero contiguous segment split by the indices where the minimum occurred. Finding the minimum directly takes $O(n)$ per level, yielding $O(n^2)$ worst-case time on sorted arrays. Accelerating range-minimum queries with a segment tree or sparse table improves this to $O(n \log n)$ time and $O(n)$ space, but still performs unnecessary tree work compared to the linear-time difference scan.

## Approach 2: Single-Pass Positive-Difference Accumulation (Optimal)

```kotlin
class MinimumNumberofIncrementsSubarraysFormaTargetArray {
    fun minNumberOperations(target: IntArray): Int {
        var operations = target[0]

        for (i in 1..target.lastIndex) {
            operations += maxOf(0, target[i] - target[i-1])
        }

        return operations
    }
}
```

```java
public class MinimumNumberOfIncrementsSubarraysFormATargetArray {
    public int minNumberOperations(int[] target) {
        int operations = target[0];

        for (int i = 1; i < target.length; i++) {
            if (target[i] > target[i - 1]) {
                operations += target[i] - target[i - 1];
            }
        }

        return operations;
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class MinimumNumberOfIncrementsSubarraysFormATargetArray {
public:
    int minNumberOperations(const std::vector<int>& target) {
        int operations = target[0];

        for (std::size_t i = 1; i < target.size(); ++i) {
            operations += std::max(0, target[i] - target[i - 1]);
        }

        return operations;
    }
};
```

```python
def min_number_operations(target: list[int]) -> int:
    operations = target[0]

    for i in range(1, len(target)):
        if target[i] > target[i - 1]:
            operations += target[i] - target[i - 1]

    return operations
```

```rust
impl Solution {
    pub fn min_number_operations(target: Vec<i32>) -> i32 {
        let Some(&first) = target.first() else {
            return 0;
        };

        let mut operations = first;

        for pair in target.windows(2) {
            if pair[1] > pair[0] {
                operations += pair[1] - pair[0];
            }
        }

        operations
    }
}
```

## Dry Run

**Input:** `target = [3, 1, 5, 4, 2]`.

```
init: operations = target[0] = 3
i=1:  target[1]=1, target[0]=3 -> delta = max(0, 1 - 3) = 0 -> operations = 3
i=2:  target[2]=5, target[1]=1 -> delta = max(0, 5 - 1) = 4 -> operations = 7
i=3:  target[3]=4, target[2]=5 -> delta = max(0, 4 - 5) = 0 -> operations = 7
i=4:  target[4]=2, target[3]=4 -> delta = max(0, 2 - 4) = 0 -> operations = 7
done -> return 7
```

## Complexity

**Time.** The loop inspects each adjacent pair `(target[i - 1], target[i])` once with constant work per element:

$$
T(n) = O(n)
$$

**Space.** $O(1)$ auxiliary space, storing only the scalar `operations` counter and loop index.

## Variants and Follow-Ups

- **Minimum Operations to Make Array Equal to Target (Increments and Decrements):** When both $+1$ and $-1$ subarray operations are allowed to transform array `nums` into `target`, define the signed difference array $d[i] = \text{target}[i] - \text{nums}[i]$. Positive runs and negative runs are processed independently with the same adjacent-difference rule, requiring $\sum \max(0, |d[i]| - |d[i - 1]|)$ when signs match and $+|d[i]|$ whenever the sign flips.
- **Reconstructing the Explicit Operations:** To output the exact list of $[l, r]$ intervals rather than just the count, maintain a stack of active start indices; whenever `target[i]` rises, push `i` (`delta` times), and whenever `target[i]` falls, pop start indices and emit `[start, i - 1]`.
- **Circular Array Variant:** If subarray increments may wrap around the end of the array, the optimal cost drops to $\max\left(\max_i \text{target}[i], \frac{1}{2}\sum_{i=0}^{n-1} |\text{target}[i] - \text{target}[(i+1) \bmod n]|\right)$ when an operation can span the boundary, shifting the problem into circular flow balancing.
