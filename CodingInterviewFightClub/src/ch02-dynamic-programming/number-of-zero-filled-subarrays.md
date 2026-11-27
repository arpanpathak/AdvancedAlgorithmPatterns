# 2.39 Number of Zero-Filled Subarrays

> **Source**: [`src/main/kotlin/array/prefixsum/NumberOfZeroFilledSubArrays.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/NumberOfZeroFilledSubArrays.kt)
> **Pattern**: run counting · **Core page**

## The Problem

Given an integer array `nums` of length $n$, return the total number of non-empty **contiguous** subarrays whose elements are all equal to `0`. Two subarrays are counted as distinct if they differ in their start or end indices, even when they have the same length. Because the count can reach $\frac{n(n + 1)}{2} \approx 5 \times 10^9$ when all elements are `0`, return the result as a 64-bit signed integer.

- Constraints: $1 \le n \le 10^5$; $-10^9 \le \text{nums}[i] \le 10^9$.

## Examples

```
Example 1
Input:  nums = [1, 3, 0, 0, 2, 0, 0, 0]
Output: 9
Explanation:
  The array contains two maximal runs of zeros:
  - [0, 0] at indices 2..3 (length 2) yields 2 * 3 / 2 = 3 subarrays.
  - [0, 0, 0] at indices 5..7 (length 3) yields 3 * 4 / 2 = 6 subarrays.
  Total zero-filled subarrays: 3 + 6 = 9.

Example 2
Input:  nums = [0, 0, 0]
Output: 6
Explanation:
  A single zero-run of length 3 contains 3 subarrays of length 1,
  2 subarrays of length 2, and 1 subarray of length 3, totaling 3 + 2 + 1 = 6.
```

<figure>
<img src="../figures/ch02_number_of_zero_filled_subarrays.svg" alt="Number of Zero-Filled Subarrays diagram"/>
</figure>

## Intuition: A Zero-Run of Length $L$ Contributes $L(L + 1) / 2$ Subarrays

Consider the first example `nums = [1, 3, 0, 0, 2, 0, 0, 0]`, focusing on the trailing run of three zeros at indices `5` to `7`. When the scan visits index `5` (`0`), it forms `1` new zero-filled subarray (`[0]`). At index `6` (`0`), it extends that earlier subarray to `[0, 0]` and starts a fresh `[0]`, adding `2` new subarrays. At index `7` (`0`), it extends both prior suffixes and adds `[0]`, contributing `3` new subarrays, for `1 + 2 + 3 = 6` subarrays in that block alone. Combined with the earlier run of two zeros at indices `2` and `3` (`1 + 2 = 3`), the array contains `3 + 6 = 9` zero-filled subarrays.

**Why exhaustive enumeration fails.** Let $n$ be the length of `nums`. Scanning all index pairs $(l, r)$ with start index $l$ and end index $r$ ($0 \le l \le r < n$) and checking whether every element in `nums[l..r]` equals `0` inspects $\Theta(n^2)$ windows (or $\Theta(n^3)$ if each window is rescanned from scratch). For $n = 10^5$, quadratic enumeration performs up to $5 \times 10^9$ checks and exceeds standard time budgets.

**Linear DP on subarray endings and minimal state.** For each array index $i$ ($0 \le i < n$) with value `nums[i]`, define $dp[i]$ as the number of zero-filled contiguous subarrays terminating *exactly* at index $i$ (with $dp[-1] = 0$ by convention). Because every valid subarray has a unique right endpoint $i$, the answer is the sum $\sum_{i=0}^{n-1} dp[i]$, governed by a two-branch recurrence:

$$
dp[i] = \begin{cases} dp[i - 1] + 1 & \text{if } \text{nums}[i] = 0 \\\\ 0 & \text{if } \text{nums}[i] \ne 0 \end{cases}
$$

In the algorithm, a zero at index $i$ increments the scalar run counter `currentZeroCount` by `1` and adds it to `count`, while any non-zero value resets `currentZeroCount` to `0`, reusing the previous state without allocating an $O(n)$ table.

Each consecutive zero extends all previous zero-only suffixes ending at the prior index and forms a new length-1 subarray of its own. Thus, when a contiguous run of zeros reaches length $L$ (tracked by `currentZeroCount`), the $L$ steps add $1 + 2 + \dots + L = L(L + 1) / 2$ valid subarrays to the total. Because $dp[i]$ depends exclusively on $dp[i - 1]$, a single scalar `currentZeroCount` replaces the full $O(n)$ array.

<div class="callout keyidea">
<span class="label">Key idea</span>

Incrementing <code>currentZeroCount</code> and adding it to <code>count</code> at each zero computes the closed-form triangular sum $1 + 2 + \dots + L = L(L + 1) / 2$ incrementally for every maximal zero-run of length $L$, without tracking run boundaries or requiring a post-loop flush.

</div>

**Step-by-step state progression.** On `nums = [1, 3, 0, 0, 2, 0, 0, 0]`, `currentZeroCount` increments across each contiguous zero block and resets to `0` on any non-zero element, while `count` accumulates the newly formed subarrays at every index:

| Index $i$ | `nums[i]` | `currentZeroCount` ($dp[i]$) | New subarrays ending at $i$ | Cumulative `count` |
| :---: | :---: | :---: | :---: | :---: |
| `0` | `1` | `0` | none | `0` |
| `1` | `3` | `0` | none | `0` |
| `2` | `0` | `1` | `[0]` | `1` |
| `3` | `0` | `2` | `[0]`, `[0, 0]` | `3` |
| `4` | `2` | `0` | none (run reset) | `3` |
| `5` | `0` | `1` | `[0]` | `4` |
| `6` | `0` | `2` | `[0]`, `[0, 0]` | `6` |
| `7` | `0` | `3` | `[0]`, `[0, 0]`, `[0, 0, 0]` | `9` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

An all-zero array of length $n = 10^5$ contains $n(n + 1) / 2 = 5{,}000{,}050{,}000$ zero-filled subarrays, which overflows a 32-bit signed integer ($2^{31} - 1 \approx 2.14 \times 10^9$). The running total <code>count</code> must therefore be stored in a 64-bit integer (<code>Long</code>, <code>long</code>, <code>long long</code>, or <code>i64</code>). Accumulating inside the loop also handles arrays ending in a zero-run without any special post-loop settlement, and arrays without zeros return <code>0</code>.

</div>

```kotlin
var count = 0L
var currentZeroCount = 0

for (num in nums) {
    if (num == 0) {
        currentZeroCount++
        count += currentZeroCount
    } else {
        currentZeroCount = 0
    }
}
return count
```

## Approach 1: Run Accumulation (Optimal)

```kotlin
class NumberOfZeroFilledSubArrays {
    /**
     * @param nums input array
     * @return     count of zero-only subarrays
     */
    fun zeroFilledSubarray(nums: IntArray): Long {
        var count = 0L
        var currentZeroCount = 0

        for (num in nums) {
            if (num == 0) {
                currentZeroCount++
                count += currentZeroCount
            } else {
                currentZeroCount = 0
            }
        }
        return count
    }
}
```

```java
public class NumberOfZeroFilledSubarrays {
    /**
     * @param nums input array
     * @return     count of zero-only subarrays
     */
    public long zeroFilledSubarray(int[] nums) {
        long count = 0;
        int run = 0;

        for (int num : nums) {
            if (num == 0) {
                run++;
                count += run;
            } else {
                run = 0;
            }
        }

        return count;
    }
}
```

```cpp
#include <vector>

class NumberOfZeroFilledSubarrays {
public:
    /**
     * @param nums input array
     * @return     count of zero-only subarrays
     */
    long long zeroFilledSubarray(std::vector<int>& nums) {
        long long count = 0;
        int run = 0;

        for (int num : nums) {
            if (num == 0) { run++; count += run; }
            else run = 0;
        }

        return count;
    }
};
```

```python
def zero_filled_subarray(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     count of zero-only subarrays
    """
    count = 0
    run = 0

    for num in nums:
        if num == 0:
            run += 1
            count += run
        else:
            run = 0

    return count
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     count of zero-only subarrays
    pub fn zero_filled_subarray(nums: Vec<i32>) -> i64 {
        let (mut count, mut run) = (0i64, 0i64);

        for num in nums {
            if num == 0 {
                run += 1;
                count += run;
            } else {
                run = 0;
            }
        }

        count
    }
}
```

## Reading the Code: Mechanics of Run Accumulation

```kotlin
var count = 0L
var currentZeroCount = 0
for (num in nums) {
    if (num == 0) {
        currentZeroCount++
        count += currentZeroCount
    } else {
        currentZeroCount = 0
    }
}
return count
```

The variable `currentZeroCount` maintains the length of the active zero-run. When a run grows from $L$ to $L + 1$ zeros, the new subarrays ending at the current index number exactly $L + 1$: the single-element subarray `[0]`, together with the $L$ suffixes that extend the preceding run. Adding the run length to `count` at each zero telescopes into the closed-form sum $L(L + 1) / 2$ for every maximal zero-run without evaluating the formula explicitly.

- **`currentZeroCount++` extends the active run.** Each consecutive zero increments the length of the current contiguous block.
- **`count += currentZeroCount` accumulates new subarrays.** At run length $L$, the subarrays ending at the current position are `[0]`, `[0, 0]`, through the full run of length $L$ (exactly $L$ subarrays). Summing $1 + 2 + \dots + L = L(L + 1) / 2$ yields 6 subarrays for a run of length 3.
- **`currentZeroCount = 0` resets on a non-zero element.** No valid subarray can span a non-zero value, so the counter restarts at zero for any subsequent block.
- **64-bit accumulator (`Long`):** A single run of length $10^5$ contributes approximately $5 \times 10^9$ subarrays, which exceeds the 32-bit signed integer range. Using a 64-bit integer is required to prevent overflow.

For `nums = [1, 3, 0, 0, 2, 0, 0, 0]`, the run of length 2 at indices 2 to 3 adds $1 + 2 = 3$ subarrays, and the run of length 3 at indices 5 to 7 adds $1 + 2 + 3 = 6$ subarrays. Because the intervening `2` resets the counter, the two runs are independent and sum to 9.

## Dry Run

**Input:** `nums = [1, 3, 0, 0, 2, 0, 0, 0]`.

```
run of 2 zeros (indices 2..3) -> 1 + 2 = 3 subarrays ([0] at 2, [0] at 3, [0,0] at 2..3)
run of 3 zeros (indices 5..7) -> 1 + 2 + 3 = 6 subarrays
Total = 3 + 6 = 9   (for [0,0,0] alone, the result is 6)
```

## Complexity

**Time.** Let $n$ be the length of `nums` and $T(n)$ be the worst-case running time. The algorithm performs a single linear pass over the array:

$$
T(n) = O(n)
$$

Each element executes one branch check and at most two scalar arithmetic operations, advancing the scan pointer once per index.

**Space.** Let $S(n)$ denote the auxiliary memory used beyond the input. The algorithm maintains constant auxiliary state:

$$
S(n) = O(1)
$$

Only two scalar counters (`count` and `currentZeroCount`) are stored in memory across the entire traversal.

## Variants and Follow-Ups

- **Follow-up question:** Why does each zero add `run` to the total? Each new zero extends all `run - 1` preceding zero-only suffixes and forms a length-1 subarray of its own, contributing `run` new subarrays per step and telescoping to $L(L + 1) / 2$ per maximal run.
