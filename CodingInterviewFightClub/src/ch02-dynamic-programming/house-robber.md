# 2.17 House Robber

> **Source:** [`src/main/kotlin/array/dp/HouseRobber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/HouseRobber.kt) (also `HouseRobber_II.kt` and `MaximumSumOfNonAdjacentElements.kt`, which formulate the same problem under alternative names)
> **Pattern:** include/exclude dynamic programming with two running variables · **Core page**

## The Problem

Given an integer array `nums` where `nums[i]` represents the amount of money in house `i`, determine the **maximum** amount of money that can be collected without selecting two **adjacent** houses.

- Constraints: $1 \le n \le 100$; values fit in a 32-bit signed integer (`Int`).

## Examples

```
Example 1
Input:  nums = [2, 7, 9, 3, 1]
Output: 12
Explanation:
  Robbing non-adjacent houses at indices 0, 2, and 4 collects 2 + 9 + 1 = 12.
  Any valid subset containing house 1 (7) or house 3 (3) sums to at most 10,
  so 12 is the maximum total.

Example 2
Input:  nums = [2, 1, 1, 2]
Output: 4
Explanation:
  Robbing houses 0 and 3 skips two consecutive middle houses and yields
  2 + 2 = 4, beating every strictly alternating choice (2 + 1 = 3).
```

<figure>
<img src="../figures/ch02_house_robber.svg" alt="House Robber diagram"/>
</figure>

## Intuition: Binary Decision and Rolling State

Consider walking along the street `nums = [2, 7, 9, 3, 1]` from the first example. After inspecting the first two houses (`2` and `7`), the best total is `7`. Upon reaching house `2` (value `9`), the robber faces a clean binary choice: either take `9` and add it to the best total from two houses back (`2`, giving `11`), or skip `9` and keep the previous house's best total (`7`). Continuing this same comparison through houses `3` and `1` yields `12` (houses `0`, `2`, and `4`). Notice that at every house, the entire earlier prefix reduces to two numbers: the best total ending in a robbery and the best total ending in a skip.

**Why exhaustive and greedy baselines fail.** Enumerating every valid non-adjacent subset of $n$ houses generates a recursion tree whose size follows the Fibonacci recurrence $F_{n+2} = \Theta(\phi^n)$, where $F_{n+2}$ is the $(n+2)$-th Fibonacci number and $\phi = (1 + \sqrt{5}) / 2 \approx 1.618$ is the golden ratio, which becomes intractable well before $n = 100$. Local greedy heuristics also fail to produce global optima:

- **Largest-value-first greedy:** On `nums = [4, 5, 4]`, selecting the single largest value (`5` at index `1`) blocks both neighbors and yields `5`, whereas selecting indices `0` and `2` yields `8`.
- **Strict even/odd alternation:** On `nums = [2, 1, 1, 2]`, summing even indices yields `2 + 1 = 3` and summing odd indices yields `1 + 2 = 3`, whereas skipping two consecutive middle houses (selecting indices `0` and `3`) yields `4`.

**Optimal substructure and minimal state.** For each house index $i$ ($0 \le i < n$) with cash value `nums[i]`, define $dp[i]$ as the maximum total collectable from the prefix `nums[0..i]` (with empty-prefix base values $dp[-1] = dp[-2] = 0$). At house $i$, the decision is binary: either select house $i$ (which prohibits selecting house $i - 1$, leaving the optimal total $dp[i-2]$ from `nums[0..i-2]`) or skip house $i$ (retaining the optimal total $dp[i-1]$ from `nums[0..i-1]`). This yields the recurrence:

$$
dp[i] = \max(dp[i-1],\; nums[i] + dp[i-2])
$$

At each step of the scan, this recurrence compares carrying forward the previous optimum $dp[i-1]$ against adding `nums[i]` to the non-adjacent optimum $dp[i-2]$ two houses back, updating the running best state in constant time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because the adjacency constraint reaches at most one position backward, the entire prefix history compresses into two scalar states: the best total ending with the current house selected (<code>include</code>) and the best total ending with the current house skipped (<code>exclude</code>). No earlier prefix choice can alter future feasibility once these two summaries are known.

</div>

**Why two previous states suffice.** Because `dp[i]` depends only on `dp[i - 1]` and `dp[i - 2]`, the repository's `rob_iterative` implementation maintains them in two scalar variables (`include` and `exclude`) updated with a temporary variable `temp`, achieving $O(1)$ auxiliary space. This compresses the table-based recurrence from [Section 2.16](coin-change.md) into two rolling scalars.

**Step-by-step state progression.** On `nums = [2, 7, 9, 3, 1]`, both `include` and `exclude` start at `0`. At each element `num`, `temp` snapshots the prior `include`, `include` transitions to `num + exclude`, and `exclude` transitions to `max(temp, exclude)`:

| Step $i$ | `nums[i]` | `temp` (prior `include`) | `include = nums[i] + exclude` | `exclude = max(temp, exclude)` | Best so far `max(include, exclude)` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| init | `-` | `-` | `0` | `0` | `0` |
| `0` | `2` | `0` | `2 + 0 = 2` | `max(0, 0) = 0` | `2` |
| `1` | `7` | `2` | `7 + 0 = 7` | `max(2, 0) = 2` | `7` |
| `2` | `9` | `7` | `9 + 2 = 11` | `max(7, 2) = 7` | `11` |
| `3` | `3` | `11` | `3 + 7 = 10` | `max(11, 7) = 11` | `11` |
| `4` | `1` | `10` | `1 + 11 = 12` | `max(10, 11) = 11` | `12` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Saving <code>temp = include</code> before overwriting <code>include</code> is mandatory: updating <code>exclude</code> from the newly overwritten <code>include</code> would allow the current house to be counted in both states and violate the non-adjacency invariant. For an empty array (<code>n = 0</code>), returning <code>0</code> avoids out-of-bounds access; for a single house (<code>n = 1</code>), one iteration sets <code>include = nums[0]</code> and <code>exclude = 0</code>, returning <code>nums[0]</code>.

</div>

**Top-down formulation.** The repository's recursive version (`rob(dp, nums, i)`) evaluates `maxOf(nums[i] + rob(i + 2), rob(i + 1))`, expressing the same recurrence as memoized depth-first search. Both versions follow the include/exclude structure introduced in [Section 12.0](../ch12-backtracking/pattern-primer.md), without requiring backtracking undo steps because adjacency is the sole constraint.

**Base case and state axis.** The base case `i >= nums.size -> 0` represents the end of the array, where no further houses remain. The state table `dp` is indexed by house position rather than monetary total because sequential adjacency is the governing constraint, in contrast to [Section 2.16](coin-change.md), where the target amount defines the state axis.

## Approach 1: Memoized Recursion

Evaluating `rob(i) = max(rob(i + 1), nums[i] + rob(i + 2))` with an `IntArray` memoization table produces the exact result in $O(n)$ time and $O(n)$ space.

## Approach 2: Two Rolling Variables (Optimal)

```kotlin
class HouseRobber {
    /**
     * @param nums money per house
     * @return     max money without robbing adjacent houses
     */
    fun rob(nums: IntArray): Int {
        if (nums.isEmpty()) return 0

        var include = 0       // best ending with robbing the current house
        var exclude = 0       // best ending with skipping it

        for (num in nums) {
            val temp = include
            include = num + exclude      // rob this house: must have skipped the last
            exclude = maxOf(temp, exclude)   // skip this house: keep the better of the two
        }
        return maxOf(include, exclude)
    }
}
```

```java
public class HouseRobber {
    /**
     * @param nums money per house
     * @return     max money without robbing adjacent houses
     */
    public int rob(int[] nums) {
        int include = 0, exclude = 0;

        for (int num : nums) {
            int temp = include;
            include = num + exclude;                 // rob this: skip the previous
            exclude = Math.max(temp, exclude);       // skip this: keep the best so far
        }

        return Math.max(include, exclude);
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class HouseRobber {
public:
    /**
     * @param nums money per house
     * @return     max money without robbing adjacent houses
     */
    int rob(std::vector<int>& nums) {
        int include = 0, exclude = 0;

        for (int num : nums) {
            int temp = include;
            include = num + exclude;                 // rob this: skip the previous
            exclude = std::max(temp, exclude);       // skip this: keep the best so far
        }

        return std::max(include, exclude);
    }
};
```

```python
def rob(nums: list[int]) -> int:
    """
    @param nums: money per house
    @return:     max money without robbing adjacent houses
    """
    include = exclude = 0

    for num in nums:
        temp = include
        include = num + exclude          # rob this: skip the previous
        exclude = max(temp, exclude)     # skip this: keep the best so far

    return max(include, exclude)
```

```rust
impl Solution {
    /// @param nums money per house
    /// @return     max money without robbing adjacent houses
    pub fn rob(nums: Vec<i32>) -> i32 {
        let (mut include, mut exclude) = (0, 0);

        for num in nums {
            let temp = include;
            include = num + exclude;             // rob this: skip the previous
            exclude = temp.max(exclude);         // skip this: keep the best so far
        }

        include.max(exclude)
    }
}
```

## Code Walkthrough: State Machine Transitions

```kotlin
var include = 0       // best ending with robbing the current house
var exclude = 0       // best ending with skipping it
for (num in nums) {
    val temp = include
    include = num + exclude          // rob this house: must have skipped the last
    exclude = maxOf(temp, exclude)   // skip this house: keep the better of the two
}
return maxOf(include, exclude)
```

These two variables form a compact two-state machine, and the order of the three assignments inside the loop preserves the recurrence invariant at each step:

- **`include` records the maximum total when the current house is selected.** To select house `i`, house `i - 1` must *not* have been selected. The updated `include` therefore equals `num + exclude`, combining the current house value with the best total ending in a skip. Adding `num` to the previous `include` is disallowed because adjacent houses cannot both be chosen.
- **`exclude` records the maximum total when the current house is skipped.** Skipping house `i` permits retaining the better of the two previous states via `maxOf(temp, exclude)`, where `temp` holds the prior `include` (house `i - 1` selected) and `exclude` holds the prior skip (house `i - 1` skipped).
- **`temp` preserves the prior `include` value** before the next statement overwrites it. Without saving `include` first, `exclude` would compare against the newly computed `include`, double-counting the current house.
- **After the loop terminates, `max(include, exclude)` yields the global optimum**, comparing the optimal total ending in a selection against the optimal total ending in a skip.

Tracing `[2,7,9,3,1]`: after `2`, `include = 2` and `exclude = 0`. After `7`, `include = 7 + 0 = 7` and `exclude = max(2, 0) = 2`. After `9`, `include = 9 + 2 = 11` and `exclude = max(7, 2) = 7`. After `3`, `include = 3 + 7 = 10` and `exclude = 11`. After `1`, `include = 1 + 11 = 12` and `exclude = 11`. The result is `max(12, 11) = 12`, corresponding to houses 0, 2, and 4.

## Dry Run

**Input:** `nums = [2,7,9,3,1]`.

```
include=0, exclude=0
num=2: temp=0.  include=2+0=2.  exclude=max(0,0)=0.
num=7: temp=2.  include=7+0=7.  exclude=max(2,0)=2.
num=9: temp=7.  include=9+2=11. exclude=max(7,2)=7.
num=3: temp=11. include=3+7=10. exclude=max(11,7)=11.
num=1: temp=10. include=1+11=12. exclude=max(10,11)=11.

Output: max(12, 11) = 12   (houses 0, 2, 4 = 2+9+1)
```

Each iteration updates the state machine: `include` (selecting the current house, which requires skipping the previous one) always builds from `exclude`, while `exclude` (skipping the current house, retaining the running optimum) incorporates the previous `include` through `temp`. These two scalar variables carry the full recurrence $dp[i] = \max(dp[i-1], nums[i] + dp[i-2])$.

## Complexity

**Time.** Let $n$ be the number of houses and $T(n)$ be the worst-case running time. The algorithm performs a single linear pass over the array:

$$
T(n) = O(n)
$$

Each house triggers three constant-time scalar updates (`temp`, `include`, and `exclude`), so work scales linearly with $n$.

**Space.** Let $S(n)$ denote the auxiliary memory used beyond the input. Only two scalar state variables and one temporary variable are maintained:

$$
S(n) = O(1)
$$

Because every transition depends solely on the two most recent states, no $O(n)$ array is allocated.

## Variants and Follow-Ups

- **House Robber II** (`array/dp/HouseRobber_II.kt`): For a circular arrangement of houses, run the linear dynamic programming algorithm twice (once excluding house `0`, once excluding house `n - 1`) and return the maximum of the two results.
- **House Robber III** (`graph/HouseRobber3.kt`): For a binary tree arrangement, perform a post-order traversal returning a `(rob, skip)` pair at each node, matching the bottom-up tree state pattern in [Section 5.4](../ch05-trees/binary-tree-maximum-path-sum.md).
- **House Robber IV** ([Section 1.10](../ch01-binary-search/house-robber-iv.md)): Minimizes the maximum capability using binary search over the answer paired with a greedy feasibility check.
- **Interview follow-up:** "Why does selecting every other house fail?" An optimal selection does not necessarily follow a strict alternating pattern. For `nums = [2, 1, 1, 2]`, choosing indices 0 and 3 yields `4`, whereas strict alternation from index 0 yields `2 + 1 = 3`. Taking the maximum at each step allows the optimal solution to skip two consecutive houses whenever doing so produces a higher total.
