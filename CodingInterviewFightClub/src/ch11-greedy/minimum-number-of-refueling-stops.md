# 11.7 Minimum Number Of Refueling Stops

> **Source:** [`src/main/kotlin/greedy/MinimumNumberOfRefuelingStops.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MinimumNumberOfRefuelingStops.kt)
> **Pattern:** max-heap deferred choice · **Core page**

## The Problem

A vehicle starts at position `0` with `startFuel` liters of fuel and must reach `target`. Along the route are stations `stations[i] = [position, fuel]` ordered by increasing position. Traveling one unit of distance consumes one liter of fuel, and each station may be used at most once. Return the **minimum number of refueling stops** needed to reach `target`, or `-1` if the destination is unreachable.

- Constraints: $1 \le n \le 500$; $0 < \text{startFuel}, \text{target} \le 10^9$.

## Examples

```
Example 1:
Input:  target = 100, startFuel = 10, stations = [[10, 60], [20, 30], [30, 30], [60, 40]]
Output: 2
Explanation:
  - Start at position 0 with 10 liters (reaches position 10).
  - Stop 1 at position 10 (+60 liters): remaining fuel reaches 10 + 60 = 70.
  - Drive past positions 20 and 30 to position 60 (costing 50 liters, 10 left).
  - Stop 2 at position 60 (+40 liters): remaining fuel is 50 liters, reaching 60 + 50 = 110 >= 100.
  The destination is reached in 2 refueling stops.

Example 2:
Input:  target = 100, startFuel = 1, stations = [[10, 100]]
Output: -1
Explanation:
  With 1 liter of starting fuel, the vehicle can reach at most position 1, which is short
  of both the first station (position 10) and the target (position 100). Return -1.

Example 3:
Input:  target = 1, startFuel = 1, stations = []
Output: 0
Explanation:
  Starting fuel (1) already covers the distance to target (1), requiring 0 stops.
```

<figure>
<img src="../figures/ch11_minimum_number_of_refueling_stops.svg" alt="Minimum Number Of Refueling Stops diagram"/>
</figure>

## Intuition: Deferred Selection with a Max-Heap

Consider `target = 100`, `startFuel = 10`, and `stations = [[10, 60], [20, 30], [30, 30], [60, 40]]`. Starting with 10 liters, the vehicle can reach position 10 and must take those 60 liters to continue, extending its total reach to `10 + 60 = 70`. With a reach of 70, the vehicle drives past three stations: 30 liters at position 20, 30 liters at position 30, and 40 liters at position 60. Rather than committing to refuel at position 20 upon arrival, the vehicle records all three fuel amounts in a max-heap and waits until more fuel is required to reach 100. It then retroactively selects the largest passed tank, 40 liters from position 60, extending its reach to `70 + 40 = 110 >= 100` in 2 stops.

With $n$ gas stations along the route, deciding eagerly whether to refuel as each station is passed fails because a nearby station with small fuel capacity may be unnecessary if a larger station lies within current reach. Conversely, dynamic programming over the number of stops (`dp[k]` = maximum distance reachable with $k$ stops) is correct but updates up to $O(n)$ states per station, running in $O(n^2)$ time.

A monotone reachability invariant unlocks an $O(n \log n)$ greedy algorithm. Because every unit of fuel adds one unit of distance regardless of when it is added, any station with `stations[i][0] <= currentFuel` remains reachable under every future fuel addition. Following the deferred-decision principle from the [pattern primer](pattern-primer.md), the algorithm pushes every passed station into a max-heap and postpones each refueling decision until `currentFuel` falls short of `target`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain `currentFuel` (the maximum distance reachable with all committed stops) and a max-heap of fuel capacities from every station with `position <= currentFuel`. Whenever `currentFuel < target`, extract the maximum fuel value from the heap, add it to `currentFuel`, and increment `stops`. By a staying-ahead induction, after $k$ extractions this greedy reach is at least as large as the reach of any $k$-stop strategy, so it reaches `target` in the minimum number of stops.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Push *all* newly reachable stations (`stations[i][0] <= currentFuel`) into the max-heap before checking `maxHeap.isEmpty()`, so a station located at the exact boundary `position == currentFuel` is never missed. Terminating the loop as soon as `currentFuel >= target` prevents superfluous extractions and keeps `currentFuel` below $2 \times 10^9 < 2^{31} - 1$ under the problem bounds (`target <= 10^9`, station fuel `<= 10^9`); under larger bounds, accumulate `currentFuel` in a 64-bit integer.

</div>

Tracing `target = 100`, `startFuel = 10`, `stations = [[10, 60], [20, 30], [30, 30], [60, 40]]` shows how deferred selection skips the smaller stations at 20 and 30 in favor of the station at 60:

| Iteration | `currentFuel` | Newly Unlocked Stations (`pos <= currentFuel`) | Max-Heap Before Pop | Retroactive Pop | Updated `currentFuel` | `stops` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 (< 100) | `[10, 60]` | `{60}` | 60 | `10 + 60 = 70` | 1 |
| 2 | 70 (< 100) | `[20, 30]`, `[30, 30]`, `[60, 40]` | `{40, 30, 30}` | 40 | `70 + 40 = 110` | 2 |
| Done | 110 ($\ge 100$) | - | `{30, 30}` | - | 110 | **2** |

**Why selecting the largest available fuel is optimal.** Whenever `currentFuel < target`, the vehicle must have made at least one additional stop among the stations already passed. Because every station in the heap was reachable before the stall, choosing the station with the largest fuel capacity maximizes the cumulative distance achievable after $k$ stops. By a staying-ahead induction, after any number $k$ of stops the greedy reach is at least as large as the reach of any other $k$-stop strategy, so the greedy algorithm reaches `target` in the minimum number of stops.

**Why retroactive refueling is feasible.** Deferring the decision preserves feasibility because reachability is monotone: any station passed with cumulative fuel $F$ remains reachable under any larger cumulative fuel $F' \ge F$. In the implementation, the inner loop pushes every newly unlocked station with `stations[i][0] <= currentFuel` into `maxHeap`, so the heap always holds the exact set of stations eligible for the next stop, and `currentFuel += maxHeap.poll()` selects the optimal station in hindsight without altering the physical order of travel.

## Approach 1: Dynamic Programming over Stops ($O(n^2)$)

Defining `dp[k]` as the maximum reachable distance after `k` stops and updating `dp[j + 1] = max(dp[j + 1], dp[j] + fuel)` for each reachable station is correct, but its $O(n^2)$ running time is asymptotically slower than the heap-based greedy algorithm.

## Approach 2: Max-Heap Deferred Decisions (Optimal)

```kotlin
import java.util.*

/**
 * @param target      destination distance
 * @param startFuel   initial fuel
 * @param stations    stations[i] = [position, fuel]
 * @return            minimum refueling stops, or -1 if unreachable
 */
fun minRefuelStops(target: Int, startFuel: Int, stations: Array<IntArray>): Int {
    // Step 1: Max-Heap stores the "best decisions we could have made"
    val maxHeap = PriorityQueue<Int>(compareByDescending { it })

    var currentFuel = startFuel
    var stops = 0
    var i = 0
    val n = stations.size

    // Step 2: Continuous simulation
    while (currentFuel < target) {
        // Add all stations reachable with the fuel we've already "committed"
        while (i < n && stations[i][0] <= currentFuel) {
            maxHeap.offer(stations[i][1])
            i++
        }

        // If we run out of fuel and have no more "backtrack" options
        if (maxHeap.isEmpty()) return -1

        // "Time Travel": Refuel at the best station we passed but didn't stop at
        currentFuel += maxHeap.poll()
        stops++
    }
    return stops
}
```

```java
import java.util.*;

public class MinimumNumberOfRefuelingStops {
    /**
     * @param target      destination distance
     * @param startFuel   initial fuel
     * @param stations    stations[i] = [position, fuel]
     * @return            minimum refueling stops, or -1 if unreachable
     */
    public int minRefuelStops(int target, int startFuel, int[][] stations) {
        PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Collections.reverseOrder());

        int fuel = startFuel, stops = 0, i = 0, n = stations.length;

        while (fuel < target) {
            while (i < n && stations[i][0] <= fuel) {   // reachable stations join the heap
                maxHeap.offer(stations[i][1]);
                i++;
            }
            if (maxHeap.isEmpty()) return -1;           // stuck with no saved options

            fuel += maxHeap.poll();                     // retroactively take the best station
            stops++;
        }

        return stops;
    }
}
```

```cpp
#include <functional>
#include <queue>
#include <vector>

class MinimumNumberOfRefuelingStops {
public:
    /**
     * @param target      destination distance
     * @param startFuel   initial fuel
     * @param stations    stations[i] = [position, fuel]
     * @return            minimum refueling stops, or -1 if unreachable
     */
    int minRefuelStops(int target, int startFuel, std::vector<std::vector<int>>& stations) {
        std::priority_queue<int> maxHeap;               // fuels of reachable stations

        int fuel = startFuel, stops = 0, i = 0, n = stations.size();

        while (fuel < target) {
            while (i < n && stations[i][0] <= fuel) {   // reachable stations join the heap
                maxHeap.push(stations[i][1]);
                i++;
            }
            if (maxHeap.empty()) return -1;             // stuck with no saved options

            fuel += maxHeap.top(); maxHeap.pop();       // retroactively take the best station
            stops++;
        }

        return stops;
    }
};
```

```python
import heapq

def min_refuel_stops(target: int, start_fuel: int, stations: list[list[int]]) -> int:
    """
    @param target:      destination distance
    @param start_fuel:  initial fuel
    @param stations:    stations[i] = [position, fuel]
    @return:            minimum refueling stops, or -1 if unreachable
    """
    max_heap = []                      # fuels of reachable stations (negated for max)
    fuel = start_fuel
    stops = 0
    i = 0

    while fuel < target:
        while i < len(stations) and stations[i][0] <= fuel:   # reachable stations join the heap
            heapq.heappush(max_heap, -stations[i][1])
            i += 1
        if not max_heap:
            return -1                  # stuck with no saved options

        fuel += -heapq.heappop(max_heap)    # retroactively take the best station
        stops += 1

    return stops
```

```rust
use std::collections::BinaryHeap;

impl Solution {
    /// @param target      destination distance
    /// @param start_fuel  initial fuel
    /// @param stations    stations[i] = [position, fuel]
    /// @return            minimum refueling stops, or -1 if unreachable
    pub fn min_refuel_stops(target: i32, start_fuel: i32, stations: Vec<Vec<i32>>) -> i32 {
        let mut max_heap = BinaryHeap::new();
        let (mut fuel, mut stops, mut i) = (start_fuel, 0, 0);

        while fuel < target {
            while i < stations.len() && stations[i][0] <= fuel {
                max_heap.push(stations[i][1]);
                i += 1;
            }
            let Some(best_fuel) = max_heap.pop() else {
                return -1;
            };
            fuel += best_fuel;
            stops += 1;
        }

        stops
    }
}
```

## Dry Run

<figure>
<img src="../figures/ch11_minimum_number_of_refueling_stops_trace.svg" alt="Minimum Number Of Refueling Stops deferred max-heap trace"/>
</figure>

**Input:** `target = 100`, `startFuel = 10`, `stations = [[10,60],[20,30],[30,30],[60,40]]`.

```
fuel=10, heap=[], stops=0

fuel < 100:
  stations with pos <= 10: [10,60] -> heap={60}, i=1
  heap non-empty -> pop 60.  fuel = 10+60 = 70, stops=1
fuel=70 < 100:
  stations with pos <= 70: [20,30], [30,30], [60,40] -> heap={40,30,30}, i=4
  pop 40 -> fuel = 70+40 = 110, stops=2
fuel=110 >= 100 -> return 2 ✓
```

At the second stall, the vehicle has passed stations at positions 20, 30, and 60, and retroactively selects the station with capacity 40. Stopping eagerly at the first reachable station after 10 (position 20, capacity 30) would reach only 100 after a third stop.

## Complexity

**Time.** With $n$ stations, each station is pushed onto and popped from the max-heap at most once at $O(\log n)$ cost:

$$
T(n) = O(n \log n)
$$

**Space.** The max-heap holds at most $n$ station fuel values:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Jump Game II** ([Section 11.2](jump-game-ii.md)): follows the same maximum-reach-per-step structure, but without a priority queue because every position's reach is fixed in advance.
- **Gas Station** (circular route variant): replaces the deferred-choice max-heap with a single-pass running-deficit invariant.
- **IPO** ([Section 7.5](../ch07-heaps/ipo.md)): applies the exact same monotone-gating max-heap pattern with capital replacing fuel and project profit replacing station capacity.
- **Interview follow-up:** "Why is deferring the refueling decision valid?" Reachability is monotone: once a station lies within the vehicle's cumulative fuel reach, it remains reachable under every subsequent fuel addition. Because the eligible set only grows, selecting the maximum-fuel station when forced is always feasible and optimal.
