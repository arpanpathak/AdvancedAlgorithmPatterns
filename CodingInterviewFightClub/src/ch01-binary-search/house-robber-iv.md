# 1.10 House Robber IV

> **Source:** [`src/main/kotlin/binarysearch/HouseRobber_IV.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/HouseRobber_IV.kt)
> **Pattern:** binary search on the answer + greedy check · **Gym page**

## The Problem

A street contains `n` houses in a row, where house `i` holds `nums[i]` units of money. Exactly `k` houses must be selected such that **no two selected houses are adjacent**, with the objective of minimizing the **maximum amount taken from any single house** (termed the *capability* of the selection).

Formally, choose indices $i_1 < i_2 < \cdots < i_k$ satisfying $i_{j+1} - i_j \ge 2$ to minimize $\max_j nums[i_j]$, and return that minimum capability.

- Constraints: $1 \le k \le \lceil n/2 \rceil$, $1 \le n \le 10^5$.

## Examples

```
Example 1
Input:  nums = [2, 3, 5, 9], k = 2
Output: 5
Explanation: The non-adjacent pairs of indices are (0, 2) with values (2, 5) and max 5, (0, 3) with values (2, 9) and max 9, and (1, 3) with values (3, 9) and max 9. Selecting houses 0 and 2 yields the smallest possible maximum of 5. Any 2-house choice with max < 5 would require {2, 3}, which are adjacent at indices 0 and 1.

Example 2
Input:  nums = [2, 7, 9, 3, 1], k = 2
Output: 2
Explanation: Selecting house 0 (value 2) and house 4 (value 1) is non-adjacent and yields max(2, 1) = 2. No pair of houses can achieve a maximum of 1 because only one house has value <= 1, so 2 is the minimum capability.
```

<figure>
<img src="../figures/ch01_house_robber_iv.svg" alt="House Robber IV diagram"/>
</figure>

## Intuition: Inverting a Minimax Optimization

Consider `nums = [2, 3, 5, 9]` with `k = 2`. Instead of asking for the best subset directly, test a fixed ceiling `cap = 5`: any house holding at most `5` is eligible, so scanning left to right picks house `0` (`2`), skips adjacent house `1` (`3`), and picks house `2` (`5`), reaching `2` houses and succeeding. Lowering the ceiling to `cap = 3` makes only houses `0` (`2`) and `1` (`3`) eligible; picking house `0` forces skipping house `1`, leaving only `1` house, so `cap = 3` fails. Notice that raising `cap` can only unlock more eligible houses and never reduce how many non-adjacent houses can be picked.

An objective of the form "minimize the maximum" is a direct signal for **binary search on the answer**. Enumerating all non-adjacent subsets of size $k$ inspects up to $\binom{n}{k}$ combinations, which grows exponentially and becomes intractable well before $n = 10^5$. Dynamic programming over `(index, count)` still requires $O(n \cdot k)$ time, which reaches $O(n^2)$ when $k \approx n / 2$.

Inverting the optimization into a threshold decision problem collapses the work per test to $O(n)$:

> **Decision problem:** Given a candidate capability ceiling `cap`, can at least $k$ non-adjacent houses be selected such that every chosen house satisfies `nums[i] <= cap`?

A single left-to-right greedy scan answers this decision problem exactly: whenever `nums[i] <= cap`, select house `i` and advance the index by two (`i += 2`) to respect non-adjacency; otherwise advance by one (`i += 1`). An exchange argument proves greedy optimality: if `nums[i] <= cap`, choosing `i` and recursing on `[i + 2..n - 1]` leaves at least as many selectable houses as skipping `i` and choosing any house from `[i + 1..n - 1]`, because any valid selection on `[i + 1..n - 1]` can take at most one of `{i + 1, i + 2}` and therefore cannot outperform taking `i` plus the suffix from `i + 2`.

Let $V = \max(\text{nums}) - \min(\text{nums})$ denote the span of candidate capabilities, and define $P(\text{cap})$ to be true if and only if the greedy scan selects at least $k$ houses under ceiling `cap`. In the binary search, a `true` result at `mid` prunes all larger capabilities (`right = mid`), while a `false` result prunes `mid` and every smaller capability (`left = mid + 1`).

<div class="callout keyidea">
<span class="label">Key idea</span>

Let <code>P(cap)</code> be true if and only if <code>greedyCount(cap) &gt;= k</code>. Increasing <code>cap</code> can only expand the set of eligible houses and never lowers the maximum selectable count, so <code>P(cap)</code> is strictly monotone over <code>[min(nums), max(nums)]</code>. The optimal capability is the first true boundary <code>min{cap : P(cap)}</code>, found by Template A in <code>O(n log V)</code> time, where <code>V = max(nums) - min(nums)</code>.

</div>

The table below traces the outer binary search and inner greedy feasibility check on `nums = [2, 3, 5, 9]`, `k = 2` over the capability domain `[2, 9]`:

| Step | `left` | `right` | `mid` (`cap`) | Eligible houses (`<= cap`) | Greedy picks | `robbed >= 2` | Next `[left, right]` |
|---|---|---|---|---|---|---|---|
| 1 | `2` | `9` | `5` | `{0:2, 1:3, 2:5}` | `0` (`2`), `2` (`5`) -> `2` | `true` | `[2, 5]` |
| 2 | `2` | `5` | `3` | `{0:2, 1:3}` | `0` (`2`) -> `1` | `false` | `[4, 5]` |
| 3 | `4` | `5` | `4` | `{0:2, 1:3}` | `0` (`2`) -> `1` | `false` | `[5, 5]` -> return `5` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

The minimum feasible capability <code>cap*</code> is always equal to an actual element of <code>nums</code>: if <code>cap*</code> were not present in <code>nums</code>, then <code>cap* - 1</code> would admit the exact same set of eligible houses and would also be feasible, contradicting minimality. When house values reach <code>10^9</code>, compute <code>left + (right - left) / 2</code> to prevent signed 32-bit overflow.

</div>

## Approach 1: Brute Force

Enumerate every subset of $k$ non-adjacent houses and evaluate the maximum value in each subset. With $\binom{n}{k}$ candidate subsets and $O(k)$ work per subset, the running time is exponential and intractable for $n = 10^5$.

## Approach 2: Binary Search on Capability (Optimal)

```kotlin
/**
 * @param nums the money in each house (values are the capability candidates)
 * @param k    the exact number of non-adjacent houses to rob
 * @return     the minimum possible maximum amount robbed from any single house
 */
fun minCapability(nums: IntArray, k: Int): Int {
    var left = nums.minOrNull() ?: 0
    var right = nums.maxOrNull() ?: 0

    /**
     * @param cap the capability ceiling being tested
     * @return    true iff greedy can pick >= k non-adjacent houses each with value <= cap
     */
    fun canRob(cap: Int): Boolean {
        var robbed = 0
        var i = 0
        while (i < nums.size) {
            if (nums[i] <= cap) {
                robbed++
                i += 2          // skip the adjacent house
            } else {
                i++
            }
        }
        return robbed >= k
    }

    while (left < right) {
        val mid = (left + right) / 2   // values fit in Int; (left+right) is safe for n <= 1e5 but
                                       // prefer left + (right-left)/2 for the overflow-proof habit
        if (canRob(mid)) {
            right = mid                 // feasible -> try a smaller capability
        } else {
            left = mid + 1              // infeasible -> need a bigger capability
        }
    }
    return left
}
```

```java
public class HouseRobberIV {
    /**
     * @param nums the money in each house
     * @param k    the exact number of non-adjacent houses to rob
     * @return     the minimum possible maximum amount robbed from any single house
     */
    public int minCapability(int[] nums, int k) {
        int left = Integer.MAX_VALUE, right = Integer.MIN_VALUE;

        for (int v : nums) { left = Math.min(left, v); right = Math.max(right, v); }

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (canRob(nums, mid, k)) right = mid;
            else left = mid + 1;
        }

        return left;
    }

    /**
     * @param nums the house values
     * @param cap  the capability ceiling being tested
     * @param k    the number of houses required
     * @return     true iff greedy can pick >= k non-adjacent houses with value <= cap
     */
    private boolean canRob(int[] nums, int cap, int k) {
        int robbed = 0;

        for (int i = 0; i < nums.length; i++) {
            if (nums[i] <= cap) { robbed++; i++; }   // skip the adjacent house
        }

        return robbed >= k;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class HouseRobberIV {
public:
    /**
     * @param nums the money in each house
     * @param k    the exact number of non-adjacent houses to rob
     * @return     the minimum possible maximum amount robbed from any single house
     */
    int minCapability(const std::vector<int>& nums, int k) {
        auto [lo, hi] = std::minmax_element(nums.begin(), nums.end());
        int left = *lo, right = *hi;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (canRob(nums, mid, k)) right = mid;
            else left = mid + 1;
        }

        return left;
    }

private:
    /**
     * @param nums the house values
     * @param cap  the capability ceiling being tested
     * @param k    the number of houses required
     * @return     true iff greedy can pick >= k non-adjacent houses with value <= cap
     */
    bool canRob(const std::vector<int>& nums, int cap, int k) {
        int robbed = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (nums[i] <= cap) { robbed++; i++; }
        }

        return robbed >= k;
    }
};
```

```python
def min_capability(nums: list[int], k: int) -> int:
    """
    @param nums: the money in each house
    @param k:    the exact number of non-adjacent houses to rob
    @return:     the minimum possible maximum amount robbed from any single house
    """
    left, right = min(nums), max(nums)

    def can_rob(cap: int) -> bool:
        """
        @param cap: the capability ceiling being tested
        @return:    True iff greedy can pick >= k non-adjacent houses with value <= cap
        """
        robbed, i = 0, 0

        while i < len(nums):
            if nums[i] <= cap:
                robbed += 1
                i += 2             # skip the adjacent house
            else:
                i += 1

        return robbed >= k

    while left < right:
        mid = left + (right - left) // 2
        if can_rob(mid):
            right = mid            # feasible -> try a smaller capability
        else:
            left = mid + 1         # infeasible -> need a bigger capability

    return left
```

```rust
impl Solution {
    /// @param nums the money in each house
    /// @param k    the exact number of non-adjacent houses to rob
    /// @return     the minimum possible maximum amount robbed from any single house
    pub fn min_capability(nums: Vec<i32>, k: i32) -> i32 {
        let (Some(&mut_lo), Some(&mut_hi)) = (nums.iter().min(), nums.iter().max()) else {
            return 0;
        };
        let (mut left, mut right) = (mut_lo, mut_hi);

        while left < right {
            let mid = left + (right - left) / 2;
            if Self::can_rob(&nums, mid, k) {
                right = mid;
            } else {
                left = mid + 1;
            }
        }

        left
    }

    /// @param nums the house values
    /// @param cap  the capability ceiling being tested
    /// @param k    the number of houses required
    /// @return     true iff greedy can pick >= k non-adjacent houses with value <= cap
    fn can_rob(nums: &[i32], cap: i32, k: i32) -> bool {
        let (mut robbed, mut i) = (0, 0);

        while i < nums.len() {
            if nums[i] <= cap {
                robbed += 1;
                i += 2;             // skip the adjacent house
            } else {
                i += 1;
            }
        }
        robbed >= k
    }
}
```

## Dry Run

**Input:** `nums = [2, 3, 5, 9]`, `k = 2`. Search space $[2, 9]$:

```
left=2  right=9  mid=5  canRob(5): rob 2 (i->2), 5 (i->4) -> 2 robbed >= 2 FEASIBLE -> right=5
left=2  right=5  mid=3  canRob(3): rob 2 (i->2), 5? >3 no (i->3), 9? no -> 1 robbed < 2 NOT -> left=4
left=4  right=5  mid=4  canRob(4): rob 2 (i->2), 5>4 no, 9>4 no -> 1 robbed NOT -> left=5
left=5  right=5  -> return 5 ✓
```

Verification of the greedy counts:

| cap | greedy trace | robbed | ≥ 2? |
|---|---|---|---|
| 5 | 2 ✓ (skip 3), 5 ✓ (skip 9) | 2 | ✓ |
| 4 | 2 ✓ (skip 3), 5 ✗, 9 ✗ | 1 | ✗ |
| 3 | 2 ✓ (skip 3), 5 ✗, 9 ✗ | 1 | ✗ |

**Optimality of the greedy choice:** When `nums[i] <= cap`, selecting house `i` and advancing to `i + 2` is at least as good as skipping `i` and advancing to `i + 1`, because any valid selection starting at `i + 1` can pick at most one of `{i + 1, i + 2}` and therefore yields no more total houses than taking `i` plus an optimal selection from `i + 2` onward. Thus, the greedy scan computes the exact maximum number of eligible non-adjacent houses.

## Complexity

**Time.** $\log_2(\max - \min)$ halving iterations, each executing an $O(n)$ greedy pass:

$$
T(n) = O(n \log V), \qquad V = \max(nums) - \min(nums) \le 10^9
$$

This product reflects one $O(n)$ greedy scan inside each of the $\lceil \log_2(V + 1) \rceil$ binary-search iterations. For $n = 10^5$, this requires approximately $10^5 \times 30 = 3 \times 10^6$ operations. Using `left + (right - left) / 2` avoids signed 32-bit overflow when house values approach $10^9$.

**Space.** $O(1)$.

## Variants and Follow-Ups

- **Koko Eating Bananas** ([1.1](koko-eating-bananas.md)) and **Capacity to Ship Packages** ([1.2](capacity-to-ship-packages.md)): Share the same binary-search-on-answer and greedy-feasibility architecture, differing only in the feasibility predicate.
- **House Robber** (dynamic programming, [`src/main/kotlin/array/dp/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/array/dp/)): Enforces the same non-adjacency constraint while maximizing the *total sum* rather than minimizing the maximum element. Because total-sum maximization lacks a monotone ceiling predicate, it requires dynamic programming instead of binary search.
- **Follow-up question:** *"Why is selecting 'exactly $k$' houses equivalent to selecting 'at least $k$' houses in the feasibility check?"* If a valid non-adjacent subset of size $m > k$ exists with every element at most `cap`, discarding any $m - k$ elements produces a valid non-adjacent subset of size exactly $k$ whose maximum remains at most `cap`. Therefore `robbed >= k` is an exact feasibility test.
