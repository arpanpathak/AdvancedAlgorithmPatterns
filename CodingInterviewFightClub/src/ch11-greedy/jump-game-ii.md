# 11.2 Jump Game II

> **Source:** [`src/main/kotlin/greedy/JumpGame_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/JumpGame_II.kt)
> **Pattern:** frontier and jump count · **Core page**

## The Problem

Given an array `nums` of non-negative integers where `nums[i]` denotes the maximum jump length from index `i`, starting at index `0`, return the **minimum number of jumps** required to reach the last index (`n - 1`). It is guaranteed that the last index is reachable.

- Constraints: $1 \le n \le 10^4$; $0 \le nums[i] \le 1000$.

## Examples

```
Example 1:
Input:  nums = [2, 3, 1, 1, 4]
Output: 2
Explanation:
  From index 0 (max jump 2), jump 1 step to index 1.
  From index 1 (max jump 3), jump 3 steps directly to index 4 (the last index).
  Total jumps = 2, which is the minimum possible.

Example 2:
Input:  nums = [2, 3, 0, 1, 4]
Output: 2
Explanation:
  From index 0 (max jump 2), jumping to index 2 lands on nums[2] = 0 and stalls,
  whereas jumping 1 step to index 1 (max jump 3) allows reaching index 4 in 1 more jump.
  Total minimum jumps = 2.
```

<figure>
<img src="../figures/ch11_jump_game_ii.svg" alt="Jump Game II diagram"/>
</figure>

## Intuition: Jumps as Layers of the Reachable Frontier

Picture `nums = [2, 3, 1, 1, 4]` as a row of stepping stones. Starting at index `0` with `nums[0] = 2`, the first jump can land anywhere in the range `[1, 2]`. Rather than choosing between index `1` and index `2` up front, the algorithm scans the entire landing zone of jump 1: index `1` (`nums[1] = 3`) reaches `1 + 3 = 4`, and index `2` (`nums[2] = 1`) reaches `2 + 1 = 3`. The best reach from that zone is `4`, so jump 2 covers `[3, 4]` and reaches the last index in `2` jumps.

For an array of length $n$, a dynamic programming baseline computes `dp[i] = 1 + min_{j < i, j + nums[j] >= i} dp[j]` in $O(n^2)$ time and $O(n)$ space, while explicit breadth-first search over the implicit jump graph materializes and inspects up to $O(n^2)$ directed edges. Both baselines repeat work because shortest-path distances in the jump graph are monotonically non-decreasing across indices, partitioning the array into contiguous BFS layers.

While [11.1](jump-game.md) determines reachability using a single frontier variable, minimizing the jump count exposes the **layer structure** of that frontier. Let $k \ge 0$ be the number of jumps taken, and define $L_k$ as the rightmost index reachable in at most $k$ jumps, where $i$ ranges over all indices in the prefix $[0, L_k]$:

$$
L_0 = 0, \qquad L_{k + 1} = \max_{0 \le i \le L_k} \bigl(i + \text{nums}[i]\bigr)
$$

Physically, this recurrence says that every index in the half-open interval $(L_{k - 1}, L_k]$ has exact shortest-path distance $k$, and scanning those indices reveals the boundary $L_{k + 1}$ of the next layer. In code, this replicates breadth-first search using the level-fencing technique from [5.2](../ch05-trees/binary-tree-level-order-traversal.md) without a queue: `currentEnd` stores the current fence $L_k$ (reachable within `jumps` jumps), and `farthest` accumulates the next fence $L_{k + 1}$ (reachable within `jumps + 1` jumps). Whenever the scan index `i` reaches `currentEnd`, every index in layer $k$ has been inspected, so the algorithm increments `jumps` and advances `currentEnd` to `farthest`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Each jump expands the reachable prefix from fence $L_k$ to $L_{k+1} = \max_{i \le L_k}(i + \text{nums}[i])$. Reaching any index beyond $L_k$ requires at least $k + 1$ jumps, and selecting `farthest` maximizes $L_{k+1}$ at every step, so the number of fence advances equals the exact BFS shortest-path distance in $O(n)$ time and $O(1)$ space.

</div>

The state-progression table below traces `nums = [2, 3, 1, 1, 4]` across `i in 0 until n - 1` (indices `0..3`), starting with `jumps = 0`, `currentEnd = 0`, and `farthest = 0`:

| Index `i` | `nums[i]` | `i + nums[i]` | `farthest` | `i == currentEnd`? | `jumps` (after) | `currentEnd` (after) | Active Layer |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 2 | 2 | 2 | Yes ($0 == 0$) | 1 | 2 | Layer 0 $\to$ Layer 1 `[1..2]` |
| 1 | 3 | 4 | 4 | No ($1 < 2$) | 1 | 2 | Scanning Layer 1 |
| 2 | 1 | 3 | 4 | Yes ($2 == 2$) | 2 | 4 | Layer 1 $\to$ Layer 2 `[3..4]` |
| 3 | 1 | 4 | 4 | No ($3 < 4$) | 2 | 4 | Scanning Layer 2; loop ends |

<div class="callout warn">
<span class="label">Watch out</span>

The loop must stop at `n - 2` (`0 until nums.lastIndex`), never `n - 1`. Reaching the final index completes the task, and no outgoing jump from `n - 1` is required. Including `i = n - 1` triggers an extraneous jump whenever `currentEnd` lands directly on `n - 1` (for instance, on `[2, 3, 1, 1, 4]`, `currentEnd` equals `4` at `i = 4`, which would erroneously increment `jumps` from `2` to `3`, and on `[0]` with $n = 1$ it would return `1` instead of `0`).

</div>

**Why extending as far as possible is optimal.** Every index in layer $k + 1$ must be reached from some index in layer $k$. Selecting the maximum reach across layer $k$ produces the largest possible boundary for layer $k + 1$. Any alternative jump that stops short covers a strict subset of what the greedy boundary covers, so the greedy expansion stays ahead at every step. The trigger `i >= currentEnd` fires precisely when all indices in the current layer have contributed their reach and a jump into the next layer is required.

## Approach 1: Explicit Breadth-First Search ($O(n^2)$)

Constructing the implicit directed graph with edges $i \to i + 1, \dots, i + \text{nums}[i]$ and running BFS yields shortest paths but inspects up to $O(n^2)$ edges. Layer tracking computes the identical BFS distances without materializing edges.

## Approach 2: Layer Tracking (Optimal)

```kotlin
class JumpGame_II {
    /**
     * @param nums nums[i] = max jump length from index i
     * @return     minimum number of jumps to reach the last index
     */
    fun jump(nums: IntArray): Int {
        var (jumps, currentEnd, farthest) = listOf(0, 0, 0)

        for (i in 0 until nums.lastIndex) {
            farthest = maxOf(farthest, i + nums[i])   // best reach within this layer

            if (i >= currentEnd) {                    // current layer exhausted: jump!
                jumps++
                currentEnd = farthest                 // the new layer's boundary
            }
        }
        return jumps
    }
}
```

```java
public class JumpGameII {
    /**
     * @param nums nums[i] = max jump length from index i
     * @return     minimum number of jumps to reach the last index
     */
    public int jump(int[] nums) {
        int jumps = 0, currentEnd = 0, farthest = 0;

        for (int i = 0; i < nums.length - 1; i++) {
            farthest = Math.max(farthest, i + nums[i]);   // best reach within this layer

            if (i == currentEnd) {                        // current layer exhausted: take a jump
                jumps++;
                currentEnd = farthest;                     // boundary of the next layer
            }
        }

        return jumps;
    }
}
```

```cpp
#include <vector>

class JumpGameII {
public:
    /**
     * @param nums nums[i] = max jump length from index i
     * @return     minimum number of jumps to reach the last index
     */
    int jump(std::vector<int>& nums) {
        int jumps = 0, currentEnd = 0, farthest = 0;

        for (int i = 0; i < (int)nums.size() - 1; i++) {
            farthest = std::max(farthest, i + nums[i]);   // best reach within this layer

            if (i == currentEnd) {                        // current layer exhausted: take a jump
                jumps++;
                currentEnd = farthest;                     // boundary of the next layer
            }
        }

        return jumps;
    }
};
```

```python
def jump(nums: list[int]) -> int:
    """
    @param nums: nums[i] = max jump length from index i
    @return:     minimum number of jumps to reach the last index
    """
    jumps = current_end = farthest = 0

    for i, jump in enumerate(nums[:-1]):       # last index need not extend
        farthest = max(farthest, i + jump)     # best reach within this layer

        if i == current_end:                   # current layer exhausted: take a jump
            jumps += 1
            current_end = farthest             # boundary of the next layer

    return jumps
```

```rust
impl Solution {
    /// @param nums nums[i] = max jump length from index i
    /// @return     minimum number of jumps to reach the last index
    pub fn jump(nums: Vec<i32>) -> i32 {
        let (mut jumps, mut current_end, mut farthest) = (0, 0usize, 0usize);

        for (i, &step) in nums.iter().enumerate().take(nums.len().saturating_sub(1)) {
            farthest = farthest.max(i + step as usize);

            if i == current_end {
                jumps += 1;
                current_end = farthest;
            }
        }

        jumps
    }
}
```

## Reading the Code: Execution Mechanics

```kotlin
var (jumps, currentEnd, farthest) = listOf(0, 0, 0)
for (i in 0 until nums.lastIndex) {
    farthest = maxOf(farthest, i + nums[i])
    if (i >= currentEnd) {
        jumps++
        currentEnd = farthest
    }
}
return jumps
```

Three scalar variables encode the BFS levels of reachability: `currentEnd` is the right boundary of the region reachable within `jumps` jumps, and `farthest` is the right boundary reachable with one additional jump.

- **`farthest = maxOf(farthest, i + nums[i])` records the maximum reach from the current layer.** From index `i`, one jump reaches up to `i + nums[i]`. Updating `farthest` across every index in the current layer computes the furthest position reachable in `jumps + 1` jumps.
- **`i >= currentEnd` is the layer-completion trigger.** Once the scan reaches `currentEnd`, every index in the current level has been inspected and `farthest` holds the exact boundary of the next level. Advancing past `currentEnd` therefore requires a jump: `jumps++` records the transition, and `currentEnd = farthest` establishes the new fence. Using `>=` rather than `==` is defensive; because reachability is guaranteed, `farthest >= i` always holds and `i` never skips past `currentEnd`.
- **Stopping before `nums.lastIndex` prevents overcounting.** The final index is the destination and does not need to initiate another jump. Stopping at `n - 2` ensures that the layer containing `n - 1` determines the final count.
- **Minimality follows from the BFS lower bound.** Reaching layer $k + 1$ requires at least one jump from layer $k$, and `farthest` maximizes the extent of each layer. Hence the number of layer expansions equals the shortest-path distance in the jump graph.

For `[2, 3, 1, 1, 4]`, at `i = 0` (`currentEnd = 0`) `farthest` becomes `2`, triggering jump `1` with new boundary `2`. At `i = 2` (`currentEnd = 2`) `farthest` is `4`, triggering jump `2` with new boundary `4`. At `i = 3`, `i < currentEnd`, and the loop ends with answer `2`.

## Dry Run

<figure>
<img src="../figures/ch11_jump_game_ii_trace.svg" alt="Jump Game II layer-fence frontier trace"/>
</figure>

**Input:** `nums = [2, 3, 1, 1, 4]`.

```
jumps = 0, currentEnd = 0, farthest = 0

i = 0: farthest = max(0, 0 + 2) = 2.  i == currentEnd (0)? yes -> jumps = 1, currentEnd = 2
i = 1: farthest = max(2, 1 + 3) = 4.  i == currentEnd (2)? no
i = 2: farthest = max(4, 2 + 1) = 4.  i == currentEnd (2)? yes -> jumps = 2, currentEnd = 4
i = 3: farthest = max(4, 3 + 1) = 4.  i == currentEnd (4)? no

Output: 2
```

Partitioned by layers, jump `1` covers `[1, 2]` and jump `2` covers `[3, 4]`. The condition `i == currentEnd` fires when the scan reaches the right boundary of the current layer, replicating the BFS level fence from [5.2](../ch05-trees/binary-tree-level-order-traversal.md) without a queue.

## Complexity

Let $n$ denote the length of `nums`.

**Time.** Single linear pass visiting each index `0..n - 2` once:

$$
T(n) = O(n)
$$

**Space.** Three scalar variables (`jumps`, `currentEnd`, and `farthest`):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Jump Game** ([11.1](jump-game.md)): the reachability-only counterpart without the layer counter.
- **Minimum Number Of Refueling Stops** ([11.7](minimum-number-of-refueling-stops.md)): shares the bounded-reach structure, but defers resource selection to a max-heap instead of taking a fixed layer boundary.
- **Gas Station (circular routes)**: determines whether a full circuit can be completed via cumulative surplus tracking and a greedy reset of the candidate starting index.
- **Interview follow-up:** "Why does counting layer expansions guarantee the minimum number of jumps?" Reaching any index in layer $k + 1$ requires at least one jump from layer $k$, establishing a lower bound equal to the number of layers. Because each greedy expansion maximizes the next layer's boundary, the algorithm achieves this lower bound.
