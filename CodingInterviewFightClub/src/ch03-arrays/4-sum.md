# 3.37 4Sum

> **Source:** [`src/main/kotlin/array/twopointer/4Sum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/4Sum.kt)
> **Pattern:** k-sum recursion · **Core page**

## The Problem

Given an integer array `nums` of length $n$ and an integer `target`, return all unique quadruplets `[nums[a], nums[b], nums[c], nums[d]]` such that `a`, `b`, `c`, and `d` are pairwise distinct indices ($0 \le a, b, c, d < n$) and `nums[a] + nums[b] + nums[c] + nums[d] == target`. The returned list must contain no duplicate value quadruplets (regardless of element ordering), and the quadruplets may be returned in any order.

- Constraints: $1 \le n \le 200$; $-10^9 \le \text{nums}[i], \text{target} \le 10^9$ (use 64-bit signed arithmetic for intermediate sums to avoid 32-bit overflow).

## Examples

```
Example 1
Input:  nums = [1, 0, -1, 0, -2, 2], target = 0
Output: [[-2, -1, 1, 2], [-2, 0, 0, 2], [-1, 0, 0, 1]]
Explanation: Three distinct value quadruplets sum to 0 using four distinct indices:
  -2 + (-1) + 1 + 2 = 0, -2 + 0 + 0 + 2 = 0, and -1 + 0 + 0 + 1 = 0.
  No other combination of four elements sums to 0.

Example 2
Input:  nums = [2, 2, 2, 2, 2], target = 8
Output: [[2, 2, 2, 2]]
Explanation: Any four distinct indices sum to 2 + 2 + 2 + 2 = 8,
  and deduplication collapses all identical value quadruplets into a single entry.
```

<figure>
<img src="../figures/ch03_4_sum.svg" alt="4Sum diagram"/>
</figure>

## Intuition: Generalizing [3.5](three-sum.md) to $k$-Sum

Consider `nums = [1, 0, -1, 0, -2, 2]` with `target = 0`. Sorting the array first produces `[-2, -1, 0, 0, 1, 2]`, which turns the four-number search into a peeling process. Fixing `-2` as the first element leaves three numbers to sum to `0 - (-2) = 2` in `[-1, 0, 0, 1, 2]`; fixing `-1` as the second element leaves two numbers to sum to `2 - (-1) = 3` in `[0, 0, 1, 2]`. Once only two numbers remain, two opposing pointers placed at the ends of `[0, 0, 1, 2]` close inward and locate `(1, 2)` in linear time, completing the quadruplet `[-2, -1, 1, 2]`.

By contrast, for an input array of length $n$, enumerating all four-element index tuples $(a, b, c, d)$ with $0 \le a < b < c < d < n$ examines $\binom{n}{4} = \Theta(n^4)$ candidates and requires an auxiliary hash set of sorted quadruplets to remove value duplicates. Even at $n = 200$, $\binom{200}{4}$ exceeds $6.4 \times 10^7$ combinations, and four nested loops do not generalize cleanly to arbitrary tuple sizes $k$.

Sorting `nums` in non-decreasing order transforms the search space into a recursive arity reduction. For a remaining tuple size $k$, starting index `start`, and remaining sum `target`, fixing the first element `nums[i]` reduces finding a $k$-tuple summing to `target` in the suffix `nums[start..n-1]` to finding a $(k - 1)$-tuple summing to `target - nums[i]` in the strict suffix `nums[i+1..n-1]`. Repeating this reduction $k - 2$ times reaches the base case $k = 2$, where two opposing pointers (`left` starting at `start` and `right` starting at `n - 1`) sweep the remaining suffix in $O(n)$ time. Because the inner two-sum sweep eliminates a full factor of $n$, the total complexity drops from $O(n^k)$ to $O(n^{k-1})$, yielding $O(n^3)$ for $k = 4$.

<div class="callout keyidea">
<span class="label">Key idea</span> Sorting enables three simultaneous optimizations: recursive arity reduction down to a linear two-pointer base case, constant-time duplicate skipping by comparing adjacent indices at each recursion level, and exact lower- and upper-bound pruning using the smallest and largest remaining values.
</div>

At every recursion level, the algorithm enforces two structural invariants before exploring subproblems. First, **duplicate suppression** skips any index `i > start` with `nums[i] == nums[i - 1]` because every valid $(k - 1)$-tuple available to the right of `i` was already available to the right of `i - 1`; inside `twoSum`, the same rule advances `left` and retreats `right` past identical values after recording a matching pair. Second, **monotonic range pruning** checks whether `target` lies within the extreme sums achievable by choosing $k$ elements from `nums[start..n-1]`. Because `nums` is sorted, the smallest possible sum of $k$ elements in the suffix is bounded below by $k \cdot \text{nums}[\text{start}]$ and the largest is bounded above by $k \cdot \text{nums}[n - 1]$. Whenever $\text{target} < k \cdot \text{nums}[\text{start}]$ or $\text{target} > k \cdot \text{nums}[n - 1]$, no valid $k$-tuple can exist in that suffix, so the recursive call returns an empty list immediately without descending further.

```kotlin
nums.sort()
return kSum(nums, target.toLong(), 0, 4)

fun kSum(nums, target, start, k): List<List<Int>> {
    if (start == nums.size || nums[start] * k > target || target > nums.last() * k) return emptyList()
    if (k == 2) return twoSum(nums, target, start)

    val result = mutableListOf<List<Int>>()
    for (i in start until nums.size) {
        if (i > start && nums[i] == nums[i - 1]) continue
        for (sub in kSum(nums, target - nums[i], i + 1, k - 1)) {
            result.add(listOf(nums[i]) + sub)
        }
    }
    return result
}
```

<div class="callout warn">
<span class="label">Boundary Condition</span> Individual elements and the input <code>target</code> may reach $\pm 10^9$. Computing <code>nums[start] * k</code>, <code>nums[left] + nums[right]</code>, or <code>target - nums[i]</code> in 32-bit signed arithmetic can overflow and invert branch decisions. Promoting <code>target</code>, intermediate sums, and pruning products to 64-bit signed integers eliminates overflow across all recursion depths. In addition, the duplicate guard must require <code>i &gt; start</code> rather than <code>i &gt; 0</code> so that a valid quadruplet can still contain repeated values drawn from distinct indices (such as <code>[-2, 0, 0, 2]</code>).
</div>

Tracing `nums = [1, 0, -1, 0, -2, 2]` (sorted as `[-2, -1, 0, 0, 1, 2]`) with `target = 0` illustrates how outer loops fix prefixes, skip duplicates, prune infeasible suffixes, and delegate to `twoSum`:

| Outer `i` (`nums[i]`) | Inner `j` (`nums[j]`) | Remaining Target | Suffix for `twoSum` | Pruning / Action | Emitted Quadruplets |
|---|---|---|---|---|---|
| `0` (`-2`) | `1` (`-1`) | `3` | `[0, 0, 1, 2]` | `left=2, right=5` finds `(1, 2)` | `[-2, -1, 1, 2]` |
| `0` (`-2`) | `2` (`0`) | `2` | `[0, 1, 2]` | `left=3, right=5` finds `(0, 2)` | `[-2, 0, 0, 2]` |
| `0` (`-2`) | `3` (`0`) | `2` | `[1, 2]` | Skipped (`nums[3] == nums[2]`) | none |
| `0` (`-2`) | `4` (`1`) | `1` | `[2]` | Pruned (`2 * 2 = 4 > 1`) | none |
| `1` (`-1`) | `2` (`0`) | `1` | `[0, 1, 2]` | `left=3, right=5` finds `(0, 1)` | `[-1, 0, 0, 1]` |
| `1` (`-1`) | `3` (`0`) | `1` | `[1, 2]` | Skipped (`nums[3] == nums[2]`) | none |
| `2` (`0`) | `3` (`0`) | `0` | `[1, 2]` | Pruned (`1 * 2 = 2 > 0`) | none |

## Approach 1: Recursive $k$-Sum (Reference Implementation, Optimal)

```kotlin
class FourSum {
    /**
     * @param nums   input array
     * @param target target sum
     * @return       all quadruplets
     */
    fun fourSum(nums: IntArray, target: Int): List<List<Int>> {
        nums.sort()
        return kSum(nums, target.toLong(), 0, 4)
    }

    private fun kSum(nums: IntArray, target: Long, start: Int, k: Int): List<List<Int>> {
        val result = mutableListOf<List<Int>>()

        if (start == nums.size || nums[start].toLong() * k > target ||
            target > nums[nums.size - 1].toLong() * k) return result

        if (k == 2) return twoSum(nums, target, start)

        for (i in start until nums.size) {
            if (i > start && nums[i] == nums[i - 1]) continue

            for (sub in kSum(nums, target - nums[i], i + 1, k - 1)) {
                result.add(listOf(nums[i]) + sub)
            }
        }
        return result
    }

    private fun twoSum(nums: IntArray, target: Long, start: Int): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        var left = start
        var right = nums.size - 1

        while (left < right) {
            val sum = nums[left].toLong() + nums[right].toLong()
            when {
                sum < target -> left++
                sum > target -> right--
                else -> {
                    result.add(listOf(nums[left], nums[right]))
                    left++
                    right--
                    while (left < right && nums[left] == nums[left - 1]) left++
                    while (left < right && nums[right] == nums[right + 1]) right--
                }
            }
        }
        return result
    }
}
```

```java
import java.util.*;

public class FourSum {
    /**
     * @param nums   input array
     * @param target target sum
     * @return       all quadruplets
     */
    public List<List<Integer>> fourSum(int[] nums, int target) {
        Arrays.sort(nums);
        return kSum(nums, target, 0, 4);
    }

    private List<List<Integer>> kSum(int[] nums, long target, int start, int k) {
        List<List<Integer>> result = new ArrayList<>();

        if (start == nums.length || nums[start] * (long) k > target ||
            target > nums[nums.length - 1] * (long) k) return result;

        if (k == 2) return twoSum(nums, target, start);

        for (int i = start; i < nums.length; i++) {
            if (i > start && nums[i] == nums[i - 1]) continue;

            for (List<Integer> sub : kSum(nums, target - nums[i], i + 1, k - 1)) {
                List<Integer> list = new ArrayList<>(sub);
                list.add(0, nums[i]);
                result.add(list);
            }
        }

        return result;
    }

    private List<List<Integer>> twoSum(int[] nums, long target, int start) {
        List<List<Integer>> result = new ArrayList<>();
        int left = start, right = nums.length - 1;

        while (left < right) {
            long sum = (long) nums[left] + nums[right];
            if (sum < target) left++;
            else if (sum > target) right--;
            else {
                result.add(Arrays.asList(nums[left], nums[right]));
                left++;
                right--;

                while (left < right && nums[left] == nums[left - 1]) left++;
                while (left < right && nums[right] == nums[right + 1]) right--;
            }
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class FourSum {
    std::vector<std::vector<int>> kSum(std::vector<int>& nums, long target, int start, int k) {
        std::vector<std::vector<int>> result;

        if (start == (int)nums.size() || nums[start] * (long)k > target ||
            target > nums.back() * (long)k) return result;

        if (k == 2) {
            int left = start, right = nums.size() - 1;

            while (left < right) {
                long sum = (long)nums[left] + nums[right];
                if (sum < target) left++;
                else if (sum > target) right--;
                else {
                    result.push_back({nums[left], nums[right]});
                    left++; right--;

                    while (left < right && nums[left] == nums[left - 1]) left++;
                    while (left < right && nums[right] == nums[right + 1]) right--;
                }
            }

            return result;
        }

        for (int i = start; i < (int)nums.size(); i++) {
            if (i > start && nums[i] == nums[i - 1]) continue;

            for (auto& sub : kSum(nums, target - nums[i], i + 1, k - 1)) {
                sub.insert(sub.begin(), nums[i]);
                result.push_back(sub);
            }
        }

        return result;
    }

public:
    /**
     * @param nums   input array
     * @param target target sum
     * @return       all quadruplets
     */
    std::vector<std::vector<int>> fourSum(std::vector<int>& nums, int target) {
        std::sort(nums.begin(), nums.end());
        return kSum(nums, target, 0, 4);
    }
};
```

```python
def four_sum(nums: list[int], target: int) -> list[list[int]]:
    """
    @param nums:   input array
    @param target: target sum
    @return:       all quadruplets
    """
    nums.sort()

    def k_sum(start: int, k: int, target: int) -> list[list[int]]:
        if start == len(nums) or nums[start] * k > target or target > nums[-1] * k:
            return []

        if k == 2:
            result = []
            left, right = start, len(nums) - 1

            while left < right:
                s = nums[left] + nums[right]
                if s < target:
                    left += 1
                elif s > target:
                    right -= 1
                else:
                    result.append([nums[left], nums[right]])
                    left += 1
                    right -= 1

                    while left < right and nums[left] == nums[left - 1]: left += 1
                    while left < right and nums[right] == nums[right + 1]: right -= 1

            return result

        result = []

        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue
            for sub in k_sum(i + 1, k - 1, target - nums[i]):
                result.append([nums[i]] + sub)

        return result

    return k_sum(0, 4, target)
```

```rust
use std::cmp::Ordering;

impl Solution {
    /// @param nums   input array
    /// @param target target sum
    /// @return       all quadruplets
    pub fn four_sum(mut nums: Vec<i32>, target: i32) -> Vec<Vec<i32>> {
        nums.sort_unstable();

        fn two_sum(nums: &[i32], target: i64, start: usize) -> Vec<Vec<i32>> {
            let (mut left, mut right) = (start, nums.len() - 1);
            let mut result = Vec::new();

            while left < right {
                let sum = nums[left] as i64 + nums[right] as i64;
                match sum.cmp(&target) {
                    Ordering::Less => left += 1,
                    Ordering::Greater => right -= 1,
                    Ordering::Equal => {
                        result.push(vec![nums[left], nums[right]]);
                        left += 1;
                        right -= 1;

                        while left < right && nums[left] == nums[left - 1] { left += 1; }
                        while left < right && nums[right] == nums[right + 1] { right -= 1; }
                    }
                }
            }

            result
        }

        fn k_sum(nums: &[i32], target: i64, start: usize, k: i64) -> Vec<Vec<i32>> {
            if start == nums.len()
                || nums[start] as i64 * k > target
                || target > *nums.last().unwrap() as i64 * k
            {
                return Vec::new();
            }
            if k == 2 {
                return two_sum(nums, target, start);
            }

            let mut result = Vec::new();

            for i in start..nums.len() {
                if i > start && nums[i] == nums[i - 1] { continue; }
                for mut sub in k_sum(nums, target - nums[i] as i64, i + 1, k - 1) {
                    sub.insert(0, nums[i]);
                    result.push(sub);
                }
            }

            result
        }

        k_sum(&nums, target as i64, 0, 4)
    }
}
```

## Dry Run

**Input:** `nums = [1,0,-1,0,-2,2]` (sorted: `[-2,-1,0,0,1,2]`), `target = 0`.

```
kSum(0, 4, 0):
  i=0 (-2): kSum(1, 3, 2):
    i=1 (-1): kSum(2, 2, 3): twoSum on [0,0,1,2] target 3: (1,2) -> [-2,-1,1,2]
    i=2 (0):  kSum(3, 2, 2): twoSum on [0,1,2]   target 2: (0,2) -> [-2,0,0,2]
    i=3 (0):  duplicate of nums[2], skipped.
    i=4 (1):  kSum(5, 2, 1): twoSum on [2]       target 1: pruned.
  i=1 (-1): kSum(2, 3, 1):
    i=2 (0):  kSum(3, 2, 1): twoSum on [0,1,2]   target 1: (0,1) -> [-1,0,0,1]
    i=3 (0):  duplicate of nums[2], skipped.
  i=2 (0):  kSum(3, 3, 0): nums[3]*3 == 0, remaining suffix yields no match.

Output: [[-2,-1,1,2],[-2,0,0,2],[-1,0,0,1]]
```

## Complexity

**Time.** Sorting requires $O(n \log n)$ time; the recursion fixes $k - 2 = 2$ elements and runs linear two-pointer scans at the leaves:

$$
T(n) = O(n^3)
$$

**Space.** Auxiliary recursion stack depth is $O(k) = O(1)$ (or $O(n)$ including sorting and intermediate sub-lists):

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Three Sum** ([3.5](three-sum.md)): the $k = 3$ specialization of the same pattern.
- **Interview follow-up:** "Why prefer recursive $k$-sum over four nested loops?" A single recursive routine handles arbitrary arity $k$ while centralizing deduplication and sorted-order pruning, extending the [3.5](three-sum.md) two-pointer machinery without code duplication.
