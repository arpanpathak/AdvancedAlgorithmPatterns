# 12.19 Closest Subsequence Sum

> **Source**: [`src/main/kotlin/array/Combinatorics/ClosestSubsequenceSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/ClosestSubsequenceSum.kt)
> **Pattern**: meet-in-the-middle subset sums · **Core page**

## The Problem

Given an integer array `nums` of length `n` and an integer `goal`, select any subsequence of `nums` (preserving relative order; the empty subsequence is permitted and has sum `0`) whose element sum is as close as possible to `goal`. Return the minimum possible value of $|\text{sum} - \text{goal}|$.

- Constraints: $1 \le n \le 40$ ($2^{40}$ exceeds practical time limits for direct enumeration); $-10^7 \le \text{nums}[i] \le 10^7$; $-10^9 \le \text{goal} \le 10^9$.

## Examples

```
Input:  nums = [5, -7, 8], goal = 6
Output: 0
Explanation: Choosing the full subsequence [5, -7, 8] gives sum 5 + (-7) + 8 = 6,
             yielding |6 - 6| = 0, which is the minimum possible absolute difference.
```

```
Input:  nums = [7, -9, 15, -2], goal = -5
Output: 1
Explanation: Choosing the subsequence [7, -9, -2] gives sum 7 + (-9) + (-2) = -4,
             yielding |-4 - (-5)| = 1. No subsequence of nums sums to -5.
```

```
Input:  nums = [5, -7, 8], goal = 0
Output: 0
Explanation: Choosing the empty subsequence [] gives sum 0, yielding |0 - 0| = 0.
             All non-empty subsequences have sums in {-7, -2, 1, 5, 6, 8, 13}, which
             are strictly farther from 0.
```

<figure>
<img src="../figures/ch12_closest_subsequence_sum.svg" alt="Closest Subsequence Sum diagram"/>
</figure>

## Intuition: Enumerate Both Halves and Binary Search Complements

Trace `nums = [5, -7, 8]` with `goal = 6`. Split `nums` into left half `[5]` and right half `[-7, 8]`, and enumerate all subset sums of each half independently: `left = [0, 5]` (only $2^1 = 2$ sums) and sorted `right = [-7, 0, 1, 8]` (only $2^2 = 4$ sums). For `l = 0`, the ideal partner is `target = 6 - 0 = 6`, whose insertion point in `right` sits between `1` and `8`, yielding error `|6 - 8| = 2`; for `l = 5`, `target = 6 - 5 = 1` hits `right[2] = 1` directly, achieving `5 + 1 = 6` with error `0`.

By contrast, for an array of length $n$, direct subset enumeration over $n = 40$ elements requires inspecting $2^{40} \approx 1.1 \times 10^{12}$ subsequences, which exceeds practical time limits by several orders of magnitude. Standard subset-sum dynamic programming also fails because element values can be large positive or negative integers (up to $\pm 10^7$), making the reachable sum range far too wide for a DP table.

The mathematical invariant that breaks the $2^n$ barrier is **Meet-in-the-Middle additive decomposition**: split `nums` into two disjoint halves $L = \text{nums}[0..n/2)$ and $R = \text{nums}[n/2..n)$. Every subsequence sum of `nums` equals $l + r$ for some subset sum $l$ of $L$ and some subset sum $r$ of $R$. Because each half has size at most $20$, enumerating all subset sums of $L$ and $R$ independently produces at most $2^{20} \approx 10^6$ sums each. In the algorithm, sorting `right` lets each left-half sum `l` query `right.binarySearch(goal - l)` in $O(\log 2^{n/2}) = O(n)$ time and inspect only the adjacent indices `idx - 1`, `idx`, and `idx + 1` to find the closest partner.

<div class="callout keyidea">
<span class="label">Key idea</span>

Splitting an $n$-element subset search into two $n/2$-element halves takes the square root of the exponential state space: $O(2^{n/2} \log 2^{n/2})$ instead of $O(2^n)$. For each left-half sum `l`, the optimal right-half partner in the sorted array `right` must lie immediately at or adjacent to the binary-search insertion point `idx` for `goal - l`.

</div>

```kotlin
fun generateSubsets(nums: IntArray, start: Int, end: Int): List<Int> {
    val sums = mutableListOf<Int>()
    val count = end - start

    for (mask in 0 until (1 shl count)) {
        var sum = 0
        for (i in 0 until count) {
            if ((mask and (1 shl i)) != 0) sum += nums[start + i]
        }
        sums.add(sum)
    }
    return sums
}

val left = generateSubsets(nums, 0, n / 2).toMutableSet().toList()
val right = generateSubsets(nums, n / 2, n).sorted()

var best = Int.MAX_VALUE
for (l in left) {
    val target = goal - l
    val idx = right.binarySearch(target).let { if (it >= 0) it else -it - 1 }

    for (c in listOf(idx - 1, idx, idx + 1)) {
        if (c in right.indices) best = minOf(best, abs(goal - (l + right[c])))
    }
}
return best
```

For `nums = [5, -7, 8]` and `goal = 6`, the table below traces how the two half-sum sets combine via binary search:

| Left Sum `l` (from `[5]`) | Complement `target = 6 - l` | Sorted `right` (`[-7, 0, 1, 8]`) Insertion `idx` | Neighbors Checked (`idx - 1, idx, idx + 1`) | Best `|6 - (l + r)|` |
|---------------------------|-----------------------------|---------------------------------------------------|---------------------------------------------|----------------------|
| `0` | `6` | `3` (before `8`) | `right[2] = 1` (`|6-1|=5`), `right[3] = 8` (`|6-8|=2`) | `2` |
| `5` | `1` | `2` (exact hit `1`) | `right[1] = 0` (`1`), `right[2] = 1` (`0`), `right[3] = 8` (`7`) | `0` (`5 + 1 = 6`) |

<div class="callout warn">
<span class="label">Neighbor-inspection trap</span>

When `target = goal - l` is not present in `right`, binary search returns the insertion index `idx` of the first element strictly greater than `target`. The closest element to `target` may be either `right[idx]` (above `target`) or `right[idx - 1]` (below `target`). Checking only `right[idx]` misses closer predecessors whenever `target - right[idx - 1] < right[idx] - target`.

</div>

This follows the meet-in-the-middle technique from [2.42](../ch02-dynamic-programming/partition-array-into-two-arrays.md), adapted to minimize absolute difference.

## Approach 1: Meet-in-the-Middle (Optimal)

```kotlin
class ClosestSubsequenceSum {
    /**
     * @param nums input array
     * @param goal target sum
     * @return     min |subsequence sum - goal|
     */
    fun minAbsDifference(nums: IntArray, goal: Int): Int {
        val n = nums.size

        fun generateSubsets(start: Int, end: Int): List<Int> {
            val sums = mutableListOf<Int>()
            val count = end - start

            for (mask in 0 until (1 shl count)) {
                var sum = 0
                for (i in 0 until count) {
                    if ((mask and (1 shl i)) != 0) sum += nums[start + i]
                }
                sums.add(sum)
            }
            return sums
        }

        val left = generateSubsets(0, n / 2).toMutableSet().toList()
        val right = generateSubsets(n / 2, n).sorted()

        var best = Int.MAX_VALUE

        for (l in left) {
            val target = goal - l
            val idx = right.binarySearch(target).let { if (it >= 0) it else -it - 1 }

            for (c in listOf(idx - 1, idx, idx + 1)) {
                if (c in right.indices) {
                    best = minOf(best, abs(goal - (l + right[c])))
                }
            }
        }
        return best
    }
}
```

```java
import java.util.*;

public class ClosestSubsequenceSum {
    private List<Integer> generate(int[] nums, int start, int end) {
        List<Integer> sums = new ArrayList<>();
        int count = end - start;

        for (int mask = 0; mask < (1 << count); mask++) {
            int sum = 0;

            for (int i = 0; i < count; i++) {
                if ((mask & (1 << i)) != 0) sum += nums[start + i];
            }
            sums.add(sum);
        }

        return sums;
    }

    /**
     * @param nums input array
     * @param goal target sum
     * @return     min |subsequence sum - goal|
     */
    public int minAbsDifference(int[] nums, int goal) {
        int n = nums.length;
        List<Integer> left = new ArrayList<>(new HashSet<>(generate(nums, 0, n / 2)));
        List<Integer> right = generate(nums, n / 2, n);
        Collections.sort(right);

        int best = Integer.MAX_VALUE;

        for (int l : left) {
            int target = goal - l;
            int idx = Collections.binarySearch(right, target);
            if (idx < 0) idx = -idx - 1;

            for (int c = idx - 1; c <= idx + 1; c++) {
                if (c >= 0 && c < right.size()) {
                    best = Math.min(best, Math.abs(goal - (l + right.get(c))));
                }
            }
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <cstdlib>

class ClosestSubsequenceSum {
    std::vector<int> generate(std::vector<int>& nums, int start, int end) {
        std::vector<int> sums;
        int count = end - start;

        for (int mask = 0; mask < (1 << count); mask++) {
            int sum = 0;

            for (int i = 0; i < count; i++) {
                if (mask & (1 << i)) sum += nums[start + i];
            }
            sums.push_back(sum);
        }

        return sums;
    }

public:
    /**
     * @param nums input array
     * @param goal target sum
     * @return     min |subsequence sum - goal|
     */
    int minAbsDifference(std::vector<int>& nums, int goal) {
        int n = nums.size();
        auto left = generate(nums, 0, n / 2);
        auto right = generate(nums, n / 2, n);
        std::sort(right.begin(), right.end());

        int best = INT_MAX;

        for (int l : left) {
            int target = goal - l;
            int idx = std::lower_bound(right.begin(), right.end(), target) - right.begin();

            for (int c = idx - 1; c <= idx + 1; c++) {
                if (c >= 0 && c < (int)right.size()) {
                    best = std::min(best, std::abs(goal - (l + right[c])));
                }
            }
        }

        return best;
    }
};
```

```python
from bisect import bisect_left

def min_abs_difference(nums: list[int], goal: int) -> int:
    """
    @param nums: input array
    @param goal: target sum
    @return:     min |subsequence sum - goal|
    """
    def generate(start: int, end: int) -> list[int]:
        sums = []
        count = end - start

        for mask in range(1 << count):
            total = 0

            for i in range(count):
                if mask & (1 << i):
                    total += nums[start + i]
            sums.append(total)

        return sums

    left = set(generate(0, len(nums) // 2))
    right = sorted(generate(len(nums) // 2, len(nums)))

    best = float("inf")

    for l in left:
        target = goal - l
        idx = bisect_left(right, target)

        for c in (idx - 1, idx, idx + 1):
            if 0 <= c < len(right):
                best = min(best, abs(goal - (l + right[c])))

    return best
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param nums input array
    /// @param goal target sum
    /// @return     min |subsequence sum - goal|
    pub fn min_abs_difference(nums: Vec<i32>, goal: i32) -> i32 {
        fn generate(slice: &[i32]) -> Vec<i32> {
            let count = slice.len();
            let mut sums = Vec::with_capacity(1 << count);

            for mask in 0..(1usize << count) {
                let mut sum = 0;

                for (i, &val) in slice.iter().enumerate() {
                    if mask & (1 << i) != 0 {
                        sum += val;
                    }
                }
                sums.push(sum);
            }

            sums
        }

        let mid = nums.len() / 2;
        let left: HashSet<i32> = generate(&nums[..mid]).into_iter().collect();
        let mut right = generate(&nums[mid..]);
        right.sort_unstable();

        let mut best = i32::MAX;

        for &l in &left {
            let target = goal - l;
            let idx = right.partition_point(|&x| x < target);

            for c in [idx.saturating_sub(1), idx, (idx + 1).min(right.len())] {
                if let Some(&r) = right.get(c) {
                    best = best.min((goal - (l + r)).abs());
                }
            }
        }

        best
    }
}
```

## Dry Run

**Input:** `nums = [5, -7, 8]`, `goal = 0`.

```
left half [5]: sums {0, 5}.  right half [-7,8]: sums {0, -7, 8, 1} sorted [-7,0,1,8].
l=0: target 0 -> idx 1 (0): |0-0| = 0.
Output: 0 ✓
```

## Complexity

Let $n$ denote the length of `nums`.

**Time.** Generating each half takes $O(n \cdot 2^{n/2})$ time, and sorting plus binary searching the right half takes $O(2^{n/2} \log 2^{n/2}) = O(n \cdot 2^{n/2})$ time:

$$
T(n) = O(2^{n/2} \log 2^{n/2})
$$

Physically, the algorithm builds two half-sum lists of size at most $2^{\lceil n/2 \rceil}$, sorts `right`, and executes one $O(n)$-step binary search in `right` for each distinct sum `l` in `left`.

**Space.** Storing all subset sums for both halves requires:

$$
S(n) = O(2^{n/2})
$$

Memory is dominated by the `left` and `right` sum collections, each storing at most $2^{\lceil n/2 \rceil}$ integers.

## Variants and Follow-Ups

- **Partition Array Into Two Arrays** ([2.42](../ch02-dynamic-programming/partition-array-into-two-arrays.md)): Applies the same split-and-binary-search structure with subset-size grouping.
- **Follow-up question:** Why are the two halves deduplicated and sorted differently? Deduplicating the left half via a hash set eliminates redundant binary searches, while sorting the right half enables $O(\log 2^{n/2})$ complement lookup. Both operations support the meet-in-the-middle contract.
