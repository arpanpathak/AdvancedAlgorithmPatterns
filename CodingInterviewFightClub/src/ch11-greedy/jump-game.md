# 11.1 Jump Game

> **Source:** [`src/main/kotlin/greedy/JumpGame.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/JumpGame.kt)
> **Pattern:** reachable-frontier tracking · **Core page**

## The Problem

Given an array `nums` of non-negative integers where `nums[i]` denotes the maximum jump length from index `i`, starting at index `0`, return `true` if the **last index** (`n - 1`) is reachable, and `false` otherwise.

- Constraints: $1 \le n \le 10^4$; $0 \le nums[i] \le 10^5$.

## Examples

```
Example 1:
Input:  nums = [2, 3, 1, 1, 4]
Output: true
Explanation:
  Start at index 0 (max jump 2). Jump 1 step to index 1 (max jump 3), then jump 3 steps
  directly to the last index 4. Since a valid path reaches index 4, return true.

Example 2:
Input:  nums = [3, 2, 1, 0, 4]
Output: false
Explanation:
  From index 0 (reach 0 + 3 = 3), index 1 (reach 1 + 2 = 3), and index 2 (reach 2 + 1 = 3),
  the furthest reachable index is 3. Because nums[3] = 0, no path can move past index 3
  to reach index 4, so return false.
```

<figure>
<img src="../figures/ch11_jump_game.svg" alt="Jump Game diagram"/>
</figure>

## Intuition: Track the Furthest Reachable Frontier

Consider `nums = [2, 3, 1, 1, 4]`. Starting at index `0` with jump length `2` makes indices `1` and `2` reachable (frontier `2`). Stepping to index `1` with jump length `3` pushes the furthest reachable index to `1 + 3 = 4`, reaching the last index immediately. By contrast, in `nums = [3, 2, 1, 0, 4]`, index `0` reaches `3`, index `1` reaches `1 + 2 = 3`, index `2` reaches `2 + 1 = 3`, and index `3` reaches `3 + 0 = 3`; the frontier stalls at `3`, leaving index `4` permanently out of reach.

For an array `nums` of length $n$, a direct dynamic programming formulation that computes a boolean table `reachable[i]` by scanning all predecessors `j < i` with `j + nums[j] >= i` takes $O(n^2)$ time and $O(n)$ space. Similarly, traversing the implicit jump graph via breadth-first or depth-first search inspects up to $O(n^2)$ edges. Both baselines waste work because they track reachability for every index individually rather than exploiting the interval geometry of jumps.

The greedy simplification observes that the algorithm does not need to record *how* an index is reached, only how far the set of reachable indices can extend. Because any jump from a reachable index $j$ can land at *any* integer position in the closed interval $[j, j + \text{nums}[j]]$, the reachable set never contains gaps: if index $i$ is reachable via a jump from some $j < i$, every index between $j$ and $i$ is also reachable from $j$. By induction, the reachable set is always a contiguous prefix `[0, maxReach]`, where `maxReach` denotes the furthest index reachable from any position scanned so far. This invariant collapses the $n$-element reachability table into a single scalar variable updated in one forward scan:

- initialize `maxReach = 0`;
- for each index `i <= maxReach` (visiting only reachable positions), update `maxReach = max(maxReach, i + nums[i])`;
- as soon as `maxReach >= n - 1`, return `true`.

If the loop terminates because `i` exceeds `maxReach` before reaching `n - 1`, the frontier has stalled and no further index is reachable; return `false`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because each jump covers a contiguous interval $[j, j + \text{nums}[j]]$, the reachable set is always a gap-free prefix $[0, \text{maxReach}]$. By a staying-ahead invariant, after processing indices $0 \dots i$, `maxReach` equals the maximum index reachable from any position in $[0, i]$, so the greedy frontier reaches $n - 1$ if and only if a valid path exists.

</div>

The state-progression table below traces the stalled trap case `nums = [3, 2, 1, 0, 4]` (where $n - 1 = 4$):

| Index `i` | `i <= maxReach`? | `nums[i]` | Candidate `i + nums[i]` | Updated `maxReach` | Frontier Status |
| --- | --- | --- | --- | --- | --- |
| 0 | Yes ($0 \le 0$) | 3 | 3 | 3 | Below target 4 |
| 1 | Yes ($1 \le 3$) | 2 | 3 | 3 | Below target 4 |
| 2 | Yes ($2 \le 3$) | 1 | 3 | 3 | Below target 4 |
| 3 | Yes ($3 \le 3$) | 0 | 3 | 3 | Stalled at zero barrier |
| 4 | No ($4 > 3$) | 4 | not evaluated | 3 | Loop exits; return `false` |

<div class="callout warn">
<span class="label">Watch out</span>

Omitting the `i <= maxReach` guard allows the loop to step past a zero barrier and extend `maxReach` from an unreachable index, producing false positives on inputs such as `[3, 2, 1, 0, 4]`. Also verify the single-element edge case `nums = [0]`: index `0` already satisfies `maxReach >= n - 1` (`0 >= 0`), so the algorithm must return `true`.

</div>

**The staying-ahead argument** (from the [pattern primer](pattern-primer.md)): after scanning indices `0..i`, `maxReach` equals the maximum index reachable from any position in `[0, i]`. No alternative strategy can maintain a larger reachable frontier after processing index `i`. Consequently, if the greedy frontier stalls before `n - 1`, every valid path stalls as well; if any path reaches `n - 1`, the greedy frontier reaches `n - 1`.

## Approach 1: Dynamic Programming ($O(n^2)$)

Evaluating `reachable[i] = any reachable j < i with j + nums[j] >= i` is correct, but its quadratic time complexity performs redundant work by checking every predecessor individually.

## Approach 2: Frontier Tracking (Optimal)

```kotlin
class JumpGame {
    /**
     * @param nums nums[i] = max jump length from index i
     * @return     true iff index n-1 is reachable from index 0
     */
    fun canJump(nums: IntArray): Boolean {
        var maxIndex = 0
        var i = 0

        while (i <= maxIndex) {                      // only visit reachable positions
            maxIndex = maxOf(maxIndex, i + nums[i])  // extend the frontier

            if (maxIndex >= nums.size - 1) {
                return true
            }
            i++
        }
        return false                                 // frontier stuck: unreachable
    }
}
```

```java
public class JumpGame {
    /**
     * @param nums nums[i] = max jump length from index i
     * @return     true iff index n-1 is reachable from index 0
     */
    public boolean canJump(int[] nums) {
        int maxReach = 0;

        for (int i = 0; i <= maxReach && i < nums.length; i++) {
            maxReach = Math.max(maxReach, i + nums[i]);
            if (maxReach >= nums.length - 1) return true;
        }

        return false;
    }
}
```

```cpp
#include <vector>

class JumpGame {
public:
    /**
     * @param nums nums[i] = max jump length from index i
     * @return     true iff index n-1 is reachable from index 0
     */
    bool canJump(std::vector<int>& nums) {
        int maxReach = 0;

        for (int i = 0; i <= maxReach && i < (int)nums.size(); i++) {
            maxReach = std::max(maxReach, i + nums[i]);
            if (maxReach >= (int)nums.size() - 1) return true;
        }

        return false;
    }
};
```

```python
def can_jump(nums: list[int]) -> bool:
    """
    @param nums: nums[i] = max jump length from index i
    @return:     true iff index n-1 is reachable from index 0
    """
    max_reach = 0

    for i, jump in enumerate(nums):
        if i > max_reach:            # index i is unreachable
            return False
        max_reach = max(max_reach, i + jump)
        if max_reach >= len(nums) - 1:
            return True

    return True
```

```rust
impl Solution {
    /// @param nums nums[i] = max jump length from index i
    /// @return     true iff index n-1 is reachable from index 0
    pub fn can_jump(nums: Vec<i32>) -> bool {
        let mut max_reach = 0usize;

        for (i, &jump) in nums.iter().enumerate() {
            if i > max_reach {
                return false;
            }
            max_reach = max_reach.max(i + jump as usize);
            if max_reach >= nums.len() - 1 {
                return true;
            }
        }

        true
    }
}
```

## Dry Run

**Input:** `nums = [2, 3, 1, 1, 4]`.

```
maxReach = 0
i = 0: i <= 0.  maxReach = max(0, 0 + 2) = 2.  2 >= 4? no.
i = 1: i <= 2.  maxReach = max(2, 1 + 3) = 4.  4 >= 4? yes -> return true
```

**Failing case:** `nums = [3, 2, 1, 0, 4]`.

```
maxReach = 0
i = 0: maxReach = max(0, 0 + 3) = 3.  3 >= 4? no.
i = 1: maxReach = max(3, 1 + 2) = 3.
i = 2: maxReach = max(3, 2 + 1) = 3.
i = 3: maxReach = max(3, 3 + 0) = 3.  3 >= 4? no.
i = 4: i > maxReach (4 > 3) -> loop condition i <= maxIndex fails -> return false
```

In the second trace, `maxReach` stalls at `3`: every index in `[0, 3]` extends no further than `3`, leaving index `4` permanently outside the reachable frontier.

## Complexity

**Time.** Single linear pass over the $n$ elements of `nums`:

$$
T(n) = O(n)
$$

**Space.** One scalar variable:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Jump Game II** ([11.2](jump-game-ii.md)): extends this frontier with a layer counter to compute the minimum number of jumps.
- **Jump Game III**: permits jumps in both directions (`i ± nums[i]`). Reachable positions are no longer guaranteed to form a contiguous prefix, so the greedy frontier invariant breaks and breadth-first search over the implicit graph is required.
- **Frog Jump** ([`src/main/kotlin/dynamic_programming/FrogJumpTopDown.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/FrogJumpTopDown.kt)): jump lengths depend on the previous step size rather than an upper bound, requiring dynamic programming over `(position, step)` states.
- **Interview follow-up:** "Why is the reachable set always a contiguous prefix `[0, maxReach]` rather than a scattered subset?" Each jump from $j$ can land on any index up to $j + \text{nums}[j]$, so reaching index $i$ implies that all indices in $[0, i]$ are also reachable. Because no gaps can form, one scalar suffices, reducing the complexity from $O(n^2)$ to $O(n)$.
