# 7.7 Single Threaded CPU

> **Source:** [`src/main/kotlin/heap/SingleThreadedCPU.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/SingleThreadedCPU.kt)
> **Pattern:** event + ready queues · **Core page**

## The Problem

A single-threaded CPU processes `n` tasks indexed `0` through `n - 1`, where `tasks[i] = [enqueueTime, processingTime]` specifies the time task `i` becomes available and the duration required to complete it. The CPU starts idle at time `0`, begins a task at the earliest moment one is available (jumping forward to the next arrival time when idle), and executes each task to completion without preemption. Upon finishing a task at time `t`, the CPU immediately selects the next task among all unexecuted tasks with `enqueueTime <= t` by **shortest processing time**, breaking ties by **smallest original index**. Return the length-`n` array of original task indices in the exact order executed.

- Constraints: $1 \le n \le 10^5$; $1 \le \text{enqueueTime}, \text{processingTime} \le 10^9$.

## Examples

**Example 1:**
```
Input:  tasks = [[1, 2], [2, 4], [3, 2], [4, 1]]
Output: [0, 2, 3, 1]
```
**Explanation:**
- `t = 1`: task `0` (`[1, 2]`) is the only available task; it executes on `[1, 3)`.
- `t = 3`: tasks `1` (`dur = 4`) and `2` (`dur = 2`) have arrived; task `2` has the shorter duration and executes on `[3, 5)`.
- `t = 5`: task `3` (`dur = 1`) has arrived alongside waiting task `1` (`dur = 4`); task `3` is shorter and executes on `[5, 6)`.
- `t = 6`: only task `1` remains and executes on `[6, 10)`.

The resulting execution order is `[0, 2, 3, 1]`.

**Example 2:**
```
Input:  tasks = [[7, 10], [7, 12], [7, 5], [7, 4], [7, 2]]
Output: [4, 3, 2, 0, 1]
```
**Explanation:** The CPU stays idle until `t = 7`, when all five tasks arrive simultaneously. Because every task is already available, the CPU executes them strictly in ascending order of `processingTime`: task `4` (`dur = 2`, `[7, 9)`), task `3` (`dur = 4`, `[9, 13)`), task `2` (`dur = 5`, `[13, 18)`), task `0` (`dur = 10`, `[18, 28)`), and task `1` (`dur = 12`, `[28, 40)`), producing `[4, 3, 2, 0, 1]`.

<figure>
<img src="../figures/ch07_single_threaded_cpu.svg" alt="Single Threaded CPU diagram"/>
</figure>

## Intuition: event-driven simulation with an arrival gate and a ready heap

Consider `tasks = [[1, 2], [2, 4], [3, 2], [4, 1]]`, where each pair is `[enqueueTime, processingTime]`. At `time = 0`, no task has arrived, so the CPU skips the empty idle tick and jumps directly to `time = 1` to execute task `0` (duration `2`), finishing at `time = 3`. While task `0` runs, task `1` (arrived at `2`, duration `4`) and task `2` (arrived at `3`, duration `2`) enter the waiting room. At `time = 3`, the CPU picks the shorter waiting job, task `2`, advancing the clock to `time = 5`. That lets task `3` (arrived at `4`, duration `1`) enter the waiting room and run ahead of task `1`, producing the execution order `[0, 2, 3, 1]`.

Let $n$ be the number of tasks. Simulating the CPU clock one time unit at a time (`time++`) is infeasible because `enqueueTime` and `processingTime` reach $10^9$: an idle gap between two tasks can span hundreds of millions of empty ticks. Conversely, sorting tasks once by `processingTime` fails because a short task that arrives later cannot preempt or precede a longer task that arrived while the CPU was idle.

Non-preemptive shortest-job-first scheduling decouples *arrival eligibility* from *execution priority* using the same gate-and-heap architecture as [7.5](ipo.md):

- **Arrival gate (sorted array):** Sort all tasks once by ascending `enqueueTime` (preserving each task's original `index`) and maintain a monotone pointer `i`. Because simulation time never decreases, every task crosses the arrival gate exactly once.
- **Ready queue (min-heap):** Store all arrived, unexecuted tasks in a min-heap ordered by `(processingTime, index)`. Its root is always the exact task chosen by the CPU scheduling rule.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Event-driven clock advancement invariant:** At the start of each scheduling cycle, pointer `i` sweeps forward to push every task with `enqueueTime <= time` into the ready min-heap `pq`. Physically, when `pq` is non-empty, `pq.poll()` executes the shortest ready task and advances `time += processingTime`; when `pq` is empty, `time` jumps directly to `allTasks[i].enqueueTime`, skipping idle gaps in $O(1)$ time and bounding the entire loop to at most $2n$ iterations and $O(n \log n)$ total time regardless of timestamp magnitude.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Preserving the original task index *before* sorting by `enqueueTime` is mandatory because both tie-breaking (`thenBy { it.index }`) and the output sequence refer to original indices. Additionally, when many long tasks execute sequentially, cumulative `time` can exceed $2^{31} - 1$ for large inputs; using a 64-bit clock (`long` / `i64`, as in the Java, C++, and Rust implementations) prevents signed 32-bit overflow.

</div>

Tracing `tasks = [[1, 2], [2, 4], [3, 2], [4, 1]]` shows how the arrival pointer and ready min-heap advance together:

| Step | `time` Start | Newly Admitted `(idx, enq, dur)` | Ready Heap `(dur, idx)` | Action / Executed | `time` End | `result` |
| :---: | :---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `0` | None | `[]` | Idle jump to `enq = 1` | `1` | `[]` |
| 2 | `1` | `(0, 1, 2)` | `[(2, 0)]` | Pop task `0` (`dur = 2`) | `3` | `[0]` |
| 3 | `3` | `(1, 2, 4), (2, 3, 2)` | `[(2, 2), (4, 1)]` | Pop task `2` (`dur = 2`) | `5` | `[0, 2]` |
| 4 | `5` | `(3, 4, 1)` | `[(1, 3), (4, 1)]` | Pop task `3` (`dur = 1`) | `6` | `[0, 2, 3]` |
| 5 | `6` | None | `[(4, 1)]` | Pop task `1` (`dur = 4`) | `10` | `[0, 2, 3, 1]` |

Each task is pushed into the ready heap once and popped once, yielding $O(n \log n)$ total time.

## Approach 1: Unit-time simulation ($O(\text{maxTime} + n)$)

Advancing `time` by 1 per iteration and collecting arrivals is correct but infeasible when `enqueueTime` reaches $10^9$.

## Approach 2: Event-driven arrival pointer and ready heap (optimal)

```kotlin
import java.util.*

class SingleThreadedCPU {
    data class Task(val enqueueTime: Int, val processingTime: Int, val index: Int)

    /**
     * @param tasks tasks[i] = [enqueueTime, processingTime]
     * @return      order of task indices executed
     */
    fun getOrder(tasks: Array<IntArray>): IntArray {
        val allTasks = tasks.mapIndexed { i, (enq, proc) -> Task(enq, proc, i) }
            .sortedBy { it.enqueueTime }                       // gate: by arrival

        val pq = PriorityQueue(compareBy<Task> { it.processingTime }.thenBy { it.index })
        val result = mutableListOf<Int>()

        var time = 0
        var i = 0

        while (i < allTasks.size || pq.isNotEmpty()) {
            // Sweep: everything that has arrived by "now" joins the ready heap
            while (i < allTasks.size && allTasks[i].enqueueTime <= time) {
                pq.add(allTasks[i++])
            }

            if (pq.isNotEmpty()) {
                val task = pq.poll()                           // shortest waiting task
                time += task.processingTime                    // run to completion
                result.add(task.index)
            } else {
                time = allTasks[i].enqueueTime                 // idle: jump to next arrival
            }
        }
        return result.toIntArray()
    }
}
```

```java
import java.util.*;

public class SingleThreadedCPU {
    private record Task(int enqueueTime, int processingTime, int index) {}

    /**
     * @param tasks tasks[i] = [enqueueTime, processingTime]
     * @return      order of task indices executed
     */
    public int[] getOrder(int[][] tasks) {
        int n = tasks.length;
        Task[] all = new Task[n];

        for (int i = 0; i < n; i++) all[i] = new Task(tasks[i][0], tasks[i][1], i);
        Arrays.sort(all, Comparator.comparingInt(Task::enqueueTime));   // gate: by arrival

        PriorityQueue<Task> pq = new PriorityQueue<>(
            Comparator.comparingInt(Task::processingTime).thenComparingInt(Task::index));

        int[] result = new int[n];
        int written = 0;
        long time = 0;
        int i = 0;

        while (i < n || !pq.isEmpty()) {
            while (i < n && all[i].enqueueTime() <= time) {    // sweep arrivals
                pq.offer(all[i++]);
            }

            if (!pq.isEmpty()) {
                Task t = pq.poll();                            // shortest waiting task
                time += t.processingTime();
                result[written++] = t.index();
            } else {
                time = all[i].enqueueTime();                   // idle: jump to next arrival
            }
        }

        return result;
    }
}
```

```cpp
#include <algorithm>
#include <functional>
#include <queue>
#include <vector>

class SingleThreadedCPU {
    struct Task { int enqueueTime, processingTime, index; };

public:
    /**
     * @param tasks tasks[i] = [enqueueTime, processingTime]
     * @return      order of task indices executed
     */
    std::vector<int> getOrder(std::vector<std::vector<int>>& tasks) {
        int n = tasks.size();
        std::vector<Task> all;

        for (int i = 0; i < n; i++) all.push_back({tasks[i][0], tasks[i][1], i});
        std::sort(all.begin(), all.end(),
                  [](const Task& a, const Task& b) { return a.enqueueTime < b.enqueueTime; });

        auto cmp = [](const Task& a, const Task& b) {
            return a.processingTime > b.processingTime ||
                   (a.processingTime == b.processingTime && a.index > b.index);
        };
        std::priority_queue<Task, std::vector<Task>, decltype(cmp)> pq(cmp);

        std::vector<int> result;
        long long time = 0;
        int i = 0;

        while (i < n || !pq.empty()) {
            while (i < n && all[i].enqueueTime <= time) {    // sweep arrivals
                pq.push(all[i++]);
            }

            if (!pq.empty()) {
                Task t = pq.top(); pq.pop();                 // shortest waiting task
                time += t.processingTime;
                result.push_back(t.index);
            } else {
                time = all[i].enqueueTime;                   // idle: jump to next arrival
            }
        }

        return result;
    }
};
```

```python
import heapq

def get_order(tasks: list[list[int]]) -> list[int]:
    """
    @param tasks: tasks[i] = [enqueue_time, processing_time]
    @return:      order of task indices executed
    """
    all_tasks = sorted((enq, proc, i) for i, (enq, proc) in enumerate(tasks))
    ready = []                                         # (processingTime, index)
    result = []
    time = 0
    i = 0

    while i < len(all_tasks) or ready:
        while i < len(all_tasks) and all_tasks[i][0] <= time:   # sweep arrivals
            heapq.heappush(ready, (all_tasks[i][1], all_tasks[i][2]))
            i += 1

        if ready:
            proc, idx = heapq.heappop(ready)           # shortest waiting task
            time += proc
            result.append(idx)
        else:
            time = all_tasks[i][0]                     # idle: jump to next arrival

    return result
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param tasks tasks[i] = [enqueue_time, processing_time]
    /// @return      order of task indices executed
    pub fn get_order(tasks: Vec<Vec<i32>>) -> Vec<i32> {
        let mut all: Vec<(i64, i64, usize)> = tasks
            .iter()
            .enumerate()
            .map(|(i, t)| (t[0] as i64, t[1] as i64, i))
            .collect();
        all.sort_unstable();

        let mut ready: BinaryHeap<Reverse<(i64, usize)>> = BinaryHeap::new();
        let mut result = Vec::with_capacity(all.len());
        let (mut time, mut i) = (0i64, 0);

        while i < all.len() || !ready.is_empty() {
            while i < all.len() && all[i].0 <= time {
                ready.push(Reverse((all[i].1, all[i].2)));
                i += 1;
            }

            if let Some(Reverse((proc, idx))) = ready.pop() {
                time += proc;
                result.push(idx as i32);
            } else {
                time = all[i].0;
            }
        }

        result
    }
}
```

## Dry run

**Input:** `tasks = [[1, 2], [2, 4], [3, 2], [4, 1]]` (task 0: enq 1, proc 2; task 1: 2, 4; task 2: 3, 2; task 3: 4, 1).

```
sorted by enqueueTime: [task0(1, 2), task1(2, 4), task2(3, 2), task3(4, 1)]
time = 0, i = 0, ready = {}

iter 1: no arrivals <= 0; ready empty -> jump time = 1
iter 2: admit task0 -> ready = {(2, 0)}, i = 1; pop (2, 0) -> time = 3, result = [0]
iter 3: admit task1, task2 -> ready = {(2, 2), (4, 1)}, i = 3; pop (2, 2) -> time = 5, result = [0, 2]
iter 4: admit task3 -> ready = {(1, 3), (4, 1)}, i = 4; pop (1, 3) -> time = 6, result = [0, 2, 3]
iter 5: no more arrivals; pop (4, 1) -> time = 10, result = [0, 2, 3, 1]
iter 6: i == 4 and ready empty -> terminate

Output: [0, 2, 3, 1]
```

At iteration 3 (`time = 3`), both tasks 1 and 2 are waiting; the heap selects task 2 because its processing time (2) is shorter than task 1's (4), even though task 1 arrived earlier.

## Complexity

Let $n$ be the number of tasks in `tasks`.

**Time.** Sorting takes $O(n \log n)$ time, and each task is pushed to and popped from the ready heap once:

$$
T(n) = O(n \log n)
$$

In the algorithm, the initial sort by `enqueueTime` costs $O(n \log n)$, pointer `i` visits each of the $n$ sorted tasks once, and each task undergoes one $O(\log n)$ push and one $O(\log n)$ pop on `pq`.

**Space.** The sorted task list and ready heap each hold up to $n$ entries:

$$
S(n) = O(n)
$$

Auxiliary memory is linear in $n$ because `allTasks`, `pq`, and `result` each store at most one entry per task.

## Variants and follow-ups

- **IPO** ([7.5](ipo.md)) and **Meeting Rooms III** ([7.6](meeting-rooms-iii.md)): share the same event-driven sorted-gate plus priority-queue architecture.
- **Correctness of the idle jump:** Between the instant the ready heap empties and the next task's `enqueueTime`, no task is eligible to run and no state transition occurs. Advancing `time` directly to `allTasks[i].enqueueTime` preserves the exact execution schedule while bounding loop iterations to $O(n)$.
- **Preemptive extension (Shortest Remaining Time First):** Allowing preemption requires interrupting the active task whenever a new task arrives with strictly smaller processing time than the current task's remaining time, reinserting the interrupted task into the ready heap with its decremented remaining duration.
