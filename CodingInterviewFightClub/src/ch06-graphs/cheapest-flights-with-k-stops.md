# 6.5 Cheapest Flights With K Stops

> **Source:** [`src/main/kotlin/graph/greedy/CheapestFlightsWithKStops.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/greedy/CheapestFlightsWithKStops.kt)
> **Pattern:** Dijkstra + stop budget · **Core page**

## The Problem

Given `n` cities labeled `0` through `n - 1` connected by directed weighted flights `flights[i] = [from, to, price]`, determine the minimum total price to travel from city `src` to city `dst` with **at most `k` intermediate stops** (cities strictly between `src` and `dst`, which corresponds to at most `k + 1` directed flight legs). Return `-1` if no route from `src` to `dst` satisfies the stop limit.

- Constraints: $1 \le n \le 100$; $0 \le \text{flights.length} \le n(n - 1) / 2$; $1 \le \text{price} \le 10^4$; $0 \le \text{src}, \text{dst}, k < n$ with $\text{src} \ne \text{dst}$; no duplicate directed flights or self-loops.

## Examples

```
Input:  n = 4, flights = [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]],
        src = 0, dst = 3, k = 1
Output: 700
Explanation: The route 0 -> 1 -> 3 uses 1 intermediate stop (city 1, 2 flight legs)
             and costs 100 + 600 = 700. The cheaper route 0 -> 1 -> 2 -> 3 costs
             100 + 100 + 200 = 400, but it uses 2 intermediate stops (cities 1 and 2),
             which exceeds k = 1.

Input:  n = 4, flights = [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]],
        src = 0, dst = 3, k = 0
Output: -1
Explanation: With k = 0 intermediate stops, only a direct flight 0 -> 3 (1 leg) is
             permitted. Because no direct edge from 0 to 3 exists in flights, no
             valid route exists and the function returns -1.
```

<figure>
<img src="../figures/ch06_cheapest_flights_with_k_stops.svg" alt="Cheapest Flights With K Stops diagram"/>
</figure>

## Intuition: Shortest Path with a Hop Budget

Consider the first example with `n = 4` cities, departure `src = 0`, destination `dst = 3`, and stop limit `k = 1`. The cheapest route overall is `0 -> 1 -> 2 -> 3` at cost `100 + 100 + 200 = 400`, yet it passes through `2` intermediate cities (`1` and `2`), violating the `k = 1` limit. The optimal feasible route is `0 -> 1 -> 3` at cost `100 + 600 = 700` using `1` intermediate stop (`2` flight legs). A route's accumulated cost and its remaining stop budget therefore interact and must be tracked together.

Let $V = n$ denote the number of cities, $E$ the number of directed flights, and $k$ the maximum number of intermediate stops (at most $k + 1$ flight legs). Two natural baselines fail for opposite reasons. Exhaustive depth-first search over all routes of at most $k + 1$ flight legs explores $O(V^k)$ paths in dense flight networks, because each of the $k + 1$ steps can branch to up to $V$ outgoing cities, degrading to exponential time. Conversely, standard Dijkstra's algorithm settles each city permanently upon its first minimum-cost extraction; when a hop limit applies, the cheapest path to an intermediate city may consume too many legs to reach `dst`, causing standard cost-only settling to discard a slightly costlier path with fewer legs that is the sole feasible continuation.

Formulating the search over augmented states `(city, cost, stops)` restores the greedy optimality invariant at the destination. Because all flight prices are non-negative and the min-heap orders states by accumulated `cost`, the **first time `dst` is popped** with `stops <= k + 1` is guaranteed to represent the minimum-cost valid itinerary.

<div class="callout keyidea">
<span class="label">Key idea</span>

Carrying the leg counter `stops` inside each priority-queue tuple `(city, cost, stops)` and filtering out any popped state with `stops > k + 1` preserves Dijkstra's greedy cost ordering while enforcing the hop budget. Because `k` counts intermediate stops, the maximum permitted leg count is `k + 1`.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two subtle traps arise in hop-constrained shortest paths. First, conflating intermediate stops with flight legs causes an off-by-one error: a direct flight uses `0` stops and `1` leg, so `k` stops allow at most `k + 1` legs. Second, pruning on `currentCost > minCost[node]` can, on adversarial graphs, discard a more expensive prefix with fewer stops that is required to reach `dst` within budget; tracking `minStops[node]` (accepting arrivals with strictly fewer legs) or running $k + 1$ layered Bellman-Ford relaxations avoids that pruning hazard completely.

</div>

The modified search enforces the hop constraint through two mechanisms:

1. **Augmented state `(city, cost, stops)`:** The leg counter travels inside the priority queue state tuple (as introduced in the [pattern primer](pattern-primer.md)), incrementing by one on each flight leg.
2. **Budget filtering:** Any popped state with `stops > k + 1` exceeds the allowed leg count and is discarded immediately regardless of cost.

Tracing the first example (`n = 4`, `src = 0`, `dst = 3`, `k = 1`, leg budget `k + 1 = 2`) illustrates how the cheaper 3-leg route is filtered out while the valid 2-leg route succeeds:

| Step | Popped `(cost, city, stops)` | Budget Check (`stops <= 2`) | Action / Pushed States | Min-Heap After Step |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `(0, 0, 0)` | Pass (`0 <= 2`) | Relax `0 -> 1` (+100); push `(100, 1, 1)` | `[(100, 1, 1)]` |
| 2 | `(100, 1, 1)` | Pass (`1 <= 2`) | Relax `1 -> 2` (+100), `1 -> 3` (+600) | `[(200, 2, 2), (700, 3, 2)]` |
| 3 | `(200, 2, 2)` | Pass (`2 <= 2`) | Relax `2 -> 0` (+100), `2 -> 3` (+200) | `[(300, 0, 3), (400, 3, 3), (700, 3, 2)]` |
| 4 | `(300, 0, 3)` | Fail (`3 > 2`) | Discard (over leg budget) | `[(400, 3, 3), (700, 3, 2)]` |
| 5 | `(400, 3, 3)` | Fail (`3 > 2`) | Discard (cheaper route `0->1->2->3` exceeds budget) | `[(700, 3, 2)]` |
| 6 | `(700, 3, 2)` | Pass (`2 <= 2`) | `city == dst`; return `700` | `[]` |

**Why compare against `k + 1` instead of `k`?** The parameter `k` counts *intermediate stops*, whereas each transition in the graph corresponds to a flight leg. A direct flight involves 0 intermediate stops and 1 leg; in general, `k` intermediate stops correspond to `k + 1` legs. Explicitly distinguishing stops from legs prevents an off-by-one error.

## Approach 1: Layered Bellman-Ford Relaxation

With $E$ directed flights and a limit of $k$ intermediate stops, relaxing all $E$ edges $k + 1$ times while copying the distance array between iterations computes the exact shortest path using at most $k + 1$ legs in $O(k \cdot E)$ time without a priority queue; each pass reads costs from the previous layer's array and writes improved costs into the next layer's array.

## Approach 2: Budget-Aware Dijkstra (Optimal)

```kotlin
import java.util.*

class CheapestFlightsWithKStops {
    data class Node(val dest: Int, val cost: Int)
    data class State(val node: Int, val cost: Int, val stops: Int)   // legs taken so far

    /**
     * @param n       number of cities (0..n-1)
     * @param flights flights[i] = [from, to, price]
     * @param src     departure city
     * @param dst     arrival city
     * @param k       max intermediate stops allowed
     * @return        cheapest price with at most k stops, or -1
     */
    fun findCheapestPrice(n: Int, flights: Array<IntArray>, src: Int, dst: Int, k: Int): Int {
        // Build the graph from the input flights
        val graph = mutableMapOf<Int, MutableList<Node>>()
        flights.forEach { flight ->
            graph.getOrPut(flight[0]) { mutableListOf() }.add(Node(flight[1], flight[2]))
        }

        // Initialize the priority queue and cost tracking
        val minCost = Array(n) { Int.MAX_VALUE }
        val pq = PriorityQueue<State>(compareBy { it.cost })
        pq.offer(State(src, 0, 0))
        minCost[src] = 0

        while (pq.isNotEmpty()) {
            val (node, currentCost, stops) = pq.poll()

            // Drop states over the budget, or ones dominated by a cheaper arrival
            if (stops > k + 1 || currentCost > minCost[node]) continue
            minCost[node] = currentCost

            // First pop of dst = cheapest state that survived the budget filter
            if (node == dst) return currentCost

            // Explore neighbors
            graph[node]?.forEach { neighbor ->
                pq.offer(State(neighbor.dest, currentCost + neighbor.cost, stops + 1))
            }
        }

        return -1
    }
}
```

```java
import java.util.*;

public class CheapestFlightsWithKStops {
    // state: (city, accumulated cost, legs taken so far)
    private record State(int node, int cost, int stops) {}

    /**
     * @param n       number of cities (0..n-1)
     * @param flights flights[i] = [from, to, price]
     * @param src     departure city
     * @param dst     arrival city
     * @param k       max intermediate stops allowed
     * @return        cheapest price with at most k stops, or -1
     */
    public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
        Map<Integer, List<int[]>> graph = new HashMap<>();

        for (int[] f : flights) {
            graph.computeIfAbsent(f[0], x -> new ArrayList<>()).add(new int[]{f[1], f[2]});
        }

        int[] minCost = new int[n];
        Arrays.fill(minCost, Integer.MAX_VALUE);
        PriorityQueue<State> pq = new PriorityQueue<>(Comparator.comparingInt(s -> s.cost));
        pq.offer(new State(src, 0, 0));
        minCost[src] = 0;

        while (!pq.isEmpty()) {
            State s = pq.poll();
            if (s.stops() > k + 1 || s.cost() > minCost[s.node()]) continue;
            minCost[s.node()] = s.cost();

            if (s.node() == dst) return s.cost();

            for (int[] edge : graph.getOrDefault(s.node(), List.of())) {
                pq.offer(new State(edge[0], s.cost() + edge[1], s.stops() + 1));
            }
        }

        return -1;
    }
}
```

```cpp
#include <queue>
#include <unordered_map>
#include <vector>

class CheapestFlightsWithKStops {
public:
    /**
     * @param n       number of cities (0..n-1)
     * @param flights flights[i] = [from, to, price]
     * @param src     departure city
     * @param dst     arrival city
     * @param k       max intermediate stops allowed
     * @return        cheapest price with at most k stops, or -1
     */
    int findCheapestPrice(int n, std::vector<std::vector<int>>& flights, int src, int dst, int k) {
        std::unordered_map<int, std::vector<std::pair<int, int>>> graph;

        for (auto& f : flights) graph[f[0]].push_back({f[1], f[2]});

        std::vector<int> minCost(n, INT_MAX);
        // min-heap ordered by (cost, node, stops)
        auto cmp = [](const std::array<int,3>& a, const std::array<int,3>& b) { return a[0] > b[0]; };
        std::priority_queue<std::array<int,3>, std::vector<std::array<int,3>>, decltype(cmp)> pq(cmp);
        pq.push({0, src, 0});
        minCost[src] = 0;

        while (!pq.empty()) {
            auto [cost, node, stops] = pq.top();
            pq.pop();

            if (stops > k + 1 || cost > minCost[node]) continue;
            minCost[node] = cost;

            if (node == dst) return cost;

            for (auto& [next, price] : graph[node]) {
                pq.push({cost + price, next, stops + 1});
            }
        }

        return -1;
    }
};
```

```python
import heapq

def find_cheapest_price(n: int, flights: list[list[int]], src: int, dst: int, k: int) -> int:
    """
    @param n:       number of cities (0..n-1)
    @param flights: flights[i] = [from, to, price]
    @param src:     departure city
    @param dst:     arrival city
    @param k:       max intermediate stops allowed
    @return:        cheapest price with at most k stops, or -1
    """
    graph: dict[int, list[tuple[int, int]]] = {}

    for frm, to, price in flights:
        graph.setdefault(frm, []).append((to, price))

    min_cost = [float("inf")] * n
    pq = [(0, src, 0)]                 # (cost, city, legs taken)
    min_cost[src] = 0

    while pq:
        cost, node, stops = heapq.heappop(pq)

        if stops > k + 1 or cost > min_cost[node]:
            continue
        min_cost[node] = cost

        if node == dst:
            return cost

        for nxt, price in graph.get(node, []):
            heapq.heappush(pq, (cost + price, nxt, stops + 1))

    return -1
```

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    /// @param n       number of cities (0..n-1)
    /// @param flights flights[i] = [from, to, price]
    /// @param src     departure city
    /// @param dst     arrival city
    /// @param k       max intermediate stops allowed
    /// @return        cheapest price with at most k stops, or -1
    pub fn find_cheapest_price(n: i32, flights: Vec<Vec<i32>>, src: i32, dst: i32, k: i32) -> i32 {
        let mut graph: HashMap<i32, Vec<(i32, i32)>> = HashMap::new();

        for f in &flights {
            graph.entry(f[0]).or_default().push((f[1], f[2]));
        }

        let mut min_cost = vec![i32::MAX; n as usize];
        // BinaryHeap is a max-heap; Reverse makes it a min-heap on (cost, node, stops)
        let mut pq = BinaryHeap::new();
        pq.push(Reverse((0, src, 0)));
        min_cost[src as usize] = 0;

        while let Some(Reverse((cost, node, stops))) = pq.pop() {
            if stops > k + 1 || cost > min_cost[node as usize] {
                continue;
            }
            min_cost[node as usize] = cost;

            if node == dst {
                return cost;
            }

            if let Some(neighbors) = graph.get(&node) {
                for &(nxt, price) in neighbors {
                    pq.push(Reverse((cost + price, nxt, stops + 1)));
                }
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `n = 4`, `flights = [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]]`, `src = 0`, `dst = 3`, `k = 1` (leg budget `k + 1 = 2`).

```
Init: pq = [(0, 0, 0)]   # tuples are (cost, city, stops)

Step 1: pop (0, 0, 0)    | stops=0 <= 2, minCost[0]=0
        relax 0 -> 1 (+100) -> push (100, 1, 1)
        pq = [(100, 1, 1)]

Step 2: pop (100, 1, 1)  | stops=1 <= 2, minCost[1]=100
        relax 1 -> 2 (+100) -> push (200, 2, 2)
        relax 1 -> 3 (+600) -> push (700, 3, 2)
        pq = [(200, 2, 2), (700, 3, 2)]

Step 3: pop (200, 2, 2)  | stops=2 <= 2, minCost[2]=200
        relax 2 -> 0 (+100) -> push (300, 0, 3)
        relax 2 -> 3 (+200) -> push (400, 3, 3)
        pq = [(300, 0, 3), (400, 3, 3), (700, 3, 2)]

Step 4: pop (300, 0, 3)  | stops=3 > 2 -> discard (over leg budget)
        pq = [(400, 3, 3), (700, 3, 2)]

Step 5: pop (400, 3, 3)  | stops=3 > 2 -> discard (route 0->1->2->3 exceeds budget)
        pq = [(700, 3, 2)]

Step 6: pop (700, 3, 2)  | stops=2 <= 2, node == dst (3) -> return 700
```

The trace illustrates the core trade-off: `(400, 3, 3)` has lower cost but exceeds the leg budget and is discarded, whereas `(700, 3, 2)` satisfies the budget constraint and is returned. Standard Dijkstra without hop tracking would have returned `400`.

## Complexity

**Time.** Let $V = n$ be the number of cities, $E$ be the number of directed flights, and $k$ be the maximum number of intermediate stops. Each heap operation takes logarithmic time, and because a city may be pushed with multiple stop counts up to $k + 1$, the worst-case time complexity is:

$$
T(V, E, k) = O(E \cdot k \cdot \log(E \cdot k))
$$

In the algorithm, each flight edge can enqueue a new `(city, cost, stops)` tuple for up to $k + 1$ leg counts, and each push or pop performs a logarithmic heap sift.

**Space.** Storing the adjacency list, cost array, and priority queue requires:

$$
S(V, E) = O(V + E)
$$

The adjacency list stores $V$ city buckets and $E$ directed flight entries, `minCost` holds $V$ entries, and the priority queue holds active frontier states.

For small values of `k`, runtime behaves close to $O(E \log E)$.

## Variants and Follow-Ups

- **Pruning caveat:** Pruning solely on `cost > minCost[node]` can, in adversarial graphs, discard a more expensive prefix with fewer stops that is the only feasible way to reach `dst` within `k + 1` legs. Two fully general alternatives are: (a) pruning on `minStops[node]` (retaining any arrival with strictly fewer legs than previously seen at `node`), or (b) running $k + 1$ layered Bellman-Ford relaxations, which avoid cost-based pruning altogether.
- **Single-Threaded CPU** ([`src/main/kotlin/heap/SingleThreadedCPU.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/SingleThreadedCPU.kt)): applies an analogous augmented-state priority queue to task scheduling.
- **Network Delay Time:** setting `k = n - 1` removes the binding stop constraint, reducing this problem to standard single-source Dijkstra.
- **Design question:** *Why cannot `minCost` serve as a hard visited set?* A city reached via 1 stop and the same city reached via 3 stops have distinct remaining hop budgets and therefore lead to different feasible continuations. Because the stop count affects future reachability, it must be part of the search state.
