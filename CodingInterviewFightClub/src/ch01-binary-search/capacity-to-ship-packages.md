# 1.2 Capacity To Ship Packages Within D Days

> **Source:** [`src/main/kotlin/binarysearch/CapacityToShipPackageWithinDDays.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/CapacityToShipPackageWithinDDays.kt)
> **Pattern:** binary search on the answer · **Core page**

## The Problem

A conveyor belt delivers packages **in a fixed order**. Given an array `weights` specifying the weight of each package and an integer `days` specifying the shipping deadline, packages must be loaded onto a vessel sequentially without reordering.

The vessel has a daily weight **capacity** `C`. On each day, the next contiguous prefix of remaining packages is loaded until adding the subsequent package would cause the daily load to exceed `C`.

The objective is to determine the **minimum capacity** `C` such that all packages can be shipped within `days` days.

- Constraints: $1 \le n \le 5 \times 10^4$, $1 \le days \le n$, $1 \le weights[i] \le 500$.

## Examples

```
Example 1
Input:  weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], days = 5
Output: 15
Explanation: with C = 15:
  day 1: 1+2+3+4+5 = 15
  day 2: 6+7      = 13
  day 3: 8        = 8
  day 4: 9        = 9
  day 5: 10       = 10   -> exactly 5 days. C = 14 fails (1+2+3+4+5=15 > 14 splits into more days).

Example 2
Input:  weights = [3, 2, 2, 4, 1, 4], days = 3
Output: 6
Explanation: day 1: 3+2 = 5, day 2: 2+4 = 6, day 3: 1+4 = 5 → 3 days with capacity 6.
```

<figure>
<img src="../figures/ch01_capacity_to_ship_packages.svg" alt="Capacity To Ship Packages Within D Days diagram"/>
</figure>

## Intuition: Binary Search on a Monotone Feasibility Predicate

Consider `weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]` with a deadline of `days = 5`. Test a concrete vessel capacity `C = 15`: day 1 loads `1 + 2 + 3 + 4 + 5 = 15`, day 2 loads `6 + 7 = 13`, day 3 takes `8`, day 4 takes `9`, and day 5 takes `10`, finishing in exactly `5` days. Dropping the capacity to `C = 14` forces package `5` onto day 2 and pushes the schedule to `6` days, which misses the deadline. Meanwhile, any capacity below `10` cannot even load the heaviest package, and a capacity of `55` (the sum of all weights) ships everything in a single day.

Let $S = \sum \text{weights}$ denote the total weight of all $n$ packages. Testing every candidate capacity $C$ sequentially from $\max(\text{weights})$ to $S$ requires up to $2.5 \times 10^7$ linear scans over $5 \times 10^4$ packages, reaching $10^{12}$ operations in the worst case. This problem shares the exact structural skeleton of Koko Eating Bananas ([1.1](koko-eating-bananas.md)), substituting contiguous daily load packing for hourly pile consumption:

- **Bounded answer space:** The minimum feasible capacity must lie in the closed interval $[\max(\text{weights}), S]$. Any capacity strictly less than the heaviest individual package cannot transport that package on any day, whereas capacity $S$ ships the entire sequence in one day.
- **Monotonicity of feasibility:** Define the predicate $P(C)$ to hold if and only if all packages can be shipped within `days` days under capacity $C$. Increasing the capacity can only reduce or preserve the number of days required, because every valid daily batch at capacity $C$ remains valid at any larger capacity $C' > C$. Consequently, $P(C)$ transitions once from false to true across the search interval:

```
P(C):   F F F F F T T T T T
              ^
        answer = first true
```

In the algorithm, whenever `feasible(mid)` returns `true`, every larger capacity is also feasible, so the search contracts the upper bound (`right = mid`) to hunt for a smaller valid capacity; whenever `feasible(mid)` returns `false`, every smaller capacity also fails, so the lower bound advances (`left = mid + 1`).

<div class="callout keyidea">
<span class="label">Key idea</span>

Because packages must be loaded in conveyor-belt order and cannot be split, greedy left-to-right packing minimizes the number of days required for any fixed capacity <code>C</code>. Coupling this <code>O(n)</code> greedy decision check with Template A binary search over <code>[max(weights), S]</code> (where <code>S = sum(weights)</code>) reduces the total runtime to <code>O(n log S)</code> (at most 25 linear passes).

</div>

The table below traces the capacity bisection and daily batching on `weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]`, `days = 5` (`left = 10`, `right = 55`):

| Step | `left` | `right` | `mid` (`C`) | Greedy daily batches | `daysNeeded` | `<= 5`? | Next `[left, right]` |
|---|---|---|---|---|---|---|---|
| 1 | `10` | `55` | `32` | `[1..7]=28`, `[8..10]=27` | `2` | `true` | `[10, 32]` |
| 2 | `10` | `32` | `21` | `[1..6]=21`, `[7..8]=15`, `[9..10]=19` | `3` | `true` | `[10, 21]` |
| 3 | `10` | `21` | `15` | `[1..5]=15`, `[6..7]=13`, `[8]`, `[9]`, `[10]` | `5` | `true` | `[10, 15]` |
| 4 | `10` | `15` | `12` | `[1..4]=10`, `[5..6]=11`, `[7]`, `[8]`, `[9]`, `[10]` | `6` | `false` | `[13, 15]` |
| 5 | `13` | `15` | `14` | `[1..4]=10`, `[5..6]=11`, `[7]`, `[8]`, `[9]`, `[10]` | `6` | `false` | `[15, 15]` -> return `15` |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Initializing <code>left = max(weights)</code> (rather than <code>1</code> or <code>sum / days</code>) is required for correctness of the greedy loop: inside <code>feasible</code>, starting a new day sets <code>currentLoad = weight</code>, which assumes every single package satisfies <code>weight &lt;= capacity</code>. If <code>capacity &lt; max(weights)</code> were ever tested, the greedy counter would undercount days unless an explicit <code>if (weight &gt; capacity) return false</code> guard were added.

</div>

## Approach 1: Brute Force (Linear Search Over Capacities)

Testing every candidate capacity $C$ sequentially from $\max(weights)$ upward and returning the first value for which the greedy day counter yields at most `days` is correct, but requires up to $S - \max(weights)$ evaluations of an $O(n)$ check. Under the worst-case constraints, this reaches approximately $2.5 \times 10^7 \times 5 \times 10^4$ operations, which is computationally prohibitive. The monotonicity of $P(C)$ permits halving the search space instead.

## Approach 2: Binary Search on the Answer (Optimal)

```kotlin
/**
 * @param weights the weight of each package, in shipping order
 * @param days    the number of days available to ship everything
 * @return        the minimum capacity C such that all packages ship within `days` days
 */
fun shipWithinDays(weights: IntArray, days: Int): Int {
    var sum = 0
    var max = 0
    for (weight in weights) {
        sum += weight
        max = maxOf(max, weight)
    }

    var left = max          // infeasible below this
    var right = sum         // always feasible
    while (left < right) {
        val mid = left + (right - left) / 2
        if (feasible(weights, mid, days)) {
            right = mid     // feasible -> try smaller capacity
        } else {
            left = mid + 1  // infeasible -> need more capacity
        }
    }
    return left
}

/**
 * @param weights the packages in order
 * @param capacity the candidate ship capacity to test
 * @param days    the day budget
 * @return        true iff a greedy day-packer fits all packages into <= `days` days
 */
fun feasible(weights: IntArray, capacity: Int, days: Int): Boolean {
    var daysNeeded = 1
    var currentLoad = 0
    for (weight in weights) {
        currentLoad += weight
        if (currentLoad > capacity) {
            daysNeeded++            // close the current day, start a fresh one with this package
            currentLoad = weight
        }
    }
    return daysNeeded <= days
}
```

```java
public class CapacityToShipPackageWithinDDays {
    /**
     * @param weights the weight of each package, in shipping order
     * @param days    the number of days available to ship everything
     * @return        the minimum capacity C such that all packages ship within `days` days
     */
    public int shipWithinDays(int[] weights, int days) {
        int sum = 0, max = 0;

        for (int w : weights) {
            sum += w;
            max = Math.max(max, w);
        }

        int left = max, right = sum;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (feasible(weights, mid, days)) right = mid;   // feasible -> smaller capacity
            else left = mid + 1;                              // infeasible -> more capacity
        }

        return left;
    }

    /**
     * @param weights  the packages in order
     * @param capacity the candidate ship capacity to test
     * @param days     the day budget
     * @return         true iff a greedy day-packer fits all packages into <= `days` days
     */
    private boolean feasible(int[] weights, int capacity, int days) {
        int daysNeeded = 1, currentLoad = 0;

        for (int w : weights) {
            currentLoad += w;
            if (currentLoad > capacity) {
                daysNeeded++;
                currentLoad = w;
            }
        }

        return daysNeeded <= days;
    }
}
```

```cpp
#include <vector>

class CapacityToShipPackageWithinDDays {
public:
    /**
     * @param weights the weight of each package, in shipping order
     * @param days    the number of days available to ship everything
     * @return        the minimum capacity C such that all packages ship within `days` days
     */
    int shipWithinDays(const std::vector<int>& weights, int days) {
        int sum = 0, max = 0;

        for (int w : weights) {
            sum += w;
            max = std::max(max, w);
        }

        int left = max, right = sum;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (feasible(weights, mid, days)) right = mid;
            else left = mid + 1;
        }

        return left;
    }

private:
    /**
     * @param weights  the packages in order
     * @param capacity the candidate ship capacity to test
     * @param days     the day budget
     * @return         true iff a greedy day-packer fits all packages into <= `days` days
     */
    bool feasible(const std::vector<int>& weights, int capacity, int days) {
        int daysNeeded = 1, currentLoad = 0;

        for (int w : weights) {
            currentLoad += w;
            if (currentLoad > capacity) {
                daysNeeded++;
                currentLoad = w;
            }
        }

        return daysNeeded <= days;
    }
};
```

```python
def ship_within_days(weights: list[int], days: int) -> int:
    """
    @param weights: the weight of each package, in shipping order
    @param days:    the number of days available to ship everything
    @return:        the minimum capacity C such that all packages ship within `days` days
    """
    left, right = max(weights), sum(weights)

    while left < right:
        mid = left + (right - left) // 2
        if feasible(weights, mid, days):
            right = mid        # feasible -> try smaller capacity
        else:
            left = mid + 1     # infeasible -> need more capacity

    return left

def feasible(weights: list[int], capacity: int, days: int) -> bool:
    """
    @param weights:  the packages in order
    @param capacity: the candidate ship capacity to test
    @param days:     the day budget
    @return:         True iff a greedy day-packer fits all packages into <= `days` days
    """
    days_needed, current_load = 1, 0

    for w in weights:
        current_load += w
        if current_load > capacity:
            days_needed += 1
            current_load = w

    return days_needed <= days
```

```rust
impl Solution {
    /// @param weights the weight of each package, in shipping order
    /// @param days    the number of days available to ship everything
    /// @return        the minimum capacity C such that all packages ship within `days` days
    pub fn ship_within_days(weights: Vec<i32>, days: i32) -> i32 {
        let (mut left, mut right) = (*weights.iter().max().unwrap(), weights.iter().sum::<i32>());

        while left < right {
            let mid = left + (right - left) / 2;
            if Self::feasible(&weights, mid, days) {
                right = mid;          // feasible -> try smaller capacity
            } else {
                left = mid + 1;       // infeasible -> need more capacity
            }
        }

        left
    }

    /// @param weights  the packages in order
    /// @param capacity the candidate ship capacity to test
    /// @param days     the day budget
    /// @return         true iff a greedy day-packer fits all packages into <= `days` days
    fn feasible(weights: &[i32], capacity: i32, days: i32) -> bool {
        let mut days_needed = 1;
        let mut current_load = 0;

        for &w in weights {
            current_load += w;
            if current_load > capacity {
                days_needed += 1;
                current_load = w;
            }
        }
        days_needed <= days
    }
}
```

## Dry Run


<figure>
<img src="../figures/ch01_capacity_to_ship_packages_trace.svg" alt="Capacity to Ship Packages day-by-day cargo packing trace"/>
</figure>
**Input:** `weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]`, `days = 5`. The initial capacity search interval is $[10, 55]$:

```
left=10  right=55  mid=32  -> greedy days(32) = 3  ≤ 5  FEASIBLE -> right=32
left=10  right=32  mid=21  -> greedy days(21) = 3  ≤ 5  FEASIBLE -> right=21
left=10  right=21  mid=15  -> greedy days(15) = 5  ≤ 5  FEASIBLE -> right=15
left=10  right=15  mid=12  -> greedy days(12) = 6  > 5  NOT      -> left=13
left=13  right=15  mid=14  -> greedy days(14) = 6  > 5  NOT      -> left=15
left=15  right=15  -> loop ends, return 15
```

Comparing the two capacities adjacent to the feasibility boundary illustrates why `15` succeeds while `14` fails:

| Capacity | Day 1 | Day 2 | Day 3 | Day 4 | Day 5 | Day 6 | Within 5 days? |
|---|---|---|---|---|---|---|---|
| 15 | 1+2+3+4+5=15 | 6+7=13 | 8 | 9 | 10 | - | Yes |
| 14 | 1+2+3+4=10 | 5+6=11 | 7 | 8 | 9 | 10 | No (6 days) |

For $C = 14$, day 1 loads `1, 2, 3, 4` for a subtotal of `10`; adding `5` reaches `15 > 14`, so day 2 begins with `5` and loads `5, 6` for `11`. Adding `7` reaches `18 > 14`, forcing day 3 to take `7` alone (since `7 + 8 = 15 > 14`), day 4 to take `8`, day 5 to take `9`, and day 6 to take `10`. This requires **6 days**, exceeding the budget of `5`. Thus `14` is infeasible and `15` is the exact threshold, identified in five binary-search probes.

## Complexity

**Time.** Let $S = \sum \text{weights}$ be the sum of all package weights and $\max = \max(\text{weights})$ be the heaviest package. The binary search performs $O(\log(S - \max))$ halving steps, each invoking an $O(n)$ greedy feasibility pass:

$$
T(n) = n \cdot \log_2(S - \max) = O(n \log S)
$$

This product reflects one linear scan over all $n$ packages inside every binary-search iteration. With $S \le 2.5 \times 10^7$ and $n \le 5 \times 10^4$, this evaluates to approximately $5 \times 10^4 \times 25 = 1.25 \times 10^6$ operations.

**Space.** $O(1)$ auxiliary space, since only a fixed number of scalar variables are maintained and the input array is read in place.

## Correctness of the Greedy Feasibility Check

Loading packages sequentially and closing a day only when the next package would exceed capacity `C` is forced by the problem structure rather than heuristic. Because packages must remain in input order and cannot be split across days, any valid schedule is completely determined by the indices where day boundaries fall. By an exchange argument, suppose an optimal schedule places day boundaries at indices $b_1 < b_2 < \dots < b_k$, while the greedy packer places boundaries at $g_1 < g_2 < \dots < g_m$ (where each $g_i$ is the last package index shipped on day $i$). By induction on the day index $i$, the greedy rule always extends each day as far right as capacity `C` permits, so $g_1 \ge b_1$, and if $g_{i-1} \ge b_{i-1}$, then starting day $i$ at $g_{i-1} + 1 \ge b_{i-1} + 1$ allows the greedy schedule to reach at least $b_i$, giving $g_i \ge b_i$. Physically, after any number of days $i$, the greedy packer has always cleared at least as much of the conveyor belt as any other valid schedule. Consequently, the greedy schedule covers all $n$ packages in at most $k$ days ($m \le k$). Therefore, the condition that the greedy day count does not exceed `days` is both necessary and sufficient for feasibility.

## Variants and Follow-Ups

- **Koko Eating Bananas** ([1.1](koko-eating-bananas.md)): Employs the identical binary-search-on-the-answer template, replacing the daily weight accumulation check with an hourly pile consumption check.
- **House Robber IV** ([1.10](house-robber-iv.md)): Applies the same monotone search framework using a greedy non-adjacent selection check.
- **Split Array Largest Sum:** Formulates the exact same optimization problem under different terminology, partitioning an array into at most $k$ contiguous subarrays to minimize the maximum subarray sum.
- **Unordered package relaxation:** If packages were permitted to be reordered across days, the feasibility predicate $P(C)$ would remain monotone in $C$, but evaluating $P(C)$ would reduce to the decision version of bin packing, which is strongly NP-complete. The sequential ordering constraint is what keeps the feasibility test polynomial-time.
