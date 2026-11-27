# Count Number of Bad Pairs

> **Source:** [`src/main/kotlin/hashtable/CountNumberOfBadPairs.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/CountNumberOfBadPairs.kt)
> **Pattern:** algebraic rearrangement and hash-table frequency counting · **Core page**

## The Problem

Given a $0$-indexed integer array `nums` of length $n$, a pair of indices $(i, j)$ is a **bad pair** if:

1. $0 \le i < j < n$, and
2. $j - i \neq \text{nums}[j] - \text{nums}[i]$.

Return the total number of bad pairs in `nums`.

- Constraints: $1 \le n \le 10^5$, $1 \le \text{nums}[i] \le 10^9$.

## Examples

```
Example 1
Input:  nums = [4, 1, 3, 3]
Output: 5
Explanation:
  Total pairs: C(4, 2) = 6.
  Transformed keys nums[i] - i: [4, 0, 1, 0].
  Only pair (1, 3) shares the same key (0 == 0), so there is 1 good pair.
  Bad pairs = 6 - 1 = 5.

Example 2
Input:  nums = [1, 2, 3, 4, 5]
Output: 0
Explanation:
  Transformed keys nums[i] - i: [1, 1, 1, 1, 1].
  All C(5, 2) = 10 pairs are good, so 10 - 10 = 0 bad pairs.
```

<figure>
<img src="../figures/ch10_count_number_of_bad_pairs.svg" alt="Count Number of Bad Pairs diagram"/>
</figure>

## Intuition

Consider `nums = [4, 1, 3, 3]`. Testing the inequality $j - i \neq \text{nums}[j] - \text{nums}[i]$ directly couples index $i$ and index $j$ on both sides, making it awkward to match elements in a hash table. Two algebraic moves decouple the indices completely:

1. **Count the complement (good pairs):** The total number of ordered index pairs $(i, j)$ with $i < j$ is $\binom{n}{2} = \frac{n(n - 1)}{2}$. Every pair is either good or bad, so:
   $$
   \text{badPairs} = \frac{n(n - 1)}{2} - \text{goodPairs}
   $$
2. **Isolate index $i$ and index $j$:** A pair $(i, j)$ is good when $j - i = \text{nums}[j] - \text{nums}[i]$. Subtracting $j$ and adding $\text{nums}[i]$ on both sides separates all $i$-dependent terms from all $j$-dependent terms:
   $$
   \text{nums}[i] - i = \text{nums}[j] - j
   $$

Define the invariant key $k_i = \text{nums}[i] - i$. For `nums = [4, 1, 3, 3]`, the keys are `k = [4, 0, 1, 0]`. Now a pair $(i, j)$ is good if and only if $k_i = k_j$. Scanning left to right, when index $i$ arrives with key $k_i$, every earlier index $p < i$ that already produced key $k_i$ forms a good pair $(p, i)$. Adding `freq[k_i]` to `goodPairs` and then incrementing `freq[k_i]` counts all good pairs in a single pass. Subtracting `goodPairs` from `n * (n - 1) / 2` yields the exact number of bad pairs.

<div class="callout keyidea">
<span class="label">Key idea</span>

Rearranging the good-pair condition <code>j - i == nums[j] - nums[i]</code> into <code>nums[i] - i == nums[j] - j</code> turns a two-variable relation into an equality check on a single per-element key <code>key = nums[i] - i</code>. Counting matching keys online with a hash table and subtracting from <code>n * (n - 1) / 2</code> solves the problem in <code>O(n)</code> time.

</div>

The table below traces the single-pass key counting on `nums = [4, 1, 3, 3]`:

| Index `i` | `nums[i]` | `key = nums[i] - i` | `freq[key]` before | `goodPairs` | `freq` after |
|---|---|---|---|---|---|
| `0` | `4` | `4` | `0` | `0` | `{4: 1}` |
| `1` | `1` | `0` | `0` | `0` | `{4: 1, 0: 1}` |
| `2` | `3` | `1` | `0` | `0` | `{4: 1, 0: 1, 1: 1}` |
| `3` | `3` | `0` | `1` | `1` | `{4: 1, 0: 2, 1: 1}` |

Finally, `totalPairs = 4 * 3 / 2 = 6`, so `badPairs = 6 - 1 = 5`.

<div class="callout warn">
<span class="label">64-Bit Arithmetic Required</span>

With <code>n = 10^5</code>, the total number of pairs is <code>10^5 * (10^5 - 1) / 2 ≈ 5 * 10^9</code>, which overflows a 32-bit signed integer. Both <code>n</code> (before computing <code>n * (n - 1) / 2</code>) and <code>goodPairs</code> must be 64-bit integers (<code>Long</code> / <code>long</code> / <code>int64_t</code> / <code>i64</code>) to prevent wraparound.

</div>

## Approach 1: Baseline (All-Pairs Enumeration)

Checking every pair $0 \le i < j < n$ directly and counting those where `j - i != nums[j] - nums[i]` requires $O(n^2)$ time and $O(1)$ space. For $n = 10^5$, this performs roughly $5 \times 10^9$ iterations, which exceeds standard interview and online-judge time limits.

## Approach 2: Key Rearrangement and Hash-Table Frequency Count (Optimal)

```kotlin
class CountNumberOfBadPairs {
    fun countBadPairs(nums: IntArray): Long {
        val freq = mutableMapOf<Int, Long>()
        var goodPairs = 0L

        for (i in nums.indices) {
            val key = nums[i] - i
            goodPairs += freq.getOrDefault(key, 0)
            freq[key] = freq.getOrDefault(key, 0) + 1
        }

        val n = nums.size.toLong()
        val totalPairs = (n * (n - 1)) / 2
        return totalPairs - goodPairs
    }
}
```

```java
import java.util.HashMap;
import java.util.Map;

public class CountNumberOfBadPairs {
    public long countBadPairs(int[] nums) {
        Map<Integer, Long> freq = new HashMap<>();
        long goodPairs = 0L;

        for (int i = 0; i < nums.length; i++) {
            int key = nums[i] - i;
            long count = freq.getOrDefault(key, 0L);
            goodPairs += count;
            freq.put(key, count + 1L);
        }

        long n = nums.length;
        long totalPairs = n * (n - 1) / 2;
        return totalPairs - goodPairs;
    }
}
```

```cpp
#include <cstdint>
#include <unordered_map>
#include <vector>

class CountNumberOfBadPairs {
public:
    std::int64_t countBadPairs(const std::vector<int>& nums) {
        std::unordered_map<int, std::int64_t> freq;
        freq.reserve(nums.size());
        std::int64_t goodPairs = 0;

        for (std::size_t i = 0; i < nums.size(); ++i) {
            int key = nums[i] - static_cast<int>(i);
            auto& count = freq[key];
            goodPairs += count;
            count++;
        }

        std::int64_t n = static_cast<std::int64_t>(nums.size());
        std::int64_t totalPairs = n * (n - 1) / 2;
        return totalPairs - goodPairs;
    }
};
```

```python
from collections import defaultdict

def count_bad_pairs(nums: list[int]) -> int:
    freq: dict[int, int] = defaultdict(int)
    good_pairs = 0

    for i, val in enumerate(nums):
        key = val - i
        good_pairs += freq[key]
        freq[key] += 1

    n = len(nums)
    total_pairs = n * (n - 1) // 2
    return total_pairs - good_pairs
```

```rust
use std::collections::HashMap;

impl Solution {
    pub fn count_bad_pairs(nums: Vec<i32>) -> i64 {
        let mut freq: HashMap<i32, i64> = HashMap::with_capacity(nums.len());
        let mut good_pairs: i64 = 0;

        for (i, &val) in nums.iter().enumerate() {
            let key = val - i as i32;
            let entry = freq.entry(key).or_insert(0);
            good_pairs += *entry;
            *entry += 1;
        }

        let n = nums.len() as i64;
        let total_pairs = n * (n - 1) / 2;
        total_pairs - good_pairs
    }
}
```

## Dry Run

**Input:** `nums = [4, 1, 3, 3]`.

```
i=0: val=4, key=4-0=4 -> goodPairs += 0 (0), freq[4]=1
i=1: val=1, key=1-1=0 -> goodPairs += 0 (0), freq[0]=1
i=2: val=3, key=3-2=1 -> goodPairs += 0 (0), freq[1]=1
i=3: val=3, key=3-3=0 -> goodPairs += 1 (1), freq[0]=2
totalPairs = 4 * 3 / 2 = 6
return 6 - 1 = 5
```

## Complexity

**Time.** Each element performs one constant-time arithmetic subtraction and one expected $O(1)$ hash-table lookup and update:

$$
T(n) = O(n)
$$

**Space.** In the worst case where all keys `nums[i] - i` are distinct, the hash table stores $n$ entries, requiring $O(n)$ auxiliary space.

## Variants and Follow-Ups

- **Count Nice Pairs in an Array (LeetCode 1814):** Applies the exact same index-separation trick to `nums[i] + rev(nums[j]) == nums[j] + rev(nums[i])`, isolating `nums[i] - rev(nums[i])` as the hash key.
- **Direct Online Bad-Pair Counting:** Instead of computing `totalPairs - goodPairs` at the end, each index `i` can directly add `i - freq[key]` to `badPairs` during the single loop, avoiding the final multiplication `n * (n - 1) / 2`.
- **Inequality Condition `nums[j] - nums[i] >= j - i`:** Rearranging to `nums[j] - j >= nums[i] - i` converts the problem from hash-table equality counting into inversion counting on the transformed array `b[i] = nums[i] - i`, solvable in $O(n \log n)$ time via merge sort or a Fenwick tree.
