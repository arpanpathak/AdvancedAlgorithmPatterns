# 7.2 Find Median From Data Stream

> **Source:** [`src/main/kotlin/heap/MedianFromRunningStream.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/MedianFromRunningStream.kt)
> **Pattern:** two heaps (max + min) · **Core page**

## The Problem

Design a `MedianFinder` data structure that supports two operations over an unbounded **stream** of integers arriving in arbitrary order:

- `addNum(num)`: inserts the integer `num` into the multiset of numbers seen so far (duplicates are retained).
- `findMedian()`: returns the median of all integers inserted so far as a floating-point number. If the sorted sequence of $m$ inserted integers has odd length, the median is the single middle element at 0-based index $(m - 1) / 2$; if $m$ is even, the median is the arithmetic mean of the two middle elements at indices $m / 2 - 1$ and $m / 2$.

At least one element is guaranteed to be present before every `findMedian()` call, and floating-point answers within $10^{-5}$ of the exact median are accepted.

- Constraints: up to $5 \times 10^4$ total calls to `addNum` and `findMedian`; $-10^5 \le \text{num} \le 10^5$.

## Examples

**Example 1:**
```
Input:  ["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"]
        [[], [1], [2], [], [3], []]
Output: [null, null, null, 1.5, null, 2.0]
```
**Explanation:** After `addNum(1)` and `addNum(2)`, the sorted stream is `[1, 2]` (even length `2`), so `findMedian()` returns the average of the two middle values `(1 + 2) / 2.0 = 1.5`. After `addNum(3)`, the sorted stream is `[1, 2, 3]` (odd length `3`), so `findMedian()` returns the middle element `2.0`.

**Example 2:**
```
Input:  ["MedianFinder", "addNum", "findMedian", "addNum", "addNum", "findMedian", "addNum", "findMedian"]
        [[], [-5], [], [10], [-5], [], [0], []]
Output: [null, null, -5.0, null, null, -5.0, null, -2.5]
```
**Explanation:** After `addNum(-5)`, the single element `-5` is the median (`-5.0`). After inserting `10` and a duplicate `-5`, the sorted stream is `[-5, -5, 10]` (length `3`), whose middle element is `-5.0`. After inserting `0`, the sorted stream is `[-5, -5, 0, 10]` (length `4`), so `findMedian()` averages the two middle values `(-5 + 0) / 2.0 = -2.5`.

<figure>
<img src="../figures/ch07_find_median_from_data_stream.svg" alt="Find Median From Data Stream diagram"/>
</figure>

## Intuition: the median sits at the boundary of two halves

Consider the incoming stream `[1, 2, 3, 0]`. After all four numbers arrive, the sorted order is `[0, 1, 2, 3]`, and the median is `(1 + 2) / 2 = 1.5`. Notice that computing `1.5` never requires knowing the internal order of `{0, 1}` or `{2, 3}`; it requires only the largest number in the lower half (`1`) and the smallest number in the upper half (`2`). Picture two rooms separated by a doorway: the lower room keeps its largest resident (`1`) standing right at the door, and the upper room keeps its smallest resident (`2`) standing right at the door. Every `findMedian()` query reads those two doorway values in $O(1)$ time without lining up the rest of either room.

By contrast, maintaining a globally sorted array across $n$ stream arrivals supports `findMedian()` in $O(1)$ time, yet every call to `addNum(num)` must shift up to $O(n)$ trailing elements to preserve contiguity. Across $5 \times 10^4$ insertions, this quadratic $\Theta(n^2)$ cost performs roughly $1.25 \times 10^9$ memory moves. Re-sorting the collection on every query is even worse at $O(n \log n)$ per query.

Pairing a max-heap with a min-heap implements the two-room doorway directly in $O(1)$ query time and $O(\log n)$ update time:

- **lower (`maxHeap`)** stores the smaller half, exposing the largest lower value at its root;
- **upper (`minHeap`)** stores the larger half, exposing the smallest upper value at its root.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Two-heap partition and cardinality invariant:** Let `lower` denote the max-heap holding the smaller half and `upper` denote the min-heap holding the larger half, with $|\text{lower}|$ and $|\text{upper}|$ denoting their element counts. Maintain two structural properties after every `addNum(num)`: (1) every element $x \in \text{lower}$ and every element $y \in \text{upper}$ satisfies $x \le y$, and (2) $|\text{upper}| - |\text{lower}| \in \{0, 1\}$. Physically, invariant (1) guarantees that the two heap roots sit directly across the global median split, while invariant (2) guarantees that an odd stream places the exact median at `upper.peek()` and an even stream places the two middle values at `lower.peek()` and `upper.peek()`.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Inserting `num` directly into whichever heap is smaller violates the ordering invariant whenever `num` belongs on the opposite side of the median. Routing every insertion unconditionally through `minHeap` and transferring `minHeap.poll()` into `maxHeap` before rebalancing enforces $x \le y$ structurally without branch-heavy comparisons. In addition, when computing `(minHeap.peek() + maxHeap.peek()) / 2.0`, integer addition can overflow if values approach `Int.MAX_VALUE` (for constrained inputs in $[-10^5, 10^5]$ it is safe, whereas general 32-bit streams should cast to 64-bit before adding).

</div>

Tracing `addNum` on the stream `[1, 2, 3, 0]` demonstrates how the staging transfer (`upper -> lower`) and size rebalance (`lower -> upper`) maintain both invariants at every step:

| Step | Operation | Stage (`upper.offer`) | Transfer (`upper -> lower`) | Rebalance (`lower -> upper`) | `lower` (max) | `upper` (min) | `findMedian()` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| 1 | `addNum(1)` | `upper = [1]` | `lower = [1], upper = []` | `lower = [], upper = [1]` | `[]` | `[1]` | `1.0` |
| 2 | `addNum(2)` | `upper = [1, 2]` | `lower = [1], upper = [2]` | None ($1 = 1$) | `[1]` | `[2]` | `1.5` |
| 3 | `addNum(3)` | `upper = [2, 3]` | `lower = [2, 1], upper = [3]` | `lower = [1], upper = [2, 3]` | `[1]` | `[2, 3]` | `2.0` |
| 4 | `addNum(0)` | `upper = [0, 2, 3]` | `lower = [1, 0], upper = [2, 3]` | None ($2 = 2$) | `[1, 0]` | `[2, 3]` | `1.5` |

<figure>
<img src="../figures/ch07_find_median_from_data_stream_trace.svg" alt="Find Median From Data Stream Two-Heap Staging and Rebalance Trace"/>
</figure>

**Insertion protocol.** Staging `num` into the upper min-heap, immediately transferring the minimum of the upper heap to the lower max-heap, and rebalancing when `upper.size < lower.size` executes at most three $O(\log n)$ heap operations per arrival while keeping `findMedian()` strictly $O(1)$.

## Approach 1: Maintain a sorted list

Insert each element at its sorted index via binary search and array shifting: `addNum` takes $O(n)$ time and `findMedian` takes $O(1)$ time. This approach is practical only for small inputs and degrades quadratically on streams.

## Approach 2: Two balanced heaps (optimal)

```kotlin
import java.util.*

class MedianFromRunningStream {
    private val minHeap = PriorityQueue<Int>()                    // larger half (smallest on top)
    private val maxHeap = PriorityQueue<Int>(compareBy() { -it }) // smaller half (largest on top)

    /**
     * @param num integer to add to the stream
     */
    fun addNum(num: Int) {
        minHeap.offer(num)              // stage into the upper half
        maxHeap.offer(minHeap.poll())   // move its smallest into the lower half

        if (minHeap.size < maxHeap.size) {   // rebalance: upper half >= lower half in size
            minHeap.offer(maxHeap.poll())
        }
    }

    /**
     * @return the median of all numbers seen so far
     */
    fun findMedian(): Double {
        return if (minHeap.size > maxHeap.size) {
            minHeap.peek().toDouble()          // odd count -> the extra sits on the upper half
        } else {
            (minHeap.peek() + maxHeap.peek()) / 2.0   // even count -> average of the middles
        }
    }
}
```

```java
import java.util.*;

public class MedianFinder {
    private PriorityQueue<Integer> minHeap = new PriorityQueue<>();          // larger half
    private PriorityQueue<Integer> maxHeap =                                 // smaller half
        new PriorityQueue<>(Collections.reverseOrder());

    /**
     * @param num integer to add to the stream
     */
    public void addNum(int num) {
        minHeap.offer(num);                 // stage into the upper half
        maxHeap.offer(minHeap.poll());      // move its smallest into the lower half

        if (minHeap.size() < maxHeap.size()) {   // rebalance
            minHeap.offer(maxHeap.poll());
        }
    }

    /**
     * @return the median of all numbers seen so far
     */
    public double findMedian() {
        if (minHeap.size() > maxHeap.size()) {
            return minHeap.peek();               // odd count
        }

        return (minHeap.peek() + maxHeap.peek()) / 2.0;   // even count
    }
}
```

```cpp
#include <queue>
#include <vector>

class MedianFinder {
    std::priority_queue<int> maxHeap;                          // smaller half (largest on top)
    std::priority_queue<int, std::vector<int>, std::greater<int>> minHeap;  // larger half

public:
    /**
     * @param num integer to add to the stream
     */
    void addNum(int num) {
        minHeap.push(num);                  // stage into the upper half
        maxHeap.push(minHeap.top());        // move its smallest into the lower half
        minHeap.pop();

        if (minHeap.size() < maxHeap.size()) {   // rebalance
            minHeap.push(maxHeap.top());
            maxHeap.pop();
        }
    }

    /**
     * @return the median of all numbers seen so far
     */
    double findMedian() {
        if (minHeap.size() > maxHeap.size()) {
            return minHeap.top();                // odd count
        }

        return (minHeap.top() + maxHeap.top()) / 2.0;   // even count
    }
};
```

```python
import heapq

class MedianFinder:
    """@param num: integer to add to the stream"""

    def __init__(self):
        self.lower = []          # max-heap: negate values (largest lower on top)
        self.upper = []          # min-heap: smallest upper on top

    def add_num(self, num: int) -> None:
        heapq.heappush(self.upper, num)                    # stage into the upper half
        heapq.heappush(self.lower, -heapq.heappop(self.upper))   # its smallest -> lower half

        if len(self.upper) < len(self.lower):              # rebalance
            heapq.heappush(self.upper, -heapq.heappop(self.lower))

    def find_median(self) -> float:
        """@return: the median of all numbers seen so far"""
        if len(self.upper) > len(self.lower):
            return self.upper[0]                           # odd count

        return (-self.lower[0] + self.upper[0]) / 2.0      # even count -> average of middles
```

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

struct MedianFinder {
    lower: BinaryHeap<i32>,          // max-heap: largest lower element on top
    upper: BinaryHeap<Reverse<i32>>, // min-heap via Reverse: smallest upper on top
}

impl MedianFinder {
    fn new() -> Self {
        Self {
            lower: BinaryHeap::new(),
            upper: BinaryHeap::new(),
        }
    }

    /// @param num integer to add to the stream
    fn add_num(&mut self, num: i32) {
        self.upper.push(Reverse(num));
        if let Some(Reverse(smallest_upper)) = self.upper.pop() {
            self.lower.push(smallest_upper);
        }

        if self.upper.len() < self.lower.len() {
            if let Some(largest_lower) = self.lower.pop() {
                self.upper.push(Reverse(largest_lower));
            }
        }
    }

    /// @return the median of all numbers seen so far
    fn find_median(&self) -> f64 {
        let Some(&Reverse(upper_min)) = self.upper.peek() else {
            return 0.0;
        };
        if self.upper.len() > self.lower.len() {
            return upper_min as f64;
        }
        let lower_max = self.lower.peek().map_or(upper_min, |&v| v);
        (lower_max + upper_min) as f64 / 2.0
    }
}
```

> **Python note:** Because Python's `heapq` module implements only a min-heap, the lower half stores negated values (`-x` on push and `-heap[0]` on inspection). This mirrors the comparator inversion (`compareBy { -it }`) used in Kotlin.

## Dry run

**Input:** the example sequence (`min` denotes the upper half; `max` denotes the lower half).

```
addNum(1):
  min.offer(1) -> min=[1]; max.offer(min.poll()=1) -> max=[1], min=[]
  min.size(0) < max.size(1) -> rebalance: min.offer(max.poll()=1) -> min=[1], max=[]
  findMedian: min.size(1) > max.size(0) -> 1.0

addNum(2):
  min.offer(2) -> min=[1,2]; max.offer(min.poll()=1) -> max=[1], min=[2]
  sizes equal (1 == 1) -> no rebalance
  findMedian: (2 + 1) / 2 = 1.5

addNum(3):
  min.offer(3) -> min=[2,3]; max.offer(min.poll()=2) -> max=[2,1], min=[3]
  min.size(1) < max.size(2) -> rebalance: min.offer(max.poll()=2) -> min=[2,3], max=[1]
  findMedian: min.size(2) > max.size(1) -> min.peek() = 2
```

At completion, the lower half contains `{1}` (max-heap root `1`) and the upper half contains `{2, 3}` (min-heap root `2`). The two roots bound the partition directly.

## Complexity

Let $n$ be the total number of integers inserted into the stream so far.

**Time.** Each `addNum` performs a constant number of heap operations, and `findMedian` inspects at most two roots:

$$
T_{\text{add}}(n) = O(\log n), \qquad T_{\text{median}}(n) = O(1)
$$

In the algorithm, `addNum` executes at most three $O(\log n)$ heap sift operations (stage into `minHeap`, transfer to `maxHeap`, and rebalance if `minHeap.size < maxHeap.size`), while `findMedian` reads only the top element of one or both heaps.

**Space.** Every inserted integer is stored in exactly one of the two heaps:

$$
S(n) = O(n)
$$

No element is duplicated across `minHeap` and `maxHeap`, so combined memory grows linearly with stream length $n$.

## Variants and follow-ups

- **Sliding Window Median** ([7.3](sliding-window-median.md)): extends the two-heap design with *lazy deletion* to remove elements exiting a fixed-length window.
- **Finding MK Average** ([7.13](finding-mk-average.md)): generalizes the partition to three buckets (smallest $k$, middle $m - 2k$, largest $k$) to compute a trimmed window mean.
- **Median of Two Sorted Arrays** ([`src/main/kotlin/binarysearch/MedianOfTwoSortedArrays.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/MedianOfTwoSortedArrays.kt)): solves the static variant in $O(\log(\min(m, n)))$ time using binary search over the partition index.
- **Invariant proof for staging (`min -> max`):** Direct insertion into one heap based on size alone can violate the ordering invariant when the new value belongs in the opposite half. Routing every insertion through the upper min-heap and transferring its minimum to the lower max-heap guarantees that every element remaining in the upper heap is greater than or equal to every element in the lower heap, preserving the partition invariant structurally at the cost of one additional $O(\log n)$ operation.
