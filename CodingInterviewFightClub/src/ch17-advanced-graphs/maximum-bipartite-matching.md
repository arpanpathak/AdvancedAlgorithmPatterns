# 17.2 Maximum Bipartite Matching

> **Source:** [`src/main/kotlin/graph/flow_network/MaximumBipartileJobMatching.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/flow_network/MaximumBipartileJobMatching.kt)
> **Pattern:** Kuhn's augmenting path · **Core page**

## The Problem

Given `numJobs` jobs labeled `0` through `numJobs - 1`, `numWorkers` workers labeled `0` through `numWorkers - 1`, and a list of compatible `(job, worker)` pairs, return the size of a **maximum cardinality matching**: the largest number of jobs that can be simultaneously assigned such that each worker is assigned at most one job and each job is assigned to at most one compatible worker.

- Constraints: small-to-medium bipartite graphs ($1 \le \text{numJobs}, \text{numWorkers} \le 10^3$).

## Examples

```
Input:  numJobs = 3, numWorkers = 3, edges = [(0,0), (0,1), (1,0), (2,1)]
Output: 2
Explanation: All three jobs have edges only into workers {0, 1} (worker 2 is isolated),
             so at most 2 jobs can be matched simultaneously. Assigning job 0 -> worker 0
             and job 2 -> worker 1 (leaving job 1 unmatched) achieves size 2.

Input:  numJobs = 3, numWorkers = 3, edges = [(0,0), (0,1), (1,0), (2,1), (2,2)]
Output: 3
Explanation: Even if job 0 initially takes worker 0, an augmenting path reassigns
             job 0 -> worker 1 and matches job 1 -> worker 0, leaving worker 2 free for
             job 2. All 3 jobs are matched simultaneously, yielding size 3.
```

<figure>
<img src="../figures/ch17_maximum_bipartite_matching.svg" alt="Maximum Bipartite Matching diagram"/>
</figure>

## Intuition: Augmenting Paths via Recursive Reassignment

Trace the example with jobs `{0, 1, 2}`, workers `{0, 1, 2}`, and compatible pairs `(0, 0), (0, 1), (1, 0), (2, 1)`. Job `0` immediately takes free worker `0`. When job `1` arrives, its only compatible worker `0` is already taken by job `0`; instead of giving up, job `1` asks job `0` whether job `0` can slide over to another compatible worker. Job `0` moves to free worker `1`, freeing worker `0` for job `1` and lifting the matching from `1` to `2`. When job `2` tries worker `1`, the chain of eviction requests hits a dead end because every reachable worker is locked, proving that `2` is the maximum possible matching.

### Why the Baseline Fails

A greedy assignment that pairs each job with its first free compatible worker can get trapped in a suboptimal maximal matching. For edges `(0,0), (0,1), (1,0)`, assigning job `0` to worker `0` leaves job `1` with no free worker, yielding cardinality `1` even though reassigning job `0` to worker `1` unlocks cardinality `2`. Conversely, constructing a full unit-capacity residual matrix for Edmonds-Karp ([17.1](max-flow-edmonds-karp.md)) on $V$ total vertices introduces $\Theta(V^2)$ space overhead unnecessary for unweighted bipartite graphs.

### The Structural Invariant

**Kuhn's algorithm** implements the augmenting-path principle from [17.0](pattern-primer.md) directly on the bipartite adjacency list via recursive DFS (`canMatch`). When attempting to match `job`:

1. If a compatible `worker` is free (`match[worker] < 0`), assign `match[worker] = job` and return `true`.
2. If `worker` is currently assigned to an incumbent job `incumbent = match[worker]`, recursively test whether `canMatch(incumbent)` can relocate `incumbent` to an alternate worker along an alternating path of unmatched and matched edges. If relocation succeeds, reassign `match[worker] = job`.

Let $V$ be the number of jobs (left-partition vertices) and $E$ be the number of compatible `(job, worker)` edges. By **Berge's Lemma**, a matching is maximum if and only if no augmenting path exists. Because every successful call increases the matching size by 1 without ever unmatching a previously matched vertex, iterating over each job once in any order is guaranteed to reach the global maximum in $O(V \cdot E)$ time. Physically in the algorithm, each successful `canMatch(job)` unwinds its recursion stack and overwrites `match[worker]` along the discovered alternating path, flipping unmatched edges to matched ones while leaving `match` untouched whenever a search fails.

<div class="callout keyidea">
<span class="label">Key idea</span>

Assigning `match[worker] = job` only *after* `canMatch(match[worker])` returns `true` ensures that any failed augmenting-path search leaves the `match` array completely untouched, eliminating explicit rollback logic.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Allocate a fresh `visited` array for each outer-loop `job` iteration, and mark `visited[worker] = true` *before* recursing into `canMatch(match[worker])`. Reusing `visited` across jobs skips valid augmenting paths, whereas omitting `visited` causes infinite recursion on alternating cycles.

</div>

### Intermediate State Progression (`edges = (0,0), (0,1), (1,0), (2,1)`)

| Outer `job` | Search Path (`canMatch`) | Outcome | `match` (`[w0, w1, w2]`) | `result` |
|-------------|--------------------------|---------|--------------------------|----------|
| Init | - | - | `[-1, -1, -1]` | `0` |
| `job = 0` | `w0` is free -> assign `0 -> w0` | matched | `[0, -1, -1]` | `1` |
| `job = 1` | `w0` held by `0` -> recurse `canMatch(0)` -> `w1` free -> move `0 -> w1`, assign `1 -> w0` | augmented | `[1, 0, -1]` | `2` |
| `job = 2` | `w1` held by `0` -> `canMatch(0)` tries `w0` -> `canMatch(1)` has only visited `w0` -> fail | unmatched | `[1, 0, -1]` | `2` |

## Approach 1: Reduction to Maximum Flow

The bipartite graph can be transformed into a unit-capacity flow network by introducing a supersource connected to all jobs and a supersink connected from all workers, then invoking Edmonds-Karp ([17.1](max-flow-edmonds-karp.md)). While exact, this reduction introduces unnecessary residual-matrix overhead for unweighted matching.

## Approach 2: Kuhn's Augmenting-Path Algorithm (Optimal for Bipartite Graphs)

```kotlin
class BipartiteMatching(private val numJobs: Int, private val numWorkers: Int) {
    // Adjacency list: Job index -> List of compatible Worker indices
    private val adj = Array(numJobs) { mutableListOf<Int>() }

    fun addEdge(job: Int, worker: Int) {
        adj[job].add(worker)
    }

    /**
     * @return maximum number of jobs that can be matched
     */
    fun maxMatching(): Int {
        // match[worker] = job assigned to them, -1 if free
        val match = IntArray(numWorkers) { -1 }
        var result = 0

        for (job in 0 until numJobs) {
            // For each job, try to find a worker using a fresh visited array
            val visited = BooleanArray(numWorkers)
            if (canMatch(job, visited, match)) {
                result++
            }
        }
        return result
    }

    // Try to find a free worker for `job`, possibly by reassigning others
    private fun canMatch(job: Int, visited: BooleanArray, match: IntArray): Boolean {
        for (worker in adj[job]) {
            if (!visited[worker]) {
                visited[worker] = true

                // If worker is free OR the job currently holding the worker can move
                if (match[worker] < 0 || canMatch(match[worker], visited, match)) {
                    match[worker] = job
                    return true
                }
            }
        }
        return false
    }
}
```

```java
import java.util.*;

public class BipartiteMatching {
    private final List<List<Integer>> adj = new ArrayList<>();
    private int[] match;

    /** @param numJobs jobs @param numWorkers workers */
    public BipartiteMatching(int numJobs, int numWorkers) {
        for (int i = 0; i < numJobs; i++) adj.add(new ArrayList<>());
        match = new int[numWorkers];
        Arrays.fill(match, -1);
    }

    public void addEdge(int job, int worker) { adj.get(job).add(worker); }

    /**
     * @return maximum number of jobs that can be matched
     */
    public int maxMatching() {
        int result = 0;

        for (int job = 0; job < adj.size(); job++) {
            boolean[] visited = new boolean[match.length];
            if (canMatch(job, visited)) result++;
        }

        return result;
    }

    private boolean canMatch(int job, boolean[] visited) {
        for (int worker : adj.get(job)) {
            if (!visited[worker]) {
                visited[worker] = true;
                // free worker, or the incumbent job can be reassigned
                if (match[worker] == -1 || canMatch(match[worker], visited)) {
                    match[worker] = job;
                    return true;
                }
            }
        }

        return false;
    }
}
```

```cpp
#include <vector>

class BipartiteMatching {
    std::vector<std::vector<int>> adj;      // job -> compatible workers
    std::vector<int> match;                 // worker -> job, -1 if free

    bool canMatch(int job, std::vector<bool>& visited) {
        for (int worker : adj[job]) {
            if (!visited[worker]) {
                visited[worker] = true;
                // free worker, or the incumbent job can be reassigned
                if (match[worker] == -1 || canMatch(match[worker], visited)) {
                    match[worker] = job;
                    return true;
                }
            }
        }

        return false;
    }

public:
    /** @param numJobs jobs @param numWorkers workers */
    BipartiteMatching(int numJobs, int numWorkers)
        : adj(numJobs), match(numWorkers, -1) {}

    void addEdge(int job, int worker) { adj[job].push_back(worker); }

    /**
     * @return maximum number of jobs that can be matched
     */
    int maxMatching() {
        int result = 0;

        for (int job = 0; job < (int)adj.size(); job++) {
            std::vector<bool> visited(match.size(), false);
            if (canMatch(job, visited)) result++;
        }

        return result;
    }
};
```

```python
class BipartiteMatching:
    """@param num_jobs: jobs  @param num_workers: workers"""

    def __init__(self, num_jobs: int, num_workers: int):
        self.adj = [[] for _ in range(num_jobs)]
        self.match = [-1] * num_workers

    def add_edge(self, job: int, worker: int) -> None:
        self.adj[job].append(worker)

    def max_matching(self) -> int:
        """@return: maximum number of jobs that can be matched"""
        result = 0

        for job in range(len(self.adj)):
            visited = [False] * len(self.match)   # fresh per job attempt
            if self._can_match(job, visited):
                result += 1

        return result

    def _can_match(self, job: int, visited: list[bool]) -> bool:
        for worker in self.adj[job]:
            if not visited[worker]:
                visited[worker] = True
                # free worker, or the incumbent job can be reassigned
                if self.match[worker] == -1 or self._can_match(self.match[worker], visited):
                    self.match[worker] = job
                    return True

        return False
```

```rust
impl Solution {
    /// @param adj     job -> compatible workers
    /// @param workers number of workers
    /// @return        maximum number of jobs that can be matched
    pub fn max_matching(adj: Vec<Vec<usize>>, workers: usize) -> i32 {
        fn can_match(job: usize, adj: &[Vec<usize>], visited: &mut [bool], matched: &mut [i32]) -> bool {
            for &worker in &adj[job] {
                if !visited[worker] {
                    visited[worker] = true;
                    // free worker, or the incumbent job can be reassigned
                    if matched[worker] == -1 || can_match(matched[worker] as usize, adj, visited, matched) {
                        matched[worker] = job as i32;
                        return true;
                    }
                }
            }

            false
        }

        let mut matched = vec![-1i32; workers];
        let mut result = 0;

        for job in 0..adj.len() {
            let mut visited = vec![false; workers];
            if can_match(job, &adj, &mut visited, &mut matched) {
                result += 1;
            }
        }

        result
    }
}
```

## Dry run

**Input:** jobs {0,1,2}, workers {0,1,2}; edges `(0,0), (0,1), (1,0), (2,1)`.

```
job 0: try worker 0 (free) -> match[0]=0.  matching = 1.
job 1: try worker 0 (taken by job 0) -> visited[0]=true; recurse canMatch(job 0):
         job 0's other worker: 1 (free) -> match[1]=0 (job 0 moves to worker 1).
       -> match[0]=1.  matching = 2.
job 2: try worker 1 (taken by job 0) -> visited[1]=true; recurse canMatch(job 0):
         job 0's workers: 0 (taken by job 1) -> visited[0]=true; recurse canMatch(job 1):
           job 1's workers: 0 only, visited -> false.
         1 (visited) -> false.  -> false.
       try worker 2? job 2 has no edge to 2.  -> false.
matching = 2 ✓
```

The chain of recursive calls during the attempt for job 2 demonstrates the core mechanism of the algorithm: because worker 1 is occupied by job 0, the search attempts to relocate job 0 to worker 0, which in turn requires relocating job 1. Since job 1 has no unvisited compatible workers, the entire alternating path fails and unwinds without modifying `match`. Assignments are committed only along paths that terminate at a genuinely free worker.

## Complexity

**Time.** Each of the $V$ job attempts explores at most $E$ edges:

$$
T(V, E) = O(VE)
$$

**Space.** Storing the `match` array, the `visited` array, and the recursion stack requires linear space in the number of vertices:

$$
S = O(V)
$$

## Variants & follow-ups

- **Maximum Flow formulation:** Adding a source and sink with unit capacities and running Edmonds-Karp ([17.1](max-flow-edmonds-karp.md)) produces the same cardinality matching and generalizes naturally when edge weights or capacities are introduced (such as minimum-cost maximum-weight matching).
- **Conflict-free assignment problems:** Bipartite matching serves as the underlying model for scheduling, resource allocation, seating constraints, and task-pairing problems where elements from two disjoint sets must be paired without conflict.
- **Interview follow-up:** When asked why a single pass over all jobs suffices, explain that if `canMatch(job)` fails, no augmenting path starts at that job. Because subsequent iterations only reassign existing matched vertices and never reduce the set of matched vertices, a failed job can never become matchable later. Therefore, a single pass with a fresh `visited` array per job is guaranteed to compute a maximum matching.
