# 2.8 Frog Jump

> **Source:** [`src/main/kotlin/dynamic_programming/FrogJump.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/FrogJump.kt) · [`FrogJumpTopDown.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/FrogJumpTopDown.kt)
> **Pattern:** set-valued DP state · **Gym page**

## The Problem

A frog attempts to cross a river by jumping across stones. The array `stones` gives the positions of the stones in strictly increasing order, starting at position 0. The frog begins on stone 0 and must reach the last stone.

If the frog's previous jump covered `k` units, its next jump must cover `k - 1`, `k`, or `k + 1` units, subject to the requirement that every jump distance is strictly positive (`step > 0`). The initial jump from stone 0 is constrained to be exactly 1 unit. Determine whether the frog can reach the final stone.

- Constraints: $2 \le n \le 2000$, with stone positions up to $2^{31} - 1$.

## Examples

```
Input:  stones = [0, 1, 3, 5, 6, 8, 12, 17]
Output: true
Explanation: 0 -> 1 (k=1), 1 -> 3 (k=2), 3 -> 5 (k=2), 5 -> 8 (k=3), 8 -> 12 (k=4), 12 -> 17 (k=5)

Input:  stones = [0, 1, 2, 3, 4, 8, 9, 11]
Output: false
Explanation: from position 4, the reachable jump sizes are k-1, k, and k+1 of each arrival jump;
             none of them can bridge the gap to position 8.
```

<figure>
<img src="../figures/ch02_frog_jump.svg" alt="Frog Jump diagram"/>
</figure>

## Intuition: Encoding Reachable Arrival Jumps

Consider the frog arriving at stone `6` in `stones = [0, 1, 3, 5, 6, 8, 12, 17]`. Two distinct paths reach stone `6`: jumping `3` units from stone `3` (`0 -> 1 -> 3 -> 6`), or jumping `1` unit from stone `5` (`0 -> 1 -> 3 -> 5 -> 6`). From that same stone, the two arrivals unlock different future reaches: arriving with jump length `3` permits next jumps of `{2, 3, 4}` (reaching up to coordinate `10`), whereas arriving with jump length `1` permits only `{1, 2}` (reaching at most `8`). On `stones = [0, 1, 2, 3, 4, 8, 9, 11]`, every path into stone `4` arrives with jump length at most `2`, so the longest legal next jump is `3` (reaching at most `7`), making the gap to stone `8` impossible to clear. Knowing *where* the frog stands is insufficient without knowing *how far* it jumped to get there.

An exhaustive depth-first search over valid jumps branches up to three ways (`k - 1`, `k`, `k + 1`) at every stone, exploring up to $O(3^n)$ paths in the worst case for $n$ stones when dense stone clusters allow many distinct jump sequences to converge on the same stone. Local greedy heuristics also fail: always taking the longest available jump (`k + 1`) can accelerate past a required intermediate stone or land at a position with a velocity $k$ so large that even $k - 1$ overshoots all subsequent stones. Conversely, always taking the shortest jump can fail to build enough momentum to clear a wider gap later in the river.

The central difficulty is that a stone's position alone does not satisfy the Markov property for future transitions: the allowable next jumps depend on the **size `k` of the jump that landed on that stone**. A single boolean array recording whether stone `p` is reachable would be insufficient, because multiple paths can reach the same stone with different arrival jump lengths, and those distinct `k` values unlock different subsequent stones. Letting $p$ denote the integer coordinate of the current stone and $k$ denote the length of the jump that landed on $p$, the minimal sufficient dynamic programming state is the ordered pair:

$$
\text{state} = (\text{stone position } p, \text{last jump } k)
$$

In the algorithm, each reachable pair $(p, k)$ acts as a node in the state graph that probes at most three candidate next stone coordinates, $p + k - 1$, $p + k$, and $p + k + 1$, whenever the candidate step is positive.

<div class="callout keyidea">
<span class="label">Key idea</span>

Let $n$ be the total number of stones in `stones`. Starting from jump size $k = 0$ at stone $0$, the frog can increase its jump length by at most $1$ per stone visited. After traversing at most $i$ stones ($0 \le i < n$), every reachable jump size satisfies $k \le i < n$. Because each of the $n$ stones can accumulate at most $O(n)$ distinct arrival jump sizes $k$, the entire reachable state space contains at most $O(n^2)$ pairs $(p, k)$.


</div>

Two canonical encodings represent this state space, and the repository provides both.

In the **bottom-up formulation (`FrogJump.kt`)**, `stoneMap[p]` stores the set of jump lengths `k` with which the frog can arrive at position `p`. Processing stones in strictly ascending order guarantees topological order: because every valid jump has `step > 0`, a transition from stone `p` lands strictly to the right at `p + step > p`, so `stoneMap[p]` is completely finalized before stone `p` is expanded:

```
for each stone p, for each k in stoneMap[p]:
    for step in {k - 1, k, k + 1} (step > 0):
        if p + step is a stone:
            add step to stoneMap[p + step]
```

Because each map entry is a set, the collection of all `(p, k)` pairs across `stoneMap` represents the reachable state space explicitly. Each reachable pair is expanded once and probes at most three candidate destinations in $O(1)$ expected hash-map time, yielding $O(n^2)$ total state transitions.

In the **top-down formulation (`FrogJumpTopDown.kt`)**, `solve(pos, k)` returns a boolean indicating whether the last stone is reachable from position `pos` after an arrival jump of size `k`, with results memoized over `(pos, k)` pairs. Both encodings traverse the same state graph; the top-down version explores only states reachable from `(0, 0)` on demand.

For `stones = [0, 1, 3, 5, 6, 8, 12, 17]`, the bottom-up `stoneMap` sets evolve across stones as follows:

| Current Stone `p` | Arrival Set `stoneMap[p]` | Positive Candidate Steps | Landings Recorded |
| :---: | :---: | :--- | :--- |
| `0` | `{0}` | `1` | `stoneMap[1] += 1` |
| `1` | `{1}` | `1, 2` | `stoneMap[3] += 2` |
| `3` | `{2}` | `1, 2, 3` | `stoneMap[5] += 2`, `stoneMap[6] += 3` |
| `5` | `{2}` | `1, 2, 3` | `stoneMap[6] += 1`, `stoneMap[8] += 3` |
| `6` | `{1, 3}` | from `1`: `1, 2`; from `3`: `2, 3, 4` | `stoneMap[8] += 2` |
| `8` | `{2, 3}` | from `2`: `1, 2, 3`; from `3`: `2, 3, 4` | `stoneMap[12] += 4` |
| `12` | `{4}` | `3, 4, 5` | `stoneMap[17] += 5` |
| `17` | `{5}` | Target reached | Non-empty set returns `true` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Every candidate transition must enforce `step > 0`. When $k = 1$, the lower neighbor $k - 1 = 0$ would jump back onto the current stone `p + 0 = p`, triggering infinite recursion in top-down search or concurrent set modification during bottom-up iteration. Additionally, because stone coordinates can reach $2^{31} - 1$, indexing a dense array by coordinate is infeasible; a hash map or hash set keyed by stone coordinate is required for $O(1)$ membership probes.


</div>

## Approach 1: Bottom-Up Propagation with Reachable-Jump Sets (Repository Version 1)

```kotlin
/**
 * @param stones the positions of the stones, strictly increasing, starting at 0
 * @return       true iff the frog can reach the last stone under the k-1/k/k+1 rule
 */
fun canCross(stones: IntArray): Boolean {
    // The very first jump is fixed: 0 -> 1.
    if (stones[1] != 1) return false

    // Map: stone position -> set of jump sizes 'k' that can land on this stone.
    val stoneMap = mutableMapOf<Int, MutableSet<Int>>()
    stones.forEach { stone -> stoneMap[stone] = mutableSetOf() }
    stoneMap[0]?.add(0)   // the "jump" that arrives at the start

    for (stone in stones) {
        for (k in stoneMap[stone]!!) {
            for (step in k - 1..k + 1) {
                if (step > 0) {
                    val nextStone = stone + step
                    if (stoneMap.containsKey(nextStone)) {   // O(1) stone lookup
                        stoneMap[nextStone]?.add(step)
                    }
                }
            }
        }
    }
    return stoneMap[stones.last()]?.isNotEmpty() ?: false
}
```

## Approach 2: Top-Down Memoized Recursion (Repository Version 2)

```kotlin
/**
 * @param stones the positions of the stones, strictly increasing, starting at 0
 * @return       true iff the frog can reach the last stone under the k-1/k/k+1 rule
 */
fun canCross(stones: IntArray): Boolean {
    val stoneSet = stones.toSet()               // O(1) membership tests
    val cache = mutableMapOf<Pair<Int, Int>, Boolean>()

    /**
     * @param pos the current stone position
     * @param k   the size of the last jump used to reach pos
     * @return    true iff the last stone is reachable from (pos, k)
     */
    fun isValidJump(pos: Int, nextJump: Int) = nextJump > 0 && (pos + nextJump) in stoneSet

    fun solve(pos: Int, k: Int): Boolean =
        cache.getOrPut(Pair(pos, k)) {
            pos == stones.last() || (k - 1..k + 1).any { nextJump ->
                isValidJump(pos, nextJump) && solve(pos + nextJump, nextJump)
            }
        }

    return solve(0, 0)
}
```

```java
import java.util.*;

public class FrogJump {
    /**
     * @param stones the positions of the stones, strictly increasing, starting at 0
     * @return       true iff the frog can reach the last stone under the k-1/k/k+1 rule
     */
    public boolean canCross(int[] stones) {
        Map<Integer, Set<Integer>> stoneMap = new HashMap<>();

        for (int s : stones) stoneMap.put(s, new HashSet<>());
        stoneMap.get(0).add(0);                        // "arrival" jump at the start

        for (int stone : stones) {
            for (int k : stoneMap.get(stone)) {
                for (int step = k - 1; step <= k + 1; step++) {
                    if (step > 0 && stoneMap.containsKey(stone + step)) {
                        stoneMap.get(stone + step).add(step);
                    }
                }
            }
        }

        return !stoneMap.get(stones[stones.length - 1]).isEmpty();
    }
}
```

```cpp
#include <vector>
#include <unordered_map>
#include <unordered_set>

class FrogJump {
public:
    /**
     * @param stones the positions of the stones, strictly increasing, starting at 0
     * @return       true iff the frog can reach the last stone under the k-1/k/k+1 rule
     */
    bool canCross(const std::vector<int>& stones) {
        std::unordered_map<int, std::unordered_set<int>> stoneMap;

        for (int s : stones) stoneMap[s];
        stoneMap[0].insert(0);

        for (int stone : stones) {
            for (int k : stoneMap[stone]) {
                for (int step = k - 1; step <= k + 1; step++) {
                    if (step > 0 && stoneMap.count(stone + step)) {
                        stoneMap[stone + step].insert(step);
                    }
                }
            }
        }

        return !stoneMap[stones.back()].empty();
    }
};
```

```python
def can_cross(stones: list[int]) -> bool:
    """
    @param stones: the positions of the stones, strictly increasing, starting at 0
    @return:       True iff the frog can reach the last stone under the k-1/k/k+1 rule
    """
    stone_map: dict[int, set[int]] = {s: set() for s in stones}
    stone_map[0].add(0)                        # "arrival" jump at the start

    for stone in stones:
        for k in list(stone_map[stone]):
            for step in (k - 1, k, k + 1):
                if step > 0 and (stone + step) in stone_map:
                    stone_map[stone + step].add(step)

    return bool(stone_map[stones[-1]])
```

```rust
use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param stones the positions of the stones, strictly increasing, starting at 0
    /// @return       true iff the frog can reach the last stone under the k-1/k/k+1 rule
    pub fn can_cross(stones: Vec<i32>) -> bool {
        let mut stone_map: HashMap<i32, HashSet<i32>> =
            stones.iter().map(|&s| (s, HashSet::new())).collect();
        if let Some(start) = stone_map.get_mut(&0) {
            start.insert(0);
        }

        for &stone in &stones {
            let jumps: Vec<i32> = stone_map[&stone].iter().map(|&x| x).collect();

            for k in jumps {
                for step in (k - 1).max(1)..=(k + 1) {
                    if let Some(next_jumps) = stone_map.get_mut(&(stone + step)) {
                        next_jumps.insert(step);
                    }
                }
            }
        }

        stones
            .last()
            .is_some_and(|last| !stone_map[last].is_empty())
    }
}
```

### 1. `FrogJumpTopDown.kt`: Expressing the Recurrence with `getOrPut` and `any`

While the bottom-up implementation tabulates reachable jump sets per stone, `FrogJumpTopDown.kt` expresses the same state space as a concise memoized recurrence:

```kotlin
class FrogJumpTopDown {
    data class State(val pos: Int, val k: Int)

    fun canCross(stones: IntArray): Boolean {
        val stoneSet = stones.toSet()
        val cache = mutableMapOf<State, Boolean>()

        fun isValidJump(pos: Int, nextJump: Int) =
            nextJump > 0 && (pos + nextJump) in stoneSet

        fun solve(pos: Int, k: Int): Boolean =
            cache.getOrPut(State(pos, k)) {
                pos == stones.last() || (k - 1..k + 1).any { nextJump ->
                    isValidJump(pos, nextJump) && solve(pos + nextJump, nextJump)
                }
            }

        return solve(0, 0)
    }
}
```

Several structural choices keep this top-down implementation concise and readable. First, `(k - 1..k + 1).any { ... }` encodes the three candidate jump lengths as a range expression rather than an explicit loop, and `any` short-circuits as soon as one valid path reaches the destination. Second, `isValidJump` encapsulates both positivity (`nextJump > 0`) and stone-set membership (`(pos + nextJump) in stoneSet`), eliminating explicit index-bounds arithmetic. Third, `pos == stones.last()` integrates the termination condition directly into the boolean disjunction of the recurrence. Finally, `data class State(val pos: Int, val k: Int)` provides structural equality and hashing for the memoization table, following the same value-object pattern used in [17.4](../ch17-advanced-graphs/travelling-salesman-held-karp.md). Together, these idioms replace the nested outer-stone and inner-jump loops of the iterative formulation with the recurrence itself.

## Dry Run

**Input:** `stones = [0, 1, 3, 5, 6, 8, 12, 17]`. Bottom-up propagation:

```
init:       stoneMap[0] = {0}
stone 0:    k=0 -> step 1 -> land on 1             => stoneMap[1] = {1}
stone 1:    k=1 -> steps 1, 2 -> land on 3         => stoneMap[3] = {2}
stone 3:    k=2 -> steps 1, 2, 3 -> land on 5, 6   => stoneMap[5] = {2}, stoneMap[6] = {3}
stone 5:    k=2 -> steps 1, 2, 3 -> land on 6, 8   => stoneMap[6] = {3, 1}, stoneMap[8] = {3}
stone 6:    k=3 -> steps 2, 3, 4 -> land on 8      => stoneMap[8] = {3, 2}
            k=1 -> steps 1, 2 -> land on 8         => stoneMap[8] = {3, 2} (unchanged)
stone 8:    k=3 -> steps 2, 3, 4 -> land on 12     => stoneMap[12] = {4}
            k=2 -> steps 1, 2, 3 -> no stones
stone 12:   k=4 -> steps 3, 4, 5 -> land on 17     => stoneMap[17] = {5}
stone 17:   stoneMap[17] = {5} is non-empty -> true
```

Tracing backwards from stone 17 reveals a valid crossing: $0 \to 1$ ($k=1$), $1 \to 3$ ($k=2$), $3 \to 5$ ($k=2$), $5 \to 8$ ($k=3$), $8 \to 12$ ($k=4$), and $12 \to 17$ ($k=5$). Stone 6 receives two distinct arrival jumps, $\{1, 3\}$, demonstrating why a set is required: retaining $k = 3$ at stone 8 is what makes the subsequent jump of length 4 from stone 8 to stone 12 possible.

Because stone positions are sparse and can span up to $2^{31} - 1$, $O(1)$ hash-table membership testing via `stoneMap.containsKey` is essential. Without a hash map or binary search, verifying whether a stone exists at `p + step` would incur $O(n)$ work per probe, inflating the overall runtime to $O(n^3)$.

## Complexity

**Time.** Let $n$ be the number of stones in `stones` and $T(n)$ be the total runtime. Each of the $n$ stones can accumulate at most $O(n)$ distinct arrival jump sizes, and each `(stone, jump)` pair generates at most three candidate probes:

$$
T(n) = O(n^2) \quad \text{(each reachable (stone, jump) pair is processed once)}
$$

Because every reachable pair $(p, k)$ is expanded once and performs at most three $O(1)$ expected-time hash-map lookups, total work scales quadratically with the number of stones.

**Space.** In the worst case, storing one set of up to $O(n)$ jump lengths per stone across all $n$ stones requires $O(n^2)$ auxiliary memory.

## Variants and Follow-Ups

- **House Robber and classic jump games:** Problems without jump-size memory reduce to one-dimensional dynamic programming or greedy scans. The dependence on the previous jump length is what elevates Frog Jump to a two-dimensional state space.
- **Insufficiency of a boolean `reachable[]` array:** A boolean array records only whether a stone can be reached, discarding *how* the frog arrived. Because the permitted next jumps depend on the arrival jump size $k$, two paths arriving at the same stone with different values of $k$ induce distinct reachable subtrees. The set of arrival jump lengths is therefore the minimal sufficient state per stone.
- **Necessity of memoization in the top-down formulation:** Without memoization, `solve(pos, k)` branches up to three ways at every step and repeatedly recomputes overlapping `(pos, k)` subproblems along different paths, degrading to exponential time. Caching `(pos, k)` outcomes bounds the number of unique recursive evaluations to $O(n^2)$.
