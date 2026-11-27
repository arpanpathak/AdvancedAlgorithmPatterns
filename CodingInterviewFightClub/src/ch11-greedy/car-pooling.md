# 11.21 Car Pooling

> **Source**: [`src/main/kotlin/simulation/CarPooling.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/simulation/CarPooling.kt)
> **Pattern**: sweep-line occupancy · **Core page**

## The Problem

A vehicle with `capacity` empty seats drives only in one direction (east) along a linear route. Given a list of `trips`, where `trips[i] = [passengers, from, to]` specifies that `passengers` board at mile `from` and alight at mile `to` (occupying seats over the half-open interval `[from, to)`, so passengers drop off at mile `to` before any new passengers board at mile `to`), return `true` if the vehicle can complete all trips without ever exceeding `capacity` passengers on board, and `false` otherwise.

- Constraints: $1 \le |\text{trips}| \le 1000$; $1 \le \text{passengers} \le 100$; $0 \le \text{from} < \text{to} \le 1000$; $1 \le \text{capacity} \le 10^5$.

## Examples

```
Example 1:
Input:  trips = [[2, 1, 5], [3, 3, 7]], capacity = 4
Output: false
Explanation:
  At mile 1, 2 passengers board -> occupancy = 2 (<= 4).
  At mile 3, 3 more passengers board while the first 2 are still on board
             -> occupancy = 2 + 3 = 5 (> 4), exceeding capacity.
  Because peak occupancy (5) exceeds capacity (4), return false.

Example 2:
Input:  trips = [[2, 1, 5], [3, 3, 7]], capacity = 5
Output: true
Explanation:
  Occupancy is 2 on [1, 3), 5 on [3, 5), 3 on [5, 7), and 0 afterward.
  Peak occupancy is 5 <= capacity (5), so all trips fit and the result is true.
```

<figure>
<img src="../figures/ch11_car_pooling.svg" alt="Car Pooling diagram"/>
</figure>

## Intuition: a difference array over locations whose prefix sum is occupancy

Picture the vehicle in the example `trips = [[2, 1, 5], [3, 3, 7]]` driving east from mile `0` with `capacity = 4` empty seats. Two passengers board at mile `1` (raising occupancy to `2`) and stay seated until mile `5`, while three more board at mile `3` (pushing occupancy to `5`, which exceeds `capacity = 4`) before alighting at mile `7`. Across interior miles such as mile `2`, occupancy stays flat; the passenger count changes *only* at pickup and drop-off coordinates.

A direct simulation that increments an occupancy counter for every mile in $[\text{from}, \text{to})$ across each of the $t$ trips over a route of $L = 1001$ mile markers takes $O(t \cdot L)$ time, performing redundant work across the interior of long intervals. Compressing each trip into two boundary deltas eliminates that inner loop.

Let `locations` be a difference array of length $L = 1001$ indexed by mile coordinate $x$, where each trip `[passengers, from, to]` adds `+passengers` at `locations[from]` and `-passengers` at `locations[to]`. By linearity of prefix sums, the cumulative sum up to any mile $k$,

$$
\sum_{x=0}^{k} \text{locations}[x]
$$

equals the exact number of passengers on board along the segment $[k, k + 1)$. In the algorithm, a single left-to-right loop adds each delta `locations[k]` into the running occupancy (or equivalently subtracts it from remaining `capacity`), reconstructing the occupancy at every mile and returning `false` the instant remaining `capacity` drops below `0`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Decompose every trip `[passengers, from, to]` into two boundary deltas: `locations[from] += passengers` and `locations[to] -= passengers`. A single left-to-right prefix-sum sweep reconstructs the vehicle occupancy at every mile in $O(t + L)$ time; all trips fit if and only if the running occupancy never exceeds `capacity`.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Each trip occupies seats on the half-open interval $[\text{from}, \text{to})$, meaning passengers alight at mile `to` *before* new passengers board at mile `to`. In the difference array, recording `-passengers` at `locations[to]` (rather than `locations[to + 1]`) nets drop-offs and pick-ups at the same mile automatically. In an event-sorting variant for unbounded coordinates, ties at the same location must order negative deltas before positive deltas to prevent false capacity violations.

</div>

Tracing `trips = [[2, 1, 5], [3, 3, 7]]` with `capacity = 4` (where `locations[1] = +2`, `locations[3] = +3`, `locations[5] = -2`, `locations[7] = -3`) shows how the prefix sum detects the capacity violation at mile 3:

| Mile $k$ | Delta `locations[k]` | Occupancy (Prefix Sum) | Remaining `capacity` | Feasible? |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 4 | yes |
| 1 | +2 | 2 | 2 | yes |
| 2 | 0 | 2 | 2 | yes |
| 3 | +3 | 5 | -1 | **no** (return `false`) |

Record each boarding as `locations[from] += passengers` and each alighting as `locations[to] -= passengers`. The running prefix sum across `locations` gives the exact number of passengers on board at every mile:

```kotlin
val locations = IntArray(1001)
for ((passengers, from, to) in trips) {
    locations[from] += passengers
    locations[to] -= passengers
}

for (p in locations) {
    capacity -= p
    if (capacity < 0) return false
}
return true
```

**Why use a difference array?** Boarding and alighting are point delta events along a bounded discrete axis, identical to the [3.32](../ch03-arrays/zero-array-transformation.md) sweep-line technique. Accumulating prefix sums reconstructs the occupancy curve in linear time; if remaining capacity drops below zero at any mile, the schedule is infeasible.

## Approach 1: Event sorting and sweep ($O(t \log t)$)

Creating two events `(from, +passengers)` and `(to, -passengers)` per trip, sorting by location (processing negative deltas before positive deltas at identical locations), and sweeping yields an $O(t \log t)$ solution that remains viable even when location coordinates are unbounded.

## Approach 2: Difference array (repository version, optimal)

```kotlin
class CarPooling {
    /**
     * @param trips    [passengers, from, to]
     * @param capacity seat count
     * @return         true iff all trips fit
     */
    fun carPooling(trips: Array<IntArray>, capacity: Int): Boolean {
        var capacity = capacity
        val locations = IntArray(1001)

        for (trip in trips) {
            val (passengers, from, to) = trip
            locations[from] += passengers
            locations[to] -= passengers
        }

        for (p in locations) {
            capacity -= p
            if (capacity < 0) return false
        }
        return true
    }
}
```

```java
public class CarPooling {
    /**
     * @param trips    [passengers, from, to]
     * @param capacity seat count
     * @return         true iff all trips fit
     */
    public boolean carPooling(int[][] trips, int capacity) {
        int[] diff = new int[1001];

        for (int[] trip : trips) {
            diff[trip[1]] += trip[0];
            diff[trip[2]] -= trip[0];
        }

        int onBoard = 0;

        for (int p : diff) {
            onBoard += p;
            if (onBoard > capacity) return false;
        }

        return true;
    }
}
```

```cpp
#include <vector>

class CarPooling {
public:
    /**
     * @param trips    [passengers, from, to]
     * @param capacity seat count
     * @return         true iff all trips fit
     */
    bool carPooling(std::vector<std::vector<int>>& trips, int capacity) {
        std::vector<int> diff(1001, 0);

        for (auto& trip : trips) {
            diff[trip[1]] += trip[0];
            diff[trip[2]] -= trip[0];
        }

        int onBoard = 0;

        for (int p : diff) {
            onBoard += p;
            if (onBoard > capacity) return false;
        }

        return true;
    }
};
```

```python
def car_pooling(trips: list[list[int]], capacity: int) -> bool:
    """
    @param trips:    [passengers, from, to]
    @param capacity: seat count
    @return:         true iff all trips fit
    """
    diff = [0] * 1001

    for passengers, fr, to in trips:
        diff[fr] += passengers
        diff[to] -= passengers

    on_board = 0

    for p in diff:
        on_board += p
        if on_board > capacity:
            return False

    return True
```

```rust
impl Solution {
    /// @param trips    [passengers, from, to]
    /// @param capacity seat count
    /// @return         true iff all trips fit
    pub fn car_pooling(trips: Vec<Vec<i32>>, capacity: i32) -> bool {
        let mut diff = [0_i32; 1001];

        for trip in &trips {
            diff[trip[1] as usize] += trip[0];
            diff[trip[2] as usize] -= trip[0];
        }

        let mut on_board = 0;

        for delta in diff {
            on_board += delta;
            if on_board > capacity {
                return false;
            }
        }

        true
    }
}
```

## Dry run

**Input:** `trips = [[2, 1, 5], [3, 3, 7]]`, `capacity = 4`.

```
Difference array updates:
  trip [2, 1, 5]: diff[1] += 2, diff[5] -= 2
  trip [3, 3, 7]: diff[3] += 3, diff[7] -= 3

Prefix-sum sweep (capacity = 4):
  mile 0: delta =  0 -> onBoard = 0 <= 4
  mile 1: delta = +2 -> onBoard = 2 <= 4
  mile 2: delta =  0 -> onBoard = 2 <= 4
  mile 3: delta = +3 -> onBoard = 5 >  4 -> return false
```

The sweep terminates as soon as the running occupancy exceeds `capacity`. With `capacity = 5`, the sweep continues through mile 5 (`onBoard = 3`) and mile 7 (`onBoard = 0`), returning `true`.

## Complexity

**Time.** One pass over `trips` of length $t$ plus one pass over the $L = 1001$ locations:

$$
T = O(t + L)
$$

**Space.** The fixed-size difference array:

$$
S = O(L)
$$

## Variants & follow-ups

- **Zero Array Transformation** ([3.32](../ch03-arrays/zero-array-transformation.md)): applies the same difference-array prefix-sum technique to range decrements.
- **Interview follow-up:** "Why does alighting decrement `diff[to]` rather than `diff[to + 1]`?" A trip occupies seats on the half-open interval $[\text{from}, \text{to})$. Passengers leave at mile `to` before new passengers board at mile `to`, so applying `-passengers` at `diff[to]` reflects the exact net occupancy at that location.
