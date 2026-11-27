# 8.15 Exclusive Time Of Functions

> **Source:** [`src/main/kotlin/stack/ExclusiveTimeOfFunctions.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/ExclusiveTimeOfFunctions.kt)
> **Pattern:** Call-stack interval accounting · **Core page**

## The Problem

Given `n` functions (numbered `0` to `n - 1`) running on a single-threaded CPU and a chronologically ordered list of execution logs formatted as `"id:start:timestamp"` or `"id:end:timestamp"`, return an array of length `n` where index `i` holds the **exclusive** execution time of function `i` (the total time spent executing function `i` itself, excluding time spent in nested callees). A `"start"` event occurs at the beginning of its timestamp unit and an `"end"` event occurs at the end of its timestamp unit, so a call starting at `t1` and ending at `t2` with no preemption runs for `t2 - t1 + 1` units. A function may call itself recursively or be invoked multiple times.

- Constraints: $1 \le n \le 100$; $1 \le \text{logs.length} \le 500$; timestamps are non-negative integers; every `"start"` has a matching `"end"` in valid call-stack order.

## Examples

```
Input:  n = 2, logs = ["0:start:0", "1:start:2", "1:end:5", "0:end:6"]
Output: [3, 4]
Explanation:
  Function 0 runs during time units [0, 1] (2 units), then is preempted at t = 2.
  Function 1 runs during [2, 5] (5 - 2 + 1 = 4 units) and ends at t = 5.
  Function 0 resumes at t = 6 and ends at t = 6 (1 unit).
  Exclusive totals: function 0 = 2 + 1 = 3, function 1 = 4.

Input:  n = 1, logs = ["0:start:0", "0:start:2", "0:end:5", "0:start:6", "0:end:6", "0:end:7"]
Output: [8]
Explanation: Function 0 invokes itself recursively across time units 0 through 7
  inclusive: outer [0, 1] (2) + inner [2, 5] (4) + inner [6, 6] (1) + outer [7, 7] (1) = 8.
```

<figure>
<img src="../figures/ch08_exclusive_time_of_functions.svg" alt="Exclusive Time Of Functions diagram"/>
</figure>

## Intuition: Track Active Functions on a Stack and Account for Intervals

Consider `logs = ["0:start:0", "1:start:2", "1:end:5", "0:end:6"]`. Function `0` begins at the start of unit `0` and runs through units `0` and `1` (`2 - 0 = 2` units) before function `1` preempts it at the start of unit `2`. Function `1` owns units `2, 3, 4, 5` (`5 - 2 + 1 = 4` units) and finishes at the end of unit `5`, handing the CPU back to function `0` at the start of unit `6`. Function `0` then completes unit `6` (`6 - 6 + 1 = 1` unit), yielding `[3, 4]`. Attempting to compute each function's total duration as `end - start + 1` and subtract overlapping intervals after sorting fails on recursive or interleaved calls and degrades to $O(L^2)$ time across $L$ log entries.

Single-threaded CPU execution nests strictly in LIFO order: the most recently started function is the sole function running on the CPU at any instant. A stack of active function identifiers paired with a time cursor `prevTime` (the start of the current unaccounted slice) resolves every log event in $O(1)$ time. When a `start` event arrives, the currently active function at the stack top has executed over the half-open interval `[prevTime, timestamp)`, so `timestamp - prevTime` is credited to it before pushing the callee and setting `prevTime = timestamp`. When an `end` event arrives, the top function has executed over the closed interval `[prevTime, timestamp]`, so `timestamp - prevTime + 1` is credited to it, the function is popped, and `prevTime` advances to `timestamp + 1`:

```kotlin
for (log in logs) {
    val (id, type, time) = log.split(":")
    val timestamp = time.toInt()

    when (type) {
        "start" -> {
            if (stack.isNotEmpty()) {
                result[stack.last()] += timestamp - prevTime   // prev fn ran [prevTime, timestamp)
            }
            stack.add(funcId)
            prevTime = timestamp
        }
        "end" -> {
            result[funcId] += timestamp - prevTime + 1        // INCLUSIVE end
            stack.removeLast()
            prevTime = timestamp + 1
        }
    }
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Every log event partitions the CPU timeline into contiguous disjoint slices assigned exclusively to the function on top of the call stack, accounting for all $L$ events in $O(L)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

A `start` timestamp marks the *beginning* of its time unit, whereas an `end` timestamp marks the *end* of its time unit. Therefore, a `start` event credits the half-open span `timestamp - prevTime` and sets `prevTime = timestamp`, while an `end` event credits the closed span `timestamp - prevTime + 1` and advances `prevTime = timestamp + 1` so unit `timestamp` is never double-counted.

</div>

Tracing `n = 2`, `logs = ["0:start:0", "1:start:2", "1:end:5", "0:end:6"]` shows the exact slice attribution:

| Event | Active Top Before | Credited Slice | `result` | Stack After | `prevTime` After |
|---|---|---|---|---|---|
| `"0:start:0"` | Empty | None | `[0, 0]` | `[0]` | `0` |
| `"1:start:2"` | `0` | `fn 0 += 2 - 0 = 2` | `[2, 0]` | `[0, 1]` | `2` |
| `"1:end:5"` | `1` | `fn 1 += 5 - 2 + 1 = 4` | `[2, 4]` | `[0]` | `6` |
| `"0:end:6"` | `0` | `fn 0 += 6 - 6 + 1 = 1` | `[3, 4]` | `[]` | `7` |

This applies the strict LIFO nesting invariant from [pattern-primer.md](../ch08-stacks/pattern-primer.md) directly to discrete interval accounting.

## Approach 1: Call-Stack Simulation (Optimal)

```kotlin
class ExclusiveTimeOfFunctions {
    /**
     * @param n    function count
     * @param logs execution logs
     * @return     exclusive time per function
     */
    fun exclusiveTime(n: Int, logs: List<String>): IntArray {
        val result = IntArray(n)
        val stack = mutableListOf<Int>()
        var prevTime = 0

        for (log in logs) {
            val (id, type, time) = log.split(":")
            val funcId = id.toInt()
            val timestamp = time.toInt()

            when (type) {
                "start" -> {
                    if (stack.isNotEmpty()) {
                        result[stack.last()] += timestamp - prevTime
                    }
                    stack.add(funcId)
                    prevTime = timestamp
                }
                "end" -> {
                    result[funcId] += timestamp - prevTime + 1
                    stack.removeLast()
                    prevTime = timestamp + 1
                }
            }
        }
        return result
    }
}
```

```java
import java.util.*;

public class ExclusiveTimeOfFunctions {
    /**
     * @param n    function count
     * @param logs execution logs
     * @return     exclusive time per function
     */
    public int[] exclusiveTime(int n, List<String> logs) {
        int[] result = new int[n];
        Deque<Integer> stack = new ArrayDeque<>();
        int prev = 0;

        for (String log : logs) {
            String[] parts = log.split(":");
            int id = Integer.parseInt(parts[0]);
            int time = Integer.parseInt(parts[2]);

            if (parts[1].equals("start")) {
                if (!stack.isEmpty()) result[stack.peek()] += time - prev;
                stack.push(id);
                prev = time;
            } else {
                result[id] += time - prev + 1;
                stack.pop();
                prev = time + 1;
            }
        }

        return result;
    }
}
```

```cpp
#include <vector>
#include <string>
#include <stack>

class ExclusiveTimeOfFunctions {
public:
    /**
     * @param n    function count
     * @param logs execution logs
     * @return     exclusive time per function
     */
    std::vector<int> exclusiveTime(int n, std::vector<std::string>& logs) {
        std::vector<int> result(n, 0);
        std::stack<int> stack;
        int prev = 0;

        for (const std::string& log : logs) {
            int firstColon = log.find(':');
            int lastColon = log.rfind(':');
            int id = std::stoi(log.substr(0, firstColon));
            bool isStart = log[firstColon + 1] == 's';
            int time = std::stoi(log.substr(lastColon + 1));

            if (isStart) {
                if (!stack.empty()) result[stack.top()] += time - prev;
                stack.push(id);
                prev = time;
            } else {
                result[id] += time - prev + 1;
                stack.pop();
                prev = time + 1;
            }
        }

        return result;
    }
};
```

```python
def exclusive_time(n: int, logs: list[str]) -> list[int]:
    """
    @param n:    function count
    @param logs: execution logs
    @return:     exclusive time per function
    """
    result = [0] * n
    stack = []
    prev = 0

    for log in logs:
        fid, typ, t = log.split(":")
        fid, t = int(fid), int(t)

        if typ == "start":
            if stack:
                result[stack[-1]] += t - prev
            stack.append(fid)
            prev = t
        else:
            result[fid] += t - prev + 1
            stack.pop()
            prev = t + 1

    return result
```

```rust
impl Solution {
    /// @param n    function count
    /// @param logs execution logs
    /// @return     exclusive time per function
    pub fn exclusive_time(n: i32, logs: Vec<String>) -> Vec<i32> {
        let mut result = vec![0; n as usize];
        let mut stack: Vec<usize> = Vec::new();
        let mut prev = 0;

        for log in &logs {
            let mut parts = log.split(':');
            let id: usize = parts.next().and_then(|s| s.parse().ok()).unwrap_or(0);
            let is_start = parts.next() == Some("start");
            let time: i32 = parts.next().and_then(|s| s.parse().ok()).unwrap_or(0);

            if is_start {
                if let Some(&top) = stack.last() {
                    result[top] += time - prev;
                }
                stack.push(id);
                prev = time;
            } else {
                result[id] += time - prev + 1;
                stack.pop();
                prev = time + 1;
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `n = 2, logs = ["0:start:0","1:start:2","1:end:5","0:end:6"]`.

```
prev=0, stack=[]
"0:start:0": stack empty.  push 0.  prev=0.
"1:start:2": top 0: result[0] += 2-0 = 2.  push 1.  prev=2.
"1:end:5":   result[1] += 5-2+1 = 4.  pop.  prev=6.
"0:end:6":   result[0] += 6-6+1 = 1.  pop.  prev=7.

Output: [3,4] ✓
```

Function 0 receives `[0, 2)` (2 units before function 1 starts) plus `[6, 6]` (1 unit after function 1 returns), totaling 3 units. Function 1 receives `[2, 5]`, totaling 4 units. The `prevTime` transitions (`timestamp` after `start` and `timestamp + 1` after `end`) partition the timeline so every discrete time unit is credited to exactly one function.

## Complexity

**Time.** The algorithm performs one pass over all $L$ log entries with $O(1)$ work per entry:

$$
T(L) = O(L)
$$

**Space.** The call stack stores active frames up to the maximum call depth (at most $O(L)$ in recursive calls, or $O(n)$ without recursion):

$$
S(L) = O(n)
$$

## Variants and Follow-Ups

- **Basic Calculator** ([8.11](basic-calculator.md)): applies the same nested-context stack structure to arithmetic subexpressions.
- **Interview follow-up:** *Why is `end` inclusive while `start` is exclusive?* In the log specification, `start` at $t$ denotes the start of time unit $t$, and `end` at $t$ denotes the completion of time unit $t$. Thus a function active over `[2, 5]` occupies units 2, 3, 4, and 5 (4 units total). Adding 1 to the duration on `end` and setting `prevTime = timestamp + 1` consistently enforces this boundary convention.
