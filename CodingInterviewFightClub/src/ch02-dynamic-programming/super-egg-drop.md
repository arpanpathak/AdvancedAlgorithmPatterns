# 2.9 Super Egg Drop

> **Source:** [`src/main/kotlin/dynamic_programming/SuperEggDropping.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/SuperEggDropping.kt)
> **Pattern:** state-inversion DP · **Core technique: inverted state table**

## The Problem

Given `k` identical eggs and a building with `n` floors, an egg dropped from floor `f` **breaks** if `f >= F` (the unknown critical floor) and survives otherwise. A broken egg cannot be reused. Determine the **minimum number of drops** required in the worst case to identify `F` with certainty.

- Constraints: $1 \le k \le 100$, $1 \le n \le 10^4$.

## Examples

```
Example 1
Input:  k = 2, n = 6
Output: 3
Explanation:
  Drop the first egg from floor 3:
  - If it breaks, 1 egg remains to scan floors 1 and 2 linearly (at most 2 more drops -> 3 total).
  - If it survives, 2 eggs remain for floors 4..6: drop from floor 5, then test floor 4 or 6
    (at most 2 more drops -> 3 total).
  No strategy guarantees identifying F in 2 drops in the worst case.

Example 2
Input:  k = 3, n = 14
Output: 4
Explanation:
  With 3 eggs, 3 drops cover at most dp[3][3] = 7 floors (< 14), whereas
  4 drops cover dp[4][3] = dp[3][2] + dp[3][3] + 1 = 6 + 7 + 1 = 14 floors,
  so 4 drops is the worst-case minimum.
```

<figure>
<img src="../figures/ch02_super_egg_drop.svg" alt="Super Egg Drop diagram"/>
</figure>

## Intuition: invert the state space

Consider `k = 2` eggs and `n = 6` floors. Dropping the first egg from floor `3` splits the building into two smaller tests: if the egg breaks, `1` egg and `2` moves remain to check floors `1` and `2` linearly; if it survives, `2` eggs and `2` moves remain to test floors `4`, `5`, and `6` (dropping next from floor `5`). Either outcome finishes within `3` total drops. By contrast, a standard binary-search strategy fails whenever eggs are scarce. With $k = 1$ egg, dropping from the midpoint floor $\lfloor n / 2 \rfloor$ risks breaking the only egg and leaving floors $1 \dots \lfloor n / 2 \rfloor - 1$ impossible to test; certainty requires a linear upward scan of $n$ drops. Even with $k = 2$ eggs on $n = 100$ floors, a binary-search first drop at floor $50$ incurs a worst case of $1 + 49 = 50$ drops (if the first egg breaks), whereas spacing drops at decreasing intervals resolves $100$ floors in only $14$ drops.

To formalize the problem, let `k` be the number of available eggs, let `n` be the number of remaining floors, let `f` ($1 \le f \le n$) be the candidate floor chosen for the next drop, and let $\text{drops}(k, n)$ denote the minimum worst-case number of drops needed to determine the critical floor. The *direct* dynamic programming formulation obeys the recurrence:

$$
\text{drops}(k, n) = 1 + \min_{1 \le f \le n} \max\!\big(\underset{\text{breaks: k-1 eggs, f-1 floors below}}{\underbrace{\text{drops}(k-1, f-1)}}, \underset{\text{survives: k eggs, n-f floors above}}{\underbrace{\text{drops}(k, n-f)}}\big)
$$

For each `(k, n)` state, this recurrence scans every candidate drop floor `f` from `1` to `n`, takes the worse of the break subproblem `(k - 1, f - 1)` and the survive subproblem `(k, n - f)`, and selects the floor `f` that minimizes that worst-case cost.

Although correct, evaluating this recurrence directly requires scanning up to $n$ candidate drop floors for each of the $k \cdot n$ states, totaling $O(kn^2)$ time. For $k = 100$ and $n = 10^4$, that amounts to $100 \times 10^8 = 10^{10}$ operations, which exceeds practical time limits. Instead, the reference implementation uses an **inverted state** indexed by the number of eggs `eggs` and the number of allowed drops `moves`:

$$
dp[\text{eggs}][\text{moves}] = \text{maximum number of floors that can be decisively tested with } \text{eggs} \text{ eggs and } \text{moves} \text{ moves}
$$

Rather than asking how many moves `k` eggs require to test `n` floors, the inverted formulation asks **how many floors `k` eggs can cover in `m` moves**. Because floor coverage increases monotonically with `m`, the algorithm grows `m` one column at a time and stops at the smallest `m` such that `dp[k][m] >= n`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Inverting the objective and one state parameter removes the $O(n)$ inner minimization loop entirely. With `e` eggs and `m` moves, performing one drop at floor `dp[e - 1][m - 1] + 1` leaves exactly `dp[e - 1][m - 1]` decidable floors below (if it breaks) and `dp[e][m - 1]` decidable floors above (if it survives), turning an $O(n)$ transition into an $O(1)$ sum.


</div>

**The recurrence.** Let `e` be the number of available eggs (`1 <= e <= k`) and let `m` be the number of remaining moves (`m >= 1`). Perform one drop:

- If the egg **breaks**, `e - 1` eggs and `m - 1` moves remain, covering `dp[e - 1][m - 1]` floors *below* the drop floor.
- If the egg **survives**, `e` eggs and `m - 1` moves remain, covering `dp[e][m - 1]` floors *above* the drop floor.

Dropping from floor `dp[e - 1][m - 1] + 1` is therefore optimal (dropping any higher risks leaving an unresolvable gap below on a break, while dropping any lower wastes coverage below), yielding a total floor coverage of:

$$
dp[e][m] = dp[e-1][m-1] + 1 + dp[e][m-1]
$$

In the DP table, updating cell `(e, m)` sums three quantities in constant time: the diagonal predecessor `dp[e - 1][m - 1]` (floors below on a break), `1` for the tested floor itself, and the left neighbor `dp[e][m - 1]` (floors above on survival). Base cases are `dp[e][0] = 0` (zero moves cover zero floors) and `dp[0][m] = 0` (zero eggs cover zero floors), from which `dp[1][1] = 1`. Building the table column by column advances `moves` one unit at a time and terminates at the first column where `dp[k][moves] >= n`.

For `k = 3` and `n = 14`, the inverted coverage table `dp[eggs][moves]` evolves column by column as follows:

| `eggs \ moves` | `m = 0` | `m = 1` | `m = 2` | `m = 3` | `m = 4` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`e = 0`** | `0` | `0` | `0` | `0` | `0` |
| **`e = 1`** | `0` | `1` | `2` | `3` | `4` |
| **`e = 2`** | `0` | `1` | `3` | `6` | `10` |
| **`e = 3`** | `0` | `1` | `3` | `7` | **`14 >= 14`** |

At `moves = 4`, `dp[3][4] = dp[2][3] + dp[3][3] + 1 = 6 + 7 + 1 = 14`, which meets `n = 14` exactly on move `4` (whereas `4` eggs in `4` moves cover `dp[4][4] = 15` floors).

<div class="callout warn">
<span class="label">Boundary Condition</span>

The loop condition `while (dp[k][moves] < n)` must test strict inequality before incrementing `moves`, ensuring that `n = 0` returns `0` and that execution stops at the smallest `moves` achieving coverage at least `n`. When compressing the 2-D table to a 1-D array `dp[0..k]` (as in the Rust listing), the inner loop must iterate `eggs` in *descending* order (`k` down to `1`) so that `dp[eggs - 1]` still holds the value from column `moves - 1` rather than the freshly overwritten value from column `moves`.


</div>

**Why this outperforms the direct formulation:** Computing a single column `m` requires $O(k)$ time (one pass over the eggs). The outer loop executes `m` iterations, yielding $O(k \cdot m)$ time where `m` is the answer itself. In the worst case with $k = 1$, $m = n$; for $k \ge 2$, $m$ grows at most as $O(\sqrt{n})$, and for large $k$, as $O(\log n)$ (for example, $m = 14$ for $k = 2, n = 100$).

## Approach 1: Direct DP (baseline recurrence)

Evaluating the $\min\max$ recurrence over all floors takes $O(k n^2)$ time and $O(kn)$ space. It is suitable for small inputs and establishes the mathematical definition before inverting the state for $n \le 10^4$.

## Approach 2: Inverted-state DP (optimal)

```kotlin
/**
 * @param k the number of eggs available
 * @param n the number of floors in the building
 * @return  the minimum number of drops (worst case) to determine the critical floor
 */
fun superEggDrop(k: Int, n: Int): Int {
    // dp[eggs][moves] = max floors decidable with `eggs` eggs and `moves` moves.
    val dp = Array(k + 1) { IntArray(n + 1) }
    var moves = 0

    // Grow the number of moves until k eggs can cover all n floors.
    while (dp[k][moves] < n) {
        moves++
        for (eggs in 1..k) {
            dp[eggs][moves] = dp[eggs][moves - 1] + dp[eggs - 1][moves - 1] + 1
        }
    }
    return moves
}
```

```java
public class SuperEggDrop {
    /**
     * @param k the number of eggs available
     * @param n the number of floors in the building
     * @return  the minimum number of drops (worst case) to determine the critical floor
     */
    public int superEggDrop(int k, int n) {
        int[][] dp = new int[k + 1][n + 1];   // dp[eggs][moves] = floors coverable
        int moves = 0;

        while (dp[k][moves] < n) {
            moves++;

            for (int eggs = 1; eggs <= k; eggs++) {
                dp[eggs][moves] = dp[eggs][moves - 1] + dp[eggs - 1][moves - 1] + 1;
            }
        }

        return moves;
    }
}
```

```cpp
#include <vector>

class SuperEggDrop {
public:
    /**
     * @param k the number of eggs available
     * @param n the number of floors in the building
     * @return  the minimum number of drops (worst case) to determine the critical floor
     */
    int superEggDrop(int k, int n) {
        std::vector<std::vector<int>> dp(k + 1, std::vector<int>(n + 1, 0));
        int moves = 0;

        while (dp[k][moves] < n) {
            moves++;

            for (int eggs = 1; eggs <= k; eggs++) {
                dp[eggs][moves] = dp[eggs][moves - 1] + dp[eggs - 1][moves - 1] + 1;
            }
        }

        return moves;
    }
};
```

```python
def super_egg_drop(k: int, n: int) -> int:
    """
    @param k: the number of eggs available
    @param n: the number of floors in the building
    @return:  the minimum number of drops (worst case) to determine the critical floor
    """
    # dp[eggs][moves] = max floors decidable with `eggs` eggs and `moves` moves
    dp = [[0] * (n + 1) for _ in range(k + 1)]
    moves = 0

    while dp[k][moves] < n:
        moves += 1

        for eggs in range(1, k + 1):
            dp[eggs][moves] = dp[eggs][moves - 1] + dp[eggs - 1][moves - 1] + 1

    return moves
```

```rust
impl Solution {
    /// @param k the number of eggs available
    /// @param n the number of floors in the building
    /// @return  the minimum number of drops (worst case) to determine the critical floor
    pub fn super_egg_drop(k: i32, n: i32) -> i32 {
        let (k, n) = (k as usize, n as usize);
        let mut dp = vec![0usize; k + 1];
        let mut moves = 0;

        while dp[k] < n {
            moves += 1;

            for eggs in (1..=k).rev() {
                dp[eggs] += dp[eggs - 1] + 1;
            }
        }

        moves
    }
}
```

## Dry run: growth of the coverage table

**Input:** `k = 2`, `n = 6`. Table (rows represent eggs, columns represent moves):

```
        moves:   0   1   2   3
eggs=0          0   0   0   0
eggs=1          0   1   2   3        (1 egg, m moves covers m floors: linear scan)
eggs=2          0   1   3   6        (2 eggs, 3 moves covers 6 floors)
```

Trace the cells:

```
moves=1: dp[1][1] = dp[1][0] + dp[0][0] + 1 = 1
         dp[2][1] = dp[2][0] + dp[1][0] + 1 = 1
moves=2: dp[1][2] = 0 + 1 + 1 = 2          (1 egg: floors 1, 2)
         dp[2][2] = dp[2][1] + dp[1][1] + 1 = 1 + 1 + 1 = 3
moves=3: dp[2][3] = dp[2][2] + dp[1][2] + 1 = 3 + 2 + 1 = 6
```

Loop termination check: after `moves = 1`, `dp[2][1] = 1 < 6` (continue); after `moves = 2`, `dp[2][2] = 3 < 6` (continue); after `moves = 3`, `dp[2][3] = 6 >= 6`, so the algorithm returns **3**, matching the example.

**Decision strategy for 6 floors in 3 drops with 2 eggs:** Drop the first egg from floor `dp[1][2] + 1 = 3`. If it breaks, 1 egg and 2 moves remain to test floors 1 to 2 linearly. If it survives, 2 eggs and 2 moves remain to test floors 4 to 6, which by symmetry are decidable in 2 moves (dropping next from floor 5). Each drop resolves the chosen floor and partitions the remaining range into two independent subproblems, matching the recurrence sum.

## Complexity

**Time.** Let `k` be the number of eggs, `n` be the number of floors, and `m` be the minimum number of drops required (the returned answer). The outer loop executes `m` times, and each iteration performs $O(k)$ work:

$$
T(k, n) = O(k \cdot m), \qquad m = \text{the answer}
$$

Each iteration of the `while` loop increments `moves` by `1` and updates `k` entries (`eggs = 1..k`) in constant time per entry. The answer `m` grows slowly: for $k \ge 2$, it is $O(\sqrt{n})$ in the egg-constrained regime and $O(\log n)$ when $k$ is large (the binary-search regime). With $n = 10^4$ and $k \le 100$, this requires at most a few hundred column updates, compared to $k \cdot n^2 = 10^{10}$ operations for the direct recurrence.

**Space.** The full 2-D table allocates $(k + 1) \times (n + 1)$ entries (with $O(k \cdot m)$ populated). Because each column reads only the preceding column, the state compresses to $O(k)$ space using a single array updated in descending egg order (as shown in the Rust listing).

## Variants and follow-ups

- **Follow-up question:** "Why does 1 egg require exactly $n$ drops in the worst case?" With a single egg, a break leaves no eggs to test lower floors, forcing a linear scan starting from floor 1. In the coverage table, this corresponds to `dp[1][m] = m`.
- **Follow-up question:** "What does the $+1$ term in the recurrence represent?" The drop itself tests one specific floor, while the two recursive terms count the floors resolvable below and above that floor under the two outcomes.
- **Follow-up question:** "How does this relate to binary search?" With sufficiently many eggs ($k \ge \lceil \log_2(n + 1) \rceil$), the strategy reduces to binary search, where `dp[k][m] = 2^m - 1` (the recurrence telescopes to a geometric series). The table smoothly interpolates between linear search ($k = 1$) and binary search (unconstrained $k$).
