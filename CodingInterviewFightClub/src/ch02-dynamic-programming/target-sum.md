# 2.21 Target Sum

> **Source:** [`src/main/kotlin/array/dp/TargetSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/TargetSum.kt)
> **Pattern:** (index, sum) memo · **Core page**

## The Problem

Given an integer array `nums` and an integer `target`, assign either `+` or `-` before each element `nums[i]` and count the number of distinct sign assignments whose resulting expression evaluates to `target`.

- Constraints: $1 \le n \le 20$; the sum of all elements fits in a 32-bit signed integer.

## Examples

```
Example 1
Input:  nums = [1, 1, 1, 1, 1], target = 3
Output: 5
Explanation:
  Evaluating to 3 requires four '+' signs and one '-' sign (4 - 1 = 3).
  There are C(5, 1) = 5 choices for the single '-' position:
  -1+1+1+1+1, +1-1+1+1+1, +1+1-1+1+1, +1+1+1-1+1, and +1+1+1+1-1.

Example 2
Input:  nums = [1], target = 1
Output: 1
Explanation:
  Assigning '+' yields +1 = 1 (valid), whereas assigning '-' yields -1 != 1,
  so there is exactly 1 valid sign assignment.
```

<figure>
<img src="../figures/ch02_target_sum.svg" alt="Target Sum diagram"/>
</figure>

## Intuition: binary sign decision with `(index, running sum)` state

Consider `nums = [1, 1, 1, 1, 1]` with `target = 3`. Assigning `+` or `-` to each element from left to right acts like a five-step walk on a number line starting at `0`, stepping `+1` or `-1` at each position. Notice that two distinct three-step prefixes, `+1 - 1 + 1` and `-1 + 1 + 1`, both arrive at running sum `1` after processing the first three elements. From that point onward, the remaining suffix `[1, 1]` faces the exact same task: move from `1` to `3`. Caching the answer by `(index, sum)` merges all equivalent prefixes into a single subproblem instead of recounting the suffix repeatedly.

### Why Exhaustive Search Fails

Let $n = |\text{nums}|$ denote the number of input elements. Each of the $n$ elements must receive either a `+` or `-` sign, creating $2^n$ distinct expressions. Evaluating every sign assignment independently via unmemoized recursion explores a full binary tree of $2^n$ leaves. Even when $n$ is moderate, many distinct sign prefixes collapse onto the exact same intermediate sum at the same index (for example, `+1 - 1 + 1` and `-1 + 1 + 1` both arrive at `(index = 3, sum = 1)`), causing exponential redundant work.

### Optimal Substructure, Minimal Sufficient State, and Subset-Sum Reduction

Once signs have been assigned to the prefix `nums[0..index - 1]`, the number of valid sign assignments for the suffix `nums[index..n - 1]` depends solely on the accumulated `sum`, independent of which individual signs produced it. Let `index` ($0 \le \text{index} \le n$) be the position of the next element to assign a sign, let `sum` be the running total from the prefix `nums[0..index - 1]`, and let `ways(index, sum)` denote the number of sign assignments for the suffix `nums[index..n - 1]` that reach `target`. This Markov property makes `(index, sum)` the minimal sufficient state:

```
ways(index, sum):
    index == n       -> 1 iff sum == target
    else             -> ways(index+1, sum + nums[index]) + ways(index+1, sum - nums[index])
```

At each state `(index, sum)`, the algorithm advances `index` to `index + 1` along two branches (adding or subtracting `nums[index]`), sums their returned counts, and caches the result under `(index, sum)` so any later prefix landing on the same state reuses the answer in $O(1)$ time.

Let $S = \sum_{i=0}^{n-1} \text{nums}[i]$ denote the total sum of all elements. Every reachable running sum lies within $[-S, +S]$, so there are at most $n \cdot (2S + 1)$ distinct `(index, sum)` states. Caching each state collapses the $O(2^n)$ recursion tree into $O(n \cdot S)$ time.

**Algebraic subset-sum reduction:** Partitioning the elements into the positive-signed subset $P$ (with sum $\text{sum}(P)$) and the negative-signed subset $N$ (with sum $\text{sum}(N)$) gives two simultaneous equations linking them to `target` and the total sum $S$:

$$
\text{sum}(P) - \text{sum}(N) = \text{target}, \qquad \text{sum}(P) + \text{sum}(N) = S
$$

Adding the two equations eliminates $\text{sum}(N)$ and yields $2 \cdot \text{sum}(P) = S + \text{target}$, or $\text{sum}(P) = (S + \text{target}) / 2$. In the bottom-up subset-sum algorithm, this transforms the signed walk into a 1-D counting array `dp[0..P_target]` (with `P_target = (S + target) / 2`) where each element `num` updates `dp[s] += dp[s - num]` in descending order of `s`, directly paralleling the 0/1 subset-sum formulation in Partition Equal Subset Sum ([2.6](partition-equal-subset-sum.md)).

<div class="callout keyidea">
<span class="label">Key idea</span>
Two equivalent DP views solve Target Sum in <code>O(n * S)</code> time: (1) top-down memoization over <code>(index, running sum)</code>, which merges all prefixes sharing the same accumulated total, and (2) bottom-up 0/1 subset-sum counting for target <code>(S + target) / 2</code>, which compresses space to <code>O(S)</code>.
</div>

### State Progression Table

For `nums = [1, 1, 1, 1, 1]` and `target = 3`, the table below shows the number of distinct sign prefixes reaching each running sum `s` after processing the first `i` elements (`0` entries omitted as `.`):

| Prefix Length `i` | Element | `-5` | `-4` | `-3` | `-2` | `-1` | `0` | `+1` | `+2` | `+3` | `+4` | `+5` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | init | . | . | . | . | . | **1** | . | . | . | . | . |
| 1 | `1` | . | . | . | . | **1** | . | **1** | . | . | . | . |
| 2 | `1` | . | . | . | **1** | . | **2** | . | **1** | . | . | . |
| 3 | `1` | . | . | **1** | . | **3** | . | **3** | . | **1** | . | . |
| 4 | `1` | . | **1** | . | **4** | . | **6** | . | **4** | . | **1** | . |
| 5 | `1` | **1** | . | **5** | . | **10** | . | **10** | . | **5** | . | **1** |

At `i = 5`, the entry under column `+3` equals `5`, confirming five valid sign assignments. Each row entry `ways[i][s]` is the sum of `ways[i - 1][s - nums[i - 1]]` and `ways[i - 1][s + nums[i - 1]]`.

<div class="callout warn">
<span class="label">Boundary Condition</span>
Watch three critical edge cases: (1) zero-valued elements (<code>nums[i] == 0</code>) double the count because <code>+0</code> and <code>-0</code> are distinct sign assignments that both preserve <code>sum</code> (handled automatically by the binary recursion and by running the 0/1 subset-sum loop down to <code>0</code>); (2) intermediate sums can be negative, requiring either a hash map keyed by <code>(index, sum)</code> or a fixed array offset of <code>+S</code>; and (3) in the subset-sum reduction, return <code>0</code> immediately if <code>|target| &gt; S</code> or <code>(S + target) % 2 != 0</code>.
</div>

## Approach 1: Exhaustive enumeration of all $2^n$ assignments

Evaluating every sign combination without caching runs in $O(2^n)$ time. It is feasible only for small $n$ and serves as the unmemoized base recurrence.

## Approach 2: Memoized `(index, sum)` DP (reference implementation, optimal)

```kotlin
class TargetSum {
    private val dp = mutableMapOf<String, Int>()

    /**
     * @param nums   input values
     * @param target target expression sum
     * @return       number of +/- assignments reaching target
     */
    fun findTargetSumWays(nums: IntArray, target: Int): Int {
        return ways(nums, target, 0, 0)
    }

    private fun ways(nums: IntArray, target: Int, index: Int, sum: Int): Int {
        val state = "$index $sum"
        return when {
            index >= nums.size -> if (sum == target) 1 else 0
            dp.containsKey(state) -> dp[state]!!
            else -> {
                val count = ways(nums, target, index + 1, sum + nums[index]) +
                        ways(nums, target, index + 1, sum - nums[index])
                dp[state] = count
                count
            }
        }
    }
}
```

```java
import java.util.*;

public class TargetSum {
    /**
     * @param nums   input values
     * @param target target expression sum
     * @return       number of +/- assignments reaching target
     */
    public int findTargetSumWays(int[] nums, int target) {
        Map<String, Integer> memo = new HashMap<>();
        return ways(nums, target, 0, 0, memo);
    }

    private int ways(int[] nums, int target, int i, int sum, Map<String, Integer> memo) {
        String key = i + " " + sum;
        if (memo.containsKey(key)) return memo.get(key);
        if (i == nums.length) return sum == target ? 1 : 0;

        int count = ways(nums, target, i + 1, sum + nums[i], memo)
                  + ways(nums, target, i + 1, sum - nums[i], memo);
        memo.put(key, count);
        return count;
    }
}
```

```cpp
#include <unordered_map>
#include <string>
#include <vector>

class TargetSum {
    std::unordered_map<std::string, int> memo;

    int ways(std::vector<int>& nums, int target, int i, int sum) {
        std::string key = std::to_string(i) + " " + std::to_string(sum);
        if (memo.count(key)) return memo[key];
        if (i == (int)nums.size()) return sum == target ? 1 : 0;

        int count = ways(nums, target, i + 1, sum + nums[i])
                  + ways(nums, target, i + 1, sum - nums[i]);
        return memo[key] = count;
    }

public:
    /**
     * @param nums   input values
     * @param target target expression sum
     * @return       number of +/- assignments reaching target
     */
    int findTargetSumWays(std::vector<int>& nums, int target) {
        return ways(nums, target, 0, 0);
    }
};
```

```python
def find_target_sum_ways(nums: list[int], target: int) -> int:
    """
    @param nums:   input values
    @param target: target expression sum
    @return:       number of +/- assignments reaching target
    """
    from functools import lru_cache

    @lru_cache(None)
    def ways(i: int, s: int) -> int:
        if i == len(nums):
            return 1 if s == target else 0

        return ways(i + 1, s + nums[i]) + ways(i + 1, s - nums[i])

    return ways(0, 0)
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param nums   input values
    /// @param target target expression sum
    /// @return       number of +/- assignments reaching target
    pub fn find_target_sum_ways(nums: Vec<i32>, target: i32) -> i32 {
        fn ways(
            nums: &[i32],
            target: i32,
            i: usize,
            sum: i32,
            memo: &mut HashMap<(usize, i32), i32>,
        ) -> i32 {
            if i == nums.len() {
                return i32::from(sum == target);
            }
            if let Some(&v) = memo.get(&(i, sum)) {
                return v;
            }

            let count = ways(nums, target, i + 1, sum + nums[i], memo)
                + ways(nums, target, i + 1, sum - nums[i], memo);
            memo.insert((i, sum), count);
            count
        }

        ways(&nums, target, 0, 0, &mut HashMap::new())
    }
}
```

## Dry run

**Input:** `nums = [1,1,1,1,1]`, `target = 3`.

```
ways(0,0): +1 -> ways(1,1): +1 -> ... -> ways(5,5): 5==3? no -> 0
                                      ... -1 -> ways(5,3): 3==3 -> 1
Each path with exactly one -1 reaches sum 3 at the end (4 - 1 = 3).
The recursion counts C(5,1) = 5 such paths.

ways(0,0) = 5 ✓
```

Memoization avoids redundant work: `ways(3, 1)` (reached via both `+1 - 1 + 1` and `-1 + 1 + 1`) is computed once and reused by both parent calls. Keying on `(index, sum)` collapses the $2^n$ recursion tree into at most $n \cdot (2S + 1)$ distinct states.

## Complexity

**Time.** Let $n = |\text{nums}|$ be the array length and $S = \sum_{i=0}^{n-1} \text{nums}[i]$ be the sum of all elements. Each `(index, sum)` state is evaluated once in $O(1)$ work:

$$
T(n, S) = O(n \cdot S)
$$

Because every running sum lies in $[-S, +S]$, at most $n \cdot (2S + 1)$ distinct `(index, sum)` keys are ever computed, and each key evaluates its two recursive branches (`+nums[index]` and `-nums[index]`) at most once.

**Space.** The memoization table and recursion stack store at most $O(n \cdot S)$ entries:

$$
S(n, S) = O(n \cdot S)
$$

The hash map retains one integer count per visited `(index, sum)` state, while the recursion call stack reaches depth at most $n$.

## Variants and follow-ups

- **Partition Equal Subset Sum** ([2.6](partition-equal-subset-sum.md)): the subset-sum formulation corresponding to $\text{sum}(P) = (\text{total} + \text{target}) / 2$.
- **Count Ways To Pick K Coins** ([2.14](count-ways-to-pick-k-coins-divisible-by-m.md)): shares the `(index, accumulator)` counting recurrence.
- **Follow-up question:** "When is the subset-sum reduction preferable?" When the sum of all elements is moderate, the subset-sum reduction runs in $O(n \cdot \text{total})$ time with a 1-D array of $O(\text{total})$ space and avoids hash-table overhead. It applies whenever $\text{total} + \text{target}$ is non-negative, even, and satisfies $|\text{target}| \le \text{total}$.
