# 17.4 Travelling Salesman (Held-Karp)

> **Source:** [`src/main/kotlin/graph/tsp/TSPHelpKarp.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/tsp/TSPHelpKarp.kt)
> **Pattern:** bitmask DP · **Core page**

## The Problem

Given `cityCount` cities labeled `0` through `cityCount - 1`, a weighted directed complete graph represented by an $n \times n$ `distanceMatrix` (where `distanceMatrix[u][v]` is the non-negative travel cost from city `u` to city `v`), and a `startCity` (default `0`), compute the minimum-cost **Hamiltonian cycle**: a closed tour that starts at `startCity`, visits every other city **exactly once**, and returns to `startCity`. Return both the minimum total tour cost and the optimal vertex sequence (returning cost `0` and route `[startCity]` when `cityCount < 2`).

- Constraints: $1 \le \text{cityCount} \le 20$ (the Held-Karp dynamic program runs in $O(n^2 \cdot 2^n)$ time); all edge weights are non-negative integers with `distanceMatrix[i][i] == 0`.

## Examples

```
Input:  cityCount = 3, startCity = 0,
        distanceMatrix = [[0,10,15],[10,0,35],[15,35,0]]
Output: cost = 60, route = [0, 1, 2, 0]
Explanation: Starting from city 0, the two valid Hamiltonian cycles are 0 -> 1 -> 2 -> 0
             (cost 10 + 35 + 15 = 60) and 0 -> 2 -> 1 -> 0 (cost 15 + 35 + 10 = 60).
             Both achieve the minimum tour cost of 60.

Input:  cityCount = 4, startCity = 0,
        distanceMatrix = [[0,10,15,20],[10,0,35,25],[15,35,0,30],[20,25,30,0]]
Output: cost = 80, route = [0, 1, 3, 2, 0]
Explanation: Among all 3! = 6 tours starting at city 0, avoiding the heavy edge (1,2) of
             weight 35 yields 0 -> 1 -> 3 -> 2 -> 0 with cost 10 + 25 + 30 + 15 = 80
             (tied with its reverse 0 -> 2 -> 3 -> 1 -> 0), beating every tour that uses
             edge (1,2) (cost 95).
```

<figure>
<img src="../figures/ch17_travelling_salesman_held_karp.svg" alt="Travelling Salesman (Held-Karp) diagram"/>
</figure>

## Intuition: Collapsing $n!$ Permutations into $n \cdot 2^n$ Subset States

Consider the 3-city triangle with distances `0 <-> 1 = 10`, `0 <-> 2 = 15`, and `1 <-> 2 = 35`, starting at city `0`. After visiting `{0, 1}` and standing at city `1`, the best prefix cost is `10`; extending to city `2` gives subset `{0, 1, 2}` ending at `2` with cost `10 + 35 = 45`, and returning to `0` closes the tour at `45 + 15 = 60`. On a larger 5-city graph, two partial routes `0 -> 1 -> 2 -> 3` and `0 -> 2 -> 1 -> 3` both cover the exact same subset `{0, 1, 2, 3}` and stop at city `3`, so the costlier prefix can be discarded immediately because both face the exact same remaining leg to city `4` and back to `0`.

### Why the Baseline Fails

Exhaustive search evaluates all $(n - 1)!$ permutations of the $n$ cities starting from `startCity`. For $n = 15$, $(15 - 1)! = 87{,}178{,}291{,}200$ tours, which exceeds practical time limits by orders of magnitude. Most of that work is redundant because different orderings of the same prefix of visited cities share identical remaining subproblems.

### The Structural Invariant

The **Held-Karp algorithm** exploits optimal substructure over vertex subsets. Let `mask` be an $n$-bit integer whose $i$-th bit is `1` if city $i$ has been visited, let $c$ be the current ending city (with bit $c$ set in `mask`), and let $d[p][c]$ denote the direct edge weight from predecessor city $p$ to city $c$. Any two partial paths that have visited the exact same subset `mask` and end at the same city $c$ face the exact same set of remaining unvisited cities, so only the cheaper prefix can belong to an optimal tour. This defines the dynamic programming state:

$$
\text{cost}[\text{mask}][c] = \min \text{ cost to visit exactly the cities in } \text{mask} \text{ and end at } c
$$

To extend a partial path to city $c$, remove bit $c$ to form the predecessor subset $\text{before} = \text{mask} \oplus (1 \ll c)$ (written `mask xor (1 shl c)` in Kotlin) and take the minimum over every city $p$ present in `before`:

$$
\text{cost}[\text{mask}][c] = \min_{p \in \text{before}} \bigl(\text{cost}[\text{before}][p] + d[p][c]\bigr)
$$

In the DP loop, this recurrence looks up an already finalized smaller row `cost[before][p]` for each set bit $p$, adds the single edge `distanceMatrix[p][c]`, and overwrites `cost[mask][c]` (and `cameFrom[mask][c]`) whenever a cheaper predecessor is found. Encoding subsets as bitmasks (as introduced in [16.0](../ch16-bit-manipulation/pattern-primer.md)) turns set membership and element removal into $O(1)$ bitwise operations. Iterating `mask` in ascending integer order from `1` to `(1 shl n) - 1` guarantees that every strictly smaller subset `before < mask` is finalized before `mask` is evaluated.

<div class="callout keyidea">
<span class="label">Key idea</span>

Collapsing internal visit order into an unordered subset bitmask reduces the state space from $O(n!)$ permutations to $n \cdot 2^n$ `(mask, endpoint)` states. Evaluating up to $n$ predecessors per state yields $O(n^2 \cdot 2^n)$ time and $O(n \cdot 2^n)$ space, making exact TSP tractable up to $n \approx 20$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Use a bounded sentinel such as `INF = 1_000_000_000` rather than `Int.MAX_VALUE` when initializing `cost[][]`. Adding `distanceMatrix[previousCity][currentCity]` to `Int.MAX_VALUE` overflows signed 32-bit integers into negative numbers and corrupts the `totalCost < cost[mask][currentCity]` comparison.

</div>

### Intermediate State Progression (`3` Cities: `d(0,1)=10`, `d(0,2)=15`, `d(1,2)=35`)

| `visitedSoFar` (binary) | Subset | `currentCity` | `visitedBefore` | Best `previousCity` | `cost[mask][c]` |
|-------------------------|--------|---------------|-----------------|---------------------|-----------------|
| `001` (1) | `{0}` | `0` | - | base | `0` |
| `011` (3) | `{0, 1}` | `1` | `001` | `0` (`0 + 10`) | `10` |
| `101` (5) | `{0, 2}` | `2` | `001` | `0` (`0 + 15`) | `15` |
| `111` (7) | `{0, 1, 2}` | `1` | `101` | `2` (`15 + 35`) | `50` |
| `111` (7) | `{0, 1, 2}` | `2` | `011` | `1` (`10 + 35`) | `45` |
| Close cycle | `{0, 1, 2} -> 0` | `0` | `111` | `2` (`45 + 15 = 60`) or `1` (`50 + 10 = 60`) | `60` |

<figure>
<img src="../figures/ch17_travelling_salesman_held_karp_trace.svg" alt="Travelling Salesman Held-Karp subset bitmask transition lattice"/>
</figure>

## Approach 1: Brute-Force Permutation Enumeration ($O(n!)$)

Evaluating every permutation of the remaining $n - 1$ cities is exact but becomes computationally intractable around $n \ge 12$.

## Approach 2: Held-Karp Bitmask Dynamic Programming (Optimal)

```kotlin
class TSPHeldKarpSolver(private val distanceMatrix: Array<IntArray>, private val cityCount: Int) {
    private val INF = 1_000_000_000

    /**
     * @param startCity where the tour starts and ends
     * @return          min tour cost (and route) visiting every city once
     */
    fun solve(startCity: Int = 0): TSPResult {
        if (cityCount < 2 || startCity !in 0 until cityCount) {
            return TSPResult(0, listOf(startCity))
        }

        val totalCityCombinations = 1 shl cityCount

        // cost[visitedCities][currentCity] = min cost to reach currentCity having visited these cities
        val cost = Array(totalCityCombinations) { IntArray(cityCount) { INF } }
        val cameFrom = Array(totalCityCombinations) { IntArray(cityCount) { -1 } }

        cost[1 shl startCity][startCity] = 0        // start: only startCity visited

        for (visitedSoFar in 1 until totalCityCombinations) {
            if (visitedSoFar and (1 shl startCity) == 0) continue   // must include the start

            for (currentCity in 0 until cityCount) {
                if (visitedSoFar and (1 shl currentCity) == 0) continue   // current must be visited

                val visitedBeforeThisCity = visitedSoFar xor (1 shl currentCity)   // set minus current

                for (previousCity in 0 until cityCount) {
                    if (visitedBeforeThisCity and (1 shl previousCity) == 0) continue

                    val totalCost = cost[visitedBeforeThisCity][previousCity] +
                            distanceMatrix[previousCity][currentCity]

                    if (totalCost < cost[visitedSoFar][currentCity]) {
                        cost[visitedSoFar][currentCity] = totalCost
                        cameFrom[visitedSoFar][currentCity] = previousCity
                    }
                }
            }
        }

        // Close the cycle: min over ending city of cost + return-to-start
        val allCitiesVisited = totalCityCombinations - 1
        var minTourCost = INF
        var lastCityBeforeReturn = -1

        for (finalStop in 0 until cityCount) {
            if (finalStop == startCity) continue
            val completeTourCost = cost[allCitiesVisited][finalStop] + distanceMatrix[finalStop][startCity]
            if (completeTourCost < minTourCost) {
                minTourCost = completeTourCost
                lastCityBeforeReturn = finalStop
            }
        }
        // ... (route reconstruction walks cameFrom backward)
        return TSPResult(minTourCost, reconstructRoute(cameFrom, startCity, lastCityBeforeReturn))
    }
}
```

```java
public class TspHeldKarp {
    private static final int INF = 1_000_000_000;

    /**
     * @param dist distance matrix
     * @param start starting city
     * @return     min tour cost visiting every city once and returning to start
     */
    public int solve(int[][] dist, int start) {
        int n = dist.length;
        int size = 1 << n;
        int[][] cost = new int[size][n];

        for (int[] row : cost) Arrays.fill(row, INF);

        cost[1 << start][start] = 0;                 // start state

        for (int mask = 1; mask < size; mask++) {
            if ((mask & (1 << start)) == 0) continue;
            for (int cur = 0; cur < n; cur++) {
                if ((mask & (1 << cur)) == 0) continue;
                int before = mask ^ (1 << cur);      // set minus current

                for (int prev = 0; prev < n; prev++) {
                    if ((before & (1 << prev)) == 0) continue;
                    cost[mask][cur] = Math.min(cost[mask][cur],
                            cost[before][prev] + dist[prev][cur]);
                }
            }
        }

        int full = size - 1;
        int best = INF;

        for (int last = 0; last < n; last++) {
            if (last == start) continue;
            best = Math.min(best, cost[full][last] + dist[last][start]);   // close the cycle
        }

        return best;
    }
}
```

```cpp
#include <algorithm>
#include <vector>

class TspHeldKarp {
    static constexpr int INF = 1'000'000'000;

public:
    /**
     * @param dist  distance matrix
     * @param start starting city
     * @return      min tour cost visiting every city once and returning to start
     */
    int solve(std::vector<std::vector<int>>& dist, int start) {
        int n = dist.size();
        int size = 1 << n;
        std::vector<std::vector<int>> cost(size, std::vector<int>(n, INF));

        cost[1 << start][start] = 0;                 // start state

        for (int mask = 1; mask < size; mask++) {
            if ((mask & (1 << start)) == 0) continue;
            for (int cur = 0; cur < n; cur++) {
                if ((mask & (1 << cur)) == 0) continue;
                int before = mask ^ (1 << cur);      // set minus current

                for (int prev = 0; prev < n; prev++) {
                    if ((before & (1 << prev)) == 0) continue;
                    cost[mask][cur] = std::min(cost[mask][cur],
                            cost[before][prev] + dist[prev][cur]);
                }
            }
        }

        int full = size - 1;
        int best = INF;

        for (int last = 0; last < n; last++) {
            if (last == start) continue;
            best = std::min(best, cost[full][last] + dist[last][start]);   // close the cycle
        }

        return best;
    }
};
```

```python
def tsp_held_karp(dist: list[list[int]], start: int = 0) -> int:
    """
    @param dist:  distance matrix
    @param start: starting city
    @return:      min tour cost visiting every city once and returning to start
    """
    n = len(dist)
    INF = float("inf")
    size = 1 << n
    cost = [[INF] * n for _ in range(size)]

    cost[1 << start][start] = 0              # start state

    for mask in range(1, size):
        if not (mask & (1 << start)):
            continue
        for cur in range(n):
            if not (mask & (1 << cur)):
                continue
            before = mask ^ (1 << cur)       # set minus current

            for prev in range(n):
                if not (before & (1 << prev)):
                    continue
                cost[mask][cur] = min(cost[mask][cur],
                                      cost[before][prev] + dist[prev][cur])

    full = size - 1
    return min(cost[full][last] + dist[last][start]
               for last in range(n) if last != start)      # close the cycle
```

```rust
impl Solution {
    /// @param dist  distance matrix
    /// @param start starting city
    /// @return      min tour cost visiting every city once and returning to start
    pub fn tsp_held_karp(dist: Vec<Vec<i32>>, start: usize) -> i32 {
        let n = dist.len();
        let size = 1usize << n;
        let inf = i32::MAX / 2;
        let mut cost = vec![vec![inf; n]; size];

        cost[1 << start][start] = 0;                    // start state

        for mask in 1..size {
            if mask & (1 << start) == 0 { continue; }
            for cur in 0..n {
                if mask & (1 << cur) == 0 { continue; }
                let before = mask ^ (1 << cur);         // set minus current

                for prev in 0..n {
                    if before & (1 << prev) == 0 { continue; }
                    cost[mask][cur] = cost[mask][cur].min(cost[before][prev] + dist[prev][cur]);
                }
            }
        }

        let full = size - 1;
        (0..n).filter(|&l| l != start)
              .map(|l| cost[full][l] + dist[l][start])  // close the cycle
              .min()
              .unwrap()
    }
}
```

> **Sources:** [`src/main/kotlin/graph/tsp/TravellingSalesPersonTopDownDP.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/tsp/TravellingSalesPersonTopDownDP.kt) · `TravellingSalesmanRecursiveDP.kt` · `TravellingSalesPersonTopDownDP.kt` · `TravellingSalespersonProblemBruteforceMatrix.kt` · `TSPHelpKarp.kt`
> **Pattern:** Variant gallery: top-down memoization compared with bottom-up Held-Karp

### Problem Recap

The Travelling Salesman Problem seeks the shortest Hamiltonian cycle visiting every city once and returning to the origin. Alongside the bottom-up Held-Karp table above, the repository includes a family of top-down recursive implementations that express the same bitmask recurrence directly as memoized search.

### Top-Down Functional Implementation: `TravellingSalesPersonTopDownDP.kt`

The entire recurrence can be written as a single `getOrPut` memoized expression supported by concise bitmask extension functions:

```kotlin
class TravellingSalesmanTopDownDP {
    private data class State(val visitedCitiesBitmask: Int, val currentCity: Int)

    private fun Int.isNotVisited(city: Int) = (this and (1 shl city)) == 0
    private fun Int.visitCity(city: Int) = this or (1 shl city)

    fun solveTSP(dist: Array<IntArray>): Int {
        val totalCities = dist.size
        // The bitmask where all bits are set: all cities visited
        val allCitiesVisitedMask = (1 shl totalCities) - 1
        val cache = mutableMapOf<State, Int>()

        fun tspDfs(visitedCitiesBitmask: Int, currentCity: Int): Int =
            cache.getOrPut(State(visitedCitiesBitmask, currentCity)) {
                when (visitedCitiesBitmask) {
                    // All cities visited: return the cost to go home (city 0)
                    allCitiesVisitedMask -> dist[currentCity][0]

                    // The unvisited city that minimizes the total tour cost
                    else -> (0 until totalCities)
                        .filter { nextCity -> visitedCitiesBitmask.isNotVisited(nextCity) }
                        .minOfOrNull { nextCity ->
                            dist[currentCity][nextCity]
                                + tspDfs(visitedCitiesBitmask.visitCity(nextCity), nextCity)
                        } ?: Int.MAX_VALUE
                }
            }

        return tspDfs(0.visitCity(0), 0)
    }
}
```

Several design details make this top-down formulation clean and self-documenting. Representing `(visitedCitiesBitmask, currentCity)` as a `data class` provides structural equality and hashing without tuple boilerplate. Defining `isNotVisited` and `visitCity` as `Int` extension functions replaces raw bitwise masks `(mask and (1 shl v)) == 0` with domain-level predicates. Finally, `getOrPut` combines lookup and insertion around a single `when` expression covering both the full-mask base case and the `minOfOrNull` transition over unvisited cities, starting from `tspDfs(0.visitCity(0), 0)`.

### Explicit Memoization Variant: `TravellingSalesmanRecursiveDP.kt`

The sibling implementation expresses the exact same recurrence using explicit `memo.containsKey` checks and `also { memo[state] = it }` storage:

```kotlin
class TravellingSalesmanRecursiveDP {
    fun solveTSP(dist: Array<IntArray>): Int {
        val n = dist.size
        val allVisited = (1 shl n) - 1
        val memo = mutableMapOf<Pair<Int, Int>, Int>()

        fun dp(mask: Int, u: Int): Int {
            // Base case: all cities visited, return the cost to go home (city 0)
            if (mask == allVisited) return dist[u][0]

            val state = mask to u
            if (memo.containsKey(state)) return memo[state]!!

            val minCost = (0 until n)
                .filter { v -> (mask and (1 shl v)) == 0 }   // unvisited cities only
                .minOfOrNull { v -> dist[u][v] + dp(mask or (1 shl v), v) }
                ?: Int.MAX_VALUE

            return minCost.also { memo[state] = it }         // cache it
        }

        // Start at home (index 0) with home already visited (mask 1)
        return dp(1, 0)
    }
}
```

Both implementations share the same $O(n^2 \cdot 2^n)$ asymptotic complexity. `TravellingSalesmanRecursiveDP` separates cache lookup, recursion, and insertion explicitly for clarity during live derivation, whereas `TravellingSalesmanTopDownDP` consolidates lookup and insertion into `getOrPut` for concise production code.

### Tour Reconstruction Variant: `TSPSolver`

To recover the optimal city sequence in addition to its minimum cost, `TSPSolver` maintains a parallel `nextCity` table keyed by the same `(mask, u)` state to record the optimal successor at each decision point, followed by a linear-time `reconstructPath()` walk from `(1, 0)`:

```kotlin
class TSPSolver(private val dist: Array<IntArray>) {
    private val n = dist.size
    private val allVisited = (1 shl n) - 1
    private val memo = mutableMapOf<Pair<Int, Int>, Int>()
    private val nextCity = mutableMapOf<Pair<Int, Int>, Int>()

    fun solve() {
        val minFuel = dp(1, 0)
        val path = reconstructPath()
        println("Minimum Fuel/Time: $minFuel")
        println("Optimal Route: ${path.joinToString(" -> ")}")
    }

    private fun dp(mask: Int, u: Int): Int {
        if (mask == allVisited) return dist[u][0]

        val state = mask to u
        if (memo.containsKey(state)) return memo[state]!!

        var minCost = Int.MAX_VALUE
        var bestNext = -1
        for (v in 0 until n) {
            if ((mask and (1 shl v)) == 0) {
                val cost = dist[u][v] + dp(mask or (1 shl v), v)
                if (cost < minCost) { minCost = cost; bestNext = v }
            }
        }
        nextCity[state] = bestNext               // remember the winning successor
        return minCost.also { memo[state] = it }
    }

    private fun reconstructPath(): List<Int> {
        val path = mutableListOf(0)
        var mask = 1
        var u = 0
        while (nextCity.containsKey(mask to u)) {
            val v = nextCity[mask to u]!!
            path.add(v)
            mask = mask or (1 shl v)
            u = v
        }
        return path
    }
}
```

Both the cost cache and the successor table share the identical `(mask, u)` state key: one records the optimal subproblem value while the other records the optimal transition, applying the standard DP reconstruction pattern from [2.2](../ch02-dynamic-programming/minimum-edit-distance.md) to bitmask dynamic programming.

### Bottom-Up Versus Top-Down Comparison

| Criterion | Bottom-Up Held-Karp | Top-Down Memoized Recursion |
|---|---|---|
| Evaluation order | Fill `dp[mask][city]` in increasing mask order | Recurse from `(1, 0)` and memoize on demand |
| Unreachable states | Allocated in the table and skipped via guards | Never generated due to `isNotVisited` filtering |
| Readability | Requires careful bitmask iteration order | Directly mirrors the recursive choice of next city |
| Interview utility | Canonical iterative dynamic programming form | Straightforward to derive directly from brute-force recursion |


## Dry run

**Input:** 3 cities, distances `0-1:10, 1-2:35, 2-0:15` (symmetric triangle), start 0.

```
cost[mask][city], INF = large
cost[001][0] = 0                                  (only city 0 visited, at 0)

mask=011 {0,1}:
  cur=1: before=010 {1}? no wait: before = 011 ^ 010 = 001 {0}.
    prev=0 (in {0}): cost[011][1] = cost[001][0] + d[0][1] = 0 + 10 = 10.
mask=101 {0,2}:
  cur=2: before=001 {0}: prev=0: cost[101][2] = 0 + d[0][2] = 15.
mask=111 {0,1,2}:
  cur=1: before=101 {0,2}: prev=0: cost[101][0]? INF.  prev=2: cost[101][2] + d[2][1] = 15+35 = 50.
  cur=2: before=011 {0,1}: prev=1: cost[011][1] + d[1][2] = 10+35 = 45.

close the cycle: full=111.
  end at 1: cost[111][1] + d[1][0] = 50 + 10 = 60.
  end at 2: cost[111][2] + d[2][0] = 45 + 15 = 60.
Output: 60 ✓   (0 -> 1 -> 2 -> 0, or 0 -> 2 -> 1 -> 0)
```

This trace illustrates the subset compression in miniature: every mask is computed strictly from subsets with one fewer city, and only the minimum-cost path reaching each `(mask, city)` state is retained because all costlier permutations reaching the same state are provably dominated.

## Complexity

**Time.** There are $n \cdot 2^n$ states, each evaluated over at most $n$ predecessor transitions:

$$
T(n) = O(n^2 \cdot 2^n)
$$

**Space.** Storing the `cost` (and optional `cameFrom`) tables requires exponential space in $n$:

$$
S(n) = O(n \cdot 2^n)
$$

## Variants & follow-ups

- **Shortest Path Visiting All Nodes** ([17.5](shortest-path-visiting-all-nodes.md)): uses the same bitmask state representation, solving the unweighted revisit-allowed variant with multi-source BFS rather than dynamic programming.
- **TSP repository variants** ([`src/main/kotlin/graph/tsp/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/graph/tsp/)): include the brute-force matrix baseline, bottom-up Held-Karp, and top-down memoized implementations (`TravellingSalesmanRecursiveDP.kt` and `TravellingSalesPersonTopDownDP.kt`).
- **Interview follow-up:** When asked why only subsets matter rather than full visit orderings, explain that the remaining cost of completing a partial tour depends solely on the set of already-visited cities and the current city. Because the internal order in which earlier cities were visited cannot affect future edge validity or costs, all permutations sharing the same `(mask, current)` state collapse to their single minimum cost, reducing $n!$ orderings to $n \cdot 2^n$ states.
