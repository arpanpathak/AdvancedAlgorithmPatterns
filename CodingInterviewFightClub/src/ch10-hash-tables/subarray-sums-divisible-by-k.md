# 10.11 Subarray Sums Divisible By K

> **Source:** [`src/main/kotlin/array/prefixsum/SubArraySumsDivisibleByK.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/SubArraySumsDivisibleByK.kt)
> **Pattern:** prefix-sum remainders with `floorMod` · **Core page**

## The Problem

Given a $0$-indexed integer array `nums` of length $n$ and a positive integer `k`, return the total number of non-empty **contiguous subarrays** `nums[l..r]` ($0 \le l \le r < n$) whose sum is divisible by `k` (that is, $\sum_{m=l}^{r} \text{nums}[m] \equiv 0 \pmod k$, including subarrays whose sum is `0` or negative multiples of `k`).

- Constraints: $1 \le n \le 3 \times 10^4$; $-10^4 \le \text{nums}[i] \le 10^4$; $1 \le k \le 10^4$.

## Examples

```
Example 1
Input:  nums = [4, 5, 0, -2, -3, 1], k = 5
Output: 7
Explanation:
  There are 7 contiguous subarrays whose sum is a multiple of 5:
  [4, 5, 0, -2, -3, 1] (sum 5), [5] (sum 5), [5, 0] (sum 5),
  [5, 0, -2, -3] (sum 0), [0] (sum 0), [0, -2, -3] (sum -5), and [-2, -3] (sum -5).

Example 2
Input:  nums = [5], k = 9
Output: 0
Explanation:
  The only non-empty contiguous subarray is [5], whose sum 5 is not divisible by 9.
```

<figure>
<img src="../figures/ch10_subarray_sums_divisible_by_k.svg" alt="Subarray Sums Divisible By K diagram"/>
</figure>

## Intuition: Counting Congruent Prefix-Sum Remainders

Consider `nums = [4, 5, 0, -2, -3, 1]` with divisor `k = 5`. After index `0`, the running prefix sum is `4`, leaving remainder `4` modulo `5`. After index `1`, the running prefix sum is `9`, which also leaves remainder `4` modulo `5`. Because both prefix sums share the same remainder, subtracting the earlier prefix from the later prefix cancels the remainder (`9 - 4 = 5`), guaranteeing that the intervening subarray `[5]` is divisible by `5`.

Testing all $\Theta(n^2)$ pairs of endpoints $(l, r)$ for divisibility by $k$ is too slow for $n = 3 \times 10^4$. Sliding-window methods fail for two independent reasons: negative elements break sum monotonicity, and divisibility by $k$ is non-monotonic under interval expansion or contraction.

This problem generalizes [10.8](subarray-sum-equals-k.md) from exact prefix sums to modular congruence classes. Let $P[0] = 0$ denote the empty prefix sum, and for each prefix length $r$ from $1$ to $n$, let $P[r] = \sum_{m=0}^{r-1} \text{nums}[m]$ denote the sum of the first $r$ elements (with summation index $m$). For any start index $l$ and end boundary $r$ ($0 \le l < r \le n$), the subarray sum $P[r] - P[l]$ is divisible by $k$ if and only if the two prefix sums are congruent modulo $k$:

$$k \mid (P[r] - P[l]) \iff P[r] \equiv P[l] \pmod k$$

In the algorithm, this equivalence partitions all prefix sums into at most $k$ residue buckets indexed by canonical remainders in $\{0, 1, \dots, k - 1\}$: whenever the running sum $P[r]$ normalizes to remainder `rem`, a single $O(1)$ lookup `remFreq[rem]` adds every earlier prefix in that bucket as a valid starting boundary for index $r - 1$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Two prefix sums bound a subarray divisible by $k$ if and only if they share the same canonical remainder modulo $k$. Seeding `remFreq` with `{0: 1}` accounts for the empty prefix $P[0] \equiv 0 \pmod k$, and accumulating `remFreq[rem]` before incrementing it counts every valid subarray in $O(n)$ time and $O(\min(n, k))$ space.

</div>

<div class="callout warn">
<span class="label">Negative remainders under truncated division</span>

In Java, Kotlin, C++, and Rust, the `%` operator computes truncated remainder and retains the sign of the dividend (for example, `-1 % 5 == -1`). Without normalization, $-1$ and $4$ hash to separate buckets even though $-1 \equiv 4 \pmod 5$. Mapping every prefix sum into $[0, k)$ via `Math.floorMod(sum, k)`, `sum.rem_euclid(k)`, or `((sum % k) + k) % k` collapses each congruence class onto a single key.

</div>

Tracing `nums = [4, 5, 0, -2, -3, 1]` with `k = 5` demonstrates how each revisit of a residue class adds all earlier prefixes in that class:

| Index $j$ | `num` | Running `sum` | Canonical `rem` | `remFreq[rem]` (before) | `count` | `remFreq` (after update) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `-` | `0` | `0` | `-` | `0` | `{0: 1}` |
| `0` | `4` | `4` | `4` | `0` | `0` | `{0: 1, 4: 1}` |
| `1` | `5` | `9` | `4` | `1` | `1` | `{0: 1, 4: 2}` |
| `2` | `0` | `9` | `4` | `2` | `3` | `{0: 1, 4: 3}` |
| `3` | `-2` | `7` | `2` | `0` | `3` | `{0: 1, 4: 3, 2: 1}` |
| `4` | `-3` | `4` | `4` | `3` | `6` | `{0: 1, 4: 4, 2: 1}` |
| `5` | `1` | `5` | `0` | `1` | `7` | `{0: 2, 4: 4, 2: 1}` |

<figure>
<img src="../figures/ch10_subarray_sums_divisible_by_k_trace.svg" alt="Subarray Sums Divisible By K: Canonical Remainders and Congruence Classes"/>
</figure>

A single pass keyed by the normalized remainder computes the exact count:

```
remFreq = {0: 1}              # the empty prefix (remainder 0)
sum = 0; count = 0
for num in nums:
    sum += num
    rem = Math.floorMod(sum, k)          # normalized to [0, k)
    count += remFreq[rem]                # earlier prefixes with the same remainder
    remFreq[rem]++
```

**Normalizing negative remainders.** In Java, Kotlin, C++, and Rust, the `%` operator yields a negative remainder when the dividend is negative (for example, `-1 % 5 == -1`). However, $-1$ and $4$ belong to the same residue class modulo $5$ and must map to the same key in $[0, k)$. Java and Kotlin provide `Math.floorMod(sum, k)`, Rust provides `sum.rem_euclid(k)`, C++ computes `((sum % k) + k) % k`, and Python's `%` operator already returns a non-negative remainder for positive $k$.

**Equivalence of matching remainders and divisibility.** By modular arithmetic, $a \equiv b \pmod k$ if and only if $k \mid (a - b)$. Since every subarray sum is a difference of two prefix sums, each earlier prefix sharing the current remainder forms a valid subarray ending at the current index.

**Seeding `{0: 1}`.** The empty prefix has remainder $0$. Seeding the map with `{0: 1}` ensures that any prefix sum already divisible by $k$ (`rem == 0`) is counted as a valid subarray starting at index $0$.

## Approach 1: Enumerate All Subarrays ($O(n^2)$)

Sum every subarray $(i, j)$ and test whether the sum is divisible by $k$. This approach is correct and uses $O(1)$ space, but requires $O(n^2)$ time.

## Approach 2: Remainder-Frequency Map (Optimal)

```kotlin
class SubArraySumsDivisibleByK {
    /**
     * @param A input array (may be negative)
     * @param K divisor
     * @return  number of contiguous subarrays with sum divisible by K
     */
    fun subarraysDivByK(A: IntArray, K: Int): Int {
        var ans = 0
        var sum = 0
        val hm = mutableMapOf<Int, Int>()
        hm[0] = 1                              // the empty prefix (remainder 0)

        for (num in A) {
            sum += num
            val rem = Math.floorMod(sum, K)    // normalize negative remainders!
            ans += hm.getOrDefault(rem, 0)
            hm[rem] = hm.getOrDefault(rem, 0) + 1
        }
        return ans
    }
}
```

```java
import java.util.*;

public class SubarraySumsDivisibleByK {
    /**
     * @param nums input array (may be negative)
     * @param k    divisor
     * @return     number of contiguous subarrays with sum divisible by k
     */
    public int subarraysDivByK(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();
        freq.put(0, 1);                              // the empty prefix (remainder 0)

        int sum = 0, count = 0;

        for (int num : nums) {
            sum += num;
            int rem = Math.floorMod(sum, k);         // normalize negative remainders
            count += freq.getOrDefault(rem, 0);
            freq.merge(rem, 1, Integer::sum);
        }

        return count;
    }
}
```

```cpp
#include <unordered_map>
#include <vector>

class SubarraySumsDivisibleByK {
public:
    /**
     * @param nums input array (may be negative)
     * @param k    divisor
     * @return     number of contiguous subarrays with sum divisible by k
     */
    int subarraysDivByK(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;
        freq[0] = 1;                                 // the empty prefix (remainder 0)

        int sum = 0, count = 0;

        for (int num : nums) {
            sum += num;
            int rem = ((sum % k) + k) % k;           // normalize negative remainders
            count += freq[rem];
            freq[rem]++;
        }

        return count;
    }
};
```

```python
def subarrays_div_by_k(nums: list[int], k: int) -> int:
    """
    @param nums: input array (may be negative)
    @param k:    divisor
    @return:     number of contiguous subarrays with sum divisible by k
    """
    freq = {0: 1}                    # the empty prefix (remainder 0)
    count = 0
    total = 0

    for num in nums:
        total += num
        rem = total % k              # Python's % is already floored
        count += freq.get(rem, 0)
        freq[rem] = freq.get(rem, 0) + 1

    return count
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums input array (may be negative)
    /// @param k    divisor
    /// @return     number of contiguous subarrays with sum divisible by k
    pub fn subarrays_div_by_k(nums: Vec<i32>, k: i32) -> i32 {
        let mut freq = HashMap::from([(0, 1)]);   // the empty prefix (remainder 0)
        let (mut count, mut total) = (0, 0);

        for num in nums {
            total += num;
            let rem = total.rem_euclid(k);        // Euclidean remainder in [0, k)
            count += freq.get(&rem).map_or(0, |&c| c);
            *freq.entry(rem).or_insert(0) += 1;
        }

        count
    }
}
```

## Dry Run

**Input:** `nums = [4,5,0,-2,-3,1]`, `k = 5`.

```
freq = {0:1}, sum=0, count=0
num=4:  sum=4.  rem=floorMod(4,5)=4.  count += freq[4]=0.  freq[4]=1
num=5:  sum=9.  rem=4.               count += 1 -> 1.       freq[4]=2
num=0:  sum=9.  rem=4.               count += 2 -> 3.       freq[4]=3
num=-2: sum=7.  rem=floorMod(7,5)=2. count += 0.            freq[2]=1
num=-3: sum=4.  rem=4.               count += 3 -> 6.       freq[4]=4
num=1:  sum=5.  rem=0.               count += freq[0]=1 -> 7.  freq[0]=2

Output: 7 ✓
```

If a prefix sum reaches `-1`, `floorMod(-1, 5)` evaluates to `4` rather than `-1`, placing it in the residue-4 bucket alongside congruent positive sums. Each new prefix with remainder $r$ pairs with every earlier prefix having remainder $r$: three earlier occurrences of remainder $4$ at `num = -3` contribute $3$ subarrays, and the final `rem = 0` pairs with the seeded empty prefix.

## Complexity

**Time.** One pass with $O(1)$ expected map operations per element:

$$
T(n) = O(n)
$$

**Space.** The remainder frequency map holds at most $\min(n + 1, k)$ entries:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Subarray Sum Equals K** ([10.8](subarray-sum-equals-k.md)): exact-sum counterpart; this problem replaces the key `sum` with `sum mod k`.
- **Continuous Subarray Sum** (`array/prefixsum/ContinuousSubarraySum.kt`): tests whether a subarray of length at least $2$ has a sum divisible by $k$ by storing the *earliest* index of each remainder rather than counts.
- **Make Sum Divisible By P** (`google/`): finds the *shortest* subarray to remove so the remaining sum is divisible by $p$, tracking the latest position of each remainder.
- **Interview follow-up:** "Why does raw `%` fail on negative prefix sums?" In Java, Kotlin, C++, and Rust, `-1 % 5` evaluates to `-1`, which hashes to a different bucket than `4` even though $-1 \equiv 4 \pmod 5$. Normalizing into $[0, k)$ with `floorMod`, `rem_euclid`, or `((x % k) + k) % k` guarantees that congruent prefix sums share a single key.
