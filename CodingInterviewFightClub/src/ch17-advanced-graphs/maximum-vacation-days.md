# 17.18 Maximum Vacation Days

> **Source**: [`src/main/kotlin/graph/dp/MaximumVacationDays.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/dp/MaximumVacationDays.kt)
> **Pattern**: week-by-week DP over cities · **Core page**

## The Problem

Given a directed graph of $c$ cities labeled `0` through `c - 1` represented by a $c \times c$ binary adjacency matrix `flights` (where `flights[i][j] == 1` indicates a direct flight from city `i` to city `j` and `0` indicates no direct flight) and a $c \times w$ integer matrix `days` (where `days[city][week]` is the non-negative number of vacation days available in `city` during `0`-indexed `week`), compute the **maximum total vacation days** obtainable over all $w$ weeks starting in city `0` at the beginning of week `0`. At the start of each week, the traveler may either remain in the current city (even when `flights[city][city] == 0`) or take one direct flight to an adjacent city, and then collects the vacation days for the chosen city in that week.

- Constraints: $1 \le c \le 100$ cities; $1 \le w \le 20$ weeks; `flights[i][j]` $\in \{0, 1\}$; $0 \le \text{days}[i][j] \le 7$.

## Examples

```
Input:  flights = [[0,1,1],[1,0,1],[1,1,0]], days = [[1,3,1],[6,0,3],[3,3,3]]
Output: 12
Explanation: Starting at city 0, the traveler flies 0 -> 1 in week 0 (earning 6 days),
             flies 1 -> 2 in week 1 (earning 3 days), and stays in city 2 in week 2
             (earning 3 days). The total is 6 + 3 + 3 = 12, which is the maximum across
             all valid 3-week itineraries.

Input:  flights = [[0,0,0],[0,0,0],[0,0,0]], days = [[1,1,1],[7,7,7],[7,7,7]]
Output: 3
Explanation: No outgoing flights leave city 0, so the traveler must stay in city 0 for
             all 3 weeks despite cities 1 and 2 offering 7 days per week. Collecting
             days[0][0] + days[0][1] + days[0][2] = 1 + 1 + 1 yields 3 vacation days.
```

<figure>
<img src="../figures/ch17_maximum_vacation_days.svg" alt="Maximum Vacation Days diagram"/>
</figure>

## Intuition: Dynamic Programming Over City-Week States

Trace the 3-city, 3-week example where all cities connect to one another and `days = [[1, 3, 1], [6, 0, 3], [3, 3, 3]]`. Starting in city `0` at week `0`, flying to city `1` earns `6` vacation days in week `0`; in week `1`, staying in city `1` earns `0` whereas flying to city `2` earns `3`; in week `2`, staying in city `2` earns `3`, totaling `6 + 3 + 3 = 12`. Whether a traveler arrives in city `2` at the start of week `2` via `0 -> 1 -> 2` or `0 -> 0 -> 2`, the remaining decision for week `2` is identical, so caching the best future total for `(city, week)` collapses all overlapping itineraries into a single lookup.

### Why the Baseline Fails

Enumerating every valid city sequence over $w$ weeks across $c$ cities explores up to $c^w$ paths ($100^{20}$ in the worst case). Two itineraries that arrive at the same `city` at the start of the same `week` face the exact same remaining future choices, so re-exploring `(city, week)` along different histories wastes exponential work.

### The Structural Invariant

Because `week` increments strictly by 1 at every transition, the `(city, week)` pairs form a layered **directed acyclic graph (DAG)**. Let $N(\text{city})$ denote the set of cities reachable by a direct flight from `city` (`flights[city][next] == 1`), and let $\text{solve}(\text{city}, w)$ denote the maximum vacation days collectable from week $w$ through `numWeeks - 1` starting in `city`. The optimal substructure transitions over every allowed destination `next` (either staying in `city` or flying to a neighbor in $N(\text{city})$):

$$
\text{solve}(\text{city}, w) = \max_{\text{next} \in \{\text{city}\} \cup N(\text{city})} \bigl(\text{days}[\text{next}][w] + \text{solve}(\text{next}, w + 1)\bigr)
$$

In the recursive solver, `cache.getOrPut(State(city, week))` reuses the already computed optimal suffix whenever another itinerary reaches the same `(city, week)` pair, evaluating each of the $c \cdot w$ states once across at most $c$ candidate destinations for $O(c^2 w)$ total time.

```kotlin
data class State(val city: Int, val week: Int)
val cache = mutableMapOf<State, Int>()

fun solve(city: Int, week: Int): Int = cache.getOrPut(State(city, week)) {
    if (week == numWeeks) 0
    else {
        var best = 0
        // stay or fly from city to any neighbor
        for (next in 0 until numCities) {
            if (city == next || flights[city][next] == 1) {
                best = maxOf(best, days[next][week] + solve(next, week + 1))
            }
        }
        best
    }
}
return solve(0, 0)
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Viewing the time-expanded flight graph as a layered DAG of `(city, week)` states guarantees acyclicity even when `flights` contains directed cycles. Longest-path computation on this DAG reduces to $O(c^2 w)$ memoized dynamic programming.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Always include the stay-in-place transition `city == next` even when `flights[city][city] == 0`. Furthermore, remember that the traveler flies at the *start* of week `w` and collects `days[next][w]` in the destination city rather than `days[city][w]`.

</div>

### Intermediate State Progression (`flights = K3`, `days = [[1,3,1], [6,0,3], [3,3,3]]`)

| State `(city, week)` | Candidate `next` (`days[next][week] + solve(next, w+1)`) | Best Value |
|----------------------|----------------------------------------------------------|------------|
| `(any, 2)` | `0: 1`, `1: 3`, `2: 3` | `3` |
| `(any, 1)` | `0: 3 + 3 = 6`, `1: 0 + 3 = 3`, `2: 3 + 3 = 6` | `6` |
| `(0, 0)` | `0: 1 + 6 = 7`, `1: 6 + 6 = 12`, `2: 3 + 6 = 9` | `12` (`0 -> 1 -> 2 -> 2`) |

## Approach 1: Memoized Week-by-Week Dynamic Programming (Optimal)

```kotlin
class MaximumVacationDays {
    /**
     * @param flights adjacency matrix
     * @param days    days[city][week]
     * @return        max vacation days
     */
    fun maxVacationDays(flights: Array<IntArray>, days: Array<IntArray>): Int {
        val numCities = flights.size
        val numWeeks = days[0].size

        data class State(val city: Int, val week: Int)
        val cache = mutableMapOf<State, Int>()

        fun solve(city: Int, week: Int): Int = cache.getOrPut(State(city, week)) {
            if (week == numWeeks) 0
            else {
                var best = 0

                for (next in 0 until numCities) {
                    if (city == next || flights[city][next] == 1) {
                        best = maxOf(best, days[next][week] + solve(next, week + 1))
                    }
                }
                best
            }
        }

        return solve(0, 0)
    }
}
```

```java
import java.util.*;

public class MaximumVacationDays {
    private int[][] flights, days;
    private int[][] memo;

    private int solve(int city, int week) {
        if (week == days[0].length) return 0;
        if (memo[city][week] != -1) return memo[city][week];

        int best = 0;

        for (int next = 0; next < flights.length; next++) {
            if (city == next || flights[city][next] == 1) {
                best = Math.max(best, days[next][week] + solve(next, week + 1));
            }
        }

        return memo[city][week] = best;
    }

    /**
     * @param flights adjacency matrix
     * @param days    days[city][week]
     * @return        max vacation days
     */
    public int maxVacationDays(int[][] flights, int[][] days) {
        this.flights = flights;
        this.days = days;
        memo = new int[flights.length][days[0].length];

        for (int[] row : memo) Arrays.fill(row, -1);
        return solve(0, 0);
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MaximumVacationDays {
    int solve(int city, int week, std::vector<std::vector<int>>& flights,
              std::vector<std::vector<int>>& days, std::vector<std::vector<int>>& memo) {
        if (week == (int)days[0].size()) return 0;
        if (memo[city][week] != -1) return memo[city][week];

        int best = 0;

        for (int next = 0; next < (int)flights.size(); next++) {
            if (city == next || flights[city][next]) {
                best = std::max(best, days[next][week] + solve(next, week + 1, flights, days, memo));
            }
        }

        return memo[city][week] = best;
    }

public:
    /**
     * @param flights adjacency matrix
     * @param days    days[city][week]
     * @return        max vacation days
     */
    int maxVacationDays(std::vector<std::vector<int>>& flights, std::vector<std::vector<int>>& days) {
        int cities = flights.size(), weeks = days[0].size();
        std::vector<std::vector<int>> memo(cities, std::vector<int>(weeks, -1));
        return solve(0, 0, flights, days, memo);
    }
};
```

```python
def max_vacation_days(flights: list[list[int]], days: list[list[int]]) -> int:
    """
    @param flights: adjacency matrix
    @param days:    days[city][week]
    @return:        max vacation days
    """
    cities, weeks = len(flights), len(days[0])
    from functools import lru_cache

    @lru_cache(None)
    def solve(city: int, week: int) -> int:
        if week == weeks:
            return 0

        best = 0

        for nxt in range(cities):
            if city == nxt or flights[city][nxt]:
                best = max(best, days[nxt][week] + solve(nxt, week + 1))

        return best

    return solve(0, 0)
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param flights adjacency matrix
    /// @param days    days[city][week]
    /// @return        max vacation days
    pub fn max_vacation_days(flights: Vec<Vec<i32>>, days: Vec<Vec<i32>>) -> i32 {
        let (cities, weeks) = (flights.len(), days[0].len());
        let mut memo = HashMap::new();

        fn solve(city: usize, week: usize, flights: &Vec<Vec<i32>>, days: &Vec<Vec<i32>>,
                 memo: &mut HashMap<(usize, usize), i32>) -> i32 {
            if week == days[0].len() { return 0; }
            if let Some(&v) = memo.get(&(city, week)) { return v; }

            let mut best = 0;

            for nxt in 0..flights.len() {
                if city == nxt || flights[city][nxt] == 1 {
                    best = best.max(days[nxt][week] + solve(nxt, week + 1, flights, days, memo));
                }
            }
            memo.insert((city, week), best);
            best
        }

        solve(0, 0, &flights, &days, &mut memo)
    }
}
```

## Dry run

**Input:** the example.

```
solve(0,0): week 0 cities: stay 0 (days[0][0]=1), fly 1 (days[1][0]=6), fly 2 (days[2][0]=3).
  best path: 1 (6) -> week 1: stay 1 (0)? days[1][1]=0; fly 2 (days[2][1]=3) -> week 2: stay 2 (3): total 6+3+3=12.
Output: 12 ✓
```

## Complexity

**Time.** Cities² × weeks:

$$
T(c, w) = O(c^2 \cdot w)
$$

**Space.** The memo:

$$
S(c, w) = O(c \cdot w)
$$

## Variants & follow-ups

- **Interview follow-up:** When asked why the transition loop unifies staying and flying under the condition `city == next || flights[city][next] == 1`, note that treating `city == next` as an implicit self-loop allows a single relaxation loop to evaluate both remaining in place and taking a flight uniformly, avoiding duplicated transition logic and special cases.
