# 2.30 Coin Change II

> **Source**: [`src/main/kotlin/array/dp/CoinChange_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dp/CoinChange_II.kt)
> **Pattern**: unbounded-knapsack combinations · **Core page**

## The Problem

Given an array `coins` of distinct positive denominations (each available in unlimited supply) and a target integer `amount`, return the total number of distinct **combinations** that sum to `amount`. Two combinations are considered identical if they use the same multiset of coins regardless of order.

- Constraints: $0 \le \text{amount} \le 5000$; $1 \le |\text{coins}| \le 300$.

## Examples

```
Example 1
Input:  amount = 5, coins = [1, 2, 5]
Output: 4
Explanation:
  There are 4 distinct unordered combinations that sum to 5:
  5, 2 + 2 + 1, 2 + 1 + 1 + 1, and 1 + 1 + 1 + 1 + 1.
  Permutations such as 1 + 2 + 2 represent the same multiset as 2 + 2 + 1
  and are not counted again.

Example 2
Input:  amount = 3, coins = [2]
Output: 0
Explanation:
  Every sum formed using only 2-unit coins is even, so no combination
  can sum to the odd target 3.
```

<figure>
<img src="../figures/ch02_coin_change_ii.svg" alt="Coin Change II diagram"/>
</figure>

## Intuition: Counting Unbounded Combinations

Consider forming `amount = 5` with `coins = [1, 2, 5]` by introducing one denomination at a time, like filling a coin tray in sorted denomination order. Starting with only the `1`-cent coin yields one way to make every sum from `1` to `5` (`{1,1,1,1,1}` for `5`). Introducing the `2`-cent coin next extends those existing sums by adding one or more `2`s, creating two new combinations for `5` (`{2,1,1,1}` and `{2,2,1}`). Finally, introducing the `5`-cent coin adds `{5}`, bringing the total to `4`. Because each denomination is processed completely before moving to the next, `2 + 1 + 1 + 1` and `1 + 2 + 1 + 1` are never counted as separate ways.

### Why Exhaustive Recursion and Amount-Outer Loops Fail

Exhaustive recursion that branches on every coin choice without memoization explores up to $O(C^A)$ paths (where $C = |\text{coins}|$ is the number of denominations and $A = \text{amount}$ is the target sum), which grows exponentially even for small targets.

Even after applying dynamic programming, a subtle counting error arises if the 1-D recurrence iterates over `amount` in the outer loop and `coins` in the inner loop (`for j in 1..amount: for coin in coins: dp[j] += dp[j - coin]`). That loop order counts *ordered permutations* rather than *unordered combinations*. For `coins = [1, 2]` and `amount = 3`, placing `amount` outside counts `1 + 2` (appending `2` to `dp[1]`) and `2 + 1` (appending `1` to `dp[2]`) as two separate ways, producing `3` (`1+1+1`, `1+2`, `2+1`) instead of the true combination count `2` (`{1, 1, 1}` and `{1, 2}`).

### Canonical Ordering Invariant and Minimal Sufficient State

This problem adapts the unbounded-knapsack recurrence of [2.16](coin-change.md) from minimization to counting while enforcing a canonical order over coin denominations. Let `i` be the index of the first denomination still available in `coins` (so only `coins[i], coins[i + 1], ...` may be used), let `a` be the remaining target amount to form, and define `dp[i][a]` as the number of distinct combinations summing to `a` using only denominations from index `i` onward. At each state `(i, a)`, the recurrence partitions all valid combinations into two disjoint sets:

1. **Take `coins[i]`:** combinations that include at least one copy of `coins[i]`, reducing the remaining amount to `a - coins[i]` while keeping the coin index at `i` (because supply is unlimited).
2. **Skip `coins[i]`:** combinations that exclude `coins[i]` entirely, advancing the index to `i + 1` with `a` unchanged.

$$
dp[i][a] = \underset{\text{take (reusable)}}{\underbrace{dp[i][a - \text{coins}[i]]}} + \underset{\text{skip (never revisit } i\text{)}}{\underbrace{dp[i + 1][a]}}
$$

In table terms, computing cell `(i, a)` adds two already-defined subproblems: the entry on the same row shifted left by `coins[i]` columns (reusing the current denomination) and the entry directly below in row `i + 1` at the same column `a` (permanently moving past `coins[i]`).

Compressing this recurrence to a 1-D rolling array lets `dp[j]` store the number of combinations summing to intermediate target `j` using the denominations processed so far. Placing the **coin loop on the outside** and sweeping `j` in **ascending** order from `coin` to `amount` on the inside updates each cell via `dp[j] += dp[j - coin]`. Each pass finishes all copies of the current denomination before moving to the next denomination, so every multiset is constructed in exactly one canonical order.

<div class="callout keyidea">
<span class="label">Key idea</span>
Loop nesting controls whether a counting DP enumerates combinations or permutations. Placing <code>coins</code> in the outer loop and <code>amount</code> in the ascending inner loop ensures every valid multiset is formed in non-decreasing denomination order (combinations) while allowing unlimited reuse of each coin. Reversing the loops enumerates ordered sequences (permutations).
</div>

### State Progression Table

For `amount = 5` and `coins = [1, 2, 5]`, the 1-D rolling array evolves one denomination at a time (starting from `dp[0] = 1`):

| Pass | Coin `c` | `dp[0]` | `dp[1]` | `dp[2]` | `dp[3]` | `dp[4]` | `dp[5]` | Combinations Newly Counted at `dp[5]` |
|---|---|---|---|---|---|---|---|---|
| Init | none | **1** | 0 | 0 | 0 | 0 | 0 | Empty multiset `{}` at `0` |
| Pass 1 | `1` | 1 | **1** | **1** | **1** | **1** | **1** | `{1,1,1,1,1}` |
| Pass 2 | `2` | 1 | 1 | **2** | **2** | **3** | **3** | `{2,1,1,1}`, `{2,2,1}` |
| Pass 3 | `5` | 1 | 1 | 2 | 2 | 3 | **4** | `{5}` |

<div class="callout warn">
<span class="label">Boundary Condition</span>
Initialize <code>dp[0] = 1</code> because there is exactly one way to form sum <code>0</code> (selecting zero coins); initializing <code>dp[0] = 0</code> causes every sum to remain <code>0</code>. In the top-down formulation, evaluate <code>amount == 0 -&gt; 1</code> whenever a branch hits zero, and return <code>0</code> when <code>amount &lt; 0</code> or <code>i == coins.size</code>. For large <code>amount</code> (up to 5000), intermediate table entries can exceed 32-bit signed integers even when the final answer fits, so 64-bit accumulators (<code>long</code> / <code>u64</code>) prevent signed overflow in bottom-up C++ and Rust implementations.
</div>

The top-down memoized recurrence directly mirrors the two-branch partition `(amount, i)`:

```kotlin
val dp = Array(amount + 1) { IntArray(coins.size) { -1 } }
return change(dp, amount, coins, 0)

fun change(dp, amount, coins, i): Int = when {
    amount < 0 || (i == coins.size && amount > 0) -> 0
    amount == 0 -> 1
    else -> {
        if (dp[amount][i] != -1) dp[amount][i]!!
        else {
            dp[amount][i] = change(dp, amount - coins[i], coins, i) +   // take (unbounded)
                            change(dp, amount, coins, i + 1)             // skip
            dp[amount][i]!!
        }
    }
}
```

**Why the take branch remains on index `i`:** Because every denomination has unlimited supply, selecting `coins[i]` does not exhaust it; subsequent recursive calls may select `coins[i]` again. Meanwhile, the skip branch strictly advances to `i + 1`, guaranteeing that once a coin is passed over it is never reconsidered. This canonical index ordering prevents duplicate counting of permutations such as `1 + 2` and `2 + 1`.

## Approach 1: Top-Down Memoized Inclusion and Exclusion

The top-down implementation in `CoinChange_II.kt` caches the `(amount, i)` state directly in a two-dimensional table, evaluating the take and skip branches with base cases `amount == 0 -> 1` and `amount < 0 || i == coins.size -> 0`.

## Approach 2: One-Dimensional Bottom-Up Dynamic Programming (Optimal)

Processing one coin at a time in the outer loop and sweeping `j` forward from `coin` to `amount` in the inner loop compresses the table to a single dimension via the update `dp[j] += dp[j - coin]`. Because `dp[j - coin]` has already incorporated earlier uses of the current `coin` during the same ascending pass, the recurrence models unlimited supply naturally while preserving combination order.

```kotlin
class CoinChange_II {
    /**
     * @param amount target amount
     * @param coins  coin values
     * @return       number of combinations
     */
    fun change(amount: Int, coins: IntArray): Int {
        val dp = Array(amount + 1) { IntArray(coins.size) { -1 } }
        return change(dp, amount, coins, 0)
    }

    private fun change(dp: Array<IntArray>, amount: Int, coins: IntArray, i: Int): Int {
        return when {
            amount < 0 || (i == coins.size && amount > 0) -> 0
            amount == 0 -> 1
            else -> {
                if (dp[amount][i] != -1) dp[amount][i]!!
                else {
                    dp[amount][i] = change(dp, amount - coins[i], coins, i) +
                                    change(dp, amount, coins, i + 1)
                    dp[amount][i]!!
                }
            }
        }
    }
}
```

```java
import java.util.*;

public class CoinChangeII {
    private int[][] memo;

    private int solve(int[] coins, int amount, int i) {
        if (amount == 0) return 1;
        if (amount < 0 || i == coins.length) return 0;

        if (memo[amount][i] != -1) return memo[amount][i];

        return memo[amount][i] = solve(coins, amount - coins[i], i)     // take
                               + solve(coins, amount, i + 1);           // skip
    }

    /**
     * @param amount target amount
     * @param coins  coin values
     * @return       number of combinations
     */
    public int change(int amount, int[] coins) {
        memo = new int[amount + 1][coins.length];

        for (int[] row : memo) Arrays.fill(row, -1);
        return solve(coins, amount, 0);
    }
}
```

```cpp
#include <vector>
#include <cstring>

class CoinChangeII {
public:
    /**
     * @param amount target amount
     * @param coins  coin values
     * @return       number of combinations
     */
    int change(int amount, std::vector<int>& coins) {
        std::vector<long> dp(amount + 1, 0);
        dp[0] = 1;

        for (int coin : coins) {                    // coin outer: combinations (orderless)
            for (int j = coin; j <= amount; j++) {
                dp[j] += dp[j - coin];
            }
        }

        return (int)dp[amount];
    }
};
```

```python
def change(amount: int, coins: list[int]) -> int:
    """
    @param amount: target amount
    @param coins:  coin values
    @return:       number of combinations
    """
    dp = [0] * (amount + 1)
    dp[0] = 1

    for coin in coins:                      # coin outer: combinations (orderless)
        for j in range(coin, amount + 1):
            dp[j] += dp[j - coin]

    return dp[amount]
```

```rust
impl Solution {
    /// @param amount target amount
    /// @param coins  coin values
    /// @return       number of combinations
    pub fn change(amount: i32, coins: Vec<i32>) -> i32 {
        let mut dp = vec![0u64; amount as usize + 1];
        dp[0] = 1;

        for coin in coins {
            for j in (coin as usize)..=(amount as usize) {
                dp[j] += dp[j - coin as usize];
            }
        }
        dp[amount as usize] as i32
    }
}
```

## Dry run

**Input:** `amount = 5, coins = [1,2,5]` (1-D version).

```
dp = [1,0,0,0,0,0]
coin 1: dp[1..5] += dp[j-1] -> [1,1,1,1,1,1]
coin 2: dp[2]=1+dp[0]=2.  dp[3]=1+dp[1]=2.  dp[4]=1+dp[2]=3.  dp[5]=1+dp[3]=3.
coin 5: dp[5]=3+dp[0]=4.
Output: 4 ✓
```

Placing the coin loop on the outside enforces combination semantics: during the pass for a given `coin`, each update appends copies of that denomination only to combinations formed from previously processed coins. Reversing the two loops (placing `amount` on the outside and `coins` on the inside) would instead count ordered permutations, treating `1 + 2` and `2 + 1` as distinct sequences.

## Complexity

**Time.** Let $c = |\text{coins}|$ be the number of denominations and $a = \text{amount}$ be the target sum. Every `(coin, amount)` pair is processed once:

$$
T(c, a) = O(c \cdot a)
$$

Each of the $c$ outer coin passes performs at most $a$ constant-time additions across the table.

**Space.** The bottom-up rolling array requires linear space in the target amount $a$, whereas the top-down memoization table uses $O(c \cdot a)$ space:

$$
S(a) = O(a)
$$

The 1-D array maintains a single row of $a + 1$ accumulators updated in place, reusing prior coin layers without allocating a separate row per denomination.

## Variants and Follow-Ups

- **Coin Change ([2.16](coin-change.md)):** Minimizes the number of coins rather than counting combinations, replacing summation with `min` and using a sentinel for unreachable amounts.
- **0/1 Knapsack and Unbounded Knapsack:** Share the same rolling-array structure; in 0/1 knapsack the inner capacity loop runs in descending order so each item is used at most once, whereas in unbounded knapsack it runs in ascending order to allow reuse.
- **Loop Ordering and Deduplication:** Fixing coins in the outer loop ensures every valid multiset is constructed in a unique canonical order corresponding to the input sequence of denominations. Moving the amount loop outside breaks this canonical ordering and counts permutations instead of combinations.
