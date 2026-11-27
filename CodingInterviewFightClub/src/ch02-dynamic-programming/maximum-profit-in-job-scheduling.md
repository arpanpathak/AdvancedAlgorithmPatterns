# 2.13 Maximum Profit In Job Scheduling

> **Source:** [`src/main/kotlin/dynamic_programming/MaximumProfitInJobScheduling.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/dynamic_programming/MaximumProfitInJobScheduling.kt)
> **Pattern:** Sorting with binary-search dynamic programming

## The Problem

Given $n$ jobs where job $i$ is defined by a half-open interval $[\text{startTime}[i], \text{endTime}[i])$ and an associated integer $\text{profit}[i]$, select a subset of pairwise non-overlapping jobs whose total profit is maximized. Two jobs are non-overlapping if the start time of the later job is greater than or equal to the end time of the earlier job ($\text{start}_b \ge \text{end}_a$).

- Constraints: $1 \le n \le 5 \times 10^4$.

## Examples

```
Example 1
Input:  startTime = [1, 2, 3, 3], endTime = [3, 4, 5, 6], profit = [50, 10, 40, 70]
Output: 120
Explanation:
  Job 1 ([1, 3), profit 50) and Job 4 ([3, 6), profit 70) do not overlap and yield 120.
  Jobs 3 and 4 both start at 3, so they cannot both be scheduled.

Example 2
Input:  startTime = [1, 2, 3, 4, 6], endTime = [3, 5, 10, 6, 9], profit = [20, 20, 100, 70, 60]
Output: 150
Explanation:
  Scheduling Job 1 ([1, 3), 20), Job 4 ([4, 6), 70), and Job 5 ([6, 9), 60)
  produces a non-overlapping schedule with total profit 20 + 70 + 60 = 150.
```

<figure>
<img src="../figures/ch02_maximum_profit_in_job_scheduling.svg" alt="Maximum Profit In Job Scheduling diagram"/>
</figure>

## Intuition: Binary-Search Predecessor Selection

Consider the four jobs in the first example, arranged in ascending order of end time: `[1, 3)` (profit `50`), `[2, 4)` (profit `10`), `[3, 5)` (profit `40`), and `[3, 6)` (profit `70`). When deciding whether to schedule the last job `[3, 6)` for profit `70`, the scheduler compares two options: skip `[3, 6)` and keep the best profit `90` already achievable from the first three jobs, or take `[3, 6)` and jump back to the latest earlier job that finishes by time `3` (`[1, 3)`, profit `50`) for a total of `70 + 50 = 120`. Because the jobs are ordered by finish time, every job compatible with `[3, 6)` sits in a single contiguous prefix at the front of the array.

This problem is the classical *weighted interval scheduling* formulation that underpins resource allocation and task scheduling engines. Exhaustively testing all $2^n$ job subsets over $n$ jobs for pairwise non-overlap requires $O(n \cdot 2^n)$ time, which is infeasible for $n = 5 \times 10^4$. Local greedy rules also fail once arbitrary profits are introduced:

- **Earliest-finish-time greedy fails:** Given `[1, 3)` (profit 10), `[2, 5)` (profit 100), and `[4, 6)` (profit 10), selecting earliest-finishing compatible jobs picks `[1, 3)` and `[4, 6)` for total profit 20, whereas `[2, 5)` alone yields 100.
- **Highest-profit-first greedy fails:** Given `[1, 10)` (profit 100), `[1, 5)` (profit 70), and `[5, 10)` (profit 70), selecting the highest-profit job `[1, 10)` yields 100, whereas scheduling `[1, 5)` followed by `[5, 10)` yields 140.

Dynamic programming restores optimality through two coordinated mechanisms. First, all $n$ jobs are sorted in ascending order of end time, so job $i$ ($0 \le i < n$) has interval $[\text{start}_i, \text{end}_i)$ and weight $\text{profit}_i$. Under this ordering, any prefix of the first $i + 1$ jobs forms a well-defined subproblem, and the set of all jobs that finish on or before $\text{start}_i$ occupies a contiguous prefix of the sorted array. Let $p(i)$ denote the largest index $j < i$ such that $\text{end}_j \le \text{start}_i$ (with $p(i) = -1$ and $dp[-1] = 0$ when no earlier job finishes in time). Second, define $dp[i]$ as the maximum profit achievable using any non-overlapping subset of the first $i + 1$ jobs:

$$
dp[i] = \max\!\big(\underset{\text{skip job } i}{\underbrace{dp[i-1]}}, \underset{\text{take job } i}{\underbrace{profit_i + dp[p(i)]}}\big)
$$

At each index $i$, the algorithm binary-searches the sorted prefix `0..i-1` to find the predecessor index $p(i)$, adds $\text{profit}_i$ to the cached prefix optimum `dp[p(i)]`, and writes the larger of the skip and take values into `dp[i]`. Because end times are monotonically non-decreasing, $p(i)$ is located in $O(\log n)$ time via binary search over `0..i-1`, applying the boundary-search framework from [1.0](../ch01-binary-search/pattern-primer.md).

The correctness of indexing directly into $dp[p(i)]$ follows from induction on the end-time ordering. Every valid schedule that terminates at or before $\text{start}_i$ consists exclusively of jobs within indices $0 \dots p(i)$, and by the inductive hypothesis $dp[p(i)]$ already captures the highest-profit non-overlapping subset among those jobs. Consequently, committing to job $i$ reduces to one binary search and one constant-time table lookup. Sorting by start time instead of end time destroys this prefix invariant, because a job with a late start time may still finish earlier than a previously indexed job, scattering compatible predecessors across non-contiguous positions.

On the first example (`jobs` sorted by end time: `[1,3):50`, `[2,4):10`, `[3,5):40`, `[3,6):70`), the `dp` array and binary-search predecessor index $p(i)$ evolve step by step as follows:

| Index `i` | Job `[start, end)` | `profit` | Search Range `[low, high]` | Predecessor `p(i)` | Skip `dp[i-1]` | Take `profit + dp[p(i)]` | Final `dp[i]` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0 | `[1, 3)` | 50 | base case | n/a | n/a | 50 | **50** |
| 1 | `[2, 4)` | 10 | `[0, 0]` | `-1` | 50 | `10 + 0 = 10` | **50** |
| 2 | `[3, 5)` | 40 | `[0, 1]` | `0` (`end=3 <= 3`) | 50 | `40 + 50 = 90` | **90** |
| 3 | `[3, 6)` | 70 | `[0, 2]` | `0` (`end=3 <= 3`) | 90 | `70 + 50 = 120` | **120** |

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting jobs by ascending end time enforces two invariants simultaneously: all jobs compatible with job $i$ form a contiguous prefix $0 \dots p(i)$ discoverable in $O(\log n)$ time via binary search, and $dp[p(i)]$ already encapsulates the optimal schedule over that entire prefix, collapsing a quadratic scan into $O(n \log n)$ total time.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

Three boundary conditions require care. First, when no earlier job finishes on or before $\text{start}_i$, binary search returns <code>-1</code> and the take branch must add <code>0</code> rather than indexing <code>dp[-1]</code>. Second, because touching intervals with $\text{end}_a = \text{start}_b$ are non-overlapping, the binary search predicate must test <code>jobs[mid].end &lt;= currentJob.start</code> (not strict <code>&lt;</code>). Third, the binary search upper bound must be <code>i - 1</code> so a zero-length or same-index interval can never select itself as its own predecessor.

</div>

## Approach 1: Exhaustive Subset Enumeration

Evaluating all $2^n$ subsets of jobs and checking each subset for pairwise non-overlap requires $O(n \cdot 2^n)$ time. For $n = 5 \times 10^4$, exponential enumeration is computationally infeasible.

## Approach 2: Sorting and Binary-Search Dynamic Programming (Optimal)

```kotlin
/**
 * @param startTime the start time of each job
 * @param endTime   the end time of each job
 * @param profit    the profit of each job
 * @return          the maximum profit from non-overlapping jobs
 */
fun jobScheduling(startTime: IntArray, endTime: IntArray, profit: IntArray): Int {
    // Bundle jobs and sort by END time — this gives the "prefix" structure.
    val jobs = startTime.indices
        .map { Job(startTime[it], endTime[it], profit[it]) }
        .sortedBy { it.end }

    val dp = IntArray(jobs.size)
    dp[0] = jobs[0].profit

    for (i in 1 until jobs.size) {
        dp[i] = dp[i - 1]                       // skip job i

        val prevJobIndex = findLastNonOverlappingJob(jobs, i)   // binary search
        val currentProfit = jobs[i].profit + if (prevJobIndex != -1) dp[prevJobIndex] else 0

        dp[i] = maxOf(dp[i], currentProfit)     // take job i (if better)
    }
    return dp.last()
}

/**
 * @param jobs        the jobs sorted by end time
 * @param currentIndex the index of the job being scheduled
 * @return            the index of the last job with end <= jobs[currentIndex].start, or -1
 */
private fun findLastNonOverlappingJob(jobs: List<Job>, currentIndex: Int): Int {
    val currentJob = jobs[currentIndex]
    var low = 0
    var high = currentIndex - 1
    var best = -1

    while (low <= high) {                     // Template: last index with jobs[mid].end <= start
        val mid = (low + high) / 2
        if (jobs[mid].end <= currentJob.start) {
            best = mid
            low = mid + 1                     // candidate works; try a later one
        } else {
            high = mid - 1
        }
    }
    return best
}
```

```java
import java.util.*;

public class MaximumProfitInJobScheduling {
    /**
     * @param startTime the start time of each job
     * @param endTime   the end time of each job
     * @param profit    the profit of each job
     * @return          the maximum profit from non-overlapping jobs
     */
    public int jobScheduling(int[] startTime, int[] endTime, int[] profit) {
        int n = startTime.length;
        int[][] jobs = new int[n][3];

        for (int i = 0; i < n; i++) jobs[i] = new int[]{startTime[i], endTime[i], profit[i]};
        Arrays.sort(jobs, (a, b) -> a[1] - b[1]);        // sort by end time

        int[] dp = new int[n];
        dp[0] = jobs[0][2];

        for (int i = 1; i < n; i++) {
            dp[i] = dp[i - 1];                            // skip job i
            int prev = findLastNonOverlapping(jobs, i);   // binary search
            dp[i] = Math.max(dp[i], jobs[i][2] + (prev == -1 ? 0 : dp[prev]));
        }

        return dp[n - 1];
    }

    /**
     * @param jobs the jobs sorted by end time
     * @param i    the index of the job being scheduled
     * @return     the last index with jobs[idx].end <= jobs[i].start, or -1
     */
    private int findLastNonOverlapping(int[][] jobs, int i) {
        int lo = 0, hi = i - 1, best = -1;

        while (lo <= hi) {
            int mid = (lo + hi) / 2;
            if (jobs[mid][1] <= jobs[i][0]) { best = mid; lo = mid + 1; }
            else hi = mid - 1;
        }

        return best;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MaximumProfitInJobScheduling {
public:
    /**
     * @param startTime the start time of each job
     * @param endTime   the end time of each job
     * @param profit    the profit of each job
     * @return          the maximum profit from non-overlapping jobs
     */
    int jobScheduling(const std::vector<int>& startTime,
                      const std::vector<int>& endTime,
                      const std::vector<int>& profit) {
        int n = (int)startTime.size();
        std::vector<std::array<int, 3>> jobs(n);

        for (int i = 0; i < n; i++) jobs[i] = {startTime[i], endTime[i], profit[i]};
        std::sort(jobs.begin(), jobs.end(), [](const auto& a, const auto& b) { return a[1] < b[1]; });

        std::vector<int> dp(n);
        dp[0] = jobs[0][2];

        for (int i = 1; i < n; i++) {
            dp[i] = dp[i - 1];                              // skip job i
            int prev = findLastNonOverlapping(jobs, i);     // binary search
            dp[i] = std::max(dp[i], jobs[i][2] + (prev == -1 ? 0 : dp[prev]));
        }

        return dp[n - 1];
    }

private:
    /**
     * @param jobs the jobs sorted by end time
     * @param i    the index of the job being scheduled
     * @return     the last index with jobs[idx][1] <= jobs[i][0], or -1
     */
    int findLastNonOverlapping(const std::vector<std::array<int, 3>>& jobs, int i) {
        int lo = 0, hi = i - 1, best = -1;

        while (lo <= hi) {
            int mid = (lo + hi) / 2;
            if (jobs[mid][1] <= jobs[i][0]) { best = mid; lo = mid + 1; }
            else hi = mid - 1;
        }

        return best;
    }
};
```

```python
def job_scheduling(start_time: list[int], end_time: list[int], profit: list[int]) -> int:
    """
    @param start_time: the start time of each job
    @param end_time:   the end time of each job
    @param profit:     the profit of each job
    @return:           the maximum profit from non-overlapping jobs
    """
    jobs = sorted(zip(start_time, end_time, profit), key=lambda j: j[1])   # sort by end
    n = len(jobs)
    dp = [0] * n
    dp[0] = jobs[0][2]

    def last_non_overlapping(i: int) -> int:
        """
        @param i: the index of the job being scheduled
        @return:  the last index with jobs[idx][1] <= jobs[i][0], or -1
        """
        lo, hi, best = 0, i - 1, -1

        while lo <= hi:
            mid = (lo + hi) // 2
            if jobs[mid][1] <= jobs[i][0]:
                best = mid
                lo = mid + 1
            else:
                hi = mid - 1

        return best

    for i in range(1, n):
        dp[i] = dp[i - 1]                                   # skip job i
        prev = last_non_overlapping(i)
        dp[i] = max(dp[i], jobs[i][2] + (dp[prev] if prev != -1 else 0))

    return dp[-1]
```

```rust
impl Solution {
    /// @param start_time the start time of each job
    /// @param end_time   the end time of each job
    /// @param profit     the profit of each job
    /// @return           the maximum profit from non-overlapping jobs
    pub fn job_scheduling(start_time: Vec<i32>, end_time: Vec<i32>, profit: Vec<i32>) -> i32 {
        let n = start_time.len();
        let mut jobs: Vec<(i32, i32, i32)> = (0..n)
            .map(|i| (start_time[i], end_time[i], profit[i]))
            .collect();
        jobs.sort_unstable_by_key(|j| j.1);

        let mut dp = vec![0i32; n];
        dp[0] = jobs[0].2;

        for i in 1..n {
            let idx = jobs[..i].partition_point(|j| j.1 <= jobs[i].0);
            let prev = if idx > 0 { dp[idx - 1] } else { 0 };
            dp[i] = dp[i - 1].max(jobs[i].2 + prev);
        }
        dp[n - 1]
    }
}
```

## Dry Run

**Input:** `startTime = [1, 2, 3, 3]`, `endTime = [3, 4, 5, 6]`, `profit = [50, 10, 40, 70]`.

**Sorted by end time:** `[1->3: 50]`, `[2->4: 10]`, `[3->5: 40]`, `[3->6: 70]`.

```
i=0: dp[0] = 50                                        (take job 0)
i=1: skip -> dp[1] = 50
     findLastNonOverlapping(1): jobs[0].end=3 <= 2? NO -> best=-1
     take -> 10 + 0 = 10. dp[1] = max(50, 10) = 50
i=2: skip -> dp[2] = 50
     findLastNonOverlapping(2): jobs[1].end=4 <= 3? NO; jobs[0].end=3 <= 3? YES -> best=0
     take -> 40 + dp[0] = 40 + 50 = 90. dp[2] = max(50, 90) = 90
i=3: skip -> dp[3] = 90
     findLastNonOverlapping(3): jobs[2].end=5<=3?NO; jobs[1].end=4<=3?NO; jobs[0].end=3<=3?YES -> best=0
     take -> 70 + dp[0] = 70 + 50 = 120. dp[3] = max(90, 120) = 120
Answer: 120 (job 0 followed by job 3: [1->3] + [3->6])
```

At $i = 3$, binary search identifies `jobs[0]` (whose end time $3$ satisfies $3 \le \text{start}_3$, confirming that shared endpoints are permitted) in two probes rather than a linear scan. At the upper constraint $n = 5 \times 10^4$, replacing linear predecessor scans with binary search reduces the operation count from $O(n^2)$ (approximately $2.5 \times 10^9$ comparisons) to $O(n \log n)$ (approximately $8 \times 10^5$ comparisons).

## Complexity

**Time.** Let $n$ be the number of jobs and $T(n)$ be the worst-case running time. Sorting the jobs requires $O(n \log n)$ time, and the subsequent dynamic programming loop executes one $O(\log n)$ binary search per job:

$$
T(n) = O(n \log n)
$$

Sorting establishes the end-time order once, and each of the $n - 1$ iterations locates `p(i)` in logarithmic time and updates `dp[i]` in constant time.

**Space.** Storing the sorted job descriptors and the one-dimensional dynamic programming table requires $O(n)$ auxiliary space.

## Variants and Follow-Ups

- **Unweighted versus weighted interval scheduling:** In the unweighted case, greedily selecting the earliest-finishing compatible job is provably optimal via an exchange argument. Introducing non-uniform weights breaks the exchange argument because a single high-profit interval can outweigh multiple shorter intervals, necessitating dynamic programming.
- **Strict non-overlap at boundaries:** The implementation permits touching intervals where $\text{end}_a = \text{start}_b$ through the predicate `jobs[mid].end <= currentJob.start`. If strict separation ($\text{end}_a < \text{start}_b$) is required, changing `<=` to `<` in the binary search predicate adapts the algorithm without altering its asymptotic complexity.
- **Schedule reconstruction:** To output the optimal subset of jobs rather than only its profit, the algorithm can record whether each $dp[i]$ arose from taking or skipping job $i$ (or compare $dp[i]$ against $dp[i - 1]$ during backtracking). Starting at $i = n - 1$, if job $i$ was taken, it is emitted and traversal jumps to $p(i)$; otherwise traversal steps to $i - 1$, reconstructing the full schedule in $O(n)$ time.
