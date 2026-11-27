# 2.16 Coin Change

> **Source:** [`src/main/kotlin/array/dp/CoinChange.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/CoinChange.kt) (alongside `CoinChangeBottomUp.kt`, `CoinChange_II.kt`, and `CoinChangeBFS.kt`)
> **Pattern:** unbounded-knapsack minimization · **Core page**

## The Problem

Given an array `coins` of distinct positive denominations (each available in unlimited supply) and a non-negative integer `amount`, return the **minimum number of coins** required to form `amount`, or `-1` if `amount` cannot be formed by any combination of the given denominations.

- Constraints: $1 \le |\text{coins}| \le 12$; $0 \le \text{amount} \le 10^4$; $1 \le \text{coins}[i] \le 2^{31} - 1$.

## Examples

```
Example 1
Input:  coins = [1, 2, 5], amount = 11
Output: 3
Explanation:
  Two 5-unit coins and one 1-unit coin sum to 5 + 5 + 1 = 11 using 3 coins.
  No 1-coin or 2-coin multiset can reach 11 because the largest denomination
  is 5 (two coins sum to at most 10), so 3 is the minimum.

Example 2
Input:  coins = [2], amount = 3
Output: -1
Explanation:
  Every combination of 2-unit coins produces an even sum, so target 3
  cannot be formed and the function returns -1.
```

<figure>
<img src="../figures/ch02_coin_change.svg" alt="Coin Change diagram"/>
</figure>

## Intuition: Unbounded-Knapsack Minimization and Equivalent Formulations

Consider forming `amount = 11` from `coins = [1, 2, 5]`. Focus on the final coin placed into an optimal pile summing to `11`. That final coin must be `1`, `2`, or `5`, which means the coins placed before it must form `10`, `9`, or `6` using as few coins as possible. Because the optimal counts for `6`, `9`, and `10` are `2`, `3`, and `2` coins respectively, the minimum count for `11` is `1 + min(2, 3, 2) = 3` coins (such as `5 + 5 + 1`). Solving every smaller target amount from `0` up to `11` in ascending order allows each amount to look up at most three already-solved subproblems instead of re-exploring every possible coin sequence.

### Why Exhaustive Search and Greedy Selection Fail

Exploring every sequence of coin additions recursively forms a branching tree of depth up to $A = \text{amount}$ (the target sum) and branching factor $C = |\text{coins}|$ (the number of distinct denominations), yielding $O(C^A)$ calls in the worst case because identical intermediate amounts are recomputed exponentially many times.

A greedy heuristic that repeatedly subtracts the largest denomination not exceeding the remaining amount succeeds on canonical currency systems (such as `{1, 5, 10, 25}`) but fails on arbitrary denominations. For `coins = [1, 3, 4]` and `amount = 6`, greedy selection chooses `4 + 1 + 1` (three coins), whereas `3 + 3` reaches the target in two coins. Even more severely, for `coins = [2, 5]` and `amount = 6`, greedy selection takes `5` and becomes stranded at remainder `1`, incorrectly reporting impossibility when `2 + 2 + 2` is valid.

### Optimal Substructure and Minimal Sufficient State

Coin Change is the canonical minimization instance of the unbounded knapsack problem. Suppose an optimal multiset of coins sums to an intermediate amount $a$ ($1 \le a \le A$) and contains a coin denomination $c \in \text{coins}$. Removing one copy of $c$ leaves a multiset summing to $a - c$ that must itself be optimal for $a - c$; otherwise, replacing it with a smaller multiset for $a - c$ would strictly improve the solution for $a$. Therefore, the current remaining amount $a$ is the minimal sufficient state.

For each intermediate target amount $a \in \{0, 1, \dots, A\}$, define `dp[a]` as the fewest coins required to sum exactly to $a$, with base case `dp[0] = 0` (zero coins are needed to form amount zero). Because the final coin added to reach $a$ must be some denomination $c \in \text{coins}$ satisfying $c \le a$, optimal substructure yields the recurrence:

$$
dp[a] = 1 + \min_{c \in \text{coins},\; c \le a} dp[a - c]
$$

In the algorithm, evaluating `dp[a]` looks up the already-finalized table cell `dp[a - c]` for each coin denomination $c$ that does not exceed $a$, adds `1` for that final coin, and writes the smallest resulting candidate into `dp[a]`. Both top-down memoization (`CoinChange.kt`) and bottom-up tabulation (`CoinChangeBottomUp.kt` / `coinChangeCleanAf`) evaluate this exact relation. In the bottom-up formulation, computing `dp[1..amount]` in ascending order guarantees that every prerequisite subproblem `dp[a - c]` has already been finalized because $a - c < a$. Structurally, this mirrors the unbounded knapsack template of [2.5](unbounded-knapsack.md), substituting minimum coin count for maximum value.

<div class="callout keyidea">
<span class="label">Key idea</span>
Every reachable amount <code>a</code> satisfies <code>dp[a] = 1 + min(dp[a - c])</code> over all denominations <code>c &lt;= a</code>. Sweeping <code>a</code> in ascending order from <code>1</code> to <code>amount</code> evaluates every subproblem in topological order of the implicit directed acyclic graph where each coin defines a unit-weight edge <code>x -&gt; x + c</code>.
</div>

**Shortest-path equivalence (`CoinChangeBFS.kt`):** Modeling each intermediate sum $x \in [0, \text{amount}]$ as a vertex and each coin addition $x \to x + c$ as a unit-weight directed edge transforms the minimization problem into an unweighted single-source shortest-path query from `0` to `amount`. Breadth-first search therefore discovers the optimal coin count on the first visit to `amount` with the same asymptotic worst-case complexity.

### State Progression Table

For `coins = [1, 2, 5]` and `amount = 11`, initializing `dp[0] = 0` and `dp[1..11] = 12` (the sentinel `amount + 1`) yields the following step-by-step table:

| Amount `i` | Candidate `c = 1` (`dp[i-1]+1`) | Candidate `c = 2` (`dp[i-2]+1`) | Candidate `c = 5` (`dp[i-5]+1`) | Final `dp[i]` | Optimal Composition |
|---|---|---|---|---|---|
| 0 | base | base | base | **0** | `{}` |
| 1 | `0 + 1 = 1` | skipped (`2 > 1`) | skipped (`5 > 1`) | **1** | `1` |
| 2 | `1 + 1 = 2` | `0 + 1 = 1` | skipped | **1** | `2` |
| 3 | `1 + 1 = 2` | `1 + 1 = 2` | skipped | **2** | `2 + 1` |
| 4 | `2 + 1 = 3` | `1 + 1 = 2` | skipped | **2** | `2 + 2` |
| 5 | `2 + 1 = 3` | `2 + 1 = 3` | `0 + 1 = 1` | **1** | `5` |
| 6 | `1 + 1 = 2` | `2 + 1 = 3` | `1 + 1 = 2` | **2** | `5 + 1` |
| 7 | `2 + 1 = 3` | `1 + 1 = 2` | `1 + 1 = 2` | **2** | `5 + 2` |
| 8 | `2 + 1 = 3` | `2 + 1 = 3` | `2 + 1 = 3` | **3** | `5 + 2 + 1` |
| 9 | `3 + 1 = 4` | `2 + 1 = 3` | `2 + 1 = 3` | **3** | `5 + 2 + 2` |
| 10 | `3 + 1 = 4` | `3 + 1 = 4` | `1 + 1 = 2` | **2** | `5 + 5` |
| 11 | `2 + 1 = 3` | `3 + 1 = 4` | `2 + 1 = 3` | **3** | `5 + 5 + 1` |

<div class="callout warn">
<span class="label">Boundary Condition</span>
Initialize unreachable entries to <code>amount + 1</code> rather than <code>Int.MAX_VALUE</code> in the bottom-up loop: because every denomination is at least <code>1</code>, no valid solution uses more than <code>amount</code> coins, so <code>amount + 1</code> is strictly unreachable while remaining safe from 32-bit signed integer overflow when computing <code>dp[i - c] + 1</code>. Guard every transition with <code>coin &lt;= i</code> because denominations may reach <code>2^31 - 1</code>, and handle <code>amount == 0</code> by returning <code>0</code>.
</div>

## Approach 1: Greedy Coin Selection (Incorrect)

Selecting the largest denomination not exceeding the remaining amount fails on non-canonical coin systems. For example, given `coins = [1, 3, 4]` and `amount = 6`, greedy selection chooses `4 + 1 + 1` (three coins), whereas the optimal solution is `3 + 3` (two coins). As analyzed in [11.0](../ch11-greedy/pattern-primer.md), the absence of the greedy-choice property necessitates dynamic programming or shortest-path search.

## Approach 2: Bottom-Up Dynamic Programming (Optimal)

```kotlin
class CoinChange {
    /**
     * @param coins  denominations (unlimited supply)
     * @param amount target amount
     * @return       fewest coins, or -1 if impossible
     */
    fun coinChange(coins: IntArray, amount: Int): Int {
        val maxVal = amount + 1                          // sentinel: impossible
        val dp = IntArray(amount + 1) { maxVal }
        dp[0] = 0

        for (i in 1..amount) {
            for (coin in coins) {
                if (coin <= i) {
                    dp[i] = minOf(dp[i], dp[i - coin] + 1)
                }
            }
        }
        return dp[amount].takeIf { it <= amount } ?: -1
    }
}
```

```java
public class CoinChange {
    /**
     * @param coins  denominations (unlimited supply)
     * @param amount target amount
     * @return       fewest coins, or -1 if impossible
     */
    public int coinChange(int[] coins, int amount) {
        int[] dp = new int[amount + 1];
        Arrays.fill(dp, amount + 1);                     // sentinel: impossible
        dp[0] = 0;

        for (int i = 1; i <= amount; i++) {
            for (int c : coins) {
                if (c <= i) dp[i] = Math.min(dp[i], dp[i - c] + 1);
            }
        }

        return dp[amount] <= amount ? dp[amount] : -1;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class CoinChange {
public:
    /**
     * @param coins  denominations (unlimited supply)
     * @param amount target amount
     * @return       fewest coins, or -1 if impossible
     */
    int coinChange(std::vector<int>& coins, int amount) {
        std::vector<int> dp(amount + 1, amount + 1);     // sentinel: impossible
        dp[0] = 0;

        for (int i = 1; i <= amount; i++) {
            for (int c : coins) {
                if (c <= i) dp[i] = std::min(dp[i], dp[i - c] + 1);
            }
        }

        return dp[amount] <= amount ? dp[amount] : -1;
    }
};
```

```python
def coin_change(coins: list[int], amount: int) -> int:
    """
    @param coins:  denominations (unlimited supply)
    @param amount: target amount
    @return:       fewest coins, or -1 if impossible
    """
    dp = [amount + 1] * (amount + 1)     # sentinel: impossible
    dp[0] = 0

    for i in range(1, amount + 1):
        for c in coins:
            if c <= i:
                dp[i] = min(dp[i], dp[i - c] + 1)

    return dp[amount] if dp[amount] <= amount else -1
```

```rust
impl Solution {
    /// @param coins  denominations (unlimited supply)
    /// @param amount target amount
    /// @return       fewest coins, or -1 if impossible
    pub fn coin_change(coins: Vec<i32>, amount: i32) -> i32 {
        let amount = amount as usize;
        let mut dp = vec![amount + 1; amount + 1];   // sentinel: impossible
        dp[0] = 0;

        for i in 1..=amount {
            for &c in &coins {
                if (c as usize) <= i {
                    dp[i] = dp[i].min(dp[i - c as usize] + 1);
                }
            }
        }
        if dp[amount] <= amount { dp[amount] as i32 } else { -1 }
    }
}
```

> **Sources:** [`src/main/kotlin/array/dp/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/array/dp) (`CoinChange.kt`, `CoinChangeBottomUp.kt`, `CoinChangeBFS.kt`, `CoinChange_II.kt`, `CoinChange_II_BottomUp.kt`)
> **Pattern:** variant gallery covering four algorithmic formulations of the same state space

### Implementation Family Overview

| File | Engine | Algorithmic Property Illustrated |
|---|---|---|
| `CoinChange.kt` | Memoized top-down and `coinChangeCleanAf` bottom-up | Equivalence of top-down and bottom-up recurrences |
| `CoinChangeBottomUp.kt` | Bottom-up table with functional `forEach` style | Declarative filter-and-minimize table sweep |
| `CoinChangeBFS.kt` | **Breadth-first search over amounts** | Reduction of minimum coin count to unweighted shortest path |
| `CoinChange_II.kt` / `_BottomUp.kt` | Ways-counting dynamic programming | Counting twin replacing `min` with summation |

### Shortest-Path Formulation: `CoinChangeBFS.kt`

Minimizing the number of coins needed to reach `amount` is equivalent to finding the shortest path from vertex `0` to vertex `amount` in an implicit directed graph where each coin defines an edge `x -> x + coin`. Level-order breadth-first search explores states in non-decreasing order of coin count and terminates in $O(\text{amount} \cdot |\text{coins}|)$ worst-case time:

```kotlin
fun coinChangeBFS(coins: IntArray, amount: Int): Int {
    if (amount == 0) return 0

    val queue = ArrayDeque<Int>().apply { add(0) }
    val visited = mutableSetOf(0)
    var steps = 0

    while (queue.isNotEmpty()) {
        steps++
        repeat(queue.size) {                  // one level = one coin
            val current = queue.removeFirst()
            for (coin in coins) {
                val next = current + coin
                if (next == amount) return steps
                if (next < amount && visited.add(next)) {
                    queue.add(next)
                }
            }
        }
    }
    return -1
}
```

**Correctness and pruning:** Every path of length $k$ from `0` to `amount` corresponds to a multiset of $k$ coins summing to `amount`, and breadth-first search expands vertices in strictly non-decreasing order of hop count. The `visited` set prunes redundant arrivals at intermediate sums (for instance, reaching `2` via `0 + 2` before `0 + 1 + 1`), mirroring the visited guard in [6.14](../ch06-graphs/rotting-oranges.md). Tracking `steps` alongside `repeat(queue.size)` enforces level boundaries in the same manner as [5.2](../ch05-trees/binary-tree-level-order-traversal.md).

**Relationship to dynamic programming:** When the problem is framed as reachability or minimum transformation steps, the graph formulation provides a complementary perspective to bottom-up tabulation and often terminates earlier in practice when `amount` is reachable in a small number of large-denomination steps.

### The Counting Twin: `CoinChange_II.kt`

Counting the number of distinct combinations replaces the `min` operator with summation, and the loop order becomes critical: placing the coin loop on the outside and the amount loop on the inside ensures that each multiset combination is counted exactly once:

```kotlin
// CoinChange_II.kt (bottom-up counting)
fun change(amount: Int, coins: IntArray): Int {
    val dp = IntArray(amount + 1)
    dp[0] = 1                                    // one way to make 0: take nothing

    for (coin in coins) {                        // coin loop OUTSIDE
        for (a in coin..amount) {
            dp[a] += dp[a - coin]                // order matters: combinations, not permutations
        }
    }
    return dp[amount]
}
```

Placing the coin loop outside separates combination counting from permutation counting, echoing the loop-direction invariant analyzed in [2.6](../ch02-dynamic-programming/partition-equal-subset-sum.md). Initializing `dp[0] = 1` represents the unique empty combination summing to zero.

### Top-Down Memoization: `CoinChange.kt`

```kotlin
class CoinChange {
    fun coinChange(coins: IntArray, amount: Int): Int {
        val dp = IntArray(amount + 1) { -1 }
        return coinChange(coins, amount, dp).let { if (it != Int.MAX_VALUE) it else -1 }
    }

    private fun coinChange(coins: IntArray, amount: Int, dp: IntArray): Int {
        return when {
            amount == 0 -> 0
            dp[amount] != -1 -> dp[amount]
            else -> {
                var minCoins = Int.MAX_VALUE
                for (coin in coins) {
                    if (coin <= amount) {
                        val result = coinChange(coins, amount - coin, dp)
                        if (result != Int.MAX_VALUE) {
                            minCoins = minOf(minCoins, 1 + result)
                        }
                    }
                }
                minCoins
            }
        }.also { dp[amount] = it }
    }
}
```

Here `Int.MAX_VALUE` serves as the unreachable sentinel, and `.also { dp[amount] = it }` records the computed value in the cache on every return path (including the base case). The public wrapper translates `Int.MAX_VALUE` into `-1` so that an impossible target is unambiguously distinguished from the zero-coin base case.

### Dry Run (BFS)

**Input:** `coins = [1,2,5]`, `amount = 11`.

```
queue=[0], visited={0}, steps=0
steps=1: 0 -> 1, 2, 5.  queue=[1,2,5]
steps=2: 1 -> 2(seen),3,6.  2 -> 3(seen),4,7.  5 -> 6(seen),7(seen),10.  queue=[3,6,4,7,10]
steps=3: 3 -> 4(seen),5(seen),8.  6 -> 7(seen),8(seen),11 == amount -> return 3 ✓
```

Breadth-first search reaches `11` at depth `3` (corresponding to `5 + 5 + 1`). The `visited` set bounds the frontier by preventing any previously discovered sum from being re-expanded at a strictly larger coin count. Both BFS and dynamic programming converge on the optimal count of `3`.


## Dry Run (Bottom-Up DP)

**Input:** `coins = [1,2,5]`, `amount = 11`.

```
dp[0]=0
dp[1] = 1 + dp[0] = 1.   dp[2] = min(1+dp[1], 1+dp[0]) = min(2,1) = 1.
dp[3] = min(1+dp[2], 1+dp[1]) = 2.   dp[4] = min(1+dp[3], 1+dp[2]) = 2.
dp[5] = min(1+dp[4], 1+dp[3], 1+dp[0]) = min(3,3,1) = 1.   (one 5-cent coin!)
dp[6] = min(1+dp[5], 1+dp[4], 1+dp[1]) = 2.
dp[7] = 2.  dp[8] = min(1+dp[7],1+dp[6],1+dp[3]) = 3.
dp[9] = 3.  dp[10] = min(1+dp[9],1+dp[8],1+dp[5]) = 2.
dp[11] = min(1+dp[10],1+dp[9],1+dp[6]) = min(3,4,3) = 3.

Output: 3 ✓   (5 + 5 + 1)
```

Each entry `dp[i]` queries already-computed states `dp[i - c]`, and the sentinel value `12` never overrides a reachable count. On an impossible instance such as `coins = [2], amount = 3`, `dp[3]` remains equal to the sentinel `4` and the wrapper returns `-1`.

## Complexity

**Time.** Let $A = \text{amount}$ (the target sum) and $C = |\text{coins}|$ (the number of distinct denominations). Each of the $A$ target subproblems examines all $C$ denominations:

$$
T(A, C) = O(A \cdot C)
$$

The outer loop advances `i` across every intermediate amount from `1` to $A$, while the inner loop tests each of the $C$ denominations in constant time to relax `dp[i]`.

**Space.** The one-dimensional table (or the BFS queue and visited set) stores at most $A + 1$ entries:

$$
S(A) = O(A)
$$

A single array `dp[0..A]` retains the minimum coin count for every subproblem amount without storing coin compositions.

## Variants and Follow-Ups

- **Coin Change II ([2.30](coin-change-ii.md)):** Counts the total number of combinations rather than minimizing coin count, using `dp[c] += dp[c - coin]` with the coin loop outside to prevent permutation overcounting (consistent with the loop-ordering analysis in [2.6](partition-equal-subset-sum.md)).
- **Minimum Number of Refueling Stops ([11.7](../ch11-greedy/minimum-number-of-refueling-stops.md)):** Solves a related minimum-count reachability problem where a max-heap greedy strategy suffices because fuel can be retroactively drawn from any previously passed station.
- **Bounds Guard and Non-Canonical Systems:** The condition `coin <= i` prevents negative array indexing on `dp[i - coin]` when a denomination exceeds the current subproblem amount. Furthermore, greedy selection fails whenever the denomination set is non-canonical, as demonstrated by `coins = [1, 3, 4]` and `amount = 6`, where `4 + 1 + 1` is strictly suboptimal relative to `3 + 3`.
