# 11.31 Minimum Time To Make Rope Colorful

> **Source**: [`src/main/kotlin/greedy/MinimumTimeToMakeRopeColorful.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MinimumTimeToMakeRopeColorful.kt)
> **Pattern**: run-max pruning · **Core page**

## The Problem

Given a string `colors` representing a sequence of balloons and an integer array `neededTime` where `neededTime[i]` is the time required to remove the $i$-th balloon, determine the minimum total removal time such that no two adjacent balloons share the same color.

- Constraints: $1 \le n \le 10^5$.

## Examples

```
Example 1:
Input:  colors = "abaac", neededTime = [1, 2, 3, 4, 5]
Output: 3
Explanation:
  Only indices 2 and 3 form an adjacent same-color pair ('a', 'a') with removal times 3 and 4.
  Removing the cheaper balloon at index 2 (cost 3) leaves "abac" with no adjacent duplicates.
  Total minimum time = 3.

Example 2:
Input:  colors = "aabaa", neededTime = [1, 2, 3, 4, 1]
Output: 2
Explanation:
  - First run "aa" (indices 0..1, times [1, 2]): remove index 0 at cost 1 (keep cost 2).
  - Second run "aa" (indices 3..4, times [4, 1]): remove index 4 at cost 1 (keep cost 4).
  The remaining rope "aba" has no adjacent same-color balloons; total time = 1 + 1 = 2.
```

<figure>
<img src="../figures/ch11_minimum_time_to_make_rope_colorful.svg" alt="Minimum Time To Make Rope Colorful diagram"/>
</figure>

## Intuition: Keep the Most Expensive Balloon in Each Same-Color Run

Consider the example `colors = "abaac"` with removal costs `neededTime = [1, 2, 3, 4, 5]`. Reading left to right, the only adjacent balloons that share a color are the two `'a'` balloons at indices `2` and `3`, with costs `3` and `4`. One of them must be removed; removing the cheaper balloon (cost `3`) and keeping the costlier one (cost `4`) resolves the conflict at minimum total cost `3`. On a longer run of identical colors, such as three `'a'` balloons with costs `[5, 3, 4]`, two balloons must be removed so that one survives; keeping the most expensive balloon (`5`) and paying for the remaining two (`3 + 4 = 7`) is optimal.

Let $n$ denote the number of balloons (`colors.length`). A general dynamic programming formulation that tracks the color of the last retained balloon across all 26 lowercase letters uses $O(26n)$ time and $O(n)$ space. That state space is unnecessary because color conflicts arise exclusively within maximal contiguous runs of identical characters; balloons in distinct runs never interfere with one another.

Decompose `colors` into maximal contiguous runs of identical colors. For any such run $R$ containing $k$ balloons indexed by $j \in R$, adjacent balloons cannot share a color, so exactly $k - 1$ balloons must be removed and exactly $1$ balloon must survive. Minimizing the removal cost $\text{cost}(R)$ of run $R$ is therefore equivalent to retaining the balloon with the maximum `neededTime[j]` in $R$ and paying the sum of the remaining $k - 1$ costs:

$$\text{cost}(R) = \sum_{j \in R} \text{neededTime}[j] - \max_{j \in R} \text{neededTime}[j]$$

In the algorithm, this formula translates directly into a single left-to-right scan: whenever `colors[i] == colors[i - 1]`, the smaller of the two adjacent costs is added to `minTime` (`minOf(neededTime[i], neededTime[i - 1])`) and the surviving maximum cost is written forward into `neededTime[i]` (`maxOf(neededTime[i], neededTime[i - 1])`). Across a run of length $k$, this pairwise elimination discards every non-maximum balloon one at a time while keeping the running maximum available for the next comparison.

Tracing `colors = "abaaac"` with `neededTime = [1, 2, 5, 3, 4, 2]` demonstrates why carrying the survivor's cost forward matters on a run of length $3$:

| Index `i` | `colors[i - 1..i]` | Same color? | Pair `(neededTime[i - 1], neededTime[i])` | Added cost | Updated `neededTime[i]` | Running `minTime` |
| --- | --- | --- | --- | --- | --- | --- |
| `1` | `'a'`, `'b'` | No | `(1, 2)` | `0` | `2` | `0` |
| `2` | `'b'`, `'a'` | No | `(2, 5)` | `0` | `5` | `0` |
| `3` | `'a'`, `'a'` | Yes | `(5, 3)` | `min(3, 5) = 3` | `max(3, 5) = 5` | `3` |
| `4` | `'a'`, `'a'` | Yes | `(5, 4)` | `min(4, 5) = 4` | `max(4, 5) = 5` | `7` |
| `5` | `'a'`, `'c'` | No | `(5, 2)` | `0` | `2` | `7` |

<div class="callout keyidea">
<span class="label">Key idea</span>

Every maximal contiguous run $R$ of identical colors must be reduced to a single surviving balloon. Retaining the maximum-cost balloon in each run achieves the strict lower bound $\sum_{j \in R} \text{neededTime}[j] - \max_{j \in R} \text{neededTime}[j]$, which a left-to-right scan computes in $O(n)$ time by removing `min` and propagating `max` forward at every matching adjacent pair.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Omitting the in-place update `neededTime[i] = maxOf(neededTime[i], neededTime[i - 1])` produces wrong answers on runs of length $3$ or more. In the run `[5, 3, 4]`, failing to overwrite `3` with `5` causes the next step to compare `3` against `4` (removing the already-deleted balloon `3` a second time) instead of comparing the surviving balloon `5` against `4`.

</div>

```kotlin
var minTime = 0

for (i in 1 until neededTime.size) {
    if (colors[i] == colors[i - 1]) {
        minTime += minOf(neededTime[i], neededTime[i - 1])
        neededTime[i] = maxOf(neededTime[i], neededTime[i - 1])
    }
}
return minTime
```

**Why carry the maximum forward?** The surviving balloon in any contiguous run of identical colors is the one with the largest removal cost. Writing that maximum cost into `neededTime[i]` ensures that the next comparison within the same run evaluates against the current surviving balloon rather than one already removed.

## Approach 1: Run-Max Pruning (Optimal)

```kotlin
class MinimumTimeToMakeRopeColorful {
    /**
     * @param colors      balloon colors
     * @param neededTime  removal times
     * @return            min total removal time
     */
    fun minCost(colors: String, neededTime: IntArray): Int {
        var minTime = 0

        for (i in 1 until neededTime.size) {
            if (colors[i] == colors[i - 1]) {
                minTime += minOf(neededTime[i], neededTime[i - 1])
                neededTime[i] = maxOf(neededTime[i], neededTime[i - 1])
            }
        }
        return minTime
    }
}
```

```java
public class MinimumTimeToMakeRopeColorful {
    /**
     * @param colors      balloon colors
     * @param neededTime  removal times
     * @return            min total removal time
     */
    public int minCost(String colors, int[] neededTime) {
        int total = 0;

        for (int i = 1; i < neededTime.length; i++) {
            if (colors.charAt(i) == colors.charAt(i - 1)) {
                total += Math.min(neededTime[i], neededTime[i - 1]);
                neededTime[i] = Math.max(neededTime[i], neededTime[i - 1]);
            }
        }

        return total;
    }
}
```

```cpp
#include <string>
#include <vector>
#include <algorithm>

class MinimumTimeToMakeRopeColorful {
public:
    /**
     * @param colors      balloon colors
     * @param neededTime  removal times
     * @return            min total removal time
     */
    int minCost(std::string colors, std::vector<int>& neededTime) {
        int total = 0;

        for (int i = 1; i < (int)neededTime.size(); i++) {
            if (colors[i] == colors[i - 1]) {
                total += std::min(neededTime[i], neededTime[i - 1]);
                neededTime[i] = std::max(neededTime[i], neededTime[i - 1]);
            }
        }

        return total;
    }
};
```

```python
def min_cost(colors: str, needed_time: list[int]) -> int:
    """
    @param colors:      balloon colors
    @param needed_time: removal times
    @return:            min total removal time
    """
    total = 0

    for i in range(1, len(needed_time)):
        if colors[i] == colors[i - 1]:
            total += min(needed_time[i], needed_time[i - 1])
            needed_time[i] = max(needed_time[i], needed_time[i - 1])

    return total
```

```rust
impl Solution {
    /// @param colors      balloon colors
    /// @param needed_time removal times
    /// @return            min total removal time
    pub fn min_cost(colors: String, mut needed_time: Vec<i32>) -> i32 {
        let bytes = colors.as_bytes();
        let mut total = 0;

        for i in 1..needed_time.len() {
            if bytes[i] == bytes[i - 1] {
                total += needed_time[i].min(needed_time[i - 1]);
                needed_time[i] = needed_time[i].max(needed_time[i - 1]);
            }
        }

        total
    }
}
```

## Mechanism Analysis

```kotlin
var minTime = 0
for (i in 1 until neededTime.size) {
    if (colors[i] == colors[i - 1]) {
        minTime += minOf(neededTime[i], neededTime[i - 1])
        neededTime[i] = maxOf(neededTime[i], neededTime[i - 1])
    }
}
return minTime
```

Partition the sequence of balloons into maximal contiguous runs of identical colors. Because adjacent balloons must differ in color, every run of length $k$ requires removing exactly $k - 1$ balloons and retaining exactly one. Minimizing the removal cost within each run therefore reduces to retaining the balloon with the maximum removal time and deleting the remaining $k - 1$ balloons.

- **`colors[i] == colors[i - 1]` detects membership in an active run.** Adjacent elements with distinct colors introduce no conflict and require no action.
- **`minTime += minOf(neededTime[i], neededTime[i - 1])` removes the cheaper element of the conflicting pair.** Because two adjacent balloons of the same color cannot both remain, discarding the smaller cost is locally optimal; scanning left to right accumulates the cost of every non-surviving element in the run.
- **`neededTime[i] = maxOf(...)` propagates the surviving cost forward.** After removing the cheaper balloon, the more expensive one remains adjacent to index `i + 1` if the run continues. Storing the running maximum in `neededTime[i]` preserves the survivor's cost in place without auxiliary memory.
- **Optimality:** In a run of $k$ identical balloons, exactly $k - 1$ removals are mandatory. Removing every balloon except the single maximum-cost element incurs cost $\text{sum} - \max$, which is the strict lower bound for that run.

Tracing `colors = "abaac"` with `neededTime = [1, 2, 3, 4, 5]`: only the run `a, a` at indices 2 to 3 conflicts, paying `min(4, 3) = 3` and retaining cost `4`, yielding a total cost of `3`.

## Dry Run

**Input:** `colors = "abaac", neededTime = [1,2,3,4,5]`.

```
i=1: b != a.  i=2: a != b.  i=3: a == a: total += min(4,3)=3; needed[3]=4.
i=4: c != a.
Output: 3
```

## Complexity

Let $n$ be the number of balloons (`colors.length`).

**Time.** One linear pass checks each adjacent pair once in constant time:

$$
T(n) = O(n)
$$

**Space.** Updating `neededTime` in place uses only scalar accumulators:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why retain the maximum?" Each contiguous run requires exactly one surviving balloon. Minimizing removal cost means removing all elements except the most expensive one, and propagating the maximum in place tracks that survivor without extra state.
