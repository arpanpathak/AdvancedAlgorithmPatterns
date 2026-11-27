# 11.34 Latest Time To Catch A Bus

> **Source**: [`src/main/kotlin/simulation/LatestTimeToCatchBus.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/simulation/LatestTimeToCatchBus.kt)
> **Pattern**: greedy passenger boarding · **Core page**

## The Problem

Given an array `buses` of distinct bus departure times, an array `passengers` of distinct passenger arrival times, and a seat `capacity` per bus, passengers board the earliest bus departing at or after their arrival time in order of arrival until a bus reaches capacity. Determine the latest integer time at which an additional traveler may arrive and still catch a bus, subject to the constraint that the chosen arrival time must not equal any existing passenger's arrival time.

- Constraints: up to $10^5$ buses and $10^5$ passengers.

## Examples

```
Example 1:
Input:  buses = [10, 20], passengers = [2, 17, 18, 19], capacity = 2
Output: 16
Explanation:
  - Bus departing at 10 boards [2] (1 of 2 seats used; next passenger arrives at 17 > 10).
  - Bus departing at 20 boards [17, 18] (2 of 2 seats used, full; passenger 19 misses the bus).
  To catch bus 20, the traveler must arrive strictly before passenger 18.
  Times 18 and 17 are already taken by existing passengers, so the latest valid time is 16.

Example 2:
Input:  buses = [20, 30, 10], passengers = [19, 13, 26, 4, 25, 11, 21], capacity = 2
Output: 20
Explanation:
  Sort buses = [10, 20, 30] and passengers = [4, 11, 13, 19, 21, 25, 26].
  - Bus 10 boards [4] (1 of 2 seats).
  - Bus 20 boards [11, 13] (2 of 2 seats).
  - Bus 30 boards [19, 21] (2 of 2 seats, full).
  To beat passenger 21 onto bus 30, the traveler can arrive at time 20, which does not
  collide with any existing passenger. Arriving at 20 lets the traveler board bus 30 with 19.
```

<figure>
<img src="../figures/ch11_latest_time_to_catch_a_bus.svg" alt="Latest Time To Catch A Bus diagram"/>
</figure>

## Intuition: Simulate Greedy Boarding, Then Back Off From the Last Slot

Walk through `buses = [10, 20]`, `passengers = [2, 17, 18, 19]`, and `capacity = 2`. Bus `10` boards passenger `2` and departs with an empty seat because passenger `17` arrives after `10`. Bus `20` then boards passengers `17` and `18` and fills both seats, leaving passenger `19` behind. To get onto bus `20`, an extra traveler must beat passenger `18` into the final seat. Arriving at `18` or `17` collides with an existing passenger, so stepping backward skips both occupied minutes and lands on `16`.

Testing candidate arrival times by repeated boarding simulations or binary search over the time range performs redundant passes over the passenger queue. Because boarding is strictly chronological and deterministic, sorting `buses` (length $b$) and `passengers` (length $p$) lets a single two-pointer simulation reveal the exact state of the final bus.

Once the final bus has been filled as far as possible, the upper bound on a valid arrival time splits into two exhaustive cases:
1. **The last bus still has an open seat** (`lastBusPassengerCount < capacity`): arriving as late as `buses.last()` secures a seat on the final bus.
2. **The last bus is full** (`lastBusPassengerCount == capacity`): to board the final bus, the traveler must displace the last passenger who boarded it (`passengers[lastPassengerIdx - 1]`), which requires arriving strictly earlier than `passengers[lastPassengerIdx - 1]`.

In both cases, any arrival time strictly earlier than that bound also catches a bus (either the final bus or an earlier one). The problem therefore reduces to finding the largest integer at or below the upper bound that is not occupied by any existing passenger.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sort `buses` and `passengers` ascending and simulate boarding with a single monotone passenger pointer. The unconstrained latest catch time is `buses.last()` if the final bus has spare capacity, or `passengers[lastPassengerIdx - 1] - 1` if it is full. Stepping backward in lockstep with `passengers` from `lastPassengerIdx - 1` skips any contiguous block of occupied minutes in $O(p)$ time (where $p$ is the number of passengers) without a hash set.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Subtracting 1 from the last boarded passenger once is insufficient when consecutive minutes are occupied (for example, passengers arriving at `17` and `18` force the traveler back to `16`). In addition, the backward collision scan is still required when the last bus has spare capacity, because an existing passenger may have arrived at the exact departure minute `buses.last()`.

</div>

Tracing `buses = [10, 20]`, `passengers = [2, 17, 18, 19]`, `capacity = 2` shows both the boarding simulation and the collision back-off:

| Phase | Bus / Check | Boarded / Compared Passenger | `idx` | `count` | `latest` | Action |
| --- | --- | --- | --- | --- | --- | --- |
| Boarding | Bus `10` | Passenger `2` (`2 <= 10`) | `0 -> 1` | 1 | - | Passenger `17 > 10`; bus 10 departs |
| Boarding | Bus `20` | Passenger `17` (`17 <= 20`) | `1 -> 2` | 1 | - | Seat 1 of 2 taken |
| Boarding | Bus `20` | Passenger `18` (`18 <= 20`) | `2 -> 3` | 2 | - | Bus 20 full (`count == capacity`) |
| Candidate | Last bus full | `passengers[2] = 18` | 3 | 2 | 18 | Initialize candidate at last boarded passenger |
| Back-off | `i = 2` | `passengers[2] == 18` | - | - | `18 -> 17` | Occupied minute skipped |
| Back-off | `i = 1` | `passengers[1] == 17` | - | - | `17 -> 16` | Occupied minute skipped |
| Back-off | `i = 0` | `passengers[0] == 2 != 16` | - | - | **16** | First unoccupied minute found |

Sorting both `buses` and `passengers` allows a linear two-pointer simulation of boarding. For each bus in chronological order, the algorithm boards as many waiting passengers with `passengers[idx] <= busTime` as fit within `capacity`:

```kotlin
busses.sort()
passengers.sort()

var lastPassengerIdx = 0
var lastBusPassengerCount = 0

busses.forEach { busTime ->
    lastBusPassengerCount = 0

    while (lastPassengerIdx < passengers.size &&
           lastBusPassengerCount < capacity &&
           passengers[lastPassengerIdx] <= busTime) {
        lastPassengerIdx++
        lastBusPassengerCount++
    }
}

// latest time = last bus's time (or the passenger before the last slot), minus 1 if taken
```

After the final bus is processed, two cases determine the upper-bound candidate arrival time:

1. **The last bus has an open seat** (`lastBusPassengerCount < capacity`): arriving as late as `buses.last()` boards that bus.
2. **The last bus is full** (`lastBusPassengerCount == capacity`): to displace the final passenger who boarded (`passengers[lastPassengerIdx - 1]`), the traveler must arrive strictly earlier than that passenger.

In either case, if the candidate time coincides with an existing passenger's arrival time, decrementing backward through the sorted `passengers` array finds the largest unoccupied minute.

## Approach 1: Greedy Boarding and Collision Back-Off (Optimal)

```kotlin
class LatestTimeToCatchBus {
    /**
     * @param buses      bus times
     * @param passengers passenger times
     * @param capacity   seats per bus
     * @return           latest catch time
     */
    fun latestTimeCatchTheBus(buses: IntArray, passengers: IntArray, capacity: Int): Int {
        buses.sort()
        passengers.sort()

        var lastPassengerIdx = 0
        var lastBusPassengerCount = 0

        for (busTime in buses) {
            lastBusPassengerCount = 0

            while (lastPassengerIdx < passengers.size &&
                   lastBusPassengerCount < capacity &&
                   passengers[lastPassengerIdx] <= busTime) {
                lastPassengerIdx++
                lastBusPassengerCount++
            }
        }

        // the last bus's last slot
        var latestTime = if (lastBusPassengerCount < capacity) {
            buses.last()
        } else {
            passengers[lastPassengerIdx - 1] - 1
        }

        // avoid collision with existing passengers
        var idx = lastPassengerIdx - 1
        while (idx >= 0 && passengers[idx] == latestTime) {
            latestTime--
            idx--
        }

        return latestTime
    }
}
```

```java
import java.util.*;

public class LatestTimeToCatchABus {
    /**
     * @param buses      bus times
     * @param passengers passenger times
     * @param capacity   seats per bus
     * @return           latest catch time
     */
    public int latestTimeCatchTheBus(int[] buses, int[] passengers, int capacity) {
        Arrays.sort(buses);
        Arrays.sort(passengers);

        int idx = 0, count = 0;

        for (int bus : buses) {
            count = 0;

            while (idx < passengers.length && count < capacity && passengers[idx] <= bus) {
                idx++;
                count++;
            }
        }

        int latest = count < capacity ? buses[buses.length - 1] : passengers[idx - 1];

        int i = idx - 1;

        while (i >= 0 && passengers[i] == latest) {
            latest--;
            i--;
        }

        return latest;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class LatestTimeToCatchABus {
public:
    /**
     * @param buses      bus times
     * @param passengers passenger times
     * @param capacity   seats per bus
     * @return           latest catch time
     */
    int latestTimeCatchTheBus(std::vector<int>& buses, std::vector<int>& passengers, int capacity) {
        std::sort(buses.begin(), buses.end());
        std::sort(passengers.begin(), passengers.end());

        int idx = 0, count = 0;

        for (int bus : buses) {
            count = 0;

            while (idx < (int)passengers.size() && count < capacity && passengers[idx] <= bus) {
                idx++;
                count++;
            }
        }

        int latest = count < capacity ? buses.back() : passengers[idx - 1];

        int i = idx - 1;

        while (i >= 0 && passengers[i] == latest) {
            latest--;
            i--;
        }

        return latest;
    }
};
```

```python
def latest_time_catch_the_bus(buses: list[int], passengers: list[int], capacity: int) -> int:
    """
    @param buses:      bus times
    @param passengers: passenger times
    @param capacity:   seats per bus
    @return:           latest catch time
    """
    buses.sort()
    passengers.sort()

    idx = 0
    count = 0

    for bus in buses:
        count = 0

        while idx < len(passengers) and count < capacity and passengers[idx] <= bus:
            idx += 1
            count += 1

    latest = buses[-1] if count < capacity else passengers[idx - 1]

    i = idx - 1

    while i >= 0 and passengers[i] == latest:
        latest -= 1
        i -= 1

    return latest
```

```rust
impl Solution {
    /// @param buses      bus times
    /// @param passengers passenger times
    /// @param capacity   seats per bus
    /// @return           latest catch time
    pub fn latest_time_catch_the_bus(
        mut buses: Vec<i32>,
        mut passengers: Vec<i32>,
        capacity: i32,
    ) -> i32 {
        buses.sort_unstable();
        passengers.sort_unstable();

        let (mut idx, mut count) = (0usize, 0);

        for &bus in &buses {
            count = 0;

            while idx < passengers.len() && count < capacity && passengers[idx] <= bus {
                idx += 1;
                count += 1;
            }
        }

        let mut latest = if count < capacity {
            buses.last().map_or(0, |&v| v)
        } else {
            passengers[idx - 1]
        };

        while idx > 0 && passengers[idx - 1] == latest {
            latest -= 1;
            idx -= 1;
        }

        latest
    }
}
```

## Dry Run

**Input:** `buses = [10, 20]`, `passengers = [2, 17, 18, 19]`, `capacity = 2`.

```
bus 10: boards passenger 2          -> idx = 1, count = 1
bus 20: boards passengers 17, 18    -> idx = 3, count = 2
count == capacity -> candidate latest = passengers[2] = 18
back-off:
  passengers[2] == 18 -> latest = 17, idx = 2
  passengers[1] == 17 -> latest = 16, idx = 1
  passengers[0] == 2 != 16 -> stop

Output: 16
```

## Complexity

Let $b$ be the number of buses and $p$ be the number of passengers.

**Time.** Sorting both arrays takes $O(b \log b + p \log p)$, followed by a linear two-pointer simulation and backward collision scan of $O(b + p)$:

$$
T(b, p) = O(b \log b + p \log p)
$$

**Space.** In-place sorting and scalar pointers (excluding the sorting algorithm's internal stack):

$$
S(b, p) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why walk backward from the candidate time rather than subtracting one?" Because the traveler cannot share an arrival time with any existing passenger, a contiguous block of occupied minutes (such as `17` and `18` in the example) must be skipped completely. Decrementing in lockstep with the sorted `passengers` index finds the first unoccupied minute in linear time without a hash set.
