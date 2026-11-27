# 7.5 IPO (Maximize Capital)

> **Source:** [`src/main/kotlin/heap/IPO.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/IPO.kt)
> **Pattern:** greedy + max-profit heap · **Core page**

## The Problem

Given an initial capital `w`, a limit of at most `k` distinct projects, and two length-$n$ integer arrays `profits` and `capital` representing `n` projects indexed `0` through `n - 1`, determine the maximum final capital achievable after completing at most `k` projects. Project `i` can be started whenever current capital is at least `capital[i]` (the requirement is a minimum threshold and is not deducted when starting the project), can be completed at most once, and adds `profits[i]` directly to current capital upon completion. If fewer than `k` projects can be afforded or `k > n`, the process stops early and returns the capital accumulated so far.

- Constraints: $1 \le k \le 10^5$; $0 \le w \le 10^9$; $1 \le n = \text{profits.length} = \text{capital.length} \le 10^5$; $0 \le \text{profits}[i] \le 10^4$; $0 \le \text{capital}[i] \le 10^9$.

## Examples

**Example 1:**
```
Input:  k = 2, w = 0, profits = [1, 2, 3], capital = [0, 1, 1]
Output: 4
```
**Explanation:** Starting with capital `w = 0`, only project `0` (`capital[0] = 0 <= 0`) is affordable. Completing project `0` adds `profits[0] = 1`, raising capital to `0 + 1 = 1` (1 project completed). At capital `1`, both project `1` (`profit = 2`) and project `2` (`profit = 3`) are unlocked; selecting project `2` adds `3`, raising capital to `1 + 3 = 4`. Reaching the `k = 2` limit gives final capital `4`.

**Example 2:**
```
Input:  k = 3, w = 0, profits = [1, 2, 3], capital = [0, 1, 2]
Output: 6
```
**Explanation:** Starting with capital `0`, only project `0` (`capital = 0, profit = 1`) is affordable, raising capital to `0 + 1 = 1`. At capital `1`, project `1` (`capital = 1, profit = 2`) unlocks, raising capital to `1 + 2 = 3`. At capital `3`, project `2` (`capital = 2, profit = 3`) unlocks, raising capital to `3 + 3 = 6`. All `k = 3` projects are completed for final capital `6`.

<figure>
<img src="../figures/ch07_ipo.svg" alt="IPO (Maximize Capital) diagram"/>
</figure>

## Intuition: affordability as a monotone gate, profit as a dynamic ranking

Consider `k = 2`, starting capital `w = 0`, `profits = [1, 2, 3]`, and `capital = [0, 1, 1]`. At capital `0`, only project `0` (requires `0`, yields `1`) is unlocked; completing it raises capital from `0` to `1`. That single step opens the gate for both project `1` (requires `1`, yields `2`) and project `2` (requires `1`, yields `3`). Between those two unlocked projects, taking profit `3` raises final capital to `4`. Notice two physical facts: capital only grows (never shrinks), so an unlocked project never locks again, and among all currently unlocked projects, picking the largest profit is always strictly best.

More formally, let $n$ be the number of available projects, $k$ be the maximum number of projects to complete, and $w$ be the initial capital. Sorting projects by descending profit alone fails because a high-profit project may require initial capital greater than `w`; cheaper projects must be completed first to unlock it. Conversely, scanning all $n$ projects on each of the $k$ rounds to locate the highest-profit affordable project requires $O(k \cdot n)$ time, which reaches $10^{10}$ operations when $k, n = 10^5$.

Because every project yields non-negative profit (`profits[i] >= 0`), `currentCapital` is monotonically non-decreasing across rounds. Once a project becomes affordable (`capital[i] <= currentCapital`), it remains affordable forever. This monotonicity splits the problem into two decoupled structures:

1. **Eligibility gate (sorted array + monotone pointer):** Sort all projects once by ascending `capital[i]` and maintain a single pointer `i`. As `currentCapital` increases, advance `i` to admit every newly affordable project exactly once across the entire run.
2. **Priority ranking (max-heap):** Store the profits of all currently affordable, uncompleted projects in a max-heap so the highest-profit choice is extracted in $O(\log n)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Greedy exchange and monotone-gate invariant:** At every round, selecting the affordable project with maximum profit strictly dominates every other feasible choice: it maximizes `currentCapital` for all subsequent rounds, which in turn maximizes the superset of projects unlocked by the capital gate. Physically, pointer `i` advances monotonically from `0` to `n` pushing each project's profit into `maxHeap` at most once, while each of the $k$ rounds performs one `maxHeap.poll()`, bounding total work to $O((n + k) \log n)$.

</div>

<div class="callout warn">
<span class="label">Warning</span>

If the max-heap becomes empty before all `k` rounds complete, no remaining project can be afforded with `currentCapital` and no future round can increase capital. Failing to terminate early causes a null dereference or empty-heap exception on `poll()`.

</div>

Tracing `k = 2, w = 0, profits = [1, 2, 3], capital = [0, 1, 1]` (sorted as `[(cap=0, p=1), (cap=1, p=2), (cap=1, p=3)]`) illustrates how the capital gate feeds the profit heap:

| Round | `currentCapital` Start | Pointer `i` Admits | `maxHeap` Before Poll | Selected Profit | `currentCapital` End |
| :---: | :---: | :--- | :--- | :---: | :---: |
| 1 | `0` | `(0, 1)` -> `i = 1` | `[1]` | `1` | `1` |
| 2 | `1` | `(1, 2), (1, 3)` -> `i = 3` | `[3, 2]` | `3` | `4` |

**Structural pattern.** Separating *static feasibility* (sorted array with a monotone pointer) from *dynamic priority* (binary heap) recurs across event-driven scheduling problems whenever the eligible candidate set expands monotonically over time, including [7.7](single-threaded-cpu.md).

## Approach 1: Sort by profit alone (incorrect)

Sorting exclusively by descending profit fails because the highest-profit project may require capital that is initially unavailable; lower-profit projects must often be completed first to unlock it.

## Approach 2: Capital-sorted pointer with profit max-heap (optimal)

```kotlin
import java.util.*

class IPO {
    data class Project(val capital: Int, val profit: Int)

    /**
     * @param k       max number of projects
     * @param w       starting capital
     * @param profits profit[i] for project i
     * @param capital capital[i] required by project i
     * @return        maximum capital after at most k projects
     */
    fun findMaximizedCapital(k: Int, w: Int, profits: IntArray, capital: IntArray): Int {
        val projects = capital.indices
            .map { Project(capital[it], profits[it]) }
            .sortedBy { it.capital }                     // gate: sorted by affordability

        val maxHeap = PriorityQueue<Int>(compareByDescending { it })   // ranking: by profit

        var currentCapital = w
        var i = 0

        repeat(k) {
            // Pour every newly-affordable project into the heap
            while (i < projects.size && projects[i].capital <= currentCapital)
                maxHeap.offer(projects[i++].profit)

            // Take the most profitable affordable one
            maxHeap.poll()?.let { currentCapital += it } ?: return currentCapital
        }
        return currentCapital
    }
}
```

```java
import java.util.*;

public class IPO {
    /**
     * @param k       max number of projects
     * @param w       starting capital
     * @param profits profit[i] for project i
     * @param capital capital[i] required by project i
     * @return        maximum capital after at most k projects
     */
    public int findMaximizedCapital(int k, int w, int[] profits, int[] capital) {
        int n = profits.length;
        int[][] projects = new int[n][2];               // {capital, profit}

        for (int i = 0; i < n; i++) { projects[i][0] = capital[i]; projects[i][1] = profits[i]; }
        Arrays.sort(projects, Comparator.comparingInt(p -> p[0]));   // gate: by capital

        PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Collections.reverseOrder());
        int current = w, i = 0;

        while (k-- > 0) {
            while (i < n && projects[i][0] <= current) {
                maxHeap.offer(projects[i++][1]);        // newly affordable -> heap
            }
            if (maxHeap.isEmpty()) break;               // nothing affordable: stop
            current += maxHeap.poll();                  // most profitable affordable
        }

        return current;
    }
}
```

```cpp
#include <algorithm>
#include <functional>
#include <queue>
#include <vector>

class IPO {
public:
    /**
     * @param k       max number of projects
     * @param w       starting capital
     * @param profits profit[i] for project i
     * @param capital capital[i] required by project i
     * @return        maximum capital after at most k projects
     */
    int findMaximizedCapital(int k, int w, std::vector<int>& profits, std::vector<int>& capital) {
        int n = profits.size();
        std::vector<std::pair<int,int>> projects;       // {capital, profit}

        for (int i = 0; i < n; i++) projects.push_back({capital[i], profits[i]});
        std::sort(projects.begin(), projects.end());    // gate: by capital

        std::priority_queue<int> maxHeap;               // ranking: by profit
        int current = w, i = 0;

        while (k-- > 0) {
            while (i < n && projects[i].first <= current) {
                maxHeap.push(projects[i++].second);     // newly affordable -> heap
            }
            if (maxHeap.empty()) break;                 // nothing affordable: stop
            current += maxHeap.top();
            maxHeap.pop();
        }

        return current;
    }
};
```

```python
import heapq

def find_maximized_capital(k: int, w: int, profits: list[int], capital: list[int]) -> int:
    """
    @param k:       max number of projects
    @param w:       starting capital
    @param profits: profit[i] for project i
    @param capital: capital[i] required by project i
    @return:        maximum capital after at most k projects
    """
    projects = sorted(zip(capital, profits))        # gate: sorted by capital
    max_heap = []                                   # ranking: by profit (negated)

    current = w
    i = 0

    for _ in range(k):
        while i < len(projects) and projects[i][0] <= current:
            heapq.heappush(max_heap, -projects[i][1])   # newly affordable -> heap
            i += 1
        if not max_heap:
            break                                   # nothing affordable: stop
        current += -heapq.heappop(max_heap)         # most profitable affordable

    return current
```

```rust
use std::collections::BinaryHeap;

impl Solution {
    /// @param k       max number of projects
    /// @param w       starting capital
    /// @param profits profit[i] for project i
    /// @param capital capital[i] required by project i
    /// @return        maximum capital after at most k projects
    pub fn find_maximized_capital(k: i32, w: i32, profits: Vec<i32>, capital: Vec<i32>) -> i32 {
        let mut projects: Vec<(i32, i32)> = capital.into_iter().zip(profits).collect();
        projects.sort_unstable();

        let mut max_heap: BinaryHeap<i32> = BinaryHeap::new();
        let mut current = w;
        let mut i = 0;

        for _ in 0..k {
            while i < projects.len() && projects[i].0 <= current {
                max_heap.push(projects[i].1);
                i += 1;
            }
            let Some(profit) = max_heap.pop() else { break; };
            current += profit;
        }

        current
    }
}
```

## Dry run

**Input:** `k = 2`, `w = 0`, `profits = [1, 2, 3]`, `capital = [0, 1, 1]`.

```
projects sorted by capital: [(0, 1), (1, 2), (1, 3)]   (capital, profit)

Round 1: current = 0
  admit: (0, 1) has capital 0 <= 0 -> heap = {1}, i = 1
         (1, 2) has capital 1 <= 0? no
  pop max profit 1 -> current = 0 + 1 = 1

Round 2: current = 1
  admit: (1, 2) has capital 1 <= 1 -> heap = {2}, i = 2
         (1, 3) has capital 1 <= 1 -> heap = {2, 3}, i = 3
  pop max profit 3 -> current = 1 + 3 = 4

k rounds completed -> return 4
```

In round 2, both remaining projects cross the affordability threshold when capital reaches 1, and the max-heap selects profit 3 over profit 2 in $O(\log n)$ time.

## Complexity

Let $n$ be the number of projects and $k$ be the maximum number of projects that can be completed.

**Time.** Sorting $n$ projects requires $O(n \log n)$ time; each project is pushed at most once and at most $k$ extractions occur:

$$
T(n, k) = O(n \log n + k \log n)
$$

In the algorithm, the $O(n \log n)$ term covers the initial sort by required capital plus at most $n$ heap insertions as pointer `i` sweeps forward, while the $O(k \log n)$ term covers up to $k$ calls to `maxHeap.poll()`.

**Space.** The sorted project array and the profit max-heap each require linear space:

$$
S(n) = O(n)
$$

Both `projects` and `maxHeap` store at most one entry per input project, bounding auxiliary memory by $O(n)$.

## Variants and follow-ups

- **Single Threaded CPU** ([7.7](single-threaded-cpu.md)): uses the identical two-phase architecture with arrival time as the sorted gate and processing time as the heap key.
- **Course Schedule III (deadline scheduling):** replaces affordability with a deadline constraint and uses a max-heap to evict the longest duration when a deadline is exceeded.
- **Meeting Rooms III** ([7.6](meeting-rooms-iii.md)): pairs two heaps to track room availability and earliest release times.
- **Role of both data structures:** Sorting alone cannot efficiently identify the maximum profit among dynamically unlocked projects without $O(n)$ scans per round ($O(kn)$ total), while a heap alone without sorting cannot admit newly affordable projects without scanning all locked projects. Combining both achieves $O((n + k) \log n)$.
