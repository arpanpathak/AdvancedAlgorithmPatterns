# 2.14 Count Ways To Pick K Coins Divisible By M

> **Source:** [`src/main/kotlin/google/CountNumberOfWaysToPickKCoinsSumDivisibleByM.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/google/CountNumberOfWaysToPickKCoinsSumDivisibleByM.kt)
> **Pattern:** memoized (index, count, remainder) · **Core page**

## The Problem

Given $n$ distinct coins labeled `0` through `n - 1`, count the number of subsets of **exactly `k` coins** whose sum is **divisible by `m`**. Because the count can grow large, return the result modulo $10^9 + 7$.

- Constraints: $1 \le k \le n$; `m` is a positive 32-bit signed integer.

## Examples

```
Example 1
Input:  n = 4, k = 2, m = 3
Output: 2
Explanation:
  The coins are {0, 1, 2, 3}. Among all C(4, 2) = 6 pairs, the sums are
  {0,1}->1, {0,2}->2, {0,3}->3, {1,2}->3, {1,3}->4, and {2,3}->5.
  Exactly 2 subsets ({0, 3} and {1, 2}) have sums divisible by 3.

Example 2
Input:  n = 5, k = 3, m = 3
Output: 4
Explanation:
  The coins are {0, 1, 2, 3, 4}. Among all C(5, 3) = 10 triples, exactly 4
  have sums divisible by 3: {0, 1, 2} (sum 3), {0, 2, 4} (sum 6),
  {1, 2, 3} (sum 6), and {2, 3, 4} (sum 9).
```

<figure>
<img src="../figures/ch02_count_ways_to_pick_k_coins_divisible_by_m.svg" alt="Count Ways to Pick K Coins Divisible by M diagram"/>
</figure>

## Intuition: Three-Dimensional State with Modular Residue Carry

Consider the first example with `n = 4` coins labeled `{0, 1, 2, 3}`, target count `k = 2`, and divisor `m = 3`. Scanning the coins from `0` to `3`, each coin is either skipped or picked, and divisibility by `3` depends solely on the running remainder modulo `3` rather than the raw sum. Picking coin `0` (remainder `0`) and coin `3` (remainder `(0 + 3) % 3 = 0`) finishes on remainder `0`, and picking coin `1` (remainder `1`) followed by coin `2` (remainder `(1 + 2) % 3 = 0`) likewise finishes on remainder `0`, yielding `2` valid subsets. Any two partial choices that reach the same coin index with the same number of picks remaining and the same remainder modulo `3` admit the exact same valid completions, so their counts collapse into a single subproblem.

### Why Exhaustive Enumeration and Greedy Selection Fail

Exhaustive enumeration inspects all $\binom{n}{k}$ subsets of size $k$ chosen from $n$ coins and checks whether each sum is divisible by $m$. Even for moderate inputs, this binomial coefficient explodes: $\binom{30}{15} = 155{,}117{,}520$, and $\binom{50}{25} > 10^{14}$. A greedy selection strategy does not apply because divisibility modulo $m$ is a global congruence constraint that depends on the collective residue of all $k$ chosen coins rather than any local ordering of individual coins.

### Modular Homomorphism and Minimal Sufficient State

Let `n` denote the total number of coins (`0` through `n - 1`) and `m` denote the positive divisor. Counting subsets subject to both a cardinality constraint and a divisibility constraint requires tracking three state dimensions in the subproblem `solve(idx, k, rem)`, which returns the number of ways to pick `k` coins from the suffix `idx..n - 1` so that the final sum, starting from current residue `rem`, is divisible by `m`:

- `idx`: the current coin index under consideration ($0 \le \text{idx} \le n$);
- `k`: the number of coin selections still required;
- `rem`: the accumulated sum modulo `m` ($0 \le \text{rem} < m$), which is the sole residue needed to test divisibility by `m`.

Each coin `idx` is either excluded or included, yielding the binary-choice recurrence:

```
solve(idx, k, rem):
    k == 0        -> 1 iff rem == 0
    (n - idx) < k -> 0               (not enough coins left: pruning)
    else          -> solve(idx+1, k, rem)                 # skip coin idx
                  +  solve(idx+1, k-1, (rem + idx) % m)   # pick coin idx
```

In this recurrence, reaching `k == 0` checks whether the accumulated residue `rem` is `0` to record a valid subset, `(n - idx) < k` prunes branches that lack enough remaining coins, and the recursive step advances `idx` to `idx + 1` in both branches while leaving `(k, rem)` unchanged on a skip and decrementing `k` as `idx` is folded into `rem` modulo `m` on a pick.

**Compression via modular arithmetic:** Divisibility by `m` depends exclusively on `sum % m`. For any two integers $a$ and $b$ (such as a partial sum and the next selected coin value), modular addition satisfies the homomorphism $(a + b) \bmod m = ((a \bmod m) + (b \bmod m)) \bmod m$, which means reducing after every pick yields the exact same final remainder as reducing only at the end. Two partial subsets of the same size drawn from the same prefix that share the same residue `rem` have identical valid completions. Maintaining only `rem` rather than the raw partial sum (which can reach $n(n-1)/2 = O(n^2)$) compresses the third state dimension from $O(n^2)$ down to $m$, bounding the total state space by $O(n \cdot k \cdot m)$.

**Feasibility pruning (`(n - idx) < k`):** Only `n - idx` coins remain available from index `idx` onward. Whenever `n - idx < k`, no valid $k$-element completion exists, so the recursion returns `0` immediately without exploring infeasible subtrees. This mirrors the remaining-capacity feasibility check used in [11.2](../ch11-greedy/jump-game-ii.md).

**Zero-based coin labels:** Because the coins are indexed `0` through `n - 1`, selecting coin `idx` contributes value `idx` (not `idx + 1`) to the running sum, updating the residue to `(rem + (idx % m)) % m`.

<div class="callout keyidea">
<span class="label">Key idea</span>
Because <code>(a + b) % m == ((a % m) + (b % m)) % m</code>, replacing the raw partial sum with its modular residue <code>rem in [0, m - 1]</code> preserves exact divisibility semantics while collapsing the state space from <code>O(n^3 * k)</code> down to <code>O(n * k * m)</code>.
</div>

### State Progression Table

For `n = 4, k = 2, m = 3` (coins `{0, 1, 2, 3}`), let `dp[picked][rem]` denote the number of subsets of size `picked` chosen from the coins processed so far whose sum has remainder `rem` modulo `m` (with `r` indexing the three possible remainders `0`, `1`, and `2`). Tracking `dp[picked][rem]` after considering each coin `idx = 0, 1, 2, 3` shows how counts accumulate across `(picked, rem)` states:

| After Coin `idx` | `picked=0` (`r=0,1,2`) | `picked=1` (`r=0,1,2`) | `picked=2` (`r=0,1,2`) | Valid 2-Coin Subsets (`r = 0`) |
|---|---|---|---|---|
| Init | `[1, 0, 0]` | `[0, 0, 0]` | `[0, 0, 0]` | none |
| Coin `0` (`0 % 3 = 0`) | `[1, 0, 0]` | `[1, 0, 0]` | `[0, 0, 0]` | none |
| Coin `1` (`1 % 3 = 1`) | `[1, 0, 0]` | `[1, 1, 0]` | `[0, 1, 0]` | none |
| Coin `2` (`2 % 3 = 2`) | `[1, 0, 0]` | `[1, 1, 1]` | `[1, 1, 1]` | `{1, 2}` (`1 + 2 = 3`) |
| Coin `3` (`3 % 3 = 0`) | `[1, 0, 0]` | `[2, 1, 1]` | `[2, 2, 2]` | `{1, 2}`, `{0, 3}` |

The final entry `dp[2][0] = 2` matches the two valid pairs `{0, 3}` and `{1, 2}`.

<div class="callout warn">
<span class="label">Boundary Condition</span>
Check <code>k == 0</code> <em>before</em> <code>idx == n</code>: when the final coin <code>n - 1</code> is picked as the <code>k</code>-th coin, the recursive call enters <code>(n, 0, rem)</code>, which must return <code>1</code> if <code>rem == 0</code> rather than being rejected as out of bounds. In addition, apply <code>% 1_000_000_007</code> immediately after summing <code>skip + pick</code> to avoid 32-bit signed integer overflow.
</div>

## Approach 1: Exhaustive Subset Enumeration

Generating all $\binom{n}{k}$ subsets and testing each sum modulo `m` is exact, but its combinatorial growth makes it infeasible even for moderate inputs such as $n = 30, k = 15$.

## Approach 2: Memoized Dynamic Programming over `(idx, k, rem)` (Optimal)

```kotlin
fun countWays(n: Int, k: Int, m: Int): Int {
    val mod = 1_000_000_007
    data class State(val idx: Int, val k: Int, val rem: Int)

    val _cache = mutableMapOf<State, Int>()

    fun solve(idx: Int, k: Int, rem: Int): Int =
        _cache.getOrPut(State(idx, k, rem)) {
            when {
                k == 0 -> if (rem == 0) 1 else 0
                // Pruning: if coins remaining (n - idx) < coins needed (k), stop
                (n - idx) < k || idx == n -> 0
                else -> {
                    val skip = solve(idx + 1, k, rem)
                    val pick = solve(idx + 1, k - 1, (rem + (idx % m)) % m)
                    (skip + pick) % mod
                }
            }
        }

    return solve(0, k, 0)
}
```

```java
import java.util.*;

public class CountWaysToPickKCoinsDivisibleByM {
    private static final int MOD = 1_000_000_007;

    /**
     * @param n number of coins (0..n-1)
     * @param k coins to pick
     * @param m divisor
     * @return  ways to pick k coins with sum divisible by m
     */
    public int countWays(int n, int k, int m) {
        Map<String, Integer> memo = new HashMap<>();
        return solve(0, k, 0, n, m, memo);
    }

    private int solve(int idx, int k, int rem, int n, int m, Map<String, Integer> memo) {
        if (k == 0) return rem == 0 ? 1 : 0;
        if (n - idx < k || idx == n) return 0;

        String key = idx + "," + k + "," + rem;
        if (memo.containsKey(key)) return memo.get(key);

        int skip = solve(idx + 1, k, rem, n, m, memo);
        int pick = solve(idx + 1, k - 1, (rem + idx) % m, n, m, memo);
        int result = (skip + pick) % MOD;
        memo.put(key, result);
        return result;
    }
}
```

```cpp
#include <cstring>

class CountWaysToPickKCoinsDivisibleByM {
    long long memo[31][31][31];
    int n, m, k;
    const long long MOD = 1'000'000'007LL;

    long long solve(int idx, int left, int rem) {
        if (left == 0) return rem == 0 ? 1 : 0;
        if (n - idx < left || idx == n) return 0;
        if (memo[idx][left][rem] != -1) return memo[idx][left][rem];

        long long skip = solve(idx + 1, left, rem);
        long long pick = solve(idx + 1, left - 1, (rem + idx) % m);
        return memo[idx][left][rem] = (skip + pick) % MOD;
    }

public:
    /**
     * @param n number of coins (0..n-1)
     * @param k coins to pick
     * @param m divisor
     * @return  ways to pick k coins with sum divisible by m
     */
    int countWays(int n, int k, int m) {
        this->n = n; this->k = k; this->m = m;
        std::memset(memo, -1, sizeof memo);
        return (int)solve(0, k, 0);
    }
};
```

```python
from functools import lru_cache

MOD = 1_000_000_007

def count_ways(n: int, k: int, m: int) -> int:
    """
    @param n: number of coins (0..n-1)
    @param k: coins to pick
    @param m: divisor
    @return:  ways to pick k coins with sum divisible by m
    """
    @lru_cache(None)
    def solve(idx: int, left: int, rem: int) -> int:
        if left == 0:
            return 1 if rem == 0 else 0
        if n - idx < left or idx == n:
            return 0                        # not enough coins left — pruning

        skip = solve(idx + 1, left, rem)
        pick = solve(idx + 1, left - 1, (rem + idx) % m)
        return (skip + pick) % MOD

    return solve(0, k, 0)
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param n number of coins (0..n-1)
    /// @param k coins to pick
    /// @param m divisor
    /// @return  ways to pick k coins with sum divisible by m
    pub fn count_ways(n: i32, k: i32, m: i32) -> i32 {
        const MOD: i64 = 1_000_000_007;
        let mut memo: HashMap<(i32, i32, i32), i64> = HashMap::new();

        fn solve(idx: i32, left: i32, rem: i32, n: i32, m: i32,
                 memo: &mut HashMap<(i32, i32, i32), i64>) -> i64 {
            if left == 0 { return if rem == 0 { 1 } else { 0 }; }
            if n - idx < left || idx == n { return 0; }      // pruning

            if let Some(&v) = memo.get(&(idx, left, rem)) { return v; }
            let skip = solve(idx + 1, left, rem, n, m, memo);
            let pick = solve(idx + 1, left - 1, (rem + idx) % m, n, m, memo);
            let v = (skip + pick) % MOD;
            memo.insert((idx, left, rem), v);
            v
        }

        solve(0, k, 0, n, m, &mut memo) as i32
    }
}
```

## Dry Run

**Input:** `n = 4, k = 2, m = 3` (coins `{0, 1, 2, 3}`, selecting 2 coins with `sum % 3 == 0`).

```
enumerate (idx strictly increasing): pairs {0,3} -> 0+3=3 ✓, {1,2} -> 3 ✓.
All other pairs: 0+1=1, 0+2=2, 1+3=4≡1, 2+3=5≡2 -> fail.  Answer: 2.

DP path (abridged): solve(0,2,0)
  skip -> solve(1,2,0): eventually counts pairs among {1,2,3}: {1,2} ✓ -> 1
  pick -> solve(1,1,0%3=0): counts pairs starting with coin 0:
            pick coin 1 -> solve(2,0,1): rem 1 != 0 -> 0
            pick coin 2 -> solve(3,0,2): 0
            pick coin 3 -> solve(4,0,3%3=0): 1  -> the {0,3} pair ✓
  total = 1 + 1 = 2 ✓
```

The trace demonstrates modular state compression in practice: selecting coin `3` adds `3 % 3 = 0`, transitioning to `(4, 0, 0)` to confirm `{0, 3}` without ever storing the unreduced sum. Meanwhile, the feasibility guard `(n - idx) < left` terminates impossible branches (such as attempting to pick two coins when only one remains) in constant time.

## Complexity

**Time.** There are at most $n \cdot k \cdot m$ reachable states `(idx, k, rem)` across `n` coins, `k` picks, and `m` remainders, and each state is resolved in $O(1)$ time by combining its `skip` and `pick` transitions:

$$
T(n, k, m) = O(n \cdot k \cdot m)
$$

Every distinct `(idx, k, rem)` entry in the memoization table is evaluated at most once and reused in constant time on subsequent visits.

**Space.** The memoization table holds at most $O(n \cdot k \cdot m)$ entries, and the recursion stack depth is $O(n)$:

$$
S(n, k, m) = O(n \cdot k \cdot m)
$$

Because $n \cdot k \cdot m$ dominates the $O(n)$ call stack, total auxiliary memory scales with the number of cached three-dimensional states.

## Variants and Follow-Ups

- **Target Sum (`array/dp/TargetSum.kt`):** Uses the same index-and-accumulator memoization structure, replacing the modular residue with a signed running sum.
- **Partition Equal Subset Sum ([2.6](partition-equal-subset-sum.md)):** Solves a subset-sum reachability problem without a fixed cardinality axis `k`.
- **State-Space Compression Analysis:** Because `sum % m` is a homomorphism under addition, replacing the raw partial sum with its residue modulo `m` loses no information required for divisibility while shrinking the third axis from $O(n^2)$ to $m$. Without modular reduction, the state space expands to $O(n^3 \cdot k)$.
