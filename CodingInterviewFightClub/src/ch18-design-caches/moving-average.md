# 18.13 Moving Average From Data Stream

> **Source**: [`src/main/kotlin/stream/MovingAverageOfARunningStream.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stream/MovingAverageOfARunningStream.kt)
> **Pattern**: windowed queue with running sum · **Core page**

## The Problem

Design a streaming estimator `MovingAverage` that maintains the arithmetic mean over a fixed-width trailing window:

- `MovingAverage(size)`: initializes the estimator with a positive window capacity `size`.
- `next(val)`: appends integer `val` to the stream, evicting the oldest retained element if the window already holds `size` elements, and returns the floating-point arithmetic mean of all elements currently inside the window (dividing by the count of retained elements when fewer than `size` values have arrived).

- Constraints: $1 \le \text{size} \le 10^3$; $-10^5 \le \text{val} \le 10^5$; at most $10^4$ calls to `next(val)`.

## Examples

### Example 1 (Warmup Phase Followed by Window Sliding)

- **Input:**
  ```
  ["MovingAverage", "next", "next", "next", "next"]
  [[3], [1], [10], [3], [5]]
  ```
- **Output:** `[null, 1.0, 5.5, 4.66667, 6.0]`
- **Explanation:** `MovingAverage(3)` creates an empty queue of capacity `3` with `sum = 0`. `next(1)` yields window `[1]` and `1 / 1 = 1.0`. `next(10)` yields `[1, 10]` and `11 / 2 = 5.5`. `next(3)` fills the window to `[1, 10, 3]` with `sum = 14`, returning `14 / 3 = 4.66667`. `next(5)` appends `5` and evicts the oldest entry `1`, updating the window to `[10, 3, 5]` and `sum = 14 + 5 - 1 = 18`, returning `18 / 3 = 6.0`.

### Example 2 (Unit Window Capacity with Negative Values)

- **Input:**
  ```
  ["MovingAverage", "next", "next", "next"]
  [[1], [-4], [8], [0]]
  ```
- **Output:** `[null, -4.0, 8.0, 0.0]`
- **Explanation:** With `size = 1`, each call retains only the most recently ingested value. `next(-4)` sets the window to `[-4]` and returns `-4.0`. `next(8)` appends `8` and evicts `-4`, updating `sum` to `8` and returning `8.0`. `next(0)` evicts `8`, leaving `[0]` with `sum = 0`, and returns `0.0`.

<figure>
<img src="../figures/ch18_moving_average.svg" alt="Moving Average From Data Stream diagram"/>
</figure>

## Intuition: Bounded FIFO Queue with Incremental Running Sum

Trace `MovingAverage(3)` as `1`, `10`, `3`, and `5` arrive. The first three calls fill the queue `[1, 10, 3]` with running sum `14` (returning `1.0`, `5.5`, and `14 / 3 = 4.66667`). When `5` arrives, the window slides from `[1, 10, 3]` to `[10, 3, 5]`: instead of adding `10 + 3 + 5` from scratch, adding `5` and subtracting the evicted front element `1` updates `sum` directly from `14` to `18`, yielding `18 / 3 = 6.0` in constant time.

Appending every stream element to an unbounded list and re-summing the trailing `size` entries on each `next(val)` call costs $O(\text{size})$ time per query and $O(n)$ unbounded memory over $n$ arrivals. Because consecutive windows of length `size` overlap in `size - 1` elements, re-adding those shared terms is redundant.

<div class="callout keyidea">
<span class="label">Key idea</span>

Pair a bounded FIFO queue of capacity `size` with a running scalar `sum`. Each arrival adds `val` to `sum` and appends `val` to the tail; if the queue exceeds `size`, the oldest element is popped from the front and subtracted from `sum`. The invariant `sum == sum(window)` holds after every step in $O(1)$ time and $O(\text{size})$ space.

</div>

The state table below traces `MovingAverage(3)` across four arrivals:

| Call | Queue Before | Evicted | Queue After | `sum` | Returned Mean (`sum / window.size`) |
|---|---|---|---|---|---|
| `next(1)` | `[]` | none | `[1]` | `1` | `1.0 / 1 = 1.0` |
| `next(10)` | `[1]` | none | `[1, 10]` | `11` | `11.0 / 2 = 5.5` |
| `next(3)` | `[1, 10]` | none | `[1, 10, 3]` | `14` | `14.0 / 3 = 4.66667` |
| `next(5)` | `[1, 10, 3]` | `1` | `[10, 3, 5]` | `18` | `18.0 / 3 = 6.0` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Always divide by `window.size` rather than the constant `size` so the warmup phase (when fewer than `size` elements have arrived) returns the exact mean of seen elements. Furthermore, convert `sum` to floating-point (`sum.toDouble()`) *before* division to prevent integer truncation, and use a 64-bit accumulator (`Long` or `Double`) if `size * maxVal` can exceed 32-bit signed integer limits.

</div>

```kotlin
fun next(`val`: Int): Double {
    window.add(`val`)
    sum += `val`

    if (window.size > size) {
        sum -= window.removeFirst()
    }
    return sum.toDouble() / window.size
}
```

Maintaining the running sum avoids re-scanning the window on every query, reducing each step to $O(1)$ time while keeping memory bounded by $O(\text{size})$. This pattern belongs to the same windowed-queue family as the timestamped hit counter in Section [7.9](../ch07-heaps/design-hit-counter.md), carrying an incremental numeric sum as its aggregate payload.

## Approach 1: Unbounded History with On-Demand Summation ($O(\text{size})$ per Call)

Appending every incoming value to an unbounded list and summing the trailing `min(size, len)` elements on each call is straightforward, but it incurs $O(\text{size})$ time per query and $O(n)$ unbounded memory over $n$ calls.

## Approach 2: Bounded Queue with Running Sum (Optimal)

```kotlin
class MovingAverage(private val size: Int) {
    private val window = ArrayDeque<Int>()
    private var sum = 0

    /**
     * @param val new value
     * @return    average of the last `size` values
     */
    fun next(`val`: Int): Double {
        window.add(`val`)
        sum += `val`

        if (window.size > size) {
            sum -= window.removeFirst()
        }
        return sum.toDouble() / window.size
    }
}
```

```java
import java.util.*;

public class MovingAverage {
    private final Deque<Integer> window = new LinkedList<>();
    private final int size;
    private double sum = 0;

    public MovingAverage(int size) { this.size = size; }

    /**
     * @param val new value
     * @return    average of the last `size` values
     */
    public double next(int val) {
        window.offer(val);
        sum += val;

        if (window.size() > size) sum -= window.poll();
        return sum / window.size();
    }
}
```

```cpp
#include <queue>

class MovingAverage {
    std::queue<int> window;
    int size;
    double sum = 0;

public:
    MovingAverage(int size) : size(size) {}

    /**
     * @param val new value
     * @return    average of the last `size` values
     */
    double next(int val) {
        window.push(val);
        sum += val;

        if ((int)window.size() > size) {
            sum -= window.front();
            window.pop();
        }

        return sum / window.size();
    }
};
```

```python
from collections import deque

class MovingAverage:
    def __init__(self, size: int):
        self.size = size
        self.window = deque()
        self.sum = 0

    def next(self, val: int) -> float:
        self.window.append(val)
        self.sum += val

        if len(self.window) > self.size:
            self.sum -= self.window.popleft()

        return self.sum / len(self.window)
```

```rust
use std::collections::VecDeque;

struct MovingAverage {
    window: VecDeque<i32>,
    size: usize,
    sum: i64,
}

impl MovingAverage {
    fn new(size: i32) -> Self {
        Self { window: VecDeque::new(), size: size as usize, sum: 0 }
    }

    /// @param val new value
    /// @return    average of the last `size` values
    fn next(&mut self, val: i32) -> f64 {
        self.window.push_back(val);
        self.sum += val as i64;

        if self.window.len() > self.size {
            self.sum -= self.window.pop_front().unwrap() as i64;
        }
        self.sum as f64 / self.window.len() as f64
    }
}
```

## Dry run

**Input:** `size = 3`, `next(1); next(10); next(3); next(5)`.

```
next(1):  window [1].  sum 1.  avg 1.0.
next(10): [1,10].  sum 11.  avg 5.5.
next(3):  [1,10,3].  sum 14.  avg 4.666...
next(5):  add 5 -> sum 19.  size 4 > 3 -> evict 1 -> sum 18.  window [10,3,5].  avg 6.0 ✓
```

During the first three calls, the queue grows up to capacity `3` and divides by `window.size`. On the fourth call, `5` enters and the oldest element `1` is evicted, updating `sum` from `14` to `14 + 5 - 1 = 18` in constant time.

## Complexity

**Time.** Each call performs one enqueue, at most one dequeue, and constant-time arithmetic:

$$
T = O(1)
$$

**Space.** The queue retains at most `size` active elements at any point:

$$
S = O(\text{size})
$$

## Variants & follow-ups

- **Number Of Recent Calls** ([18.14](number-of-recent-calls.md)): applies the same FIFO sliding-window queue, maintaining a count over a time horizon instead of an arithmetic mean.
- **Design Hit Counter** ([7.9](../ch07-heaps/design-hit-counter.md)): a timestamp-bucketed sibling in the bounded-window streaming family.
- **Interview follow-up (why a running sum beats per-query summation):** Maintaining an incremental sum reduces each query to one addition, one conditional subtraction, and one division ($O(1)$ time), whereas summing the window from scratch requires $O(\text{size})$ work per call. This is the stateful data-structure counterpart of the fixed-size sliding-window sum technique introduced in Section [15.x](../ch15-sliding-window/pattern-primer.md). When `size` is fixed, the `ArrayDeque` can also be replaced by a fixed-length circular array to eliminate dynamic allocations.
