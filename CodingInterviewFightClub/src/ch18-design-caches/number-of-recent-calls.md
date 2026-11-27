# 18.14 Number Of Recent Calls

> **Source**: [`src/main/kotlin/queueu/dequeue/NumberOfRecentCalls.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/queueu/dequeue/NumberOfRecentCalls.kt)
> **Pattern**: monotone time-window queue · **Core page**

## The Problem

Design a request counter `RecentCounter` that counts recent requests within a trailing 3000-millisecond window:

- `RecentCounter()`: initializes the counter with zero recorded requests.
- `ping(t)`: records a new request at timestamp `t` (in milliseconds) and returns the total number of recorded requests whose timestamps lie inside the **inclusive** window $[t - 3000, t]$.

- Constraints: $1 \le t \le 10^9$; every call to `ping` uses a strictly larger value of `t` than the previous call; at most $10^4$ calls to `ping`.

## Examples

### Example 1 (Exact Boundary Retention at 3000 ms and Eviction at 3001 ms)

- **Input:**
  ```
  ["RecentCounter", "ping", "ping", "ping", "ping"]
  [[], [1], [100], [3001], [3002]]
  ```
- **Output:** `[null, 1, 2, 3, 3]`
- **Explanation:** `ping(1)` enqueues `1` (`[-2999, 1]`, deque `[1]`, returns `1`). `ping(100)` enqueues `100` (`[-2900, 100]`, deque `[1, 100]`, returns `2`). `ping(3001)` checks front `1` against lower bound `3001 - 3000 = 1`: because the window `[1, 3001]` is inclusive, `1` stays and deque becomes `[1, 100, 3001]`, returning `3`. `ping(3002)` shifts the lower bound to `2`, evicting `1` (`1 < 2`) while retaining `100` and `3001`, leaving `[100, 3001, 3002]` and returning `3`.

### Example 2 (Large Timestamp Jump Evicting Multiple Expired Entries)

- **Input:**
  ```
  ["RecentCounter", "ping", "ping", "ping", "ping"]
  [[], [10], [20], [30], [5000]]
  ```
- **Output:** `[null, 1, 2, 3, 1]`
- **Explanation:** The first three calls build the deque `[10, 20, 30]`, returning `1`, `2`, and `3`. When `ping(5000)` arrives, the inclusive window becomes `[2000, 5000]`. The eviction loop pops `10`, `20`, and `30` from the front because all three are strictly less than `2000`, appends `5000`, and leaves deque `[5000]`, returning `1`.

<figure>
<img src="../figures/ch18_number_of_recent_calls.svg" alt="Number Of Recent Calls diagram"/>
</figure>

## Intuition: Evicting Expired Timestamps from a Monotonic Queue

Trace `ping(1)`, `ping(100)`, `ping(3001)`, and `ping(3002)` with a FIFO queue. After `ping(3001)`, the active window is `[1, 3001]`, so timestamp `1` has age `3001 - 1 = 3000` and stays in the queue (`[1, 100, 3001]`, size `3`). When `ping(3002)` arrives, the window shifts to `[2, 3002]`: timestamp `1` now has age `3001 > 3000`, so popping `1` from the front leaves `[100, 3001, 3002]` (size `3`), and `1` never needs to be inspected again.

Over $n$ calls to `ping`, storing every historical timestamp in an array and running binary search for $t - 3000$ answers `ping(t)` in $O(\log n)$ time, but retains expired timestamps indefinitely in $O(n)$ space. Because timestamps are guaranteed to be strictly increasing, any request older than $t - 3000$ can never re-enter any future window $[t' - 3000, t']$ for any later timestamp $t' > t$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintain a FIFO deque storing only timestamps currently inside $[t - 3000, t]$. On each `ping(t)`, evict all front entries satisfying `t - deque.first() > 3000`, append `t` to the back, and return `deque.size`. Because every timestamp enters the deque once and leaves at most once, `ping(t)` runs in $O(1)$ amortized time and $O(W)$ bounded space, where $W \le 3001$ is the maximum number of distinct integer timestamps inside the $3000\text{ ms}$ inclusive window.

</div>

The state progression below traces `RecentCounter` across four pings:

| Call | Active Window $[t - 3000, t]$ | Evicted from Front | Deque After | Return |
|---|---|---|---|---|
| `ping(1)` | `[-2999, 1]` | none | `[1]` | `1` |
| `ping(100)` | `[-2900, 100]` | none | `[1, 100]` | `2` |
| `ping(3001)` | `[1, 3001]` | none (`3001 - 1 = 3000`) | `[1, 100, 3001]` | `3` |
| `ping(3002)` | `[2, 3002]` | `1` (`3002 - 1 = 3001 > 3000`) | `[100, 3001, 3002]` | `3` |

<div class="callout warn">
<span class="label">Boundary trap</span>

The window $[t - 3000, t]$ is **closed (inclusive)** at both endpoints. A timestamp at exactly $t - 3000$ (such as `1` during `ping(3001)`) remains valid and must *not* be evicted; therefore the eviction predicate must be strict `>` (`t - deque.first() > 3000`, equivalently `deque.first() < t - 3000`).

</div>

```kotlin
fun ping(t: Int): Int {
    while (deque.isNotEmpty() && (t - deque.first()) > TIME_WINDOW_MS) {
        deque.removeFirst()          // expired
    }
    deque.addLast(t)
    return deque.size
}
```

At the end of each call, the queue contains precisely the timestamps inside $[t - 3000, t]$, so its size directly yields the answer. This is the same expiration-eviction mechanism used in Design Hit Counter ([7.9](../ch07-heaps/design-hit-counter.md)), specialized to a $3000\text{ ms}$ inclusive window.

## Approach 1: Binary Search Over Stored Timestamps

Appending every timestamp to a growing array and performing a binary search for the lower bound of $t - 3000$ correctly computes the window size in $O(\log n)$ time per call, but retains expired timestamps indefinitely in $O(n)$ space.

## Approach 2: Monotonic Expiry Queue (Optimal)

```kotlin
class NumberOfRecentCalls {
    val deque = LinkedList<Int>()
    val TIME_WINDOW_MS = 3000

    /**
     * @param t ping time (strictly increasing)
     * @return  pings in the last 3000 ms
     */
    fun ping(t: Int): Int {
        while (deque.isNotEmpty() && (t - deque.first()) > TIME_WINDOW_MS) {
            deque.removeFirst()
        }
        deque.addLast(t)
        return deque.size
    }
}
```

```java
import java.util.*;

public class NumberOfRecentCalls {
    private final Deque<Integer> deque = new LinkedList<>();

    /**
     * @param t ping time (strictly increasing)
     * @return  pings in the last 3000 ms
     */
    public int ping(int t) {
        while (!deque.isEmpty() && deque.peekFirst() < t - 3000) deque.pollFirst();
        deque.offerLast(t);
        return deque.size();
    }
}
```

```cpp
#include <queue>

class NumberOfRecentCalls {
    std::queue<int> q;

public:
    /**
     * @param t ping time (strictly increasing)
     * @return  pings in the last 3000 ms
     */
    int ping(int t) {
        while (!q.empty() && q.front() < t - 3000) q.pop();
        q.push(t);
        return (int)q.size();
    }
};
```

```python
from collections import deque

class RecentCounter:
    def __init__(self):
        self.pings = deque()

    def ping(self, t: int) -> int:
        while self.pings and self.pings[0] < t - 3000:
            self.pings.popleft()
        self.pings.append(t)
        return len(self.pings)
```

```rust
use std::collections::VecDeque;

struct RecentCounter {
    pings: VecDeque<i32>,
}

impl RecentCounter {
    fn new() -> Self { Self { pings: VecDeque::new() } }

    /// @param t ping time (strictly increasing)
    /// @return  pings in the last 3000 ms
    fn ping(&mut self, t: i32) -> i32 {
        while let Some(&front) = self.pings.front() {
            if front >= t - 3000 { break; }
            self.pings.pop_front();
        }
        self.pings.push_back(t);
        self.pings.len() as i32
    }
}
```

## Dry run

**Input:** `ping(1); ping(100); ping(3001); ping(3002)`.

```
ping(1):   queue [].  add 1.  size 1.
ping(100): 1 >= 100-3000? yes -> keep.  [1,100].  2.
ping(3001): front 1 >= 1? 1 >= 3001-3000 = 1 YES -> keep.  [1,100,3001].  3.
ping(3002): front 1 >= 2? no -> pop 1.  front 100 >= 2 yes.  [100,3001,3002].  3.

Output: [1,2,3,3] ✓
```

The inclusive lower boundary $t_{\text{front}} \ge t - 3000$ keeps `ping(1)` active at `t = 3001`, where its age is exactly $3000\text{ ms}$. The eviction condition `t - first > 3000` in the Kotlin implementation is algebraically equivalent to `first < t - 3000` in the Java, C++, Python, and Rust implementations; both retain timestamps whose age is exactly $3000\text{ ms}$ and evict only those strictly older than $3000\text{ ms}$.

## Complexity

**Time.** Each timestamp is enqueued once and dequeued at most once, yielding constant amortized time per `ping` call:

$$
T = O(1) \text{ amortized}
$$

**Space.** Because timestamps are strictly increasing integers, at most $3001$ timestamps can reside simultaneously in the inclusive window $[t - 3000, t]$:

$$
S = O(3000) = O(1)
$$

## Variants & follow-ups

- **Design Hit Counter ([7.9](../ch07-heaps/design-hit-counter.md)):** Applies the same sliding-window expiration queue over a $300$-second interval, with the additional consideration of duplicate timestamps.
- **Moving Average from Data Stream ([18.13](moving-average.md)):** Maintains a fixed-count sliding queue augmented with a running sum to answer mean queries in $O(1)$ time.
- **Interview follow-up:** When asked why the queue remains sorted without explicit sorting, the invariant follows from the strictly increasing timestamp constraint. Because every new timestamp is larger than all previous entries, appending to the rear preserves chronological order, guaranteeing that the front element is always the oldest. A single front comparison therefore suffices to drive the $O(1)$ amortized eviction loop.
