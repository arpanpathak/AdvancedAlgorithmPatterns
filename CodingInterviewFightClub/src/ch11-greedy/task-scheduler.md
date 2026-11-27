# 11.6 Task Scheduler

> **Source:** [`src/main/kotlin/greedy/TaskScheduler.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/TaskScheduler.kt)
> **Pattern:** frequency math · **Core page**

## The Problem

Given a character array `tasks` and an integer `n`, each task executes in one unit of time, and any two **identical** tasks must be separated by at least `n` units of time (inserting *idle* slots when necessary). Return the **minimum total time** (tasks plus idle slots) required to complete all tasks.

- Constraints: $1 \le n \le 100$; up to $10^4$ tasks; uppercase English letters.

## Examples

```
Example 1:
Input:  tasks = ["A", "A", "A", "B", "B", "B"], n = 2
Output: 8
Explanation:
  Identical tasks must be separated by at least 2 time units.
  One optimal schedule is: A -> B -> idle -> A -> B -> idle -> A -> B.
  This uses 6 task slots plus 2 idle slots, for a minimum total time of 8.

Example 2:
Input:  tasks = ["A", "C", "A", "B", "D", "B"], n = 1
Output: 6
Explanation:
  Identical tasks must be separated by at least 1 time unit.
  One optimal schedule is: A -> B -> C -> D -> A -> B.
  No idle slots are required, so the minimum total time equals the number of tasks, 6.
```

<figure>
<img src="../figures/ch11_task_scheduler.svg" alt="Task Scheduler diagram"/>
</figure>

## Intuition: The Most Frequent Task Dictates the Frame

Compare the two examples to see the two regimes of this problem. For `tasks = ["A","A","A","B","B","B"]` with cooldown `n = 2`, the most frequent tasks `'A'` and `'B'` each appear `3` times. Separating the three copies of `'A'` by at least `2` ticks creates `2` full cooling frames of length `2 + 1 = 3` (`A _ _ | A _ _`) followed by a final frame (`A`); placing `'B'` into each frame gives `A B _ | A B _ | A B`, for `(3 - 1) * (2 + 1) + 2 = 8` ticks. By contrast, for `tasks = ["A","C","A","B","D","B"]` with `n = 1`, the frame geometry spans only `(2 - 1) * (1 + 1) + 2 = 4` slots, yet `6` tasks must run. The extra distinct tasks (`'C'` and `'D'`) fill every cooldown slot and widen the frames so zero idle ticks occur, giving `6` ticks.

Let $m = |\text{tasks}|$ be the total number of tasks and let $|\Sigma|$ be the alphabet size (at most 26 uppercase English letters). Simulating the schedule tick by tick with a max-heap and cooldown queue (Approach 1) is general and produces an explicit schedule, but its runtime scales with the output schedule length $\text{time}$ as $O(\text{time} \cdot \log |\Sigma|)$, which includes every idle tick. Because only the *minimum total time* is required, two elementary lower bounds determine the exact answer in $O(m)$ time without simulating individual ticks.

Let $T$ denote the total length of any valid schedule, let `maxFreq` be the highest frequency among all task types, and let `maxCount` be the number of distinct task types that occur `maxFreq` times. Two independent lower bounds govern $T$:

1. **Workload lower bound:** every task consumes one unit of time, so $T \ge m$.
2. **Cooling-frame lower bound:** the `maxFreq` copies of any bottleneck task must be separated by at least `n` units. Each of the first `maxFreq - 1` copies opens a frame of length `n + 1` (the task itself followed by `n` cooldown slots). Every one of the `maxCount` tasks tied for `maxFreq` must also appear once in the final frame, which requires no trailing cooldown. Thus:

$$
T \ge (\text{maxFreq} - 1)(n + 1) + \text{maxCount}.
$$

Physically, the first `maxFreq - 1` frames lock in `(maxFreq - 1) * (n + 1)` ticks of cooling structure, and the final frame appends one tick for each of the `maxCount` tied bottleneck tasks.

**Constructive tightness (round-robin column fill).** Combining both lower bounds gives:

$$
\text{answer} = \max\bigl(m,\; (\text{maxFreq} - 1)(n + 1) + \text{maxCount}\bigr).
$$

In the optimal algorithm, this closed form eliminates simulation entirely: one linear pass counts task frequencies to compute `maxFreq` and `maxCount`, and a single `max` expression returns the exact minimum time.

This bound is always achievable. Place the `maxCount` bottleneck tasks into the first `maxCount` columns of all `maxFreq` rows (frames). Every remaining task type has frequency $f \le \text{maxFreq} - 1$, so filling the remaining cells of the first `maxFreq - 1` rows column by column assigns at most one copy of any task type per row, preserving distance at least `n` between identical tasks. If non-bottleneck tasks overflow the `(maxFreq - 1) * (n + 1 - maxCount)` interior slots, appending extra columns to the first `maxFreq - 1` rows widens every frame beyond `n + 1`; this strictly increases inter-copy separation while eliminating all idle slots, achieving total length exactly $m$.

<div class="callout keyidea">
<span class="label">Key idea</span>

The minimum schedule length is the exact maximum of two lower bounds: the cooling-frame geometry $(\text{maxFreq} - 1)(n + 1) + \text{maxCount}$ imposed by the most frequent tasks, and the total task count `tasks.size` when lower-frequency tasks saturate all interior cooldown slots.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two boundary errors frequently break closed-form implementations:
1. **Saturation omission:** returning only `(maxFreq - 1) * (n + 1) + maxCount` without `max(tasks.size, ...)` undercounts whenever diverse low-frequency tasks overflow the cooldown slots (for example, `["A","C","A","B","D","B"]` with `n = 1` gives frame length `4`, whereas `6` tasks require at least `6` ticks).
2. **Final-frame tie omission:** adding `1` instead of `maxCount` for the last frame undercounts whenever multiple tasks tie for `maxFreq` (for example, `["A","A","A","B","B","B"]` with `n = 2` has `maxCount = 2` and requires `8` ticks, not `7`).

</div>

### State Progression

Comparing two workloads with `n = 2` shows both regimes of the `max` formula:

| Case | `tasks` | Frequencies | `maxFreq` | `maxCount` | Frame Bound `(maxFreq - 1)(n + 1) + maxCount` | `tasks.size` | Optimal Time & Schedule |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Idle-forced | `A,A,A,B,B,B,C` | `A:3, B:3, C:1` | `3` | `2` | `(3 - 1)(2 + 1) + 2 = 8` | `7` | `max(7, 8) = 8` (`A B C \| A B _ \| A B`) |
| Saturated | `A,A,A,B,B,B,C,D,E` | `A:3, B:3, C:1, D:1, E:1` | `3` | `2` | `(3 - 1)(2 + 1) + 2 = 8` | `9` | `max(9, 8) = 9` (`A B C D \| A B E \| A B`) |

<figure>
<img src="../figures/ch11_task_scheduler_trace.svg" alt="Task Scheduler cooling-frame geometry trace"/>
</figure>

## Approach 1: Simulation with a Max-Heap and Cooldown Queue

A direct simulation schedules the highest-frequency available task at each tick, places it into a cooldown queue for `n` ticks, and increments the clock on every tick (including idle ticks). Letting $k \le 26$ denote the number of distinct task types, this approach is general and runs in $O(\text{time} \cdot \log k)$, while the closed-form expression in Approach 2 computes the exact same result in linear time.

```kotlin
import java.util.*

// 1. The schedulable unit in the max-heap
data class Task(val name: Char, var remainingCount: Int)

// 2. A task waiting for a specific time slot to become available
data class Cooldown(val task: Task, val availableTime: Int)

fun leastInterval(tasks: CharArray, n: Int): Int {
    // Frequency map -> max-heap of tasks, prioritized by remaining count
    val freqMap = tasks.groupingBy { it }.eachCount()
    val maxHeap = PriorityQueue<Task> { t1, t2 -> t2.remainingCount - t1.remainingCount }
    maxHeap.addAll(freqMap.map { (name, count) -> Task(name, count) })

    val queue: Queue<Cooldown> = LinkedList()
    var time = 0

    while (maxHeap.isNotEmpty() || queue.isNotEmpty()) {
        time++                                 // advance time (idles count)

        if (maxHeap.isNotEmpty()) {
            val currentTask = maxHeap.poll()   // greedily pick the highest-priority task
            currentTask.remainingCount--

            if (currentTask.remainingCount > 0) {
                // Cool down: this task can't run again until time + n
                queue.offer(Cooldown(currentTask, time + n))
            }
        }

        // Release tasks whose cooldown has expired
        if (queue.isNotEmpty() && queue.peek().availableTime == time) {
            maxHeap.add(queue.poll().task)
        }
    }
    return time
}
```

The simulation increments `time` on every tick, including idle slots, and handles any cooldown `n` in $O(\text{time} \cdot \log k)$. The closed-form formula below gives the exact value to which this simulation converges. The [11.10](reorganize-string.md) problem uses this same heap-and-queue engine for the $k = 1$ string rearrangement case.

## Approach 2: Closed-Form Frequency Formula (Optimal)

```kotlin
class TaskScheduler {
    /**
     * @param tasks task types (each takes one unit)
     * @param n     minimum separation between identical tasks
     * @return      minimum total time (tasks + idle)
     */
    fun leastInterval(tasks: CharArray, n: Int): Int {
        val freq = tasks.toList().groupingBy { it }.eachCount().values
        val maxFreq = freq.maxOrNull() ?: 0
        val maxCount = freq.count { it == maxFreq }      // how many tasks tie for the max

        return maxOf(tasks.size, (maxFreq - 1) * (n + 1) + maxCount)
    }
}
```

```java
public class TaskScheduler {
    /**
     * @param tasks task types (each takes one unit)
     * @param n     minimum separation between identical tasks
     * @return      minimum total time (tasks + idle)
     */
    public int leastInterval(char[] tasks, int n) {
        int[] freq = new int[26];

        for (char c : tasks) freq[c - 'A']++;

        int maxFreq = 0, maxCount = 0;

        for (int f : freq) maxFreq = Math.max(maxFreq, f);
        for (int f : freq) if (f == maxFreq) maxCount++;

        return Math.max(tasks.length, (maxFreq - 1) * (n + 1) + maxCount);
    }
}
```

```cpp
#include <algorithm>
#include <string>
#include <vector>

class TaskScheduler {
public:
    /**
     * @param tasks task types (each takes one unit)
     * @param n     minimum separation between identical tasks
     * @return      minimum total time (tasks + idle)
     */
    int leastInterval(std::vector<char>& tasks, int n) {
        int freq[26] = {0};

        for (char c : tasks) freq[c - 'A']++;

        int maxFreq = *std::max_element(freq, freq + 26);
        int maxCount = 0;

        for (int f : freq) if (f == maxFreq) maxCount++;

        return std::max((int)tasks.size(), (maxFreq - 1) * (n + 1) + maxCount);
    }
};
```

```python
def least_interval(tasks: list[str], n: int) -> int:
    """
    @param tasks: task types (each takes one unit)
    @param n:     minimum separation between identical tasks
    @return:      minimum total time (tasks + idle)
    """
    from collections import Counter

    freq = Counter(tasks).values()
    max_freq = max(freq)
    max_count = sum(1 for f in freq if f == max_freq)

    return max(len(tasks), (max_freq - 1) * (n + 1) + max_count)
```

```rust
impl Solution {
    /// @param tasks task types (each takes one unit)
    /// @param n     minimum separation between identical tasks
    /// @return      minimum total time (tasks + idle)
    pub fn least_interval(tasks: Vec<char>, n: i32) -> i32 {
        let mut freq = [0i32; 26];

        for c in &tasks {
            freq[(*c as u8 - b'A') as usize] += 1;
        }

        let max_freq = freq.into_iter().max().unwrap_or(0);
        let max_count = freq.into_iter().filter(|&f| f == max_freq).count() as i32;

        (tasks.len() as i32).max((max_freq - 1) * (n + 1) + max_count)
    }
}
```

## Dry Run

**Input:** `tasks = ["A","A","A","B","B","B"]`, `n = 2`.

```
freq = {A:3, B:3}; maxFreq = 3; maxCount = 2 (A and B both hit 3)
frame formula: (3 - 1) * (2 + 1) + 2 = 2 * 3 + 2 = 8
tasks.size = 6
answer = max(6, 8) = 8   (A B idle A B idle A B: two idles forced)
```

Now consider `tasks = ["A","C","A","B","D","B"]`, `n = 1`:

```
freq = {A:2, B:2, C:1, D:1}; maxFreq = 2; maxCount = 2
frame formula: (2 - 1) * (1 + 1) + 2 = 1 * 2 + 2 = 4
tasks.size = 6
answer = max(6, 4) = 6   (A B C A B D: no idles; the frame is smaller than the work)
```

Both branches of the `max` appear in these traces: the first case forces idle slots (8), whereas the second case is bounded directly by the total task count (6). The formula computes the shortest schedule permitted by the bottleneck tasks, and taking the maximum with `tasks.size` handles workloads that exceed the frame capacity.

## Complexity

Here $n$ denotes the total number of input tasks (`tasks.size`, written as $m$ in the cooldown derivation above) and $|\Sigma| \le 26$ is the uppercase alphabet size.

**Time.** One counting pass over the tasks plus fixed-size alphabet scans to compute `maxFreq` and `maxCount`:

$$
T(n) = O(n)
$$

**Space.** Frequency array bounded by the alphabet size:

$$
S(n) = O(|\Sigma|) \subseteq O(n)
$$

## Variants and Follow-Ups

- **Task Scheduler II:** tasks arrive in a fixed *sequence* that must be preserved rather than reordered as a multiset; the same cooldown constraint is tracked with a per-task map storing the next eligible timestamp.
- **Minimum Number Of Refueling Stops** ([11.7](minimum-number-of-refueling-stops.md)): applies a related bottleneck-driven greedy principle with a max-heap selecting where to allocate resources.
- **Interview follow-up:** "Why add `maxCount` at the end of the formula instead of `1`?" Every task tied for `maxFreq` requires one slot in the *final* frame; for example, `A B idle A B idle A B` schedules both `A` and `B` at the end. Using `1` instead of `maxCount` undercounts whenever multiple tasks share the maximum frequency (yielding `7` instead of `8` in the first example).
