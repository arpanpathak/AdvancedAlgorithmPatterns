# 2.6 Partition Equal Subset Sum

> **Source:** [`src/main/kotlin/dynamic_programming/PartitionEqualSubsetSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/PartitionEqualSubsetSum.kt)
> **Pattern:** subset-sum reachability (boolean knapsack) · **Core page**

## The Problem

Given a non-empty array `nums` of positive integers, determine whether `nums` can be partitioned into two subsets with equal sums.

- Constraints: $1 \le n \le 200$, $1 \le \text{nums}[i] \le 100$ (total sum $\le 20{,}000$).

## Examples

```
Input:  nums = [1, 5, 11, 5]   -> true   (partition {1, 5, 5} and {11}; both sum to 11)
Input:  nums = [1, 2, 3, 5]    -> false  (total 11 is odd, impossible)
Input:  nums = [1, 2, 5]       -> false  (even total 8, but no subset sums to 4)
```

<figure>
<img src="../figures/ch02_partition_equal_subset_sum.svg" alt="Partition Equal Subset Sum diagram"/>
</figure>

## Intuition: Reduce to Subset-Sum

### Why Exhaustive Search and Greedy Balancing Fail

Evaluating all $2^n$ subsets requires exponential time and is intractable at the constraint limit $n = 200$ ($2^{200} > 10^{60}$).

A greedy balancing strategy that sorts `nums` in descending order and assigns each number to whichever partition currently has the smaller sum also fails. Consider `nums = [3, 3, 3, 4, 5]`, whose total sum is $18$ (target $9$). Sorted descending as `[5, 4, 3, 3, 3]`, greedy assignment places `5` in $A$ ($A = 5$), `4` in $B$ ($B = 4$), `3` in $B$ ($B = 7$), `3` in $A$ ($A = 8$), and `3` in $B$ ($B = 10$), producing the imbalanced split $(8, 10)$. The valid equal partition is $\{5, 4\}$ and $\{3, 3, 3\}$, both summing to $9$. Because local balance decisions cannot be undone when smaller elements arrive, global state tracking is required.

### Algebraic Reduction and Optimal Substructure

Two structural observations reduce equal partitioning directly to 0/1 knapsack reachability:

1. **The target sum is fixed.** If the total sum $S = \sum_{i=0}^{n-1} \text{nums}[i]$ is odd, no integer split into two equal halves exists and the answer is immediately `false`. Otherwise, both subsets must sum to $T = S / 2$.
2. **A single subset determines both halves.** It suffices to decide whether *any* subset of `nums` sums to $T$; the complementary elements automatically sum to $S - T = T$.

This is the **subset-sum** problem, equivalent to 0/1 knapsack where every item's value equals its weight and the objective is boolean reachability. In the 2-D formulation, let $dp[i][s]$ indicate whether some subset of the first $i$ elements sums to $s$:

$$
dp[i][s] = dp[i - 1][s] \;\lor\; dp[i - 1][s - x_i]
$$

Because row $i$ depends solely on row $i - 1$, compressing to a 1-D boolean array `dp[0..target]` and iterating $s$ in **descending** order from `target` down to $x$ preserves 0/1 semantics (following the discipline developed in [2.4](zero-one-knapsack.md)):

$$
dp[s] = dp[s] \;\lor\; dp[s - x]
$$

Here $dp[s]$ represents skipping $x$, and $dp[s - x]$ represents including $x$. The base case is `dp[0] = true` (the empty subset sums to 0), and the answer is `dp[target]`.

<div class="callout keyidea">
<span class="label">Key idea</span>
Equal subset partitioning is algebraically identical to 0/1 subset-sum reachability for target <code>T = S / 2</code>. Sweeping the boolean reachability array from <code>T</code> down to <code>x</code> guarantees that <code>dp[s - x]</code> reflects only items strictly before <code>x</code>, preventing a single element from contributing to a sum more than once.
</div>

### State Progression Table

For `nums = [1, 5, 11, 5]`, the total sum is $S = 22$ and the target is $T = 11$. The boolean array `dp[0..11]` evolves one item at a time (`T` = true, `F` = false):

| Step | Element `x` | `0` | `1` | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` | `10` | `11` | Newly Reachable Sums |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Init | none | **T** | F | F | F | F | F | F | F | F | F | F | F | `{0}` |
| 1 | `1` | T | **T** | F | F | F | F | F | F | F | F | F | F | `{1}` |
| 2 | `5` | T | T | F | F | F | **T** | **T** | F | F | F | F | F | `{5, 6}` |
| 3 | `11` | T | T | F | F | F | T | T | F | F | F | F | **T** | `{11}` (target reached) |
| 4 | `5` | T | T | F | F | F | T | T | F | F | F | **T** | T | `{10}` (`5 + 5`) |

<div class="callout warn">
<span class="label">Boundary Condition</span>
Three edge conditions govern correctness: (1) check <code>sum % 2 != 0</code> before allocating the table to reject odd totals in <code>O(n)</code> time; (2) initialize <code>dp[0] = true</code> so that the first element <code>x</code> can transition <code>dp[x]</code> from <code>dp[0]</code> (omitting this leaves the entire table <code>false</code>); and (3) loop <code>s</code> down to <code>num</code> so that elements exceeding <code>target</code> execute zero iterations rather than indexing negatively into <code>dp[s - num]</code>.
</div>

## Approach 1: Exhaustive Search

Enumerating all $2^n$ subsets and summing each requires $O(2^n)$ time, which is infeasible for $n = 200$. Dynamic programming exploits the bounded sum $S \le 20{,}000$ to achieve pseudo-polynomial time.

## Approach 2: Top-Down Memoized DFS

```kotlin
/**
 * @param nums the array of positive integers
 * @return     true iff nums can be split into two subsets of equal sum
 */
fun canPartition(nums: IntArray): Boolean {
    val sum = nums.sum()
    if (sum % 2 != 0) return false
    val target = sum / 2

    // memo[i][s] = -1 unknown, 0 false, 1 true
    val memo = Array(nums.size) { IntArray(target + 1) { -1 } }

    /**
     * @param i          the current item index
     * @param currentSum the running sum of the chosen subset
     * @return           true iff a subset of nums[i..] can reach `target` from currentSum
     */
    fun dfs(i: Int, currentSum: Int): Boolean = when {
        currentSum == target -> true
        i == nums.size      -> false
        memo[i][currentSum] != -1 -> memo[i][currentSum] == 1
        else -> (
            dfs(i + 1, currentSum + nums[i]) ||   // take nums[i]
            dfs(i + 1, currentSum)                // skip nums[i]
        ).also { memo[i][currentSum] = if (it) 1 else 0 }
    }
    return dfs(0, 0)
}
```

## Approach 3: Bottom-Up Boolean Knapsack (Optimal)

```kotlin
/**
 * @param nums the array of positive integers
 * @return     true iff nums can be split into two subsets of equal sum
 */
fun canPartitionBottomUp(nums: IntArray): Boolean {
    val sum = nums.sum()
    if (sum % 2 != 0) return false

    val target = sum / 2
    val dp = BooleanArray(target + 1).apply { this[0] = true }   // empty subset sums to 0

    for (num in nums) {
        for (s in target downTo num) {          // DESCENDING: 0/1 usage of each number
            dp[s] = dp[s] || dp[s - num]
        }
    }
    return dp[target]
}
```

```java
public class PartitionEqualSubsetSum {
    /**
     * @param nums the array of positive integers
     * @return     true iff nums can be split into two subsets of equal sum
     */
    public boolean canPartition(int[] nums) {
        int sum = 0;
        for (int x : nums) sum += x;
        if (sum % 2 != 0) return false;

        int target = sum / 2;
        boolean[] dp = new boolean[target + 1];
        dp[0] = true;                                    // empty subset sums to 0

        for (int num : nums) {
            for (int s = target; s >= num; s--) {        // descending: 0/1 semantics
                dp[s] = dp[s] || dp[s - num];
            }
        }
        return dp[target];
    }
}
```

```cpp
#include <vector>

class PartitionEqualSubsetSum {
public:
    /**
     * @param nums the array of positive integers
     * @return     true iff nums can be split into two subsets of equal sum
     */
    bool canPartition(const std::vector<int>& nums) {
        int sum = 0;
        for (int x : nums) sum += x;
        if (sum % 2 != 0) return false;

        int target = sum / 2;
        std::vector<bool> dp(target + 1, false);
        dp[0] = true;

        for (int num : nums) {
            for (int s = target; s >= num; s--) {        // descending: 0/1 semantics
                dp[s] = dp[s] || dp[s - num];
            }
        }
        return dp[target];
    }
};
```

```python
def can_partition(nums: list[int]) -> bool:
    """
    @param nums: the array of positive integers
    @return:     True iff nums can be split into two subsets of equal sum
    """
    total = sum(nums)
    if total % 2 != 0:
        return False

    target = total // 2
    dp = [False] * (target + 1)
    dp[0] = True                                 # empty subset sums to 0

    for num in nums:
        for s in range(target, num - 1, -1):     # descending: 0/1 semantics
            dp[s] = dp[s] or dp[s - num]
    return dp[target]
```

```rust
impl Solution {
    /// @param nums the array of positive integers
    /// @return     true iff nums can be split into two subsets of equal sum
    pub fn can_partition(nums: Vec<i32>) -> bool {
        let sum: i32 = nums.iter().sum();
        if sum % 2 != 0 {
            return false;
        }
        let target = (sum / 2) as usize;
        let mut dp = vec![false; target + 1];
        dp[0] = true;

        for num in nums {
            let num = num as usize;
            for s in (num..=target).rev() {              // descending: 0/1 semantics
                dp[s] = dp[s] || dp[s - num];
            }
        }
        dp[target]
    }
}
```

## Dry Run

**Input:** `nums = [1, 5, 11, 5]`. `sum = 22`, `target = 11`.

```
dp (booleans over sums 0..11):
initial:        T F F F F F F F F F F F
after 1:        T T F F F F F F F F F F      (1 reachable)
after 5:        T T F F F F T T F F F F      (5 and 6 reachable)
after 11:       T T F F F F T T F F F T      (11 reachable)
after 5 (2nd):  T T F F F T T T T T T T      (5, 6, 7, 8, 10, 11 reachable)
Answer: dp[11] = true  (subset {11}, or {1, 5, 5})
```

Trace of the update for the second `5` at `s = 10`:

```
s=10: dp[10] = dp[10] || dp[5] = false || true -> true   ({5, 5}: both 5s used once)
```

**Comparison of descending and ascending iteration** for `nums = [1, 5]`, `sum = 6`, `target = 3`:

| Loop Order | After Item 1 ($x = 1$) | After Item 5 | `dp[3]` |
|---|---|---|---|
| Descending | `s=3: F; s=2: F; s=1: T` | `s=3`: skipped ($3 < 5$) | **false** |
| Ascending | `s=1: T; s=2: T; s=3: T` (item `1` reused three times) | `s=3`: skipped | **true** (incorrect) |

In ascending order, item `1` reaches sum 3 by reusing itself three times, violating 0/1 semantics. Descending order prevents self-reuse, matching the invariant established in [2.4](zero-one-knapsack.md).

## Complexity

**Time.** One pass over the sum axis per item:

$$
T(n, S) = O\!\left(n \cdot \frac{S}{2}\right) = O(nS)
$$

With $n = 200$ and $S = 20{,}000$, this executes at most $2 \times 10^6$ operations.

**Space.** $O(S / 2)$ for the one-dimensional boolean array (or $O(nS / 2)$ for the top-down memoized table).

## Variants and Follow-Ups

- **[2.4 Zero-One Knapsack](zero-one-knapsack.md):** the general value-maximizing formulation from which subset-sum reduces.
- **Target Sum** ([`src/main/kotlin/array/dp/TargetSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/TargetSum.kt)): counts subsets reaching a signed target via a direct algebraic reduction to subset-sum counting.
- **Partition Array Into Two Arrays To Minimize Sum Difference** ([2.42](partition-array-into-two-arrays.md)): the minimization variant that finds the reachable sum closest to $S / 2$.
- **Follow-up question:** Why can elements greater than `target` be ignored? Because all elements are positive, no element exceeding `target` can belong to a subset summing to `target`. The inner loop bound `s >= num` skips such elements automatically.
- **Follow-up question:** Can bit-level parallelism accelerate this decision problem? Representing `dp` as a bitset of length $S / 2$ replaces the inner loop with `dp |= dp << num`, reducing the running time to $O(nS / w)$ for machine word width $w$.
