# 11.15 Max Profit Assigning Work

> **Source**: [`src/main/kotlin/greedy/MaxProfiAssigningWork.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MaxProfiAssigningWork.kt)
> **Pattern**: sort + best-so-far sweep · **Core page**

## The Problem

Given arrays `difficulty` and `profit` describing available tasks, and an array `worker` describing each worker's maximum difficulty capacity, assign at most one task to each worker such that the task's difficulty does not exceed the worker's ability. Multiple workers may complete the same task. Return the maximum total profit achievable.

- Constraints: number of tasks $T \le 10^4$, number of workers $W \le 10^4$.

## Examples

```
Example 1:
Input:  difficulty = [2, 4, 6, 8, 10], profit = [10, 20, 30, 40, 50], worker = [4, 5, 6, 7]
Output: 100
Explanation:
  - Worker with ability 4 can do difficulties {2, 4} -> best profit is 20 (difficulty 4).
  - Worker with ability 5 can do difficulties {2, 4} -> best profit is 20 (difficulty 4).
  - Worker with ability 6 can do difficulties {2, 4, 6} -> best profit is 30 (difficulty 6).
  - Worker with ability 7 can do difficulties {2, 4, 6} -> best profit is 30 (difficulty 6).
  Total maximum profit = 20 + 20 + 30 + 30 = 100.

Example 2:
Input:  difficulty = [85, 47, 57], profit = [24, 66, 99], worker = [40, 25, 25]
Output: 0
Explanation:
  The easiest task has difficulty 47, which exceeds every worker's ability (40, 25, 25).
  No worker can complete any task, so the total profit is 0.
```

<figure>
<img src="../figures/ch11_max_profit_assigning_work.svg" alt="Max Profit Assigning Work diagram"/>
</figure>

## Intuition: Sorting Tasks and Workers for a Monotone Sweep

Walk through `difficulty = [2, 4, 6, 8, 10]`, `profit = [10, 20, 30, 40, 50]`, and `worker = [4, 5, 6, 7]` in ascending order of worker ability. Worker `4` can complete tasks of difficulty `2` (profit `10`) and `4` (profit `20`), so the best choice earns `20`. Worker `5` can still perform every task worker `4` unlocked and unlocks no new task (since `6 > 5`), so worker `5` also earns `20`. Worker `6` unlocks difficulty `6` (profit `30`), raising the best available profit to `30` for both worker `6` and worker `7`, for a total of `20 + 20 + 30 + 30 = 100`.

Scanning all $T$ tasks for each of the $W$ workers requires $O(W \cdot T)$ time, repeatedly re-examining the same prefix of doable tasks. Because multiple workers may execute the same task, each worker's optimal assignment is completely independent: a worker with ability $a$ should select a task index $i$ achieving

$$
\max \{ \text{profit}[i] \mid \text{difficulty}[i] \le a \}
$$

(or `0` if no task satisfies the threshold). In the algorithm, sorting tasks by `difficulty` ascending and workers by `ability` ascending makes the set of eligible tasks expand monotonically from one worker to the next: a single pointer `taskIndex` advances across `tasks` at most $T$ times in total, while `currentMaxProfit` maintains that running maximum over all unlocked tasks so each worker adds `currentMaxProfit` in amortized $O(1)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Pair and sort tasks by `difficulty` ascending, sort `worker` by ability ascending, and sweep both arrays with a single monotone task pointer. Because every task unlocked for an earlier worker remains eligible for all stronger workers, `currentMaxProfit` maintains the exact optimal profit for the current worker in amortized $O(1)$ time per worker.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Task profit is *not* guaranteed to increase with difficulty: a harder task may yield strictly less profit than an easier one. Updating `currentMaxProfit = maxOf(currentMaxProfit, tasks[taskIndex].profit)` preserves the best profit seen across all unlocked tasks rather than overwriting it with the newest task. Initializing `currentMaxProfit = 0` also handles workers whose ability is strictly below the easiest task's difficulty.

</div>

Tracing a non-monotone instance `tasks = [(2, 30), (4, 20), (6, 50), (8, 40)]` with `worker = [1, 4, 5, 8]` demonstrates both zero-profit workers and non-monotone profits:

| Worker Ability | Newly Unlocked Tasks (`diff <= ability`) | `taskIndex` After | `currentMaxProfit` | Added to `maxProfit` | Running `maxProfit` |
| --- | --- | --- | --- | --- | --- |
| 1 | none (`2 > 1`) | 0 | 0 | 0 | 0 |
| 4 | `(2, 30)`, `(4, 20)` | 2 | $\max(0, 30, 20) = 30$ | 30 | 30 |
| 5 | none (`6 > 5`) | 2 | 30 | 30 | 60 |
| 8 | `(6, 50)`, `(8, 40)` | 4 | $\max(30, 50, 40) = 50$ | 50 | **110** |

When workers are processed in non-decreasing order of ability, the set of tasks each worker can perform grows monotonically. If tasks are likewise sorted in non-decreasing order of difficulty, a single pointer can advance through the tasks as worker ability increases, maintaining the highest profit observed among all tasks unlocked so far:

```kotlin
val tasks = difficulty.zip(profit).map { Task(it.first, it.second) }.sortedBy { it.difficulty }
worker.sort()

var (taskIndex, maxProfit, currentMaxProfit) = listOf(0, 0, 0)

for (ability in worker) {
    while (taskIndex < tasks.size && tasks[taskIndex].difficulty <= ability) {
        currentMaxProfit = maxOf(currentMaxProfit, tasks[taskIndex].profit)
        taskIndex++
    }
    maxProfit += currentMaxProfit
}
return maxProfit
```

**Correctness of the running maximum.** Because tasks may be repeated across workers, each worker's optimal assignment is independent of other workers' choices: the optimal task for a worker with capacity $a$ is the maximum-profit task with difficulty at most $a$. Since both sequences are sorted ascending, any task unlocked for an earlier worker remains available for every subsequent worker, so the task pointer never moves backward. This follows the two-pointer greedy pattern in [11.0](pattern-primer.md).

## Approach 1: Exhaustive Scan per Worker

For each worker, scan all $T$ tasks to find the highest-profit task with difficulty at most the worker's ability. This requires $O(W \cdot T)$ time and $O(1)$ auxiliary space, which is quadratic in the worst case.

## Approach 2: Sorted Two-Pointer Sweep (Optimal)

Pair each difficulty with its corresponding profit, sort the tasks by difficulty, sort the worker abilities, and sweep both arrays once while tracking the best profit unlocked so far.

```kotlin
class MaxProfiAssigningWork {
    data class Task(val difficulty: Int, val profit: Int)

    /**
     * @param difficulty task difficulties
     * @param profit     task profits
     * @param worker     worker abilities
     * @return           max total profit
     */
    fun maxProfitAssignment(difficulty: IntArray, profit: IntArray, worker: IntArray): Int {
        val tasks = difficulty.zip(profit).map { Task(it.first, it.second) }.sortedBy { it.difficulty }
        worker.sort()

        var (taskIndex, maxProfit, currentMaxProfit) = listOf(0, 0, 0)

        for (ability in worker) {
            while (taskIndex < tasks.size && tasks[taskIndex].difficulty <= ability) {
                currentMaxProfit = maxOf(currentMaxProfit, tasks[taskIndex].profit)
                taskIndex++
            }
            maxProfit += currentMaxProfit
        }
        return maxProfit
    }
}
```

```java
import java.util.*;

public class MaxProfitAssigningWork {
    /**
     * @param difficulty task difficulties
     * @param profit     task profits
     * @param worker     worker abilities
     * @return           max total profit
     */
    public int maxProfitAssignment(int[] difficulty, int[] profit, int[] worker) {
        int n = difficulty.length;
        int[][] tasks = new int[n][2];

        for (int i = 0; i < n; i++) { tasks[i][0] = difficulty[i]; tasks[i][1] = profit[i]; }
        Arrays.sort(tasks, (a, b) -> a[0] - b[0]);
        Arrays.sort(worker);

        int idx = 0, best = 0, total = 0;

        for (int ability : worker) {
            while (idx < n && tasks[idx][0] <= ability) {
                best = Math.max(best, tasks[idx][1]);
                idx++;
            }
            total += best;
        }

        return total;
    }
}
```

```cpp
#include <vector>
#include <algorithm>

class MaxProfitAssigningWork {
public:
    /**
     * @param difficulty task difficulties
     * @param profit     task profits
     * @param worker     worker abilities
     * @return           max total profit
     */
    int maxProfitAssignment(std::vector<int>& difficulty, std::vector<int>& profit,
                            std::vector<int>& worker) {
        int n = difficulty.size();
        std::vector<std::pair<int, int>> tasks;

        for (int i = 0; i < n; i++) tasks.push_back({difficulty[i], profit[i]});
        std::sort(tasks.begin(), tasks.end());
        std::sort(worker.begin(), worker.end());

        int idx = 0, best = 0, total = 0;

        for (int ability : worker) {
            while (idx < n && tasks[idx].first <= ability) {
                best = std::max(best, tasks[idx].second);
                idx++;
            }
            total += best;
        }

        return total;
    }
};
```

```python
def max_profit_assignment(difficulty: list[int], profit: list[int], worker: list[int]) -> int:
    """
    @param difficulty: task difficulties
    @param profit:     task profits
    @param worker:     worker abilities
    @return:           max total profit
    """
    tasks = sorted(zip(difficulty, profit))
    worker.sort()

    idx = best = total = 0

    for ability in worker:
        while idx < len(tasks) and tasks[idx][0] <= ability:
            best = max(best, tasks[idx][1])
            idx += 1
        total += best

    return total
```

```rust
impl Solution {
    /// @param difficulty task difficulties
    /// @param profit     task profits
    /// @param worker     worker abilities
    /// @return           max total profit
    pub fn max_profit_assignment(
        difficulty: Vec<i32>,
        profit: Vec<i32>,
        mut worker: Vec<i32>,
    ) -> i32 {
        let mut tasks: Vec<(i32, i32)> = difficulty.into_iter().zip(profit).collect();
        tasks.sort_unstable();
        worker.sort_unstable();

        let (mut idx, mut best, mut total) = (0, 0, 0);

        for ability in worker {
            while idx < tasks.len() && tasks[idx].0 <= ability {
                best = best.max(tasks[idx].1);
                idx += 1;
            }
            total += best;
        }

        total
    }
}
```

## Dry Run

**Input:** `difficulty = [2,4,6,8,10], profit = [10,20,30,40,50], worker = [4,5,6,7]`.

```
tasks sorted: (2,10),(4,20),(6,30),(8,40),(10,50).  workers [4,5,6,7]
ability 4: unlock (2,10): best 10.  (4,20): best 20.  total += 20.
ability 5: no new tasks (6 > 5).  total += 20 = 40.
ability 6: unlock (6,30): best 30.  total += 30 = 70.
ability 7: no new.  total += 30 = 100.

Output: 100 ✓
```

The monotonicity of the inner `while` loop guarantees linear sweep time: task index `idx` advances at most $T$ times across the entire execution, so each task is examined once. The variable `best` maintains the maximum attainable profit for the current ability threshold, and each worker adds that value to `total`.

## Complexity

Let $T$ be the number of tasks and $W$ be the number of workers.

**Time.** Sorting both sequences ($O(T \log T + W \log W)$) dominates the $O(T + W)$ linear sweep:

$$
T_{\text{time}} = O((T + W) \log (T + W))
$$

**Space.** Storing the paired task list requires linear space in the number of tasks:

$$
S = O(T)
$$

## Variants and Follow-Ups

- **Why sort both sequences:** Sorting both tasks and workers in ascending order ensures that unlocked tasks remain valid for all subsequent workers, reducing the lookup phase to a single linear pass rather than repeated binary searches or scans.
