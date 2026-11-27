# 6.24 Parallel Courses II

> **Source**: [`src/main/kotlin/google/SemesterScheduler.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/google/SemesterScheduler.kt) (with `CourseWithSemesterConstraint.kt` and `MinimumTimeToFinishBuildByKWorkers.kt`)
> **Pattern**: bitmask DP over taken courses · **Core page**

## The Problem

Given `n` courses labeled `1` through `n`, a list of directed prerequisite pairs `dependencies` where `dependencies[i] = [prevCourse, nextCourse]` indicates that `prevCourse` must be completed in a strictly earlier semester than `nextCourse`, and a per-semester limit `k` (at most `k` courses may be taken in any single semester), return the **minimum number of semesters** required to complete all `n` courses. The prerequisite graph is guaranteed to be a directed acyclic graph (DAG), so all courses can always be completed.

- Constraints: $1 \le n \le 15$ (tractable for bitmask dynamic programming); $1 \le k \le n$; $0 \le |\text{dependencies}| \le n(n - 1) / 2$; all pairs are distinct and form a DAG.

## Examples

```
Input:  n = 4, dependencies = [[2,1],[3,1],[1,4]], k = 2
Output: 3
Explanation: Courses 2 and 3 have no prerequisites, so both are taken in semester 1
             (within limit k = 2). Completing {2, 3} unlocks course 1 for semester 2,
             which unlocks course 4 for semester 3, yielding 3 semesters total.

Input:  n = 5, dependencies = [[2,1],[3,1],[4,1],[1,5]], k = 2
Output: 4
Explanation: Courses 2, 3, and 4 have no prerequisites, but at most k = 2 can be
             taken in one semester. Semester 1 takes {2, 3}, semester 2 takes {4}
             (course 1 remains locked until all three finish), semester 3 takes {1},
             and semester 4 takes {5}, requiring 4 semesters total.
```

<figure>
<img src="../figures/ch06_parallel_courses_ii.svg" alt="Parallel Courses II diagram"/>
</figure>

## Intuition: Bitmask Dynamic Programming over Completed Courses

Consider the example with `n = 4` courses, prerequisite pairs `dependencies = [[2,1],[3,1],[1,4]]`, and semester cap `k = 2`. In semester 1, courses `2` and `3` have no prerequisites, so taking both (`k = 2`) completes `{2, 3}` and unlocks course `1`. In semester 2, only course `1` is eligible; completing it unlocks course `4` for semester 3, yielding `3` semesters total. Now consider a slightly larger curriculum where three courses are simultaneously eligible while `k = 2`: picking two courses that unlock nothing immediately can delay a third course sitting at the head of a long prerequisite chain, adding an unnecessary semester.

### Why Greedy Scheduling Fails

A standard topological sort such as Kahn's algorithm processes courses layer by layer, which is optimal when semester capacity is unbounded. Once at most `k` courses may be taken per semester, selecting an arbitrary subset of `k` eligible courses (or prioritizing solely by immediate out-degree or critical-path height) can fail on general directed acyclic graphs (DAGs). Deferring a course that unlocks a long downstream chain can extend the total schedule by one or more semesters. Indeed, precedence-constrained scheduling on $k$ identical processors is NP-hard in general (as noted in `MinimumTimeToFinishBuildByKWorkers.kt`), and unmemoized backtracking over semester sequences recomputes the same completed-course subsets along exponentially many orderings.

### Structural Invariant

Re-index the $n$ courses to $0, \dots, n - 1$ so each course occupies one bit position. Let $S \subseteq \{0, \dots, n - 1\}$ denote the set of already completed courses (stored as the $n$-bit integer mask `finished`), let $\text{prereqs}[i]$ denote the bitmask of prerequisites for course $i$, and let $f(S)$ denote the minimum number of additional semesters needed to complete all remaining courses starting from $S$. The value $f(S)$ depends exclusively on $S$, not on the earlier semester partition by which $S$ was reached. Because $n \le 15$, all $2^n$ possible subsets fit inside a small memoization table. Let $A(S) = \{i \notin S : \text{prereqs}[i] \subseteq S\}$ denote the set of currently eligible unfinished courses (computed as `availableMask`).

- If $|A(S)| \le k$, taking every course in $A(S)$ immediately is provably optimal: an exchange argument shows that deferring an eligible course when semester capacity permits cannot decrease the remaining schedule length.
- If $|A(S)| > k$, the recurrence evaluates every non-empty subset $T \subseteq A(S)$ of eligible courses chosen for the current semester with size $1 \le |T| \le k$:

$$
f(S) = 1 + \min_{\substack{T \subseteq A(S) \\\\ 1 \le |T| \le k}} f(S \cup T), \qquad f(2^n - 1) = 0.
$$

In the algorithm, each recursive call looks up `finished` in `cache`, constructs `availableMask` via bitwise AND checks against `requirements[i]`, and transitions to `finished | subset` for each valid submask `subset` of size at most `k` (or directly to `finished | availableMask` when at most `k` courses are eligible), adding `1` semester for the current round until all $n$ bits equal `1` (`2^n - 1`).

<div class="callout keyidea">
<span class="label">Key idea</span>

Encoding the completed course set $S$ as a bitmask `finished` enables $O(1)$ prerequisite checks via `(finished & requirements[i]) == requirements[i]` and direct memoization over at most $2^n$ states. When $|A(S)| > k$, iterating `sub = (sub - 1) & availableMask` enumerates only valid submasks $T \subseteq A(S)$ of unfinished courses; because each of the $n$ courses is either already in $S$, chosen in $T$, or deferred for later, the total number of transitions across all states is bounded by $\sum_{S} 2^{n - |S|} = 3^n$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Input course labels are 1-indexed (`1` to `n`), so every prerequisite pair `[pre, course]` must be shifted to 0-based bit positions `pre - 1` and `course - 1`. In addition, computing `availableMask` must verify both `(finished & (1 << i)) == 0` and `(finished & prereqs[i]) == prereqs[i]`; omitting the first guard would re-select already completed courses and cause infinite recursion.

</div>

### Intermediate State Progression

For `n = 4, dependencies = [[2,1],[3,1],[1,4]], k = 2`, mapping course $c$ to bit $c - 1$ gives `requirements = [0110, 0000, 0000, 0001]` (binary, bit 3 down to bit 0):

| Step | `finished` (binary) | Completed Courses | `availableMask` (binary) | Eligible Courses | `possibleCount` vs. `k = 2` | Transition | `minSemesters` |
|---|---|---|---|---|---|---|---|
| 1 | `0000` | $\emptyset$ | `0110` | $\{2, 3\}$ | $2 \le 2$ | Take $\{2, 3\} \to$ `0110` | $1 + f(\text{0110}) = 3$ |
| 2 | `0110` | $\{2, 3\}$ | `0001` | $\{1\}$ | $1 \le 2$ | Take $\{1\} \to$ `0111` | $1 + f(\text{0111}) = 2$ |
| 3 | `0111` | $\{1, 2, 3\}$ | `1000` | $\{4\}$ | $1 \le 2$ | Take $\{4\} \to$ `1111` | $1 + f(\text{1111}) = 1$ |
| 4 | `1111` | $\{1, 2, 3, 4\}$ | `0000` | $\emptyset$ | Base case | `finished == allFinished` | $0$ |

The memoized top-down recurrence follows directly from this bitmask transition structure:

```kotlin
val allFinished = (1L shl n) - 1

fun minSemesters(finished: Long): Int = cache.getOrPut(finished) {
    when {
        finished == allFinished -> 0
        else -> {
            var availableMask = 0L
            for (i in 0 until n) {
                val isFinished = (finished and (1L shl i)) != 0L
                val prereqsMet = (finished and requirements[i]) == requirements[i]
                if (!isFinished && prereqsMet) availableMask = availableMask or (1L shl i)
            }

            val possibleCount = availableMask.countOneBits()

            when {
                possibleCount <= k -> 1 + minSemesters(finished or availableMask)   // take all
                else -> {
                    // enumerate subsets of availableMask of size <= k, take the best
                    1 + min over valid subsets of minSemesters(finished or subset)
                }
            }
        }
    }
}
```

**Bitmask state representation:** The set of completed courses completely determines which prerequisites are satisfied and which courses remain. Encoding this set as a bitmask enables $O(1)$ state transitions and direct memoization, following the bitmask dynamic programming pattern used in [Section 17.4](../ch17-advanced-graphs/travelling-salesman-held-karp.md) (see also [Chapter 17](../ch17-advanced-graphs/pattern-primer.md)).

**Submask enumeration when `possibleCount > k`:** When more than `k` courses are simultaneously eligible, selecting an arbitrary subset of size `k` is not guaranteed to be optimal. Precedence-constrained scheduling with $k$ identical processors is NP-hard in general (as noted in `MinimumTimeToFinishBuildByKWorkers.kt`), so the algorithm enumerates subsets of `availableMask` using the standard `sub = (sub - 1) & availableMask` iteration.

## Approach 1: Greedy Breadth-First Search per Semester (Suboptimal)

Selecting any `k` eligible courses (or prioritizing solely by immediate out-degree) fails on general DAGs because deferring a course on a long critical chain can increase the total number of semesters.

## Approach 2: Bitmask Dynamic Programming (`SemesterScheduler`, Optimal)

```kotlin
class SemesterScheduler(val n: Int, val k: Int, val requirements: LongArray) {
    private val cache = mutableMapOf<Long, Int>()
    private val allFinished = (1L shl n) - 1

    /**
     * @param finished bitmask of completed courses
     * @return        min semesters to finish the rest
     */
    fun minSemesters(finished: Long = 0L): Int = cache.getOrPut(finished) {
        when {
            finished == allFinished -> 0
            else -> {
                var availableMask = 0L
                for (i in 0 until n) {
                    val isFinished = (finished and (1L shl i)) != 0L
                    val prereqsMet = (finished and requirements[i]) == requirements[i]
                    if (!isFinished && prereqsMet) {
                        availableMask = availableMask or (1L shl i)
                    }
                }

                val possibleCount = availableMask.countOneBits()

                when {
                    possibleCount <= k -> 1 + minSemesters(finished or availableMask)
                    else -> {
                        var best = Int.MAX_VALUE
                        var subset = availableMask
                        while (subset > 0) {          // enumerate submasks
                            if (subset.countOneBits() <= k) {
                                best = minOf(best, 1 + minSemesters(finished or subset))
                            }
                            subset = (subset - 1) and availableMask
                        }
                        best
                    }
                }
            }
        }
    }
}
```

```java
import java.util.*;

public class ParallelCoursesII {
    private Map<Integer, Integer> memo = new HashMap<>();
    private int n, k;
    private int[] prereqs;

    private int solve(int finished) {
        if (finished == (1 << n) - 1) return 0;
        if (memo.containsKey(finished)) return memo.get(finished);

        int available = 0;

        for (int i = 0; i < n; i++) {
            if ((finished & (1 << i)) == 0 && (finished & prereqs[i]) == prereqs[i]) {
                available |= (1 << i);
            }
        }

        if (Integer.bitCount(available) <= k) {
            return memo.put(finished, 1 + solve(finished | available));
        }

        int best = Integer.MAX_VALUE;

        for (int sub = available; sub > 0; sub = (sub - 1) & available) {
            if (Integer.bitCount(sub) <= k) {
                best = Math.min(best, 1 + solve(finished | sub));
            }
        }

        return memo.put(finished, best);
    }

    /**
     * @param n            course count
     * @param dependencies prerequisite pairs
     * @param k            semester cap
     * @return             min semesters
     */
    public int minNumberOfSemesters(int n, int[][] dependencies, int k) {
        this.n = n;
        this.k = k;
        prereqs = new int[n];

        for (int[] d : dependencies) {
            prereqs[d[1] - 1] |= (1 << (d[0] - 1));    // bit i = course i's prerequisite set
        }

        return solve(0);
    }
}
```

```cpp
#include <vector>
#include <unordered_map>

class ParallelCoursesII {
    std::unordered_map<int, int> memo;
    int n, k;
    std::vector<int> prereqs;

    int solve(int finished) {
        if (finished == (1 << n) - 1) return 0;
        if (memo.count(finished)) return memo[finished];

        int available = 0;

        for (int i = 0; i < n; i++) {
            if ((finished & (1 << i)) == 0 && (finished & prereqs[i]) == prereqs[i]) {
                available |= (1 << i);
            }
        }

        if (__builtin_popcount(available) <= k) {
            return memo[finished] = 1 + solve(finished | available);
        }

        int best = INT_MAX;

        for (int sub = available; sub > 0; sub = (sub - 1) & available) {
            if (__builtin_popcount(sub) <= k) {
                best = std::min(best, 1 + solve(finished | sub));
            }
        }

        return memo[finished] = best;
    }

public:
    /**
     * @param n            course count
     * @param dependencies prerequisite pairs
     * @param k            semester cap
     * @return             min semesters
     */
    int minNumberOfSemesters(int n, std::vector<std::vector<int>>& dependencies, int k) {
        this->n = n;
        this->k = k;
        prereqs.assign(n, 0);

        for (auto& d : dependencies) {
            prereqs[d[1] - 1] |= (1 << (d[0] - 1));
        }

        return solve(0);
    }
};
```

```python
from functools import lru_cache

def min_number_of_semesters(n: int, dependencies: list[list[int]], k: int) -> int:
    """
    @param n:            course count
    @param dependencies: prerequisite pairs
    @param k:            semester cap
    @return:             min semesters
    """
    prereqs = [0] * n

    for pre, course in dependencies:
        prereqs[course - 1] |= 1 << (pre - 1)

    all_finished = (1 << n) - 1

    @lru_cache(None)
    def solve(finished: int) -> int:
        if finished == all_finished:
            return 0

        available = 0

        for i in range(n):
            if (finished & (1 << i)) == 0 and (finished & prereqs[i]) == prereqs[i]:
                available |= 1 << i

        if available.bit_count() <= k:
            return 1 + solve(finished | available)

        best = float("inf")
        sub = available

        while sub:
            if sub.bit_count() <= k:
                best = min(best, 1 + solve(finished | sub))
            sub = (sub - 1) & available

        return best

    return solve(0)
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param n            course count
    /// @param dependencies prerequisite pairs
    /// @param k            semester cap
    /// @return             min semesters
    pub fn min_number_of_semesters(n: i32, dependencies: Vec<Vec<i32>>, k: i32) -> i32 {
        let n = n as usize;
        let mut prereqs = vec![0u32; n];

        for d in dependencies {
            prereqs[d[1] as usize - 1] |= 1 << (d[0] - 1);
        }

        let all = (1u32 << n) - 1;
        let mut memo: HashMap<u32, i32> = HashMap::new();

        fn solve(finished: u32, prereqs: &Vec<u32>, k: usize, n: usize,
                 all: u32, memo: &mut HashMap<u32, i32>) -> i32 {
            if finished == all { return 0; }
            if let Some(&v) = memo.get(&finished) { return v; }

            let mut available = 0u32;

            for i in 0..n {
                if finished & (1 << i) == 0 && finished & prereqs[i] == prereqs[i] {
                    available |= 1 << i;
                }
            }

            let result = if available.count_ones() as usize <= k {
                1 + solve(finished | available, prereqs, k, n, all, memo)
            } else {
                let mut best = i32::MAX;
                let mut sub = available;

                while sub > 0 {
                    if sub.count_ones() as usize <= k {
                        best = best.min(1 + solve(finished | sub, prereqs, k, n, all, memo));
                    }
                    sub = (sub - 1) & available;
                }

                best
            };
            memo.insert(finished, result);
            result
        }

        solve(0, &prereqs, k as usize, n, all, &mut memo)
    }
}
```

## Dry Run

**Input:** `n = 4`, `dependencies = [[2,1],[3,1],[1,4]]`, `k = 2`.

```
0-indexed bitmasks (bit c-1 = course c), allFinished = 1111_2:
  requirements[0] (course 1) = 0110_2   (needs courses 2, 3)
  requirements[1] (course 2) = 0000_2   (no prerequisites)
  requirements[2] (course 3) = 0000_2   (no prerequisites)
  requirements[3] (course 4) = 0001_2   (needs course 1)

call 1: minSemesters(0000_2)
        availableMask = 0110_2 (courses {2, 3}), possibleCount = 2 <= k = 2
        take all -> 1 + minSemesters(0110_2)

call 2: minSemesters(0110_2)
        availableMask = 0001_2 (course {1}), possibleCount = 1 <= k = 2
        take all -> 1 + minSemesters(0111_2)

call 3: minSemesters(0111_2)
        availableMask = 1000_2 (course {4}), possibleCount = 1 <= k = 2
        take all -> 1 + minSemesters(1111_2)

call 4: minSemesters(1111_2) == allFinished -> return 0

unwinding: cache[0111_2] = 1 -> cache[0110_2] = 2 -> cache[0000_2] = 3
return 3
```

When `availableCount <= k`, taking all eligible courses immediately is always optimal and avoids submask enumeration. When the semester capacity binds (`availableCount > k`), enumerating submasks of size at most `k` resolves the precedence-constrained scheduling tradeoff, which is the NP-hard core also documented in `MinimumTimeToFinishBuildByKWorkers.kt`.

## Complexity

**Time.** Over $n$ courses, summing submask enumerations across all $2^n$ bitmasks $S$ yields at most $3^n$ transitions (since each course is either already in `finished`, chosen in the current semester's `subset`, or deferred):

$$
T(n) = O(3^n)
$$

In the algorithm, the `while (subset > 0)` submask loop explores only subsets of `availableMask` (which is disjoint from `finished`), so each of the $3^n$ `(finished, subset)` assignments is evaluated at most once across the entire memoized recursion.

**Space.** Storing the memoization table over all reachable bitmasks requires:

$$
S(n) = O(2^n)
$$

The `cache` map stores at most one integer answer per bitmask `finished` in $[0, 2^n - 1]$, and the recursion stack depth never exceeds $n$ semesters.

## Variants & Follow-Ups

- **Course Schedule II** ([6.3](course-schedule-ii.md)): Topological ordering without a per-semester capacity constraint, solvable in linear time with Kahn's algorithm.
- **Travelling Salesman (Held-Karp)** ([17.4](../ch17-advanced-graphs/travelling-salesman-held-karp.md)): Uses the same bitmask dynamic programming state representation over vertex subsets.
- **Correctness question:** *Why does greedy scheduling fail?* Selecting courses by local criteria (such as arbitrary order or immediate out-degree) can delay a vertex that unlocks a long prerequisite chain. Enumerating subsets of size at most `k` explores every feasible scheduling choice, making exact optimization tractable for $n \le 15$.
