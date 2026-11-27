# 1.1 Koko Eating Bananas

> **Source:** [`src/main/kotlin/binarysearch/KokoEatingBanana.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/KokoEatingBanana.kt)
> **Pattern:** binary search on the answer · **Core page**

## The Problem

There are `n` piles of bananas, where the `i`-th pile contains `piles[i]` bananas. The guards will return in `h` hours. Koko chooses a constant integer eating speed `k` (bananas per hour). During each hour, she selects one pile and eats up to `k` bananas from it. If the pile has fewer than `k` bananas, she finishes that pile and does not eat from any other pile during the remainder of that hour.

Determine the **minimum** integer eating speed `k` such that Koko can finish all piles within `h` hours.

- Constraints: $1 \le n \le 10^4$, $n \le h \le 10^9$, $1 \le piles[i] \le 10^9$.

## Examples

```
Example 1
Input:  piles = [3, 6, 7, 11], h = 8
Output: 4
Explanation: at k = 4:  pile 3 → 1h, pile 6 → 2h, pile 7 → 2h, pile 11 → 3h. Total = 8h. ✓
             at k = 3:  3→1h, 6→2h, 7→3h, 11→4h. Total = 10h > 8. ✗
             So 4 is the minimum speed that works.

Example 2
Input:  piles = [30, 11, 23, 4, 20], h = 5
Output: 30
Explanation: with only 5 hours, Koko must finish each pile in exactly 1 hour → k = 30 (max pile).
```

<figure>
<img src="../figures/ch01_koko_eating_bananas.svg" alt="Koko Eating Bananas diagram"/>
</figure>

## Intuition: Searching the Answer Space

Suppose Koko has piles `[3, 6, 7, 11]` and `8` hours. Before thinking about formulas, test a single concrete speed: say `4` bananas per hour.
- The pile of `3` finishes in `1` hour.
- The pile of `6` needs `2` hours (4 in the first hour, 2 in the second).
- The pile of `7` needs `2` hours (4, then 3).
- The pile of `11` needs `3` hours (4, 4, then 3).

That adds up to `1 + 2 + 2 + 3 = 8` hours, which fits inside the 8-hour budget. Now ask two direct questions:

1. **If speed `4` finishes in time, could speed `5`, `6`, or `11` ever fail?** No. Eating faster can only finish each pile in the same number of hours or fewer.
2. **If speed `3` takes `10` hours (too slow), could speed `2` or `1` ever succeed?** No. Eating slower only adds more hours.

This single observation splits every possible speed from `1` up to the largest pile (`11`) into two clean halves: a left region that is always too slow, and a right region that always finishes in time. Define the feasibility predicate $P(k)$ to be true if and only if speed $k$ finishes all piles within `h` hours. Eating faster than the largest pile (`11`) never helps because each pile still consumes at least one full hour, so `max(piles)` is always a valid upper bound.

```
speed k:   1  2  3 | 4  5  6  7  8  9 10 11
fits 8h?:  F  F  F | T  T  T  T  T  T  T  T
                     ^
                 minimum valid speed = 4
```

Testing speeds one by one (`k = 1, 2, 3, ...`) would check up to a billion speeds when piles hold $10^9$ bananas. Because the yes/no answer flips from false to true at a single boundary, binary search tests the midpoint speed, discards half of all remaining speeds on every check, and reaches the exact minimum in roughly 30 checks ($\lceil \log_2(10^9) \rceil$).

<div class="callout keyidea">
<span class="label">Key idea</span>

For a single pile of size `p` at speed `k`, the hours needed is integer ceiling division `(p + k - 1) / k`. Checking whether a candidate speed finishes within `h` hours takes one linear pass over the piles, and binary search over `[1, max(piles)]` finds the smallest feasible speed in $O(n \log \max(\text{piles}))$ time.

</div>

The table below traces how the candidate interval `[left, right]` contracts on `piles = [3, 6, 7, 11]`, `h = 8`:

| Step | `left` | `right` | `mid` (`k`) | Per-pile hours `[3, 6, 7, 11]` | Total hours | `<= 8`? | Next `[left, right]` |
|---|---|---|---|---|---|---|---|
| 1 | `1` | `11` | `6` | `[1, 1, 2, 2]` | `6` | `true` | `[1, 6]` |
| 2 | `1` | `6` | `3` | `[1, 2, 3, 4]` | `10` | `false` | `[4, 6]` |
| 3 | `4` | `6` | `5` | `[1, 2, 2, 3]` | `8` | `true` | `[4, 5]` |
| 4 | `4` | `5` | `4` | `[1, 2, 2, 3]` | `8` | `true` | `[4, 4]` -> return `4` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Two integer overflow pitfalls occur when <code>piles[i]</code> and <code>k</code> approach <code>10^9</code>. First, the numerator <code>pile + k - 1</code> can approach <code>2 * 10^9</code> and overflow 32-bit signed arithmetic if <code>pile</code> and <code>k</code> are near <code>Int.MAX_VALUE</code>; widening to 64-bit integers (<code>(pile + k - 1L) / k</code>) or rewriting as <code>(pile - 1) / k + 1</code> (valid for <code>pile &gt;= 1</code>) prevents numerator overflow. Second, when <code>k = 1</code> and <code>n = 10^4</code> with <code>piles[i] = 10^9</code>, <code>totalHours</code> can reach <code>10^13</code>, so accumulating into a 64-bit integer is required in fixed-width languages.

</div>

## Approach 1: Brute force (linear scan over speeds)

Test $k = 1, 2, 3, \dots$ sequentially and return the first speed that satisfies the time budget.

```python
def min_eating_speed(piles: list[int], h: int) -> int:
    """O(R) candidate speeds × O(n) check each = O(R·n). Too slow for R up to 1e9."""

    for k in range(1, max(piles) + 1):
        if sum((p + k - 1) // k for p in piles) <= h:
            return k

    return max(piles)
```

- **Time:** $O(R \cdot n)$ where $R = \max(piles)$, reaching $10^{13}$ operations under the stated constraints. This exceeds practical time limits.
- **Space:** $O(1)$.

An exhaustive scan ignores the monotonicity of $P(k)$; the optimal algorithm exploits it directly.

## Approach 2: Binary search on the answer (optimal)

```kotlin
/**
 * @param piles the number of bananas in each pile (1..1e9 each)
 * @param h     the number of hours the guards are away (h >= piles.size)
 * @return      the minimum integer eating speed k (bananas/hour) such that
 *              Koko can finish all piles within h hours
 */
fun minEatingSpeed(piles: IntArray, h: Int): Int {
    var left = 1                      // too slow to be feasible, but a valid lower bound
    var right = piles.maxOrNull()!!   // always feasible: one hour per pile at most

    while (left < right) {            // Template A: find first true
        val mid = left + (right - left) / 2
        if (canEatAllBananas(piles, h, mid)) {
            right = mid               // feasible -> try slower
        } else {
            left = mid + 1            // infeasible -> must go faster
        }
    }
    return left
}

/**
 * @param piles the pile sizes
 * @param h     the hour budget
 * @param k     the candidate speed to test
 * @return      true iff sum of ceil(pile / k) over all piles is <= h
 */
private fun canEatAllBananas(piles: IntArray, h: Int, k: Int): Boolean {
    var totalHours = 0
    for (pile in piles) {
        totalHours += (pile + k - 1) / k   // ceiling division without floating point
    }
    return totalHours <= h
}
```

```java
public class KokoEatingBanana {
    /**
     * @param piles the number of bananas in each pile
     * @param h     the number of hours the guards are away (h >= piles.length)
     * @return      the minimum integer speed k such that all piles finish within h hours
     */
    public int minEatingSpeed(int[] piles, int h) {
        int left = 1;
        int right = 0;

        for (int pile : piles) right = Math.max(right, pile);   // max pile = always-feasible speed

        while (left < right) {
            int mid = left + (right - left) / 2;                // overflow-safe midpoint
            if (canEatAllBananas(piles, h, mid)) {
                right = mid;                                    // feasible -> slow down
            } else {
                left = mid + 1;                                 // infeasible -> speed up
            }
        }

        return left;
    }

    /**
     * @param piles the pile sizes
     * @param h     the hour budget
     * @param k     candidate speed to test
     * @return      true iff sum of ceil(pile / k) over all piles is <= h
     */
    private boolean canEatAllBananas(int[] piles, int h, int k) {
        long totalHours = 0;

        for (int pile : piles) {
            totalHours += (pile + k - 1L) / k;                  // 1L avoids overflow on the +k-1
        }

        return totalHours <= h;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class KokoEatingBanana {
public:
    /**
     * @param piles the number of bananas in each pile
     * @param h     the number of hours the guards are away (h >= piles.size())
     * @return      the minimum integer speed k such that all piles finish within h hours
     */
    int minEatingSpeed(const std::vector<int>& piles, int h) {
        int left = 1;
        int right = *std::max_element(piles.begin(), piles.end());  // always-feasible speed

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (canEatAllBananas(piles, h, mid)) {
                right = mid;
            } else {
                left = mid + 1;
            }
        }

        return left;
    }

private:
    /**
     * @param piles the pile sizes
     * @param h     the hour budget
     * @param k     candidate speed to test
     * @return      true iff sum of ceil(pile / k) over all piles is <= h
     */
    bool canEatAllBananas(const std::vector<int>& piles, int h, int k) {
        long long totalHours = 0;

        for (int pile : piles) {
            totalHours += (pile + k - 1LL) / k;   // integer ceiling division
        }

        return totalHours <= h;
    }
};
```

```python
def min_eating_speed(piles: list[int], h: int) -> int:
    """
    @param piles: the number of bananas in each pile
    @param h:     the number of hours the guards are away (h >= len(piles))
    @return:      the minimum integer speed k such that all piles finish within h hours
    """
    left, right = 1, max(piles)          # right = always-feasible speed

    while left < right:
        mid = left + (right - left) // 2
        if can_eat_all(piles, h, mid):
            right = mid                  # feasible -> try slower
        else:
            left = mid + 1               # infeasible -> must go faster

    return left

def can_eat_all(piles: list[int], h: int, k: int) -> bool:
    """
    @param piles: the pile sizes
    @param h:     the hour budget
    @param k:     candidate speed to test
    @return:      True iff sum of ceil(pile / k) over all piles is <= h
    """
    total_hours = sum((pile + k - 1) // k for pile in piles)   # ceiling division
    return total_hours <= h
```

```rust
impl Solution {
    /// @param piles the number of bananas in each pile
    /// @param h     the number of hours the guards are away (h >= piles.len())
    /// @return      the minimum integer speed k such that all piles finish within h hours
    pub fn min_eating_speed(piles: Vec<i32>, h: i32) -> i32 {
        let Some(&max_pile) = piles.iter().max() else {
            return 0;
        };

        let mut left: u64 = 1;
        let mut right: u64 = max_pile as u64;

        while left < right {
            let mid: u64 = left + (right - left) / 2;
            let hours: u64 = piles.iter().map(|&p| (p as u64).div_ceil(mid)).sum();

            if hours <= h as u64 {
                right = mid;
            } else {
                left = mid + 1;
            }
        }

        left as i32
    }
}
```

## Dry run


<figure>
<img src="../figures/ch01_koko_eating_bananas_trace.svg" alt="Koko Eating Bananas interval bisection trace"/>
</figure>
**Input:** `piles = [3, 6, 7, 11]`, `h = 8`. Candidate space $[1, 11]$:

```
left=1  right=11  mid=6  -> hours(6) = 1+1+2+2 = 6 <= 8  FEASIBLE -> right=6
left=1  right=6   mid=3  -> hours(3) = 1+2+3+4 = 10 > 8  NOT      -> left=4
left=4  right=6   mid=5  -> hours(5) = 1+2+2+3 = 8  <= 8  FEASIBLE -> right=5
left=4  right=5   mid=4  -> hours(4) = 1+2+2+3 = 8  <= 8  FEASIBLE -> right=4
left=4  right=4   -> loop ends, return 4
```

The table below verifies the feasibility calculation for the two critical midpoints:

| Speed $k$ | pile 3 | pile 6 | pile 7 | pile 11 | total hours | vs $h=8$ |
|---|---|---|---|---|---|---|
| 3 | $\lceil 3/3 \rceil=1$ | $\lceil 6/3 \rceil=2$ | $\lceil 7/3 \rceil=3$ | $\lceil 11/3 \rceil=4$ | **10** | infeasible ✗ |
| 4 | $\lceil 3/4 \rceil=1$ | $\lceil 6/4 \rceil=2$ | $\lceil 7/4 \rceil=2$ | $\lceil 11/4 \rceil=3$ | **8** | feasible ✓ |

The search never evaluates speeds 1, 2, or 7 to 11, discarding them in 4 halving steps instead of inspecting up to 11 candidates.

**Invariant preservation:** `right` starts at $\max(piles)$ (always feasible, since each pile takes at most one hour) and only moves downward onto feasible midpoints. Every value strictly below `left` has been proven infeasible. Consequently, when `left == right`, that single value is the minimum feasible speed.

## Complexity

**Time.** Let $R = \max(\text{piles})$ denote the largest pile size (the upper bound of the speed range). Each iteration executes `canEatAllBananas` in $O(n)$ time (one linear pass with constant-time integer division). The search space $[1, R]$ has size $R$ and is halved $\lceil \log_2 R \rceil$ times:

$$
T(n) = n \cdot \log_2 R = O(n \log R)
$$

This product represents one linear scan over all $n$ piles for each midpoint speed tested by the binary search. For $n \le 10^4$ and $R \le 10^9$, this requires approximately $10^4 \times 30 = 3 \times 10^5$ operations.

**Space.** Four scalar variables beyond the input array: $O(1)$ auxiliary space.

## Variants & follow-ups

- **Capacity To Ship Packages Within D Days** ([1.2](capacity-to-ship-packages.md)): identical binary-search structure, with a greedy day-packing feasibility check.
- **Minimum Number of Taps to Water a Garden** ([`src/main/kotlin/array/greedy/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/array/greedy/)): monotone answer space paired with a greedy interval-covering check.
- **House Robber IV** ([1.10](house-robber-iv.md)): binary search over a capability threshold paired with a greedy non-adjacent selection check.
- **Follow-up question:** What if `h` equals `n`? The search range remains valid because $k = \max(piles)$ is feasible and requires exactly $n$ hours, so the loop converges directly to $\max(piles)$.
- **Follow-up question:** Prove the integer ceiling-division identity. Writing $a = qb + r$ with $0 \le r < b$, the expression $\lfloor (a + b - 1) / b \rfloor = q + \lfloor (r + b - 1) / b \rfloor$ equals $q$ when $r = 0$ and $q + 1$ when $1 \le r < b$, matching $\lceil a / b \rceil$ in all cases.
