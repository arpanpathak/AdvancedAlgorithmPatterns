# 12.9 Partition To K Equal Sum Subsets

> **Source:** [`src/main/kotlin/backtracking/PartitionToKEqualSumSubsets.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/PartitionToKEqualSumSubsets.kt)
> **Pattern:** subset-building backtracking · **Core page**

## The Problem

Given an array `nums` of positive integers and a positive integer `k`, determine whether `nums` can be partitioned into `k` disjoint non-empty subsets that all have **equal sums**. Every element of `nums` must be assigned to exactly one of the `k` subsets, and elements placed in the same subset need not be contiguous in `nums`. Return `true` if such a partition exists, and `false` otherwise.

- Constraints: $1 \le k \le n \le 16$; $1 \le \text{nums}[i] \le 10^4$; values fit in `Int`.

## Examples

```
Input:  nums = [4, 3, 2, 3, 5, 2, 1], k = 4
Output: true
Explanation: The total sum is 4 + 3 + 2 + 3 + 5 + 2 + 1 = 20, so each of the 4 subsets
             must sum to 20 / 4 = 5. One valid partition is {5}, {1, 4}, {2, 3}, {2, 3},
             which uses every element of nums exactly once.
```

```
Input:  nums = [1, 2, 3, 4], k = 3
Output: false
Explanation: The total sum is 1 + 2 + 3 + 4 = 10, which is not divisible by 3
             (10 % 3 = 1). Because all elements are integers, no partition into 3
             equal-sum subsets exists.
```

<figure>
<img src="../figures/ch12_partition_to_k_equal_sum_subsets.svg" alt="Partition To K Equal Sum Subsets diagram"/>
</figure>

## Intuition: Building Subsets Sequentially Under a Target Cap

Walk through `nums = [4, 3, 2, 3, 5, 2, 1]` with `k = 4`. The elements sum to `20`, so every subset must sum to `target = 20 / 4 = 5`. Building the first subset from index `0`, the solver picks `4` (`currentSum = 4`), skips `3, 2, 3, 5, 2` because each pushes `currentSum` past `5`, and picks `1` (`i = 6`) to hit `5`. Once `{4, 1}` is complete, indices `0` and `6` stay marked `used`, `start` and `currentSum` reset to `0`, and `remainingSubsets` drops from `4` to `3`, allowing the solver to assemble `{3, 2}`, `{5}`, and `{3, 2}` from the remaining unused elements.

By contrast, for an array of $n$ elements, assigning each element independently to one of $k$ labeled buckets yields $k^n$ configurations (up to $16^{16}$), most of which are redundant relabelings of the same partition or exceed the per-subset budget before finishing.

Three invariants turn this exponential search into a tightly pruned subset-building procedure, where `total` is the sum of `nums`, `target = total / k` is the required sum per subset, `start` is the scan cursor within the active subset, `currentSum` is the active subset's running sum, and `remainingSubsets` counts subsets left to complete:
1. **Divisibility precondition:** Every valid partition must give each of the $k$ subsets the exact integer sum `target = total / k`. If `total % k != 0`, no partition exists and the algorithm returns `false` in $O(1)$ time.
2. **Capacity pruning:** Because all elements are positive, any placement with `currentSum + nums[i] > target` can never be rebalanced later and is pruned immediately.
3. **Two-tier indexing discipline:** Within the *current* subset, recursing with `i + 1` constructs that subset in strictly increasing index order (preventing intra-subset permutations). Once `currentSum == target`, transitioning via `backtrack(0, 0, remainingSubsets - 1)` resets `start` to `0` so the next subset may pick any remaining unused element.

In the algorithm, these three rules map directly to the upfront divisibility guard, the loop filter `!used[i] && currentSum + nums[i] <= target`, and the handoff call `backtrack(0, 0, remainingSubsets - 1)`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Constructing the $k$ subsets one at a time separates intra-subset canonical ordering (`start = i + 1`) from inter-subset handoff (`start = 0` when `currentSum == target`). A single shared `used` boolean array tracks global element availability across all $k$ subsets.

</div>

```
backtrack(start, currentSum, remainingSubsets):
    remainingSubsets == 0  -> true (all k subsets built)
    currentSum == target   -> backtrack(0, 0, remainingSubsets - 1)   # this subset done
    for i in start..n-1:
        if !used[i] && currentSum + nums[i] <= target:
            used[i] = true
            if backtrack(i + 1, currentSum + nums[i], remainingSubsets): return true
            used[i] = false     # undo
    return false
```

For `nums = [4, 3, 2, 3, 5, 2, 1]` and `k = 4` (`total = 20`, `target = 5`), the state progression shows each subset completing and handing off to the next:

| Remaining Subsets | Active Subset Elements | `currentSum` | Candidate Action | `used` Indices | Transition |
|-------------------|------------------------|--------------|------------------|----------------|------------|
| `4` | `{4}` | `4` | `3, 2, 3, 5, 2` exceed `5`; take `1` (`i = 6`) | `{0, 6}` | `sum == 5` -> `backtrack(0, 0, 3)` |
| `3` | `{3}` (`i = 1`) | `3` | Take `2` (`i = 2`) | `{0, 1, 2, 6}` | `sum == 5` -> `backtrack(0, 0, 2)` |
| `2` | `{5}` (`i = 4`) | `5` | Skip `3` (`i = 3`) or fill `{3, 2}` | `{0, 1, 2, 4, 6}` | `sum == 5` -> `backtrack(0, 0, 1)` |
| `1` | `{3, 2}` (`i = 3, 5`) | `5` | Last unused elements complete sum `5` | `{0..6}` | `remaining == 0` -> return `true` |

<div class="callout warn">
<span class="label">Performance trap</span>

Sorting `nums` in descending order (as shown in the Python and Rust listings) fails fast when any element exceeds `target` and saturates each subset earlier, drastically reducing branching. Without descending order or duplicate-skipping, adversarial inputs with many small elements can trigger exponential backtracking on infeasible tails.

</div>

## Approach 1: Bitmask Dynamic Programming ($O(k \cdot 2^n)$)

A dynamic programming formulation defines `dp[mask]` as whether the subset of elements encoded by `mask` can be partitioned into complete groups of sum `target` plus one partial group. This approach is asymptotically sound and avoids repeated subproblems, whereas subset-building backtracking below searches directly with aggressive pruning.

## Approach 2: Subset-Building Backtracking (Optimal)

```kotlin
class PartitionToKEqualSumSubsets {
    /**
     * @param nums input array
     * @param k    number of equal-sum subsets
     * @return     true iff nums partitions into k equal-sum subsets
     */
    fun canPartitionKSubsets(nums: IntArray, k: Int): Boolean {
        val totalSum = nums.sum()
        if (totalSum % k != 0) return false          // equal sums need an integer target

        val targetSum = totalSum / k
        val used = BooleanArray(nums.size)

        fun backtrack(start: Int, currentSum: Int, remainingSubsets: Int): Boolean {
            if (remainingSubsets == 0) return true
            if (currentSum == targetSum)
                return backtrack(0, 0, remainingSubsets - 1)   // this subset is complete

            for (i in start until nums.size) {
                if (!used[i] && currentSum + nums[i] <= targetSum) {
                    used[i] = true
                    if (backtrack(i + 1, currentSum + nums[i], remainingSubsets))
                        return true
                    used[i] = false                          // undo
                }
            }
            return false
        }
        return backtrack(0, 0, k)
    }
}
```

```java
public class PartitionToKEqualSumSubsets {
    /**
     * @param nums input array
     * @param k    number of equal-sum subsets
     * @return     true iff nums partitions into k equal-sum subsets
     */
    public boolean canPartitionKSubsets(int[] nums, int k) {
        int total = 0;

        for (int x : nums) total += x;
        if (total % k != 0) return false;            // equal sums need an integer target

        int target = total / k;
        boolean[] used = new boolean[nums.length];

        return backtrack(0, 0, k, target, used, nums);
    }

    private boolean backtrack(int start, int sum, int remaining,
                              int target, boolean[] used, int[] nums) {
        if (remaining == 0) return true;
        if (sum == target) return backtrack(0, 0, remaining - 1, target, used, nums);  // complete

        for (int i = start; i < nums.length; i++) {
            if (!used[i] && sum + nums[i] <= target) {
                used[i] = true;
                if (backtrack(i + 1, sum + nums[i], remaining, target, used, nums)) return true;
                used[i] = false;                     // undo
            }
        }

        return false;
    }
}
```

```cpp
#include <vector>

class PartitionToKEqualSumSubsets {
    bool backtrack(int start, int sum, int remaining, int target,
                   std::vector<bool>& used, std::vector<int>& nums) {
        if (remaining == 0) return true;
        if (sum == target) return backtrack(0, 0, remaining - 1, target, used, nums);  // complete

        for (int i = start; i < (int)nums.size(); i++) {
            if (!used[i] && sum + nums[i] <= target) {
                used[i] = true;
                if (backtrack(i + 1, sum + nums[i], remaining, target, used, nums)) return true;
                used[i] = false;                     // undo
            }
        }

        return false;
    }

public:
    /**
     * @param nums input array
     * @param k    number of equal-sum subsets
     * @return     true iff nums partitions into k equal-sum subsets
     */
    bool canPartitionKSubsets(std::vector<int>& nums, int k) {
        int total = 0;

        for (int x : nums) total += x;
        if (total % k != 0) return false;            // equal sums need an integer target

        std::vector<bool> used(nums.size(), false);
        return backtrack(0, 0, k, total / k, used, nums);
    }
};
```

```python
def can_partition_k_subsets(nums: list[int], k: int) -> bool:
    """
    @param nums: input array
    @param k:    number of equal-sum subsets
    @return:     true iff nums partitions into k equal-sum subsets
    """
    total = sum(nums)
    if total % k != 0:
        return False                         # equal sums need an integer target

    target = total // k
    nums.sort(reverse=True)                  # big-first: fail fast on impossible elements
    used = [False] * len(nums)

    def backtrack(start: int, cur: int, remaining: int) -> bool:
        if remaining == 0:
            return True
        if cur == target:
            return backtrack(0, 0, remaining - 1)    # this subset is complete

        for i in range(start, len(nums)):
            if not used[i] and cur + nums[i] <= target:
                used[i] = True
                if backtrack(i + 1, cur + nums[i], remaining):
                    return True
                used[i] = False                        # undo

        return False

    return backtrack(0, 0, k)
```

```rust
impl Solution {
    /// @param nums input array
    /// @param k    number of equal-sum subsets
    /// @return     true iff nums partitions into k equal-sum subsets
    pub fn can_partition_k_subsets(nums: Vec<i32>, k: i32) -> bool {
        let total: i32 = nums.iter().sum();
        if total % k != 0 { return false; }            // equal sums need an integer target

        let target = total / k;
        let mut nums = nums;
        nums.sort_unstable_by(|a, b| b.cmp(a));        // big-first: fail fast
        let mut used = vec![false; nums.len()];

        fn backtrack(start: usize, cur: i32, remaining: i32, target: i32,
                     nums: &Vec<i32>, used: &mut Vec<bool>) -> bool {
            if remaining == 0 { return true; }
            if cur == target {
                return backtrack(0, 0, remaining - 1, target, nums, used);   // complete
            }

            for i in start..nums.len() {
                if !used[i] && cur + nums[i] <= target {
                    used[i] = true;
                    if backtrack(i + 1, cur + nums[i], remaining, target, nums, used) {
                        return true;
                    }
                    used[i] = false;                   // undo
                }
            }

            false
        }

        backtrack(0, 0, k, target, &nums, &mut used)
    }
}
```

## Dry run

**Input:** `nums = [4,3,2,3,5,2,1]`, `k = 4`. `total = 20`, `target = 5`.

```
backtrack(0, 0, 4): i=0: take 4 -> cur 4.  i=1: 3 -> 7 > 5 skip.  i=2: 2 -> 6 > 5 skip.
                   i=3: 3 -> 7 skip.  i=4: 5 skip.  i=5: 2 skip.  i=6: 1 -> 4+1 = 5 == target
                   -> backtrack(0, 0, 3):
                     i=0: 4 unused? no (used).  i=1: 3 -> cur 3.  i=2: 2 -> 5 == target
                     -> backtrack(0, 0, 2):
                       i=1..: 4,3 used.  i=4: 5 -> 5 == target -> backtrack(0,0,1):
                         i=2: 2 -> cur 2.  i=3: 3 -> 5 == target -> backtrack(0,0,0): remaining == 0 -> true

Output: true ✓   (subsets {4,1}, {3,2}, {5}, {2,3})
```

The handoff between completed subsets is clearly visible in this trace: each time `cur == target`, the call `backtrack(0, 0, remaining - 1)` initiates a fresh subset scan from index `0` so that any remaining unused element can seed it, while the `used` array remains the sole shared state. The sequence `{4, 1}`, `{3, 2}`, `{5}`, `{2, 3}` constructs all four subsets without conflict.

## Complexity

Let $n$ denote the length of `nums` and $k$ denote the number of target equal-sum subsets.

**Time.** The worst-case time complexity is exponential, though the `<= target` bound and descending-order sorting substantially reduce the explored search tree in practice:

$$
T(n) = O(k \cdot 2^n) \text{ worst}
$$

Physically, building each of the $k$ subsets can make include/exclude choices over up to $n$ elements, while capacity pruning (`currentSum + nums[i] <= target`) and `used[i]` discard infeasible branches early.

**Space.** The `used` array and recursion stack require linear auxiliary space:

$$
S(n) = O(n)
$$

Memory is bounded by the length-$n$ boolean `used` array and at most $n$ active recursion frames (one per chosen element).

## Variants and Follow-Ups

This partitioning pattern connects directly to several classical problems. **Partition Equal Subset Sum** ([2.6](../ch02-dynamic-programming/partition-equal-subset-sum.md)) is the $k = 2$ special case, which is efficiently solved by subset-sum dynamic programming rather than backtracking. **Matchsticks to Square** corresponds directly to the $k = 4$ instance of this problem and uses the exact same backtracking structure.

Sorting `nums` in descending order before searching is a standard optimization with two distinct benefits. First, if any individual element exceeds `target`, descending order encounters it immediately on the first step and terminates with `false` rather than discovering the impossibility deep in the recursion tree. Second, placing larger elements first saturates each subset's capacity faster, reducing the branching factor at upper levels of the tree and reaching valid partitions in fewer recursive calls.
