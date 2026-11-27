# 17.12 Bus Routes

> **Source:** [`src/main/kotlin/graph/BusRoutes.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/BusRoutes.kt)
> **Pattern:** stop→bus two-layer BFS · **Core page**

## The Problem

Given an array `routes`, where `routes[i]` lists the stops visited cyclically by bus `i`, compute the minimum number of **buses** required to travel from `source` to `target` (stops may be shared across multiple bus routes). Boarding a bus counts as 1 regardless of how many stops are traversed along that route; if `source == target`, no bus is needed and the answer is `0`. Return `-1` if `target` is unreachable.

- Constraints: $1 \le \text{routes.length} \le 500$; total stop entries across all routes $\le 10^5$; $0 \le \text{stop} < 10^6$.

## Examples

```
Input:  routes = [[1,2,7],[3,6,7]], source = 1, target = 6
Output: 2
Explanation: Board bus 0 at stop 1 and ride to stop 7 (1 bus). Transfer to bus 1 at
             stop 7 and ride to stop 6 (2 buses). No single route contains both stop 1
             and stop 6, so 2 buses is minimal.

Input:  routes = [[7,12],[4,5,15],[6],[15,19],[9,12,13]], source = 15, target = 12
Output: -1
Explanation: From stop 15, buses 1 and 3 reach only stops {4, 5, 15, 19}. None of those
             stops appear on buses 0, 2, or 4, so stop 12 cannot be reached.
```

<figure>
<img src="../figures/ch17_bus_routes.svg" alt="Bus Routes diagram"/>
</figure>

## Intuition: Modeling Buses as the Cost Unit

Trace the example `routes = [[1, 2, 7], [3, 6, 7]]` from `source = 1` to `target = 6`. Standing at stop `1`, boarding bus `0` (`busCount = 1`) unlocks every stop on that route at once: stops `2` and `7` both become reachable for the price of `1` bus ride. Stop `7` is also served by bus `1`, so transferring to bus `1` (`busCount = 2`) unlocks stops `3` and `6` together, hitting `target = 6` in `2` buses. Each BFS layer therefore expands one entire bus route rather than one adjacent stop.

### Why the Baseline Fails

Building a standard stop-to-stop graph where adjacent stops on a route are connected by edges optimizes the wrong objective: BFS minimizes the number of *stops* traversed rather than the number of *buses* boarded. Furthermore, connecting every pair of stops on a single route of length $L$ creates $\Theta(L^2)$ edges, blowing up memory and time when long routes contain thousands of stops.

### The Structural Invariant

The objective counts **bus boardings**: once a passenger boards bus `b`, every stop in `routes[b]` becomes reachable at the same bus count `count + 1`. Constructing an inverted index `stop -> [buses serving stop]` models a two-layer bipartite graph between stops and buses. Running BFS from `(source, 0)` expands each unvisited bus at most once and enqueues all of its unvisited stops at depth `count + 1`, matching the layered BFS structure from [Section 6.1](../ch06-graphs/word-ladder.md). Physically in the queue loop, `visitedBuses` ensures the inner loop scans `routes[bus]` at most once per bus, while `visitedStops` ensures no stop is pushed twice at a larger bus count.

<div class="callout keyidea">
<span class="label">Key idea</span>

Let $|\text{routes}[i]|$ denote the number of stops on bus route $i$. Maintaining two distinct visited sets (`visitedBuses` and `visitedStops`) guarantees linear traversal over the total route-stop incidence size $\sum_i |\text{routes}[i]|$. Every bus route is expanded at most once, and every stop is enqueued at most once at its minimum bus-boarding distance.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Handle `source == target` upfront by returning `0` before consulting the stop-to-bus map. If `source == target` does not appear in any bus route, omitting this early guard incorrectly returns `-1` instead of `0`.

</div>

### Intermediate State Progression (`routes = [[1,2,7], [3,6,7]]`, `source = 1`, `target = 6`)

| Step | Popped `(stop, count)` | Newly Boarded Buses | Enqueued `(stop, count + 1)` | `visitedBuses` |
|------|------------------------|---------------------|------------------------------|----------------|
| Init | - | - | `(1, 0)` | `{}` |
| 1 | `(1, 0)` | bus `0` (`[1,2,7]`) | `(2, 1)`, `(7, 1)` | `{0}` |
| 2 | `(2, 1)` | none (`0` visited) | none | `{0}` |
| 3 | `(7, 1)` | bus `1` (`[3,6,7]`) | `(3, 2)`, `(6, 2)` | `{0, 1}` |
| 4 | `(3, 2)` | none (`1` visited) | none | `{0, 1}` |
| 5 | `(6, 2)` | `stop == target` -> return `2` | - | `{0, 1}` |

## Approach 1: Stop-to-Stop BFS (Incorrect Cost Model)

A standard BFS connecting adjacent stops counts individual stop transitions rather than bus boardings, violating the problem objective.

## Approach 2: Stop-to-Bus Two-Layer BFS (Optimal)

```kotlin
import java.util.*

class BusRoutes {
    data class Node(val stop: Int, val busCount: Int)

    /**
     * @param routes bus -> stops
     * @param source start stop
     * @param target target stop
     * @return      fewest buses, or -1
     */
    fun numBusesToDestination(routes: Array<IntArray>, source: Int, target: Int): Int {
        if (source == target) return 0

        val graph = mutableMapOf<Int, MutableList<Int>>()   // stop -> buses through it

        for (bus in routes.indices) {
            for (stop in routes[bus]) {
                graph.getOrPut(stop) { mutableListOf() }.add(bus)
            }
        }

        val queue: Queue<Node> = LinkedList()
        val visitedBuses = mutableSetOf<Int>()
        val visitedStops = mutableSetOf<Int>()

        queue.offer(Node(source, 0))
        visitedStops.add(source)

        while (queue.isNotEmpty()) {
            val (currentStop, busCount) = queue.poll()

            if (currentStop == target) return busCount

            graph[currentStop]?.let { buses ->
                for (bus in buses) {
                    if (bus !in visitedBuses) {
                        visitedBuses.add(bus)

                        for (stop in routes[bus]) {
                            if (stop !in visitedStops) {
                                queue.offer(Node(stop, busCount + 1))
                                visitedStops.add(stop)
                            }
                        }
                    }
                }
            }
        }
        return -1
    }
}
```

```java
import java.util.*;

public class BusRoutes {
    /**
     * @param routes bus -> stops
     * @param source start stop
     * @param target target stop
     * @return      fewest buses, or -1
     */
    public int numBusesToDestination(int[][] routes, int source, int target) {
        if (source == target) return 0;

        Map<Integer, List<Integer>> graph = new HashMap<>();   // stop -> buses through it

        for (int bus = 0; bus < routes.length; bus++) {
            for (int stop : routes[bus]) {
                graph.computeIfAbsent(stop, k -> new ArrayList<>()).add(bus);
            }
        }

        Queue<int[]> queue = new LinkedList<>();               // {stop, busCount}
        Set<Integer> visitedBuses = new HashSet<>();
        Set<Integer> visitedStops = new HashSet<>();
        queue.offer(new int[]{source, 0});
        visitedStops.add(source);

        while (!queue.isEmpty()) {
            int[] top = queue.poll();
            int stop = top[0], count = top[1];

            if (stop == target) return count;

            for (int bus : graph.getOrDefault(stop, List.of())) {
                if (visitedBuses.add(bus)) {                   // first ride of this bus
                    for (int s : routes[bus]) {
                        if (visitedStops.add(s)) {
                            queue.offer(new int[]{s, count + 1});
                        }
                    }
                }
            }
        }

        return -1;
    }
}
```

```cpp
#include <queue>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class BusRoutes {
public:
    /**
     * @param routes bus -> stops
     * @param source start stop
     * @param target target stop
     * @return      fewest buses, or -1
     */
    int numBusesToDestination(std::vector<std::vector<int>>& routes, int source, int target) {
        if (source == target) return 0;

        std::unordered_map<int, std::vector<int>> graph;      // stop -> buses through it

        for (int bus = 0; bus < (int)routes.size(); bus++) {
            for (int stop : routes[bus]) graph[stop].push_back(bus);
        }

        std::queue<std::pair<int, int>> queue;                // {stop, busCount}
        std::unordered_set<int> visitedBuses, visitedStops;
        queue.push({source, 0});
        visitedStops.insert(source);

        while (!queue.empty()) {
            auto [stop, count] = queue.front(); queue.pop();

            if (stop == target) return count;

            for (int bus : graph[stop]) {
                if (visitedBuses.insert(bus).second) {        // first ride of this bus
                    for (int s : routes[bus]) {
                        if (visitedStops.insert(s).second) {
                            queue.push({s, count + 1});
                        }
                    }
                }
            }
        }

        return -1;
    }
};
```

```python
from collections import deque

def num_buses_to_destination(routes: list[list[int]], source: int, target: int) -> int:
    """
    @param routes: bus -> stops
    @param source: start stop
    @param target: target stop
    @return:       fewest buses, or -1
    """
    if source == target:
        return 0

    graph = {}                                   # stop -> buses through it

    for bus, stops in enumerate(routes):
        for stop in stops:
            graph.setdefault(stop, []).append(bus)

    queue = deque([(source, 0)])
    visited_buses = set()
    visited_stops = {source}

    while queue:
        stop, count = queue.popleft()

        if stop == target:
            return count

        for bus in graph.get(stop, []):
            if bus not in visited_buses:
                visited_buses.add(bus)

                for s in routes[bus]:
                    if s not in visited_stops:
                        visited_stops.add(s)
                        queue.append((s, count + 1))

    return -1
```

```rust
use std::collections::{HashMap, HashSet, VecDeque};

impl Solution {
    /// @param routes bus -> stops
    /// @param source start stop
    /// @param target target stop
    /// @return      fewest buses, or -1
    pub fn num_buses_to_destination(routes: Vec<Vec<i32>>, source: i32, target: i32) -> i32 {
        if source == target { return 0; }

        let mut graph: HashMap<i32, Vec<usize>> = HashMap::new();   // stop -> buses

        for (bus, stops) in routes.iter().enumerate() {
            for &stop in stops { graph.entry(stop).or_default().push(bus); }
        }

        let mut queue = VecDeque::new();
        let mut visited_buses = HashSet::new();
        let mut visited_stops = HashSet::new();
        queue.push_back((source, 0));
        visited_stops.insert(source);

        while let Some((stop, count)) = queue.pop_front() {
            if stop == target { return count; }

            if let Some(buses) = graph.get(&stop) {
                for &bus in buses {
                    if visited_buses.insert(bus) {                  // first ride of this bus
                        for &s in &routes[bus] {
                            if visited_stops.insert(s) {
                                queue.push_back((s, count + 1));
                            }
                        }
                    }
                }
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `routes = [[1,2,7],[3,6,7]]`, `source = 1`, `target = 6`.

```
graph: 1->[0], 2->[0], 7->[0,1], 3->[1], 6->[1]

queue=[(1,0)].  visitedStops={1}, visitedBuses={}
poll (1,0): not target.  buses at 1: [0].  bus 0 new -> visitedBuses={0}.
   stops of bus 0: 1(seen), 2(new) -> enqueue (2,1); 7(new) -> enqueue (7,1).  visitedStops={1,2,7}
poll (2,1): buses at 2: [0] visited -> skip.
poll (7,1): buses at 7: [0] visited; [1] new -> visitedBuses={0,1}.
   stops of bus 1: 3(new) -> (3,2); 6(new) -> (6,2); 7(seen).  visitedStops={1,2,7,3,6}
poll (3,2): buses [1] visited.
poll (6,2): == target -> return 2 ✓
```

The two-layer structure is evident at stop 7, which serves as the transfer point between bus 0 and bus 1, incrementing `busCount` from 1 to 2. `visitedStops` prevents re-enqueueing stop 7 from bus 1, and `visitedBuses` prevents re-examining bus 0; both guards are necessary to maintain the $O(B \cdot S)$ bound.

## Complexity

Let $B$ be the number of bus routes and $S$ be the maximum number of stops on a single route (so $B \cdot S$ upper-bounds $\sum_i |\text{routes}[i]|$).

**Time.** Each bus route and its stops are processed at most once:

$$
T(B, S) = O(B \cdot S)
$$

**Space.** The inverted stop-to-bus map and BFS structures:

$$
S(B, S) = O(B \cdot S)
$$

## Variants and Follow-Ups

- **Word Ladder** ([6.1](../ch06-graphs/word-ladder.md)): Uses the same layered BFS over implicit adjacency lists of words.
- **Minimum Genetic Mutations** ([17.13](minimum-genetic-mutations.md)): A compact counterpart using 4-character neighbor generation in place of route tables.
- **Follow-up question:** *Why are buses rather than stops modeled as the primary graph transitions?* The unit of cost is a single bus boarding: an edge connects any two buses sharing a stop, while traveling along stops of the same bus incurs zero additional cost. Modeling stops as vertices measures stop count rather than transfers; identifying the exact cost unit determines the correct graph abstraction.
