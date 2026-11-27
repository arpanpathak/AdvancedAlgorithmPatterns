# 3.51 Maximum Population Year

> **Source:** [`src/main/kotlin/array/sweepline/MaximumPopulationYear.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/sweepline/MaximumPopulationYear.kt)
> **Pattern:** difference map sweep · **Core page**

## The Problem

Given a two-dimensional integer array `logs` where `logs[i] = [birth_i, death_i]` records the birth and death years of person $i$, return the **earliest** year with the maximum alive population. A person is counted as alive in year $y$ if and only if $\text{birth}_i \le y < \text{death}_i$.

- Constraints: all years lie within $[1950, 2050]$.

## Examples

```
Example 1
Input:  logs = [[1993, 1999], [2000, 2010]]
Output: 1993
Explanation: Person 0 is alive during [1993, 1998] and person 1 during [2000, 2009].
  Because their lifespans do not overlap, the peak population is 1, and the earliest
  year with population 1 is 1993.

Example 2
Input:  logs = [[1950, 1961], [1960, 1971], [1970, 1981]]
Output: 1960
Explanation: Alive intervals are [1950, 1960], [1960, 1970], and [1970, 1980].
  Population reaches the maximum of 2 in years 1960 (persons 0 and 1) and 1970
  (persons 1 and 2); returning the earliest peak year gives 1960.
```

<figure>
<img src="../figures/ch03_maximum_population_year.svg" alt="Maximum Population Year diagram"/>
</figure>

## Intuition: Sweep-Line Difference Accumulation

Consider `logs = [[1993, 1999], [2000, 2010]]`. Rather than incrementing a counter for every individual year from `1993` through `1998` and from `2000` through `2009`, record only the years where the population changes: `+1` at `1993` when the first person is born, `-1` at `1999` when that person dies and stops being counted, `+1` at `2000`, and `-1` at `2010`. Walking forward chronologically while maintaining a running total reconstructs the exact headcount at every year: `1` across `1993..1998`, dropping to `0` in `1999`, rising back to `1` across `2000..2009`, and returning to `0` in `2010`. Because ties favor the earliest year, `1993` remains the peak year even when `2000` also reaches population `1`.

By contrast, a direct counting baseline iterates over every year $y \in [1950, 2050]$ and scans all $n$ lifespan records to count how many satisfy $\text{birth}_i \le y < \text{death}_i$, requiring $O(n \cdot Y)$ time where $Y$ is the width of the year domain ($Y = 101$ here). Updating every individual year inside each person's lifespan interval incurs the same $O(n \cdot Y)$ cost, which degrades rapidly if the year span expands.

Applying the difference-sweep technique from [11.21](../ch11-greedy/car-pooling.md) reduces each half-open lifespan interval $[\text{birth}_i, \text{death}_i)$ to two constant-time endpoint events in a difference map `deltas`: a $+1$ entry delta at $\text{birth}_i$ and a $-1$ exit delta at $\text{death}_i$. Let $t$ index calendar years and let $\text{deltas}[t]$ denote the net population change occurring in year $t$. Because person $i$ contributes $+1$ for every year from $\text{birth}_i$ through $\text{death}_i - 1$ and $0$ thereafter, the alive population in any year $y$ equals the prefix sum of all deltas up to $y$:

$$
\text{population}(y) = \sum_{t \le y} \text{deltas}[t]
$$

In the algorithm, sweeping `year` chronologically from `minYear` to `maxYear` and executing `population += deltas[year]` evaluates this prefix sum incrementally in $O(1)$ time per year; updating `resultYear` only when `population > maxPopulation` guarantees that ties retain the earliest peak year.

```kotlin
val deltas = mutableMapOf<Int, Int>()
var (minYear, maxYear) = Int.MAX_VALUE to Int.MIN_VALUE

for ((birth, death) in logs) {
    deltas[birth] = (deltas[birth] ?: 0) + 1
    deltas[death] = (deltas[death] ?: 0) - 1
    minYear = minOf(minYear, birth)
    maxYear = maxOf(maxYear, death)
}

var population = 0
var (maxPopulation, resultYear) = 0 to minYear
for (year in minYear..maxYear) {
    population += deltas[year] ?: 0
    if (population > maxPopulation) {
        maxPopulation = population
        resultYear = year
    }
}
return resultYear
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Representing each half-open interval $[\text{birth}_i, \text{death}_i)$ by two endpoint deltas ($+1$ at <code>birth</code>, $-1$ at <code>death</code>) converts $n$ range increments into $2n$ point updates. A single chronological prefix-sum sweep then recovers the exact population at every year in $O(n + Y)$ time.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Because a person is alive in year $y$ if and only if $\text{birth}_i \le y &lt; \text{death}_i$, the interval is half-open on the right and the decrement must occur at <code>death</code> rather than <code>death + 1</code>. When one person dies and another is born in the same year $y$, their $-1$ and $+1$ deltas combine into the exact net change at year $y$ before the peak comparison runs. Finally, the comparison must be strict (<code>population &gt; maxPopulation</code>) so that later years matching the same maximum do not overwrite the earliest peak year.

</div>

### State Progression Trace

Consider `logs = [[1993, 1999], [2000, 2010]]`, which produces endpoint deltas `{1993: +1, 1999: -1, 2000: +1, 2010: -1}`:

| Year | `deltas[year]` | Running `population` | `maxPopulation` | `resultYear` | Update Reason |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `1993` | `+1` | `1` | `1` | `1993` | `1 > 0`: new maximum |
| `1994..1998` | `0` | `1` | `1` | `1993` | Tie; retain earliest year |
| `1999` | `-1` | `0` | `1` | `1993` | First person exits at death year |
| `2000` | `+1` | `1` | `1` | `1993` | `1 > 1` is false; retain `1993` |
| `2001..2009` | `0` | `1` | `1` | `1993` | Tie; retain earliest year |
| `2010` | `-1` | `0` | `1` | `1993` | Second person exits at death year |

## Approach 1: Difference Map Sweep (Reference Implementation, Optimal)

```kotlin
class MaximumPopulationYear {
    /**
     * @param logs [birth, death] pairs
     * @return     earliest peak-population year
     */
    fun maximumPopulation(logs: Array<IntArray>): Int {
        val deltas = mutableMapOf<Int, Int>()
        var (minYear, maxYear) = Int.MAX_VALUE to Int.MIN_VALUE

        for ((birth, death) in logs) {
            deltas[birth] = (deltas[birth] ?: 0) + 1
            deltas[death] = (deltas[death] ?: 0) - 1
            minYear = minOf(minYear, birth)
            maxYear = maxOf(maxYear, death)
        }

        var population = 0
        var (maxPopulation, resultYear) = 0 to minYear

        for (year in minYear..maxYear) {
            population += deltas[year] ?: 0
            if (population > maxPopulation) {
                maxPopulation = population
                resultYear = year
            }
        }
        return resultYear
    }
}
```

```java
import java.util.*;

public class MaximumPopulationYear {
    /**
     * @param logs [birth, death] pairs
     * @return     earliest peak-population year
     */
    public int maximumPopulation(int[][] logs) {
        int[] delta = new int[2051];

        for (int[] log : logs) {
            delta[log[0]]++;
            delta[log[1]]--;
        }

        int population = 0, best = 0, year = 1950;

        for (int y = 1950; y <= 2050; y++) {
            population += delta[y];
            if (population > best) {
                best = population;
                year = y;
            }
        }

        return year;
    }
}
```

```cpp
#include <vector>
#include <array>

class MaximumPopulationYear {
public:
    /**
     * @param logs [birth, death] pairs
     * @return     earliest peak-population year
     */
    int maximumPopulation(std::vector<std::vector<int>>& logs) {
        std::array<int, 2051> delta{};

        for (auto& log : logs) {
            delta[log[0]]++;
            delta[log[1]]--;
        }

        int population = 0, best = 0, year = 1950;

        for (int y = 1950; y <= 2050; y++) {
            population += delta[y];
            if (population > best) { best = population; year = y; }
        }

        return year;
    }
};
```

```python
def maximum_population(logs: list[list[int]]) -> int:
    """
    @param logs: [birth, death] pairs
    @return:     earliest peak-population year
    """
    delta = [0] * 2051

    for birth, death in logs:
        delta[birth] += 1
        delta[death] -= 1

    population = best = 0
    year = 1950

    for y in range(1950, 2051):
        population += delta[y]
        if population > best:
            best = population
            year = y

    return year
```

```rust
impl Solution {
    /// @param logs [birth, death] pairs
    /// @return     earliest peak-population year
    pub fn maximum_population(logs: Vec<Vec<i32>>) -> i32 {
        let mut delta = vec![0i32; 2051];

        for log in &logs {
            delta[log[0] as usize] += 1;
            delta[log[1] as usize] -= 1;
        }

        let (mut population, mut best, mut year) = (0, 0, 1950);

        for y in 1950..=2050 {
            population += delta[y as usize];
            if population > best { best = population; year = y; }
        }

        year
    }
}
```

## Dry Run

**Input:** `logs = [[1993,1999],[2000,2010]]`.

```
deltas: 1993:+1, 1999:-1, 2000:+1, 2010:-1
sweep:  1993 -> pop=1 (new max, resultYear=1993)
        1994..1998 -> pop=1
        1999 -> pop=0
        2000 -> pop=1 (tie, not > 1, resultYear remains 1993)
Output: 1993
```

## Complexity

**Time.** Processing $n$ log entries and sweeping across the bounded $101$-year domain $[1950, 2050]$ runs in $O(n + 101)$ time; for a fixed input count over the bounded year span, the sweep itself is constant:

$$
T = O(101) = O(1)
$$

**Space.** The difference map or fixed-size delta array stores at most one entry per year in the bounded domain:

$$
S = O(1)
$$

## Variants and Follow-Ups

- **Car Pooling** ([11.21](../ch11-greedy/car-pooling.md)): applies the identical endpoint-delta difference sweep to track passenger occupancy along a linear route.
- **Interview follow-up:** "Why is the population decremented at `death` rather than `death + 1`?" Because the problem defines a person as alive in year $y$ if and only if $\text{birth} \le y < \text{death}$, the interval is half-open on the right. Decrementing at `death` removes the person from the running total in the exact year of death, excluding that year from the alive count.
