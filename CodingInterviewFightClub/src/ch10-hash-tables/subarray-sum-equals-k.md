# 10.8 Subarray Sum Equals K

> **Source:** [`src/main/kotlin/array/prefixsum/SubArraySumEqualsToK.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/prefixsum/SubArraySumEqualsToK.kt)
> **Pattern:** prefix sums + frequency map · **Core page**

## The Problem

Given a $0$-indexed integer array `nums` of length $n$ (which may contain negative values and zeros) and an integer `k`, return the total number of non-empty **contiguous subarrays** `nums[l..r]` ($0 \le l \le r < n$) whose elements sum to `k`.

- Constraints: $1 \le n \le 2 \times 10^4$; $-1000 \le \text{nums}[i] \le 1000$; $-10^7 \le k \le 10^7$.

## Examples

```
Example 1
Input:  nums = [1, 1, 1], k = 2
Output: 2
Explanation:
  The contiguous subarrays summing to 2 are nums[0..1] = [1, 1] and
  nums[1..2] = [1, 1], giving 2 subarrays in total.

Example 2
Input:  nums = [1, 2, 3], k = 3
Output: 2
Explanation:
  The contiguous subarrays summing to 3 are nums[0..1] = [1, 2] (1 + 2 = 3)
  and nums[2..2] = [3], giving 2 subarrays in total.

Example 3
Input:  nums = [1, -1, 0], k = 0
Output: 3
Explanation:
  Three contiguous subarrays sum to 0:
  nums[0..1] = [1, -1], nums[2..2] = [0], and nums[0..2] = [1, -1, 0].
```

<figure>
<img src="../figures/ch10_subarray_sum_equals_k.svg" alt="Subarray Sum Equals K diagram"/>
</figure>

## Intuition: Subarray Sums as Differences of Prefix Sums

Consider `nums = [1, 2, 3]` with target `k = 3`. As a single left-to-right scan accumulates the running total, the prefix sums are `0` (before index `0`), `1`, `3`, and `6`. When the scan reaches index `2` with running sum `6`, any subarray ending at index `2` with sum `3` requires an earlier prefix of sum `6 - 3 = 3`. Because prefix sum `3` occurred once before (after index `1`), the subarray `[3]` is counted immediately via one hash-map lookup without scanning backward.

Enumerating every pair of endpoints $(l, r)$ inspects $\Theta(n^2)$ subarrays, which exceeds linear latency bounds when $n = 2 \times 10^4$. A two-pointer sliding window fails structurally because `nums` may contain negative values and zeros: shrinking the left boundary no longer guarantees a decrease in the window sum, breaking the monotonicity invariant that sliding-window pruning requires.

Formalizing the running total turns subarray search into complement lookup. Let the empty prefix sum be $P[0] = 0$, and for each prefix length $r$ from $1$ to $n$, let $P[r] = \sum_{m=0}^{r-1} \text{nums}[m]$ denote the sum of the first $r$ elements (with summation index $m$). For any starting index $l$ and ending boundary $r$ satisfying $0 \le l < r \le n$, the contiguous subarray $\text{nums}[l \dots r - 1]$ satisfies the difference identity:

$$\sum_{m=l}^{r-1} \text{nums}[m] = P[r] - P[l]$$

In the algorithm, this identity means that at index $r - 1$ with running sum $P[r]$, every earlier prefix satisfying $P[l] = P[r] - k$ marks a distinct valid starting boundary $l$. Maintaining a hash map `preSumFreq` from each previously observed prefix sum to its multiplicity counts all valid starting boundaries for index $r - 1$ in a single $O(1)$ expected-time lookup of `preSumFreq[sum - k]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every subarray sum is a difference of two prefix sums, $P[r] - P[l] = k \iff P[l] = P[r] - k$. Seeding `preSumFreq` with `{0: 1}` represents the empty prefix $P[0] = 0$, allowing subarrays starting at index $0$ to match through the same lookup as interior subarrays without any monotonicity assumption on element signs.

</div>

<div class="callout warn">
<span class="label">Lookup-before-insert ordering</span>

The lookup `preSumFreq[sum - k]` must execute before incrementing `preSumFreq[sum]`. Recording the current prefix first would permit a zero-length interval ($l = r$) to match itself whenever $k = 0$, inflating the answer by $n$.

</div>

Tracing `nums = [1, -1, 0]` with `k = 0` shows how negative elements and zeros revisit prefix sum `0` and accumulate multiple valid subarrays ending at the same index:

| Index $j$ | `num` | Running `sum` | Target `sum - k` | `preSumFreq[sum - k]` | `count` | `preSumFreq` (after update) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Init | `-` | `0` | `-` | `-` | `0` | `{0: 1}` |
| `0` | `1` | `1` | `1` | `0` | `0` | `{0: 1, 1: 1}` |
| `1` | `-1` | `0` | `0` | `1` | `1` | `{0: 2, 1: 1}` |
| `2` | `0` | `0` | `0` | `2` | `3` | `{0: 3, 1: 1}` |

<figure>
<img src="../figures/ch10_subarray_sum_equals_k_trace.svg" alt="Subarray Sum Equals K: Prefix-Sum Frequency Map Evolution"/>
</figure>

The resulting single-pass algorithm updates the frequency map immediately after querying it:

```
preSumFreq = {0: 1}          # the empty prefix: subarrays starting at index 0
for num in nums:
    sum += num
    count += preSumFreq[sum - k]     # how many earlier prefixes complete this subarray?
    preSumFreq[sum]++                # this prefix is now available to later endings
```

**Why `{0: 1}` is required.** A valid subarray beginning at index $0$ has no preceding element; its preceding prefix is the empty prefix of sum $0$. Seeding the map with `{0: 1}` ensures that any prefix with `sum == k` is counted as a valid subarray.

**Why a frequency map is required instead of a sliding window.** The sliding-window pattern ([15.0](../ch15-sliding-window/pattern-primer.md)) relies on *monotone* window sums, which negative elements violate. Prefix-sum counting depends only on equality of prefix values and therefore handles negative numbers without modification.

**Order of map operations.** The lookup for `sum - k` must occur *before* incrementing `preSumFreq[sum]`. Recording `sum` first would allow a zero-length subarray to match itself when $k = 0$.

## Approach 1: Enumerate All Subarrays ($O(n^2)$)

A nested loop that accumulates the sum of every pair of endpoints $(i, j)$ is straightforward and uses $O(1)$ extra space, but runs in $O(n^2)$ time.

## Approach 2: Prefix-Sum Frequency Map (Optimal)

```kotlin
class SubArraySumEqualsToK {
    /**
     * @param nums input array (may contain negatives)
     * @param k    target subarray sum
     * @return     number of contiguous subarrays with sum == k
     */
    fun subarraySum(nums: IntArray, k: Int): Int {
        val preSumFreq = mutableMapOf<Int, Int>()
        preSumFreq[0] = 1          // the empty prefix: subarrays starting at index 0

        var count = 0
        var sum = 0
        for (num in nums) {
            sum += num
            count += preSumFreq[sum - k] ?: 0     // earlier prefixes completing a k-sum window
            preSumFreq[sum] = (preSumFreq[sum] ?: 0) + 1
        }
        return count
    }
}
```

```java
import java.util.*;

public class SubarraySumEqualsK {
    /**
     * @param nums input array (may contain negatives)
     * @param k    target subarray sum
     * @return     number of contiguous subarrays with sum == k
     */
    public int subarraySum(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();
        freq.put(0, 1);                       // the empty prefix

        int count = 0, sum = 0;

        for (int num : nums) {
            sum += num;
            count += freq.getOrDefault(sum - k, 0);   // earlier prefixes completing a k-sum window
            freq.merge(sum, 1, Integer::sum);
        }

        return count;
    }
}
```

```cpp
#include <unordered_map>
#include <vector>

class SubarraySumEqualsK {
public:
    /**
     * @param nums input array (may contain negatives)
     * @param k    target subarray sum
     * @return     number of contiguous subarrays with sum == k
     */
    int subarraySum(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;
        freq[0] = 1;                          // the empty prefix

        int count = 0, sum = 0;

        for (int num : nums) {
            sum += num;
            count += freq[sum - k];           // earlier prefixes completing a k-sum window
            freq[sum]++;
        }

        return count;
    }
};
```

```python
def subarray_sum(nums: list[int], k: int) -> int:
    """
    @param nums: input array (may contain negatives)
    @param k:    target subarray sum
    @return:     number of contiguous subarrays with sum == k
    """
    freq = {0: 1}                      # the empty prefix
    count = 0
    total = 0

    for num in nums:
        total += num
        count += freq.get(total - k, 0)   # earlier prefixes completing a k-sum window
        freq[total] = freq.get(total, 0) + 1

    return count
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums input array (may contain negatives)
    /// @param k    target subarray sum
    /// @return     number of contiguous subarrays with sum == k
    pub fn subarray_sum(nums: Vec<i32>, k: i32) -> i32 {
        let mut freq = HashMap::from([(0, 1)]);   // the empty prefix
        let (mut count, mut total) = (0, 0);

        for num in nums {
            total += num;
            count += freq.get(&(total - k)).map_or(0, |&c| c);
            *freq.entry(total).or_insert(0) += 1;
        }

        count
    }
}
```

## Dry Run

**Input:** `nums = [1,1,1]`, `k = 2`.

```
freq = {0:1}, total = 0, count = 0

num=1: total=1.  count += freq[1-2=-1]? 0.  freq[1]=1 -> {0:1, 1:1}
num=1: total=2.  count += freq[0]=1 -> count=1.  freq[2]=1
num=1: total=3.  count += freq[1]=1 -> count=2.  freq[3]=1

Output: 2 ✓   ([1,1] ending at index 1 via prefix 0; [1,1] ending at index 2 via prefix 1)
```

The second subarray is counted via the prefix sum recorded after the first element, because each stored prefix corresponds to a valid starting boundary. The same mechanism handles negative inputs such as `nums = [1,-1,0], k = 0`: `total` returns to $0$, and each revisit of `freq[0]` counts all zero-sum subarrays ending at the current index.

## Complexity

**Time.** One pass with $O(1)$ expected hash-map operations per element:

$$
T(n) = O(n)
$$

**Space.** The prefix-frequency map stores at most $n + 1$ distinct sums:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Path Sum III** ([5.9](../ch05-trees/path-sum-iii.md)): applies the same prefix-sum frequency map to root-to-node paths in a binary tree, backtracking map entries on DFS return.
- **Subarray Sums Divisible By K** ([10.11](subarray-sums-divisible-by-k.md)): keys the frequency map by normalized remainders `sum mod k`.
- **Contiguous Array** (`array/prefixsum/ContiguousArray.kt`): encodes binary values as $+1$ and $-1$ and stores the *first* occurrence index of each prefix sum instead of counts.
- **Interview follow-up:** "Why cannot a sliding window solve this problem when negative numbers are present?" Shrinking a sliding window requires monotonicity so that removing elements from the left decreases the window sum. Negative elements break monotonicity, preventing the shrink condition from guaranteeing correctness. Prefix-sum counting makes no monotonicity assumption and depends solely on previously recorded prefix sums.
