# 10.21 Max Number Of K-Sum Pairs

> **Source**: [`src/main/kotlin/array/hashtable/MaxNUmWithKSumPairs.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/MaxNUmWithKSumPairs.kt)
> **Pattern**: complement counting map · **Core page**

## The Problem

Given an integer array `nums` and a target integer `k`, determine the maximum number of disjoint operations that can be performed on the array, where a single operation selects two distinct indices whose values sum to `k` and removes both elements from further consideration. The array contains at most $10^5$ elements.

## Examples

```
Example 1
Input:  nums = [1, 2, 3, 4], k = 5
Output: 2
Explanation:
  Operation 1: remove 1 and 4 (1 + 4 = 5), leaving [2, 3].
  Operation 2: remove 2 and 3 (2 + 3 = 5), leaving [].
  No elements remain, so the maximum number of disjoint operations is 2.

Example 2
Input:  nums = [3, 1, 3, 4, 3], k = 6
Output: 1
Explanation:
  Operation 1: remove two copies of 3 (3 + 3 = 6), leaving [1, 4, 3].
  Among [1, 4, 3], no two remaining elements sum to 6 (1+4=5, 1+3=4, 4+3=7),
  so at most 1 operation can be performed.
```

<figure>
<img src="../figures/ch10_max_number_of_k_sum_pairs.svg" alt="Max Number Of K-Sum Pairs diagram"/>
</figure>

## Intuition: Complement Frequency Tracking with Immediate Consumption

Consider `nums = [3, 1, 3, 4, 3]` with target `k = 6`, keeping a frequency map of unmatched elements seen so far. The first `3` looks for its complement `6 - 3 = 3`, finds none waiting, and buffers `{3: 1}`; `1` looks for `5` and buffers `{3: 1, 1: 1}`; the second `3` finds one buffered `3`, immediately forms a pair (`count = 1`), and decrements `map[3]` to `0`; `4` looks for `2` and buffers; the third `3` sees `map[3] == 0` and remains buffered, ending with `1` pair in a single linear pass.

Searching the remaining subarray linearly for an unmatched complement `k - nums[i]` for each index `i` takes $O(n^2)$ time on an array of length $n$ and requires an auxiliary marker array to prevent reusing elements. Sorting `nums` and converging two pointers from both ends lowers the runtime to $O(n \log n)$, but still pays comparison-sorting overhead even though the output depends only on element multiplicities rather than sorted order.

Formalizing the multiset structure explains why immediate pairing is optimal. Let $c(x)$ denote the total multiplicity of value $x$ in `nums`, and let $\mathbb{I}[k \text{ even}]$ be the indicator equal to $1$ when $k$ is even and $0$ otherwise. Because each value $x$ pairs exclusively with its unique additive complement $k - x$, the input multiset partitions into disjoint complementary classes $\{x, k - x\}$. Within any class where $x < k - x$, at most $\min(c(x), c(k - x))$ disjoint pairs can be formed; for the self-complementary class $x = k / 2$ (when $k$ is even), at most $\lfloor c(k / 2) / 2 \rfloor$ pairs can be formed:

$$
\text{maxOperations} = \sum_{x < k - x} \min(c(x), c(k - x)) + \mathbb{I}[k \text{ even}] \cdot \left\lfloor \frac{c(k / 2)}{2} \right\rfloor.
$$

In the algorithm, because all copies of a value are interchangeable and every valid pair contributes $+1$, this closed-form maximum means that testing `map[k - num] > 0` on each arriving element and immediately decrementing `map[k - num]` (or incrementing `map[num]` when no partner is waiting) achieves the exact multiset optimum in one pass.

<div class="callout keyidea">
<span class="label">Key idea</span>

A complement frequency map tracks the multiset of currently unmatched elements. For each incoming `num`, testing `map[k - num] > 0` either consumes one buffered complement in $O(1)$ expected time or stashes `num` for a future match, achieving the exact multiset optimum in a single $O(n)$ pass.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

A boolean set cannot substitute for a frequency map because duplicate values carry independent multiplicities: on `[1, 1, 2, 2]` with `k = 3`, two copies of `1` must be buffered before both copies of `2` arrive. In the self-complement case (`2 * num == k`), checking and decrementing the stored count before inserting ensures that an element never pairs with itself.

</div>

Tracing `nums = [3, 1, 3, 4, 3]` with `k = 6` demonstrates the consume-or-stash invariant, including the self-complement value `3`:

| Step | `num` | `remainingSum = k - num` | `map[remainingSum] > 0` | Action | `map` (after) | `count` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `3` | `3` | `false` (`0`) | Stash `3` | `{3: 1}` | `0` |
| 2 | `1` | `5` | `false` (`0`) | Stash `1` | `{3: 1, 1: 1}` | `0` |
| 3 | `3` | `3` | `true` (`1`) | Consume `3` | `{3: 0, 1: 1}` | `1` |
| 4 | `4` | `2` | `false` (`0`) | Stash `4` | `{3: 0, 1: 1, 4: 1}` | `1` |
| 5 | `3` | `3` | `false` (`0`) | Stash `3` | `{3: 1, 1: 1, 4: 1}` | `1` |

Extending the complement lookup from [3.1](../ch03-arrays/two-sum-ii.md), the single-pass loop updates the frequency map as follows:

```kotlin
val map = mutableMapOf<Int, Int>()
var count = 0

for (num in nums) {
    val remainingSum = k - num
    when {
        map.getOrDefault(remainingSum, 0) > 0 -> {
            count++
            map[remainingSum] = map[remainingSum]!! - 1    // consume the complement
        }
        else -> map[num] = map.getOrDefault(num, 0) + 1     // stash for later
    }
}
return count
```

A frequency map is required rather than a boolean set because duplicate values carry independent multiplicities. In `[3, 3, 3]` with `k = 6`, three occurrences of `3` yield $\lfloor 3 / 2 \rfloor = 1$ pair, whereas in `[1, 1, 2, 2]` with `k = 3`, two occurrences of `1` and two of `2` yield two disjoint `(1, 2)` pairs. A set collapses multiplicity to presence or absence and cannot track how many unmatched copies of a value remain available. Decrementing the stored frequency models element removal directly, following the frequency-map discipline used in [10.8](subarray-sum-equals-k.md).

## Approach 1: Sorting with Two Pointers ($O(n \log n)$)

Sorting `nums` in non-decreasing order enables a converging two-pointer scan from both ends. If `nums[left] + nums[right] == k`, both pointers advance inward and the pair count increments; if the sum is smaller than `k`, `left` advances; otherwise `right` retreats. This approach uses $O(1)$ auxiliary space beyond the sort (if in-place sorting is permitted) but requires $O(n \log n)$ time.

## Approach 2: Complement Frequency Map (Optimal)

```kotlin
class MaxNUmWithKSumPairs {
    /**
     * @param nums input array
     * @param k    target sum
     * @return     max number of pairs
     */
    fun maxOperations(nums: IntArray, k: Int): Int {
        val map = mutableMapOf<Int, Int>()
        var count = 0

        for (num in nums) {
            val remainingSum = k - num
            when {
                map.getOrDefault(remainingSum, 0) > 0 -> {
                    count++
                    map[remainingSum] = map[remainingSum]!! - 1
                }
                else -> map[num] = map.getOrDefault(num, 0) + 1
            }
        }
        return count
    }
}
```

```java
import java.util.*;

public class MaxNumberOfKSumPairs {
    /**
     * @param nums input array
     * @param k    target sum
     * @return     max number of pairs
     */
    public int maxOperations(int[] nums, int k) {
        Map<Integer, Integer> map = new HashMap<>();
        int count = 0;

        for (int num : nums) {
            int complement = k - num;
            if (map.getOrDefault(complement, 0) > 0) {
                count++;
                map.put(complement, map.get(complement) - 1);    // consume
            } else {
                map.put(num, map.getOrDefault(num, 0) + 1);      // stash
            }
        }

        return count;
    }
}
```

```cpp
#include <vector>
#include <unordered_map>

class MaxNumberOfKSumPairs {
public:
    /**
     * @param nums input array
     * @param k    target sum
     * @return     max number of pairs
     */
    int maxOperations(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> map;
        int count = 0;

        for (int num : nums) {
            int complement = k - num;
            if (map[complement] > 0) {
                count++;
                map[complement]--;          // consume
            } else {
                map[num]++;                 // stash
            }
        }

        return count;
    }
};
```

```python
def max_operations(nums: list[int], k: int) -> int:
    """
    @param nums: input array
    @param k:    target sum
    @return:     max number of pairs
    """
    counts = {}
    pairs = 0

    for num in nums:
        complement = k - num
        if counts.get(complement, 0) > 0:
            pairs += 1
            counts[complement] -= 1        # consume
        else:
            counts[num] = counts.get(num, 0) + 1   # stash

    return pairs
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @param k    target sum
    /// @return     max number of pairs
    pub fn max_operations(nums: Vec<i32>, k: i32) -> i32 {
        let mut counts: HashMap<i32, i32> = HashMap::new();
        let mut pairs = 0;

        for num in nums {
            let complement = k - num;
            if counts.get(&complement).map_or(0, |&v| v) > 0 {
                pairs += 1;
                *counts.get_mut(&complement).unwrap() -= 1;    // consume
            } else {
                *counts.entry(num).or_insert(0) += 1;          // stash
            }
        }

        pairs
    }
}
```

## Dry run

**Input:** `nums = [3,1,3,4,3], k = 6`.

```
3: complement 3? map empty -> stash {3:1}
1: complement 5? no -> stash {3:1, 1:1}
3: complement 3? yes (1 left) -> pairs=1, consume -> {3:0, 1:1}
4: complement 2? no -> stash {3:0, 1:1, 4:1}
3: complement 3? 0 -> stash {3:1, ...}

Output: 1 ✓
```

The consume-or-stash transition enforces disjointness in a single pass. Whenever an incoming value finds a positive count for its complement, the pair is formed and the complement's count is decremented so that neither element can participate in a subsequent pair; otherwise, the incoming value is stored in the map to await a later complement. Decrementing the count models physical removal in $O(1)$ expected time while preserving exact multiplicities for duplicate values.

## Complexity

**Time Complexity.** The algorithm performs one hash lookup and one hash update per array element in a single linear pass:

$$
T(n) = O(n)
$$

**Space Complexity.** In the worst case where no two elements sum to `k`, every distinct value is stored in the frequency map:

$$
S(n) = O(n)
$$

## Variants & Follow-Ups

**Two Sum ([3.1](../ch03-arrays/two-sum-ii.md)).** Two Sum is the foundational special case that seeks a single pair summing to `k` rather than maximizing the number of disjoint pairs, allowing termination on the first match without decrementing multiplicities.

**Why a Frequency Map Is Required Instead of a Set.** Pairs consume element multiplicities rather than distinct value types. While a set might coincidentally produce the right answer on `[3, 3, 3]` with `k = 6` if the element is removed on match, it fails on inputs with multiple disjoint copies of the same complementary pair such as `[1, 1, 2, 2]` with `k = 3`, where two copies of `1` must be buffered before the two copies of `2` arrive. Tracking integer counts models multiset removal exactly.
