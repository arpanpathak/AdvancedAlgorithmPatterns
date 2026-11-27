# 2.36 Stone Game

> **Source**: [`src/main/kotlin/array/dp/StoneGame.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/StoneGame.kt)
> **Pattern**: relative-score range DP · **Core page**

## The Problem

An even number of stone piles are arranged in a row, where `piles[i]` is a positive integer representing the number of stones in pile $i$, and the total number of stones across all piles is odd (precluding ties). Two players alternate turns removing an entire pile from either the left end or the right end of the remaining row. Assuming both players play optimally to maximize their own total stone counts, determine whether the first player is guaranteed to win.

- Constraints: $2 \le n \le 500$, $n$ is even, $1 \le \text{piles}[i] \le 500$, and $\sum_i \text{piles}[i]$ is odd.

## Examples

```
Example 1
Input:  piles = [5, 3, 4, 5]
Output: true
Explanation:
  The first player takes the left 5, leaving [3, 4, 5]. Whether the second
  player takes 3 or 5, the first player takes 4 next and finishes with
  5 + 4 = 9 stones against the second player's 3 + 5 = 8 stones.

Example 2
Input:  piles = [3, 7, 2, 3]
Output: true
Explanation:
  The even-indexed piles sum to 3 + 2 = 5 while the odd-indexed piles sum to
  7 + 3 = 10. Taking the rightmost pile (index 3, value 3) forces the opponent
  to expose an odd-indexed pile, guaranteeing the first player 10 > 5 stones.
```

<figure>
<img src="../figures/ch02_stone_game.svg" alt="Stone Game diagram"/>
</figure>

## Intuition: Relative-Score Minimax over Contiguous Ranges

Trace the opening turn on `piles = [5, 3, 4, 5]`. Both exposed ends hold `5`; if the first player takes the left `5`, the board shrinks to `[3, 4, 5]` for the second player. On `[3, 4, 5]`, the second player takes the right `5` to leave `[3, 4]`, where the first player claims `4` and the second player takes `3`, producing final totals of `5 + 4 = 9` against `5 + 3 = 8` (a net lead of `+1`). Every turn removes one endpoint, so the remaining piles always form a contiguous subarray, and every stone claimed by the opponent subtracts directly from the active player's lead.

A direct recursive simulation of the two-player game over $n$ piles branches twice at every turn (taking either the left endpoint or the right endpoint), generating $O(2^n)$ game states across $n$ turns. For $n = 500$, exhaustive game-tree exploration is intractable. A local greedy heuristic that selects $\max(\text{piles}[i], \text{piles}[j])$ on each turn also fails because removing the larger endpoint can uncover a much larger interior pile for the opponent. For example, on `[3, 9, 1, 2]`, choosing the larger endpoint `3` exposes `9` to the second player (yielding final scores $3 + 2 = 5$ against $9 + 1 = 10$), whereas choosing the smaller endpoint `2` forces the second player to yield `9` on the following turn (giving the first player $2 + 9 = 11$ against $3 + 1 = 4$).

Two structural properties collapse this exponential search space into a quadratic dynamic program. First, because every move removes either the leftmost or rightmost remaining element, the residual board is always a contiguous subarray `piles[i..j]`, where $i$ and $j$ are the inclusive left and right endpoint indices ($0 \le i \le j < n$). Second, because the game is zero-sum and symmetric between turns, tracking each player's absolute score separately is unnecessary. Define $\text{dp}(i, j)$ as the maximum net score advantage (active player's stones minus opponent's stones) achievable by the player whose turn it is on `piles[i..j]`.

If the active player removes the left endpoint $\text{piles}[i]$, the opponent becomes the active player on `piles[i + 1..j]` and achieves net advantage $\text{dp}(i + 1, j)$ from the opponent's perspective, which contributes $-\text{dp}(i + 1, j)$ to the current player's net advantage. Symmetrically, taking the right endpoint $\text{piles}[j]$ yields $\text{piles}[j] - \text{dp}(i, j - 1)$. Therefore:

$$
\text{dp}(i, j) = \max\bigl(\text{piles}[i] - \text{dp}(i + 1, j),\; \text{piles}[j] - \text{dp}(i, j - 1)\bigr)
$$

with base case $\text{dp}(i, j) = 0$ for $i > j$. Each state `(i, j)` compares the two legal endpoint moves by subtracting the opponent's cached optimal margin on the shrunken subinterval `(i + 1, j)` or `(i, j - 1)`, and stores the larger net lead in the memoization table.

<div class="callout keyidea">
<span class="label">Key idea</span>

Encoding the state as the active player's relative margin $\text{dp}(i, j) = \text{current} - \text{opponent}$ eliminates turn parity from the state tuple. Negating the subproblem value at each ply automatically switches perspectives (the negamax formulation), reducing the game state to the interval endpoints $(i, j)$ alone.


</div>

During memoized recursion or bottom-up tabulation, interval values resolve from single-element ranges (`dp(i, i) = piles[i]`) outward by increasing interval length $L = j - i + 1$. Each cell $(i, j)$ reads only its lower neighbor $(i + 1, j)$ and left neighbor $(i, j - 1)$, populating the upper-triangular matrix until $\text{dp}(0, n - 1)$ is obtained. For `piles = [5, 3, 4, 5]`, the upper-triangular table evolves as follows:

| Interval `[i..j]` | Length | Take Left (`piles[i] - dp(i+1, j)`) | Take Right (`piles[j] - dp(i, j-1)`) | `dp(i, j)` |
| :--- | :---: | :---: | :---: | :---: |
| `[0..0]` (`[5]`) | 1 | `5 - 0 = 5` | `5 - 0 = 5` | **5** |
| `[1..1]` (`[3]`) | 1 | `3 - 0 = 3` | `3 - 0 = 3` | **3** |
| `[2..2]` (`[4]`) | 1 | `4 - 0 = 4` | `4 - 0 = 4` | **4** |
| `[3..3]` (`[5]`) | 1 | `5 - 0 = 5` | `5 - 0 = 5` | **5** |
| `[0..1]` (`[5, 3]`) | 2 | `5 - 3 = 2` | `3 - 5 = -2` | **2** |
| `[1..2]` (`[3, 4]`) | 2 | `3 - 4 = -1` | `4 - 3 = 1` | **1** |
| `[2..3]` (`[4, 5]`) | 2 | `4 - 5 = -1` | `5 - 4 = 1` | **1** |
| `[0..2]` (`[5, 3, 4]`) | 3 | `5 - 1 = 4` | `4 - 2 = 2` | **4** |
| `[1..3]` (`[3, 4, 5]`) | 3 | `3 - 1 = 2` | `5 - 1 = 4` | **4** |
| `[0..3]` (`[5, 3, 4, 5]`) | 4 | `5 - 4 = 1` | `5 - 4 = 1` | **1** |

<div class="callout warn">
<span class="label">Boundary Condition</span>

The base case $i > j$ returns $0$ (an empty board yields zero advantage). In array-backed memoization tables initialized to $0$, a true tie margin of $\text{dp}(i, j) = 0$ can collide with the uncomputed sentinel on generalized inputs that permit even sums (such as Predict the Winner). Using a hash map (as in the Kotlin implementation) or a distinct sentinel value such as `Int.MIN_VALUE` prevents redundant recomputation on zero-margin subintervals.


</div>

The recursive transition translates directly into code:

```kotlin
fun solve(i: Int, j: Int): Int {
    if (i > j) return 0

    val key = i to j
    if (key in cache) return cache[key]!!

    return maxOf(
        piles[i] - solve(i + 1, j),   // take left: opponent gets the rest
        piles[j] - solve(i, j - 1)    // take right
    ).also { cache[key] = it }
}
return solve(0, n - 1) > 0
```

**Eliminating Turn State via Negamax.** Representing the state as `current - opponent` negates the subproblem value automatically at each ply (the negamax formulation of minimax). The first player wins if and only if $\text{dp}(0, n - 1) > 0$. This interval recurrence belongs to the range dynamic programming family surveyed in [2.0](../ch02-dynamic-programming/pattern-primer.md).

## Approach 1: Memoized Range Dynamic Programming

Memoizing $\text{dp}(i, j)$ over all $O(n^2)$ contiguous intervals solves the general game for any array length (even or odd) and any pile weights, without relying on parity assumptions.

## Approach 2: Parity Invariant ($O(1)$ Analytical Shortcut)

Under the specific constraints that $n$ is even and $\sum_i \text{piles}[i]$ is odd, let $k$ range over the $n/2$ pairs ($0 \le k < n/2$), and compare the sum of stones at even indices $S_{\text{even}} = \sum_{k=0}^{n/2 - 1} \text{piles}[2k]$ with the sum at odd indices $S_{\text{odd}} = \sum_{k=0}^{n/2 - 1} \text{piles}[2k + 1]$. Because their total $S_{\text{even}} + S_{\text{odd}}$ is odd, $S_{\text{even}}$ and $S_{\text{odd}}$ cannot be equal. Because the endpoints of the initial array have opposite parities ($0$ is even, $n - 1$ is odd), the first player can commit to whichever parity has the larger total: after taking an even-indexed (or odd-indexed) endpoint, both newly exposed endpoints have the opposite parity, forcing the second player to expose the first player's chosen parity again on every subsequent turn. Thus the first player always wins under these constraints, whereas the dynamic programming solution generalizes directly to odd lengths and arbitrary tie-breaking.

```kotlin
class StoneGame {
    /**
     * @param piles stone piles
     * @return     true iff the first player can win
     */
    fun stoneGame(piles: IntArray): Boolean {
        val cache = mutableMapOf<Pair<Int, Int>, Int>()

        fun solve(i: Int, j: Int): Int {
            if (i > j) return 0

            val key = i to j
            if (key in cache) return cache[key]!!

            return maxOf(
                piles[i] - solve(i + 1, j),
                piles[j] - solve(i, j - 1)
            ).also { cache[key] = it }
        }

        return solve(0, piles.size - 1) > 0
    }
}
```

```java
import java.util.*;

public class StoneGame {
    private int[] piles;
    private int[][] memo;

    private int solve(int i, int j) {
        if (i > j) return 0;
        if (memo[i][j] != 0) return memo[i][j];

        return memo[i][j] = Math.max(
            piles[i] - solve(i + 1, j),
            piles[j] - solve(i, j - 1));
    }

    /**
     * @param piles stone piles
     * @return     true iff the first player can win
     */
    public boolean stoneGame(int[] piles) {
        this.piles = piles;
        memo = new int[piles.length][piles.length];
        return solve(0, piles.length - 1) > 0;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class StoneGame {
    int solve(std::vector<int>& piles, int i, int j, std::vector<std::vector<int>>& memo) {
        if (i > j) return 0;
        if (memo[i][j]) return memo[i][j];

        return memo[i][j] = std::max(
            piles[i] - solve(piles, i + 1, j, memo),
            piles[j] - solve(piles, i, j - 1, memo));
    }

public:
    /**
     * @param piles stone piles
     * @return     true iff the first player can win
     */
    bool stoneGame(std::vector<int>& piles) {
        std::vector<std::vector<int>> memo(piles.size(), std::vector<int>(piles.size(), 0));
        return solve(piles, 0, piles.size() - 1, memo) > 0;
    }
};
```

```python
def stone_game(piles: list[int]) -> bool:
    """
    @param piles: stone piles
    @return:      true iff the first player can win
    """
    from functools import lru_cache

    @lru_cache(None)
    def solve(i: int, j: int) -> int:
        if i > j:
            return 0

        return max(piles[i] - solve(i + 1, j), piles[j] - solve(i, j - 1))

    return solve(0, len(piles) - 1) > 0
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param piles stone piles
    /// @return     true iff the first player can win
    pub fn stone_game(piles: Vec<i32>) -> bool {
        fn solve(piles: &[i32], i: usize, j: usize, memo: &mut HashMap<(usize, usize), i32>) -> i32 {
            if i == j { return piles[i]; }
            if let Some(&v) = memo.get(&(i, j)) { return v; }

            let result = (piles[i] - solve(piles, i + 1, j, memo))
                .max(piles[j] - solve(piles, i, j - 1, memo));
            memo.insert((i, j), result);
            result
        }

        solve(&piles, 0, piles.len() - 1, &mut HashMap::new()) > 0
    }
}
```

## Dry Run

**Input:** `piles = [5, 3, 4, 5]`.

```
Base intervals (length 1):
  solve(0, 0) = 5,  solve(1, 1) = 3,  solve(2, 2) = 4,  solve(3, 3) = 5

Length 2:
  solve(0, 1) = max(5 - 3, 3 - 5) = 2
  solve(1, 2) = max(3 - 4, 4 - 3) = 1
  solve(2, 3) = max(4 - 5, 5 - 4) = 1

Length 3:
  solve(0, 2) = max(5 - solve(1, 2), 4 - solve(0, 1)) = max(5 - 1, 4 - 2) = 4
  solve(1, 3) = max(3 - solve(2, 3), 5 - solve(1, 2)) = max(3 - 1, 5 - 1) = 4

Length 4:
  solve(0, 3) = max(5 - solve(1, 3), 5 - solve(0, 2)) = max(5 - 4, 5 - 4) = 1 > 0 -> true
```

Each subinterval's exact net advantage propagates upward. On `piles = [5, 3, 4, 5]`, after the first player takes either `5`, the second player takes the remaining `5` (leaving `[3, 4]` where the first player claims `4` and the second claims `3`), resulting in scores $9$ versus $8$ and a net margin of $+1 > 0$.

## Complexity

**Time.** Let $n$ be the number of piles and $T(n)$ be the total runtime. There are $\frac{n(n + 1)}{2} = O(n^2)$ distinct intervals $(i, j)$ with $0 \le i \le j < n$, and each state performs $O(1)$ work:

$$
T(n) = O(n^2)
$$

Memoization guarantees that each interval `(i, j)` is evaluated once, executing two subtractions and one `max` comparison.

**Space.** Letting $S(n)$ denote auxiliary memory, storing the memoization table requires $O(n^2)$ space (reducible to $O(n)$ in a bottom-up implementation by iterating over interval lengths):

$$
S(n) = O(n^2)
$$

The cache holds one integer net advantage for each upper-triangular pair `(i, j)`, and recursion depth reaches at most $n$.

## Variants and Follow-Ups

- **Predict the Winner:** Relaxes the even-length and odd-sum constraints, allowing arbitrary array lengths and ties (where $\text{dp}(0, n - 1) \ge 0$ suffices for the first player to win). Because the parity shortcut no longer applies, the $O(n^2)$ range dynamic programming formulation is required.
- **Why Relative Score Replaces Two-Score Tuples:** Storing a pair `(score1, score2)` is redundant because the sum of stones in `piles[i..j]` is a fixed constant $T_{i,j}$. Given the net difference $D = \text{score}\sb{1} - \text{score}\sb{2}$, both individual scores are uniquely recovered as $\frac{T_{i,j} + D}{2}$ and $\frac{T_{i,j} - D}{2}$, so maximizing $D$ is strictly equivalent to maximizing the active player's absolute stone count.
