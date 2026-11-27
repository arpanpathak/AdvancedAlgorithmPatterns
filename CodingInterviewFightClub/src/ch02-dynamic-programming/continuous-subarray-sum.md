# 2.38 Continuous Subarray Sum

> **Source**: [`src/main/kotlin/array/prefixsum/ContinuousSubarraySum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/ContinuousSubarraySum.kt)
> **Pattern**: prefix-mod repetition · **Core page**

## The Problem

Given an integer array `nums` and a positive integer `k`, determine whether there exists a contiguous subarray of length at least $2$ whose elements sum to a multiple of `k` (noting that $0$ is always a multiple of `k`).

- Constraints: $1 \le n \le 10^5$.

## Examples

```
Example 1
Input:  nums = [23, 2, 4, 6, 7], k = 6
Output: true
Explanation:
  The contiguous subarray [2, 4] (indices 1..2) has length 2 >= 2 and
  sum 2 + 4 = 6 = 1 * 6, which is a multiple of k = 6.

Example 2
Input:  nums = [23, 2, 6, 4, 7], k = 13
Output: false
Explanation:
  Prefix sums modulo 13 are 0 (empty), 10, 12, 5, 9, 3.
  Because all prefix remainders are distinct, no contiguous subarray
  of length at least 2 sums to a multiple of 13.
```

<figure>
<img src="../figures/ch02_continuous_subarray_sum.svg" alt="Continuous Subarray Sum diagram"/>
</figure>

## Intuition: Congruent Prefix Sums Modulo k

Consider `nums = [23, 2, 4, 6, 7]` with divisor `k = 6`, tracking the running prefix sum modulo `6` as the scan advances from left to right. Before reading any element, the empty prefix has remainder `0`. After `23`, the remainder is `23 % 6 = 5`; after adding `2`, the remainder is `(5 + 2) % 6 = 1`; after adding `4`, the remainder is `(1 + 4) % 6 = 5`. Returning to remainder `5` after scanning `[2, 4]` means the intervening elements shifted the running sum by `0` modulo `6`, confirming that `2 + 4 = 6` is a multiple of `6`. Viewing prefix remainders as positions on a modular clock of size `k` converts a quadratic search over subarray endpoints into a single linear scan for a repeated remainder separated by at least two indices.

**Why exhaustive enumeration and sliding windows fail.** For an input array of length $n$, testing every contiguous subarray of length at least $2$ inspects $\binom{n}{2} = \Theta(n^2)$ index pairs; for $n = 10^5$, this requires roughly $5 \times 10^9$ checks. A two-pointer sliding window cannot be applied either because divisibility by $k$ is *not* monotonic under window expansion or contraction: adding a positive element can convert a non-multiple into a multiple or convert a multiple into a non-multiple, leaving no monotone criterion for advancing the left boundary.

**Modular prefix-sum invariant.** Extending the repeated-prefix technique of [10.24](../ch10-hash-tables/contiguous-array.md) to modular arithmetic resolves the problem in linear time. Let $n$ be the length of `nums`, $k$ be the positive divisor, $t$ be the summation index, and $P_i = \sum_{t=0}^{i} \text{nums}[t]$ denote the prefix sum through index $i$ (with the empty prefix defined as $P_{-1} = 0$). For any two prefix boundary indices $i$ and $j$ satisfying $-1 \le i < j < n$, the contiguous subarray `nums[i + 1 .. j]` has sum $P_j - P_i$, which is divisible by $k$ if and only if:

$$
P_j - P_i \equiv 0 \pmod{k} \quad \Longleftrightarrow \quad P_j \equiv P_i \pmod{k}, \qquad j - i \ge 2
$$

In the algorithm, whenever the current prefix remainder $P_j \bmod k$ matches a previously stored remainder $P_i \bmod k$ from an index at least two positions earlier ($j - i \ge 2$), the hash lookup immediately certifies a valid subarray and terminates the scan with `true`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Two prefix sums sharing the same remainder modulo $k$ at indices separated by at least $2$ certify a contiguous subarray of length at least $2$ whose sum is a multiple of $k$. By the pigeonhole principle, there are only $k$ distinct residues in $\{0, 1, \dots, k - 1\}$, so the hash structure stores at most $\min(n, k)$ entries.

</div>

**Step-by-step state progression.** Maintaining a set of previously observed remainders delayed by one iteration enforces the $j - i \ge 2$ separation automatically. On `nums = [23, 2, 4, 6, 7]` with $k = 6$, `sum` starts at `0` (representing the empty prefix $P_{-1} = 0$) and `sumsSet` starts empty:

| Index $i$ | `num` | `prevSum` (prior `sum`) | `sum = (sum + num) % 6` | `sum in sumsSet`? | `sumsSet` after `add(prevSum)` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| init | `-` | `-` | `0` | `-` | `{}` |
| `0` | `23` | `0` | `(0 + 23) % 6 = 5` | `false` | `{0}` |
| `1` | `2` | `5` | `(5 + 2) % 6 = 1` | `false` | `{0, 5}` |
| `2` | `4` | `1` | `(1 + 4) % 6 = 5` | `true` (matches `5`) | returns `true` (`[2, 4]`) |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Inserting the current remainder <code>sum</code> immediately rather than delaying insertion via <code>prevSum</code> causes a false positive on any single element divisible by <code>k</code> (for example, <code>[6]</code> with <code>k = 6</code> or a solitary <code>[0]</code>). Conversely, two consecutive zeros (<code>[0, 0]</code>) must return <code>true</code>: at index <code>0</code>, <code>prevSum = 0</code> enters <code>sumsSet</code>, and at index <code>1</code>, <code>sum = 0</code> matches the stored <code>0</code> with span <code>2</code>. If inputs can include negative integers, truncated modulo operators in C++, Java, and Kotlin can yield negative remainders and must be normalized via <code>((sum + num) % k + k) % k</code> (or Rust's <code>rem_euclid</code>).

</div>

```kotlin
val sumsSet: HashSet<Int> = HashSet(nums.size)
var sum = 0
var prevSum: Int

for (num in nums) {
    prevSum = sum
    sum = (sum + num) % k

    if (sumsSet.contains(sum)) return true
    sumsSet.add(prevSum)
}
return false
```

**Role of the one-step-delayed set:** Inserting `prevSum` (the prefix remainder from one step earlier) rather than the current `sum` guarantees that every entry present in `sumsSet` lies at least two positions behind the newly computed `sum`. Consequently, a single element that is itself a multiple of `k` (which repeats the immediately preceding remainder) does not trigger a false positive. This belongs to the same prefix-hash family as [10.8](../ch10-hash-tables/subarray-sum-equals-k.md).

## Approach 1: Earliest-Remainder Hash Map

A direct alternative records the earliest index `first[rem]` at which each remainder `rem` appears, seeded with `first[0] = -1` for the empty prefix. Whenever the current remainder already exists in the map, the algorithm checks whether `i - first[rem] >= 2`; storing only the first occurrence maximizes the span `i - first[rem]` for every subsequent match.

## Approach 2: One-Step-Delayed Remainder Set (Optimal)

```kotlin
class ContinuousSubarraySum {
    /**
     * @param nums input array
     * @param k    modulus
     * @return     true iff a length >= 2 multiple-of-k subarray exists
     */
    fun checkSubarraySum(nums: IntArray, k: Int): Boolean {
        val sumsSet: HashSet<Int> = HashSet(nums.size)
        var sum = 0
        var prevSum: Int

        for (num in nums) {
            prevSum = sum
            sum = (sum + num) % k

            if (sumsSet.contains(sum)) return true
            sumsSet.add(prevSum)
        }
        return false
    }
}
```

```java
import java.util.*;

public class ContinuousSubarraySum {
    /**
     * @param nums input array
     * @param k    modulus
     * @return     true iff a length >= 2 multiple-of-k subarray exists
     */
    public boolean checkSubarraySum(int[] nums, int k) {
        Map<Integer, Integer> first = new HashMap<>();
        first.put(0, -1);
        int sum = 0;

        for (int i = 0; i < nums.length; i++) {
            sum = (sum + nums[i]) % k;

            if (first.containsKey(sum)) {
                if (i - first.get(sum) >= 2) return true;
            } else {
                first.put(sum, i);
            }
        }

        return false;
    }
}
```

```cpp
#include <vector>
#include <unordered_set>

class ContinuousSubarraySum {
public:
    /**
     * @param nums input array
     * @param k    modulus
     * @return     true iff a length >= 2 multiple-of-k subarray exists
     */
    bool checkSubarraySum(std::vector<int>& nums, int k) {
        std::unordered_set<int> seen;
        int sum = 0, prev = 0;

        for (int num : nums) {
            prev = sum;
            sum = (sum + num) % k;

            if (seen.count(sum)) return true;
            seen.insert(prev);
        }

        return false;
    }
};
```

```python
def check_subarray_sum(nums: list[int], k: int) -> bool:
    """
    @param nums: input array
    @param k:    modulus
    @return:     true iff a length >= 2 multiple-of-k subarray exists
    """
    first = {0: -1}
    total = 0

    for i, num in enumerate(nums):
        total = (total + num) % k

        if total in first:
            if i - first[total] >= 2:
                return True
        else:
            first[total] = i

    return False
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @param k    modulus
    /// @return     true iff a length >= 2 multiple-of-k subarray exists
    pub fn check_subarray_sum(nums: Vec<i32>, k: i32) -> bool {
        let mut first: HashMap<i32, i32> = HashMap::new();
        first.insert(0, -1);
        let mut sum = 0;

        for (i, &num) in nums.iter().enumerate() {
            sum = (sum + num).rem_euclid(k);

            if let Some(&j) = first.get(&sum) {
                if i as i32 - j >= 2 { return true; }
            } else {
                first.insert(sum, i as i32);
            }
        }

        false
    }
}
```

## Dry run

**Input:** `nums = [23,2,4,6,7], k = 6`.

```
prefix mods: 23%6=5.  (5+2)=7%6=1.  (1+4)=5 — repeated!  indices 0 and 2, length 3 >= 2 -> true ✓
```

## Complexity

Let $n$ denote the length of `nums` and $k$ denote the positive divisor.

**Time.** The array is scanned once with expected $O(1)$ hash-table operations per element:

$$
T(n) = O(n)
$$

Each iteration performs one modular addition, one hash membership check, and one insertion, so total work scales linearly with $n$.

**Space.** The hash set or map stores at most $\min(n, k)$ distinct remainders (by the pigeonhole principle, any array of length exceeding $k + 1$ must repeat a remainder):

$$
S(n) = O(\min(n, k))
$$

Because at most one entry is inserted per scanned element and there are only $k$ possible residues in $\{0, 1, \dots, k - 1\}$, auxiliary memory is bounded by the smaller of $n$ and $k$.

## Variants and Follow-Ups

- **Subarray Sum Equals K ([10.8](../ch10-hash-tables/subarray-sum-equals-k.md)):** Tracks exact prefix-sum frequencies rather than modular residues, counting all matching subarrays of any positive length.
- **Minimum Length Constraint:** Requiring length at least $2$ prevents trivial matches from single elements divisible by `k` (such as a solitary `0` or `k`). Both the earliest-index check `i - first[rem] >= 2` and the one-step-delayed insertion of `prevSum` exclude length-1 matches while still accepting two consecutive zeros (whose subarray sum is `0`, a valid multiple of `k`).
