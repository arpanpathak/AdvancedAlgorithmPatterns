# 7.9 Design Hit Counter

> **Source:** [`src/main/kotlin/queueu/dequeue/DesignHitCounter.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/queueu/dequeue/DesignHitCounter.kt)
> **Pattern:** monotone deque of timestamps · **Core page**

## The Problem

Design a `HitCounter` class that counts hits received within the past 5 minutes (300 seconds) and supports two operations:

- `hit(timestamp)`: records a hit at the given positive integer `timestamp` (in seconds). Multiple hits may arrive at the exact same timestamp, and each call counts as a distinct hit.
- `getHits(timestamp)`: returns the total number of hits recorded within the preceding 300 seconds, covering the half-open interval `(timestamp - 300, timestamp]` (inclusive of `timestamp` and exclusive of `timestamp - 300`). Returns `0` if no hits fall inside that window.

All calls to `hit` and `getHits` are made in chronologically non-decreasing order of `timestamp`.

- Constraints: $1 \le \text{timestamp} \le 2 \times 10^9$; at most 300 calls total (and in follow-up scaling, multiple hits per second).

## Examples

**Example 1:**
```
Input:  ["HitCounter", "hit", "hit", "hit", "getHits", "getHits", "hit", "getHits"]
        [[], [1], [2], [3], [4], [300], [301], [301]]
Output: [null, null, null, null, 3, 3, null, 3]
```
**Explanation:** After `hit(1)`, `hit(2)`, and `hit(3)`, the recorded hits are `[1, 2, 3]`.
- `getHits(4)` checks the window `(-296, 4]`: all `3` hits (`1, 2, 3`) qualify, returning `3`.
- `getHits(300)` checks the window `(0, 300]`: because `1 > 0`, all `3` hits still qualify, returning `3`.
- After `hit(301)`, `getHits(301)` checks the window `(1, 301]`: timestamp `1` expires (`1 <= 301 - 300`), leaving `[2, 3, 301]` and returning `3`.

**Example 2:**
```
Input:  ["HitCounter", "hit", "hit", "getHits", "getHits"]
        [[], [10], [10], [10], [310]]
Output: [null, null, null, 2, 0]
```
**Explanation:** Two separate hits occur at `t = 10`, so `getHits(10)` counts both within `(-290, 10]` and returns `2`. At `getHits(310)`, the window is `(10, 310]`, which excludes both hits at `t = 10` (`10 <= 310 - 300`), returning `0`.

<figure>
<img src="../figures/ch07_design_hit_counter.svg" alt="Design Hit Counter diagram"/>
</figure>

## Intuition: a FIFO queue with front expiry

Picture the example calls `hit(1), hit(2), hit(3), getHits(4), getHits(300), hit(301), getHits(301)` riding along a conveyor belt. After the first three hits, the belt holds `[1, 2, 3]`. At `getHits(300)`, the active 300-second window is `(0, 300]`, so every entry from `1` onward is still valid and the belt retains all `3` items. When `hit(301)` arrives and `getHits(301)` asks for `(1, 301]`, timestamp `1` sits right at the front of the belt, falls off because `1 <= 301 - 300`, and can never become valid again for any future timestamp; the remaining belt `[2, 3, 301]` immediately reports size `3`.

Let $N$ be the total number of historical hits recorded. Storing all historical hits in an unbounded list and scanning backward on every `getHits(timestamp)` call degrades to $O(N)$ per query as $N$ grows, while using a binary heap to order timestamps by arrival time pays an unnecessary $O(\log N)$ factor per operation.

Because the problem guarantees that timestamps arrive in **monotonically non-decreasing order**, the collection is already sorted by construction. Consequently, the oldest active hit always sits at the head of a **first-in, first-out (FIFO) queue**, and any hit that has expired for `timestamp` will remain expired for every future query.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Monotone-window amortization invariant:** Maintain a FIFO queue containing only timestamps within the active half-open interval `(timestamp - 300, timestamp]`. Physically, each `hit(t)` appends `t` to the tail in $O(1)$ time, and each `getHits(t)` advances the front of the queue via `pollFirst()` while `peekFirst() <= t - 300`. Because every timestamp enters the queue once and is evicted at most once, the amortized cost per operation is strictly $O(1)$.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The window specification is inclusive of `timestamp` and exclusive of `timestamp - 300`, spanning exactly 300 integer seconds (`timestamp - 299` through `timestamp`). Using strict inequality `<` instead of `<=` in `peekFirst() <= timestamp - 300` retains a 301st second (`timestamp - 300`) and overcounts hits at boundary queries such as `getHits(301)` after `hit(1)`.

</div>

Tracing `hit(1), hit(2), hit(3), getHits(4), getHits(300), hit(301), getHits(301)` demonstrates how the front-expiry predicate enforces the exact `(timestamp - 300, timestamp]` boundary:

| Step | Operation | Cutoff `t - 300` | Evicted from Front | Queue After | Return Value |
| :---: | :--- | :---: | :--- | :--- | :---: |
| 1 | `hit(1), hit(2), hit(3)` | N/A | None | `[1, 2, 3]` | None |
| 2 | `getHits(4)` | `-296` | None (`1 > -296`) | `[1, 2, 3]` | `3` |
| 3 | `getHits(300)` | `0` | None (`1 > 0`) | `[1, 2, 3]` | `3` |
| 4 | `hit(301)` | N/A | None | `[1, 2, 3, 301]` | None |
| 5 | `getHits(301)` | `1` | `1` (`1 <= 1`) | `[2, 3, 301]` | `3` |

```kotlin
class HitCounter {
    private val hits: Deque<Int> = LinkedList()

    fun hit(timestamp: Int) { hits.offer(timestamp) }

    fun getHits(timestamp: Int): Int {
        while (hits.isNotEmpty() && hits.peekFirst() <= timestamp - 300) {
            hits.pollFirst()                  // expired: older than the window
        }
        return hits.size
    }
}
```

**Amortized $O(1)$ complexity.** Each timestamp is enqueued once and dequeued at most once; therefore, the total number of removals across any sequence of calls cannot exceed the total number of hits. This is the amortized cleanup principle discussed in [Chapter 18](../ch18-design-caches/pattern-primer.md).

## Approach 1: Fixed-size ring buffer ($O(300)$ per query, $O(1)$ space)

A circular array of 300 buckets storing `(timestamp, count)` pairs achieves $O(1)$ memory and $O(1)$ per `hit`. Each `getHits` query sums all buckets whose timestamp falls within the 300-second window, costing $O(300) = O(1)$ worst-case time per query.

## Approach 2: FIFO queue with expiry eviction (optimal amortized)

```kotlin
import java.util.*

class HitCounter() {
    private val hits: Deque<Int> = LinkedList()

    /**
     * @param timestamp record a hit at this time
     */
    fun hit(timestamp: Int) {
        hits.offer(timestamp)
    }

    /**
     * @param timestamp query time
     * @return         hits in the last 300 seconds
     */
    fun getHits(timestamp: Int): Int {
        while (hits.isNotEmpty() && hits.peekFirst() <= timestamp - 300) {
            hits.pollFirst()
        }
        return hits.size
    }
}
```

```java
import java.util.*;

public class HitCounter {
    private final Deque<Integer> hits = new LinkedList<>();

    /**
     * @param timestamp record a hit at this time
     */
    public void hit(int timestamp) {
        hits.offer(timestamp);
    }

    /**
     * @param timestamp query time
     * @return         hits in the last 300 seconds
     */
    public int getHits(int timestamp) {
        while (!hits.isEmpty() && hits.peekFirst() <= timestamp - 300) {
            hits.pollFirst();
        }

        return hits.size();
    }
}
```

```cpp
#include <queue>

class HitCounter {
    std::queue<int> hits;

public:
    /**
     * @param timestamp record a hit at this time
     */
    void hit(int timestamp) { hits.push(timestamp); }

    /**
     * @param timestamp query time
     * @return         hits in the last 300 seconds
     */
    int getHits(int timestamp) {
        while (!hits.empty() && hits.front() <= timestamp - 300) hits.pop();
        return (int)hits.size();
    }
};
```

```python
from collections import deque

class HitCounter:
    """@param timestamp: record a hit at this time"""

    def __init__(self):
        self.hits = deque()

    def hit(self, timestamp: int) -> None:
        self.hits.append(timestamp)

    def get_hits(self, timestamp: int) -> int:
        while self.hits and self.hits[0] <= timestamp - 300:
            self.hits.popleft()              # expired: older than the window

        return len(self.hits)
```

```rust
use std::collections::VecDeque;

struct HitCounter {
    hits: VecDeque<i32>,
}

impl HitCounter {
    fn new() -> Self {
        Self { hits: VecDeque::new() }
    }

    /// @param timestamp record a hit at this time
    fn hit(&mut self, timestamp: i32) {
        self.hits.push_back(timestamp);
    }

    /// @param timestamp query time
    /// @return         hits in the last 300 seconds
    fn get_hits(&mut self, timestamp: i32) -> i32 {
        while self.hits.front().is_some_and(|&front| front <= timestamp - 300) {
            self.hits.pop_front();
        }
        self.hits.len() as i32
    }
}
```

## Dry run

**Input:** `hit(1); hit(2); hit(3); getHits(4); getHits(300); hit(301); getHits(301)`.

```
hit(1), hit(2), hit(3): queue = [1, 2, 3]
getHits(4):   front 1 <= 4 - 300 = -296? no -> size 3
getHits(300): front 1 <= 0? no -> size 3   (1, 2, 3 all within (0, 300])
hit(301):     queue = [1, 2, 3, 301]
getHits(301): front 1 <= 1? yes -> pop 1; front 2 <= 1? no -> stop; size 3
```

The expiration loop enforces the exact half-open interval `(timestamp - 300, timestamp]`: `getHits(301)` evicts `1` (age $300 \ge 300$) while retaining `2` (age $299 < 300$).

## Complexity

**Time.** Each timestamp is pushed once and popped at most once, giving amortized constant time per operation:

$$
T = O(1) \text{ amortized}
$$

In the algorithm, even if a single `getHits` call evicts many expired timestamps in its `while` loop, each `pollFirst()` is charged to the earlier `hit` that enqueued that timestamp.

**Space.** Under the bounded-rate assumption, the queue holds at most the hits from the last 300 seconds (or $O(H)$ where $H$ is the peak hit volume within a 300-second window):

$$
S = O(300) \text{ worst} = O(1)
$$

Once `getHits` drains expired entries from the front, `hits` retains only timestamps inside the 300-second active window.

## Variants and follow-ups

- **Number Of Recent Calls** (`queueu/dequeue/NumberOfRecentCalls.kt`): applies the same monotone window queue over a 3000-millisecond interval.
- **Product Of Last K Numbers** (`queueu/dequeue/ProductOfLastKNumbers.kt`): maintains a sliding prefix-product window.
- **Design trade-off (queue versus 300-bucket ring buffer):** A 300-bucket ring buffer guarantees strict $O(1)$ space even under arbitrarily high hit rates per second, at the cost of scanning all 300 buckets on every `getHits` query. The FIFO queue avoids per-query scanning and offers amortized $O(1)$ cleanup, while storing one entry per individual hit in the active window.
