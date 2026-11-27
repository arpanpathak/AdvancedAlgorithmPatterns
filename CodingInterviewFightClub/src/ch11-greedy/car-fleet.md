# 11.5 Car Fleet

> **Source:** [`src/main/kotlin/greedy/CarFleet.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/CarFleet.kt)
> **Pattern:** sort by position + ETA sweep · **Core page**

## The Problem

There are `n` cars traveling toward a destination at mile `target` along a single-lane road, starting at distinct positions `position[i]` with constant speeds `speed[i]`. A car **cannot pass** another car ahead of it; instead, if a faster trailing car catches up to a slower car or fleet ahead (including catching up at the exact instant they reach `target`), it slows down and joins that **fleet**, moving at the slower fleet's speed. A single car that never merges with another car also counts as a fleet. Return the total number of fleets that arrive at `target`.

- Constraints: $1 \le n \le 10^5$; $0 \le \text{position}[i] < \text{target} \le 10^6$; $1 \le \text{speed}[i] \le 10^6$; all values in `position` are distinct.

## Examples

```
Example 1:
Input:  target = 12, position = [10, 8, 0, 5, 3], speed = [2, 4, 1, 1, 3]
Output: 3
Explanation:
  Unimpeded arrival times (target - pos) / speed, ordered from closest to farthest:
    pos 10 (speed 2): (12 - 10) / 2 = 1.0  -> leads Fleet 1 (arrives at t = 1.0).
    pos  8 (speed 4): (12 -  8) / 4 = 1.0  -> catches pos 10 right at target (joins Fleet 1).
    pos  5 (speed 1): (12 -  5) / 1 = 7.0  -> 7.0 > 1.0, leads Fleet 2 (arrives at t = 7.0).
    pos  3 (speed 3): (12 -  3) / 3 = 3.0  -> 3.0 <= 7.0, catches pos 5 at mile 6 (joins Fleet 2).
    pos  0 (speed 1): (12 -  0) / 1 = 12.0 -> 12.0 > 7.0, leads Fleet 3 (arrives at t = 12.0).
  In total, 3 distinct fleets arrive at target = 12.

Example 2:
Input:  target = 10, position = [3], speed = [3]
Output: 1
Explanation:
  There is only one car on the road, so it travels unimpeded and arrives as 1 fleet.
```

<figure>
<img src="../figures/ch11_car_fleet.svg" alt="Car Fleet diagram"/>
</figure>

## Intuition: arrival times determine which cars merge

Consider the example `target = 12`, `position = [10, 8, 0, 5, 3]`, and `speed = [2, 4, 1, 1, 3]`. The car closest to the destination starts at position `10` with speed `2` and needs `(12 - 10) / 2 = 1` hour to arrive. Behind it at position `8`, a faster car with speed `4` needs `(12 - 8) / 4 = 1` hour, so it catches the front car right at `target = 12` and joins the same fleet. Further back, the car at position `5` with speed `1` needs `7` hours, so it never catches the `1`-hour fleet ahead and leads a new fleet; the car behind it at position `3` with speed `3` would finish in `3` hours on an open road, so it catches the `5`-mile car before `target` and slows down to arrive at hour `7`.

Simulating physical catch-up events iteratively requires computing pairwise intersection times and repeatedly updating speeds whenever two cars merge, which degrades to $O(n^2)$ time for $n$ cars and fails to scale to $n = 10^5$.

A kinematic invariant eliminates all simulation. For any car `i` starting at `position[i]` with velocity `speed[i]` heading toward `target`, its unimpeded estimated time of arrival is:

$$
\text{ETA}(i) = \frac{\text{target} - \text{position}[i]}{\text{speed}[i]}
$$

In the algorithm, this ratio replaces physical collision simulation with a single floating-point comparison: after sorting cars from closest to `target` to farthest, comparing each car's $\text{ETA}(i)$ against the running maximum `currentSlowestEta` determines whether `fleets` increments and `currentSlowestEta` updates to $\text{ETA}(i)$ (a new fleet leader) or remains unchanged (the car merges into the fleet ahead).

Because cars travel on a single lane and cannot overtake, a car can interact only with fleets starting physically *ahead* of it. A trailing car catches the fleet immediately ahead at or before `target` **if and only if its unimpeded ETA is less than or equal to the ahead fleet leader's ETA**. Once merged, the trailing car adopts the leader's slower speed and never affects any car behind it differently than the leader already does.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sort cars by `position` descending (closest to `target` first) and sweep while maintaining `currentSlowestEta`, the maximum ETA seen so far. A car forms a new fleet leader if and only if its unimpeded ETA is strictly greater than `currentSlowestEta`; otherwise it merges into the fleet ahead. The total number of fleets equals the number of strict prefix maxima in the reverse-position ETA sequence.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Compute $\text{ETA}(i)$ in floating-point arithmetic (`Double` / `f64`), because integer division truncates fractional arrival times and can falsely treat a slightly slower car as catching a faster one. In addition, use a **strict** inequality (`eta > currentSlowestEta`): two cars with identical ETAs arrive at `target` at the exact same instant and merge into a single fleet.

</div>

Tracing `target = 12`, `position = [10, 8, 0, 5, 3]`, `speed = [2, 4, 1, 1, 3]` after sorting by position descending demonstrates how strict prefix maxima partition the cars into fleets:

| Step | Position | Speed | Unimpeded ETA | Previous `slowest` | `eta > slowest` | Outcome | `fleets` | Updated `slowest` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | 2 | $(12 - 10) / 2 = 1.0$ | 0.0 | true | New fleet leader | 1 | 1.0 |
| 2 | 8 | 4 | $(12 - 8) / 4 = 1.0$ | 1.0 | false | Merges at `target` (tie) | 1 | 1.0 |
| 3 | 5 | 1 | $(12 - 5) / 1 = 7.0$ | 1.0 | true | New fleet leader | 2 | 7.0 |
| 4 | 3 | 3 | $(12 - 3) / 3 = 3.0$ | 7.0 | false | Catches fleet led by 5 | 2 | 7.0 |
| 5 | 0 | 1 | $(12 - 0) / 1 = 12.0$ | 7.0 | true | New fleet leader | 3 | 12.0 |

Sorting by position rather than ETA is mandatory because lane order determines which cars can physically block which others. Once cars are ordered from front to back, the ETA comparison alone determines every merge decision.

## Approach 1: Pairwise catch-up simulation

Computing pairwise catch-up times and simulating merges iteratively takes $O(n^2)$ time and exceeds time limits for $n \le 10^5$.

## Approach 2: Position sort and ETA sweep (repository version, optimal)

```kotlin
class CarFleet {
    data class Car(val position: Double, val eta: Double)

    /**
     * @param target   destination distance
     * @param position position[i] of car i
     * @param speed    speed[i] of car i
     * @return         number of fleets reaching the target
     */
    fun carFleet(target: Int, position: IntArray, speed: IntArray): Int {
        var (fleets, n) = listOf(0, position.size)
        val cars = mutableListOf<Car>()

        // t = s / v  (time to cover the remaining distance)
        position.forEachIndexed { i, pos ->
            cars.add(Car(pos.toDouble(), (target - pos).toDouble() / speed[i].toDouble()))
        }

        // Sort by position descending: the car closest to target leads its fleet.
        cars.sortBy { -it.position }

        var currentSlowestEta = 0.0
        cars.forEach { car ->
            // ETA larger than the current fleet leader -> catches nothing: new fleet
            if (car.eta > currentSlowestEta) {
                fleets++
                currentSlowestEta = car.eta
            }
        }
        return fleets
    }
}
```

```java
import java.util.*;

public class CarFleet {
    /**
     * @param target   destination distance
     * @param position position[i] of car i
     * @param speed    speed[i] of car i
     * @return         number of fleets reaching the target
     */
    public int carFleet(int target, int[] position, int[] speed) {
        int n = position.length;
        double[][] cars = new double[n][2];       // {position, time to reach target}

        for (int i = 0; i < n; i++) {
            cars[i][0] = position[i];
            cars[i][1] = (double) (target - position[i]) / speed[i];
        }
        Arrays.sort(cars, (a, b) -> Double.compare(b[0], a[0]));   // position descending

        int fleets = 0;
        double slowest = 0;

        for (double[] car : cars) {
            if (car[1] > slowest) {               // later than the fleet ahead: new fleet
                fleets++;
                slowest = car[1];
            }
        }

        return fleets;
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class CarFleet {
public:
    /**
     * @param target   destination distance
     * @param position position[i] of car i
     * @param speed    speed[i] of car i
     * @return         number of fleets reaching the target
     */
    int carFleet(int target, std::vector<int>& position, std::vector<int>& speed) {
        int n = position.size();
        std::vector<std::pair<int, double>> cars;        // {position, time}

        for (int i = 0; i < n; i++) {
            cars.push_back({position[i], (double)(target - position[i]) / speed[i]});
        }
        std::sort(cars.begin(), cars.end(),              // position descending
                  [](const auto& a, const auto& b) { return a.first > b.first; });

        int fleets = 0;
        double slowest = 0;

        for (auto& [_, eta] : cars) {
            if (eta > slowest) {                         // later than the fleet ahead: new fleet
                fleets++;
                slowest = eta;
            }
        }

        return fleets;
    }
};
```

```python
def car_fleet(target: int, position: list[int], speed: list[int]) -> int:
    """
    @param target:   destination distance
    @param position: position[i] of car i
    @param speed:    speed[i] of car i
    @return:         number of fleets reaching the target
    """
    cars = sorted(zip(position, speed), reverse=True)    # position descending
    fleets = 0
    slowest = 0.0

    for pos, spd in cars:
        eta = (target - pos) / spd
        if eta > slowest:                                # later than the fleet ahead: new fleet
            fleets += 1
            slowest = eta

    return fleets
```

```rust
impl Solution {
    /// @param target   destination distance
    /// @param position position[i] of car i
    /// @param speed    speed[i] of car i
    /// @return         number of fleets reaching the target
    pub fn car_fleet(target: i32, position: Vec<i32>, speed: Vec<i32>) -> i32 {
        let mut cars: Vec<(i32, f64)> = position
            .into_iter()
            .zip(speed)
            .map(|(p, s)| (p, (target - p) as f64 / s as f64))
            .collect();
        cars.sort_unstable_by(|a, b| b.0.cmp(&a.0));

        let mut fleets = 0;
        let mut slowest = 0.0_f64;

        for (_, eta) in cars {
            if eta > slowest {
                fleets += 1;
                slowest = eta;
            }
        }

        fleets
    }
}
```

## Dry run

**Input:** `target = 12`, `position = [10,8,0,5,3]`, `speed = [2,4,1,1,3]`.

```
ETAs (12 - pos) / speed:  car@10: 2/2=1, car@8: 4/4=1, car@5: 7/1=7, car@3: 9/3=3, car@0: 12/1=12

cars sorted by position descending: (10,1), (8,1), (5,7), (3,3), (0,12)

fleets=0, slowest=0
(10,1):  1 > 0  -> new fleet.  fleets=1, slowest=1
(8,1):   1 > 1? no -> merges into the fleet ahead (same arrival time 1).   fleets=1
(5,7):   7 > 1  -> new fleet.  fleets=2, slowest=7
(3,3):   3 > 7? no -> catches the (5) fleet, arriving at 7 together.       fleets=2
(0,12):  12 > 7 -> new fleet.  fleets=3, slowest=12

Output: 3
```

The two merge steps illustrate the kinematics: the car at position `8` reaches `target` at the exact same instant (`1`) as the car at `10`, and the car at position `3` (unimpeded ETA `3`) catches the slower fleet led by the car at `5` (ETA `7`) before `target`. A car forms a new fleet leader only when its ETA is strictly greater than the ETA of every car ahead of it.

## Complexity

**Time.** Dominated by sorting the `n` cars by position:

$$
T(n) = O(n \log n)
$$

**Space.** Auxiliary list of `(position, eta)` pairs:

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **Car Fleet II:** computes the exact *collision time* for each car rather than total fleet count, using a monotonic stack over positions and speeds (as covered in [Chapter 8](../ch08-stacks/index.md)).
- **Maximum Profit Assigning Work** ([`src/main/kotlin/greedy/MaxProfiAssigningWork.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MaxProfiAssigningWork.kt)): applies the same sort-then-sweep pattern across two correlated axes.
- **Interview follow-up:** "Why is a car's own speed irrelevant once it merges?" A merged fleet travels at the speed of its slowest member (the fleet leader's ETA). After the merge decision, the faster car's original speed cannot affect any car behind it, so the sweep tracks only `slowest`.
