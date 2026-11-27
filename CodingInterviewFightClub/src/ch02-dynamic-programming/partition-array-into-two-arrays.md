# 2.42 Partition Array Into Two Arrays To Minimize Sum Difference

> **Source**: [`src/main/kotlin/array/dp/PartitionArrayIntoTwoArrayToMinimuzeSumDifference.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/PartitionArrayIntoTwoArrayToMinimuzeSumDifference.kt)
> **Pattern**: meet-in-the-middle subset sums · **Core page**

## The Problem

Given an integer array `nums` of length $2n$ (elements may be negative, zero, or positive), partition all $2n$ elements into two disjoint arrays of **equal size** $n$ using every element exactly once. Return the **minimum possible absolute difference** $|\text{sum}(A) - \text{sum}(B)|$ between the sums of the two arrays.

- Constraints: $1 \le n \le 15$ (so $2n \le 30$); $-10^7 \le \text{nums}[i] \le 10^7$.

## Examples

```
Example 1
Input:  nums = [3, 9, 7, 3]
Output: 2
Explanation:
  Partitioning into [3, 9] (sum 12) and [7, 3] (sum 10) yields |12 - 10| = 2.
  The other equal-size partitions give |10 - 12| = 2 and |6 - 16| = 10,
  so 2 is the minimum absolute difference.

Example 2
Input:  nums = [-36, 36]
Output: 72
Explanation:
  With n = 1, each partition must contain exactly 1 element: [-36] and [36],
  yielding |-36 - 36| = 72.
```

<figure>
<img src="../figures/ch02_partition_array_into_two_arrays.svg" alt="Partition Array Into Two Arrays To Minimize Sum Difference diagram"/>
</figure>

## Intuition: Enumerate Half-Sums by Size and Binary Search the Complement

Consider `nums = [3, 9, 7, 3]`, which has $2n = 4$ elements, total sum $S = 22$, and ideal half-sum $S / 2 = 11$. Split the array into a left half `[3, 9]` and a right half `[7, 3]`, each of length $n = 2$. Because a valid partition must contain exactly `2` elements in total, choosing `k = 1` element from the left half (for instance `3`) requires pairing it with `2 - 1 = 1` element from the right half (`3` or `7`). To bring the combined sum `3 + rightSum` as close as possible to `11`, the ideal partner from the right half is `11 - 3 = 8`. Binary searching the sorted size-1 right sums `[3, 7]` finds `7` as the closest match, giving the subset `{3, 7}` (sum `10`) against `{9, 3}` (sum `12`) for a minimum difference of `|22 - 2 * 10| = 2`.

Applying the meet-in-the-middle strategy from [12.x](../ch12-backtracking/pattern-primer.md), split `nums` into two halves of length $n$ and enumerate all subset sums for each half, bucketed by subset cardinality $k \in \{0, \dots, n\}$. Let $S = \sum \text{nums}$ be the sum of all $2n$ elements, let $L$ (`leftSum`) be the sum of a chosen $k$-element subset from the left half, and let $R$ (`rightSum`) be the sum of a complementary $(n - k)$-element subset from the right half. The two partitions then have sums $L + R$ and $S - (L + R)$, so their absolute difference is:

$$
|(L + R) - (S - (L + R))| = |S - 2(L + R)|
$$

Minimizing this difference means choosing $R$ from the right-half bucket of size $n - k$ as close as possible to the ideal complement target:

$$
R^{\star} = \frac{S}{2} - L
$$

For each left-half sum $L$ in bucket $k$, the algorithm computes `target = (totalSum / 2) - leftSum` and binary searches the sorted right-half sums of size $n - k$, evaluating the insertion index and its immediate neighbors (`idx - 1`, `idx`, `idx + 1`) to find the closest partner $R$ in logarithmic time:

```kotlin
val n = nums.size
val totalSum = nums.sum()
val halfSize = n / 2

val leftSubsets = generateSubsetsBySize(nums, 0, halfSize)
val rightSubsets = generateSubsetsBySize(nums, halfSize, n)

// for each size k on the left, binary search the right's size-(n-k) sums
```

**Why meet-in-the-middle?** Direct subset enumeration over $2n \le 30$ elements examines $2^{30}$ states, which exceeds typical time limits. Splitting the array in half reduces enumeration to $2 \cdot 2^{15}$ states, and bucketing each half's sums by cardinality enforces the equal-size constraint while enabling $O(\log 2^n)$ lookups per left-half sum.

## Approach 1: Meet-in-the-Middle (Optimal)

```kotlin
class PartitionArrayIntoTwoArrayToMinimuzeSumDifference {
    /**
     * @param nums even-length array
     * @return     min equal-size partition difference
     */
    fun minimumDifference(nums: IntArray): Int {
        val n = nums.size
        val totalSum = nums.sum()
        val halfSize = n / 2

        fun generateSubsetsBySize(start: Int, end: Int): Array<MutableList<Int>> {
            val subsets = Array(halfSize + 1) { mutableListOf<Int>() }
            val count = end - start

            for (mask in 0 until (1 shl count)) {
                var sum = 0
                var size = 0
                for (i in 0 until count) {
                    if ((mask and (1 shl i)) != 0) {
                        sum += nums[start + i]
                        size++
                    }
                }
                subsets[size].add(sum)
            }
            return subsets
        }

        val leftSubsets = generateSubsetsBySize(0, halfSize)
        val rightSubsets = generateSubsetsBySize(halfSize, n)
        rightSubsets.forEach { it.sort() }

        var minDiff = Int.MAX_VALUE

        for (k in 0..halfSize) {
            val leftSums = leftSubsets[k]
            val rightSums = rightSubsets[halfSize - k]

            for (leftSum in leftSums) {
                val target = (totalSum / 2) - leftSum

                val idx = rightSums.binarySearch(target).let { if (it >= 0) it else -it - 1 }

                for (candidate in listOf(idx - 1, idx, idx + 1)) {
                    if (candidate in rightSums.indices) {
                        val diff = abs(totalSum - 2 * (leftSum + rightSums[candidate]))
                        minDiff = minOf(minDiff, diff)
                    }
                }
            }
        }
        return minDiff
    }
}
```

```java
import java.util.*;

public class PartitionArrayIntoTwoArrays {
    private int[] nums;
    private int half;

    private List<Integer>[] sumsBySize(int start, int end) {
        List<Integer>[] result = new List[half + 1];

        for (int i = 0; i <= half; i++) result[i] = new ArrayList<>();
        int count = end - start;

        for (int mask = 0; mask < (1 << count); mask++) {
            int sum = 0, size = 0;

            for (int i = 0; i < count; i++) {
                if ((mask & (1 << i)) != 0) { sum += nums[start + i]; size++; }
            }
            result[size].add(sum);
        }

        return result;
    }

    /**
     * @param nums even-length array
     * @return     min equal-size partition difference
     */
    public int minimumDifference(int[] nums) {
        this.nums = nums;
        int n = nums.length;
        half = n / 2;
        int total = 0;

        for (int num : nums) total += num;

        List<Integer>[] left = sumsBySize(0, half);
        List<Integer>[] right = sumsBySize(half, n);

        for (List<Integer> list : right) Collections.sort(list);

        int best = Integer.MAX_VALUE;

        for (int k = 0; k <= half; k++) {
            List<Integer> leftSums = left[k];
            List<Integer> rightSums = right[half - k];

            for (int ls : leftSums) {
                int target = total / 2 - ls;
                int idx = Collections.binarySearch(rightSums, target);
                if (idx < 0) idx = -idx - 1;

                for (int c = idx - 1; c <= idx + 1; c++) {
                    if (c >= 0 && c < rightSums.size()) {
                        best = Math.min(best, Math.abs(total - 2 * (ls + rightSums.get(c))));
                    }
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
#include <climits>

class PartitionArrayIntoTwoArrays {
    std::vector<std::vector<int>> sumsBySize(std::vector<int>& nums, int start, int end, int half) {
        std::vector<std::vector<int>> result(half + 1);
        int count = end - start;

        for (int mask = 0; mask < (1 << count); mask++) {
            int sum = 0, size = 0;

            for (int i = 0; i < count; i++) {
                if (mask & (1 << i)) { sum += nums[start + i]; size++; }
            }
            result[size].push_back(sum);
        }

        return result;
    }

public:
    /**
     * @param nums even-length array
     * @return     min equal-size partition difference
     */
    int minimumDifference(std::vector<int>& nums) {
        int n = nums.size(), half = n / 2, total = 0;

        for (int num : nums) total += num;

        auto left = sumsBySize(nums, 0, half, half);
        auto right = sumsBySize(nums, half, n, half);

        for (auto& list : right) std::sort(list.begin(), list.end());

        int best = INT_MAX;

        for (int k = 0; k <= half; k++) {
            for (int ls : left[k]) {
                int target = total / 2 - ls;
                auto& rs = right[half - k];
                int idx = std::lower_bound(rs.begin(), rs.end(), target) - rs.begin();

                for (int c = idx - 1; c <= idx + 1; c++) {
                    if (c >= 0 && c < (int)rs.size()) {
                        best = std::min(best, std::abs(total - 2 * (ls + rs[c])));
                    }
                }
            }
        }

        return best;
    }
};
```

```python
from bisect import bisect_left

def minimum_difference(nums: list[int]) -> int:
    """
    @param nums: even-length array
    @return:     min equal-size partition difference
    """
    n = len(nums)
    half = n // 2
    total = sum(nums)

    def sums_by_size(start: int, end: int) -> list[list[int]]:
        subsets = [[] for _ in range(half + 1)]
        count = end - start

        for mask in range(1 << count):
            s = size = 0

            for i in range(count):
                if mask & (1 << i):
                    s += nums[start + i]
                    size += 1
            subsets[size].append(s)

        return subsets

    left = sums_by_size(0, half)
    right = sums_by_size(half, n)

    for lst in right:
        lst.sort()

    best = float("inf")

    for k in range(half + 1):
        for ls in left[k]:
            target = total // 2 - ls
            rs = right[half - k]
            idx = bisect_left(rs, target)

            for c in (idx - 1, idx, idx + 1):
                if 0 <= c < len(rs):
                    best = min(best, abs(total - 2 * (ls + rs[c])))

    return best
```

```rust
impl Solution {
    /// @param nums even-length array
    /// @return     min equal-size partition difference
    pub fn minimum_difference(nums: Vec<i32>) -> i32 {
        let half = nums.len() / 2;
        let total: i32 = nums.iter().sum();

        let sums_by_size = |slice: &[i32]| -> Vec<Vec<i32>> {
            let mut buckets = vec![Vec::new(); half + 1];

            for mask in 0usize..(1 << half) {
                let mut sum = 0;

                for (i, &val) in slice.iter().enumerate() {
                    if (mask & (1 << i)) != 0 {
                        sum += val;
                    }
                }
                buckets[mask.count_ones() as usize].push(sum);
            }

            buckets
        };

        let left = sums_by_size(&nums[..half]);
        let mut right = sums_by_size(&nums[half..]);

        for bucket in &mut right {
            bucket.sort_unstable();
        }

        let mut best = i32::MAX;

        for k in 0..=half {
            let rs = &right[half - k];

            for &ls in &left[k] {
                let target = total / 2 - ls;
                let idx = rs.partition_point(|&x| x < target);

                for c in [idx.saturating_sub(1), idx, idx + 1] {
                    if let Some(&r_val) = rs.get(c) {
                        best = best.min((total - 2 * (ls + r_val)).abs());
                    }
                }
            }
        }

        best
    }
}
```

## Dry Run

**Input:** `nums = [3, 9, 7, 3]`.

```
total = 22, half = 2.
left subsets by size:  k=0: [0].  k=1: [3, 9].  k=2: [12].
right subsets by size: k=0: [0].  k=1: [3, 7].  k=2: [10]  (sorted).
k=1: left [3, 9] vs right size 1 [3, 7]:
  ls=3: target = 11 - 3 = 8.  bisect 8 in [3, 7] -> idx 2 -> candidate 7: |22 - 2*(3+7)| = 2.
  ls=9: target = 11 - 9 = 2.  bisect 2 in [3, 7] -> idx 0 -> candidate 3: |22 - 2*(9+3)| = 2.
best = 2
```

## Complexity

**Time.** Let $n = |\text{nums}|$ denote the total array length (so each half contains $n / 2$ elements, matching the implementations above). Enumerating $2^{n/2}$ subsets per half, sorting the right-half buckets, and binary searching the complement for each left-half sum yields:

$$
T(n) = O(2^{n/2} \cdot \log 2^{n/2})
$$

Each of the $2^{n/2}$ left-half sums performs one $O(\log 2^{n/2})$ binary search in its complementary sorted right-half bucket, matching the cost of sorting the right-half buckets.

**Space.** Storing the bucketed subset sums across both halves requires:

$$
S(n) = O(2^{n/2})
$$

All $2^{n/2}$ left-half sums and $2^{n/2}$ right-half sums are distributed across $n / 2 + 1$ cardinality buckets.

## Variants and Follow-Ups

- **Partition Equal Subset Sum** ([2.6](partition-equal-subset-sum.md)): the decision-problem special case where subset sizes are unconstrained and the target difference is zero.
- **Follow-up question:** Why are subset sums bucketed by size? The problem requires both partitions to contain exactly $n$ elements; pairing left-half sums of size $k$ with right-half sums of size $n - k$ enforces this cardinality constraint, while sorting each right bucket allows binary search in $O(\log 2^{n/2})$ time per candidate.
