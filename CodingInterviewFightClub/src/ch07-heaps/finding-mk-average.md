# 7.13 Finding MK Average

> **Source:** [`src/main/kotlin/heap/FindingMKAverage.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/FindingMKAverage.kt)
> **Pattern:** three-partition ordered structure + window deque · **Core page**

## The Problem

Design an `MKAverage` data structure for fixed integer parameters `m` and `k` (`2k < m`) over a stream of positive integers supporting two operations:

- `addElement(num)`: appends the integer `num` to the stream (duplicate values are preserved).
- `calculateMKAverage()`: if fewer than `m` elements have been added to the stream so far, returns `-1`; otherwise, takes the **most recent `m` elements**, removes the `k` smallest and `k` largest elements (counting multiplicity so duplicate values are removed one copy at a time), and returns the integer average of the remaining `m - 2k` elements rounded down toward zero (`floor(sum / (m - 2k))`).

- Constraints: $3 \le m \le 10^5$; $1 \le k \times 2 < m$; $1 \le \text{num} \le 10^5$; at most $10^5$ total calls to `addElement` and `calculateMKAverage`.

## Examples

**Example 1:**
```
Input:  ["MKAverage", "addElement", "addElement", "calculateMKAverage",
         "addElement", "calculateMKAverage", "addElement", "addElement", "calculateMKAverage"]
        [[3, 1], [3], [1], [], [10], [], [5], [5], []]
Output: [null, null, null, -1, null, 3, null, null, 5]
```
**Explanation:** With `m = 3` and `k = 1`, each query trims `1` smallest and `1` largest value from the last `3` elements and averages the remaining `3 - 2(1) = 1` element:
- After `3, 1`: only `2 < 3` elements exist, so `calculateMKAverage()` returns `-1`.
- After `10`: the last `3` elements are `[3, 1, 10]` (sorted `[1, 3, 10]`); trimming `1` and `10` leaves `[3]`, giving `3 / 1 = 3`.
- After `5, 5`: the last `3` elements are `[10, 5, 5]` (sorted `[5, 5, 10]`); trimming one copy of `5` and `10` leaves `[5]`, giving `5 / 1 = 5`.

**Example 2:**
```
Input:  ["MKAverage", "addElement", "addElement", "addElement", "addElement",
         "addElement", "calculateMKAverage", "addElement", "calculateMKAverage"]
        [[5, 1], [2], [10], [7], [4], [1], [], [20], []]
Output: [null, null, null, null, null, null, 4, null, 7]
```
**Explanation:** With `m = 5` and `k = 1`, the middle partition holds `5 - 2(1) = 3` elements:
- After `2, 10, 7, 4, 1`: sorting the window gives `[1, 2, 4, 7, 10]`; trimming `1` and `10` leaves `[2, 4, 7]` with sum `13`, so `calculateMKAverage()` returns `floor(13 / 3) = 4`.
- After `20`: the oldest element `2` expires from the 5-element window, leaving `[10, 7, 4, 1, 20]` (sorted `[1, 4, 7, 10, 20]`). Trimming `1` and `20` leaves `[4, 7, 10]` with sum `21`, returning `21 / 3 = 7`.

<figure>
<img src="../figures/ch07_finding_mk_average.svg" alt="Finding MK Average diagram"/>
</figure>

## Intuition: three ordered partitions maintained across a sliding window

Consider `MKAverage(m = 3, k = 1)` receiving `3, 1, 10` followed by `5`. Once the window of `m = 3` elements is full with `[3, 1, 10]`, picture sorting those three numbers into three trays: the `k = 1` smallest value goes in `low = {1}`, the `k = 1` largest goes in `high = {10}`, and the remaining `m - 2k = 1` value sits in `mid = {3}` with running sum `midSum = 3`. Answering `calculateMKAverage()` reads `midSum / 1 = 3` in $O(1)$ time. When `5` arrives, the window slides forward by evicting the oldest arrival `3` (from `mid`) and inserting `5` (into `mid`), updating `midSum` from `3` to `5` without re-sorting the window.

More formally, let $m$ be the sliding window size, $k$ be the number of elements trimmed from each extreme ($2k < m$), and $q$ be the total number of operations. Recomputing the trimmed average by copying and sorting the last $m$ elements on every `calculateMKAverage()` call costs $O(m \log m)$ per query, which degrades to $O(q \cdot m \log m)$ across $q = 10^5$ calls. A single binary heap also cannot maintain both the $k$-th smallest boundary and the $k$-th largest boundary simultaneously while supporting arbitrary removals from a sliding window.

Extending the two-partition architecture of [7.2](find-median-from-data-stream.md) and [7.3](sliding-window-median.md), the active window of $m$ elements is partitioned into three ordered multisets:

1. `low`: the $k$ smallest elements in the window;
2. `mid`: the middle $m - 2k$ elements, accompanied by an incrementally maintained 64-bit sum `midSum`;
3. `high`: the $k$ largest elements in the window.

A FIFO `deque` records arrival order so the expiring element `oldest` is retrieved in $O(1)$ time whenever the stream exceeds $m$ elements.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Three-partition order and cardinality invariant:** Once at least $m$ elements have arrived, maintain `|low| = k`, `|high| = k`, `|mid| = m - 2k`, and `max(low) <= min(mid) <= max(mid) <= min(high)`, with `midSum` equal to the exact sum of all elements in `mid`. Physically, whenever an insertion or window eviction shifts a tray size off target, the four rebalancing `while` loops move only extreme boundary keys (`firstKey()` or `lastKey()`) between adjacent trays and adjust `midSum` in $O(1)$ time, keeping `addElement` at $O(\log m)$ and `calculateMKAverage` at `midSum / (m - 2 * k)` in $O(1)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two invariants require strict care: (1) `midSum` must be stored in a 64-bit integer (`Long` / `long long` / `i64`) because up to $10^5$ values of magnitude $10^5$ sum to $10^{10}$, overflowing signed 32-bit arithmetic; and (2) every time an element enters or leaves `mid` (whether via direct insertion, window eviction, or rebalancing transfers to/from `low` and `high`), `midSum` must be updated in lockstep with `midSize`.

</div>

Tracing `MKAverage(m = 3, k = 1)` on `addElement(3), addElement(1), addElement(10), addElement(5), addElement(5)` shows how the three ordered partitions rebalance after each arrival and eviction:

| Operation | `deque` (Window) | Evicted | `low` ($k=1$) | `mid` ($m-2k=1$) | `high` ($k=1$) | `midSum` | `calculateMKAverage()` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `add(3)` | `[3]` | None | `{3}` | `{}` | `{}` | `0` | `-1` ($< 3$) |
| `add(1)` | `[3, 1]` | None | `{1}` | `{}` | `{3}` | `0` | `-1` ($< 3$) |
| `add(10)` | `[3, 1, 10]` | None | `{1}` | `{3}` | `{10}` | `3` | `3 / 1 = 3` |
| `add(5)` | `[1, 10, 5]` | `3` (from `mid`) | `{1}` | `{5}` | `{10}` | `5` | `5 / 1 = 5` |
| `add(5)` | `[10, 5, 5]` | `1` (from `low`) | `{5}` | `{5}` | `{10}` | `5` | `5 / 1 = 5` |

Using balanced ordered maps (`TreeMap` in Kotlin/Java, `std::map` in C++, `BTreeMap` in Rust, `SortedList` in Python) provides $O(\log m)$ insertion, exact arbitrary deletion, and $O(1)$ or $O(\log m)$ boundary access without the bookkeeping overhead of lazy deletion across four heaps.

## Approach 1: Sort the window on each query ($O(m \log m)$)

Copying and sorting the last $m$ elements on every `calculateMKAverage()` call is straightforward but requires $O(m \log m)$ time per query.

## Approach 2: Three balanced ordered partitions (optimal)

Balanced ordered maps (`TreeMap` in Kotlin/Java, `std::map` in C++, `BTreeMap` in Rust, `SortedList` in Python) support $O(\log m)$ insertion, arbitrary deletion, and minimum/maximum inspection, avoiding the bookkeeping complexity of lazy deletion across three heaps.

```kotlin
import java.util.*

class MKAverage(private val m: Int, private val k: Int) {
    private val deque = ArrayDeque<Int>()
    private val low = TreeMap<Int, Int>()    // k smallest
    private val mid = TreeMap<Int, Int>()    // middle m - 2k
    private val high = TreeMap<Int, Int>()   // k largest
    private var lowSize = 0
    private var midSize = 0
    private var highSize = 0
    private var midSum = 0L

    private fun add(map: TreeMap<Int, Int>, v: Int) {
        map[v] = (map[v] ?: 0) + 1
    }

    private fun remove(map: TreeMap<Int, Int>, v: Int) {
        val c = map[v]!!
        if (c == 1) map.remove(v) else map[v] = c - 1
    }

    /**
     * @param num element to add
     */
    fun addElement(num: Int) {
        deque.addLast(num)

        if (lowSize < k || num <= low.lastKey()) {
            add(low, num); lowSize++
        } else if (highSize < k || num >= high.firstKey()) {
            add(high, num); highSize++
        } else {
            add(mid, num); midSize++; midSum += num
        }

        if (deque.size > m) {
            val oldest = deque.removeFirst()
            when {
                low.containsKey(oldest) -> { remove(low, oldest); lowSize-- }
                high.containsKey(oldest) -> { remove(high, oldest); highSize-- }
                else -> { remove(mid, oldest); midSize--; midSum -= oldest }
            }
        }

        while (lowSize > k) {
            val x = low.lastKey(); remove(low, x); lowSize--
            add(mid, x); midSize++; midSum += x
        }
        while (highSize > k) {
            val x = high.firstKey(); remove(high, x); highSize--
            add(mid, x); midSize++; midSum += x
        }
        while (lowSize < k && midSize > 0) {
            val x = mid.firstKey(); remove(mid, x); midSize--; midSum -= x
            add(low, x); lowSize++
        }
        while (highSize < k && midSize > 0) {
            val x = mid.lastKey(); remove(mid, x); midSize--; midSum -= x
            add(high, x); highSize++
        }
    }

    /**
     * @return average of the middle m - 2k elements
     */
    fun calculateMKAverage(): Int {
        if (deque.size < m) return -1
        return (midSum / (m - 2 * k)).toInt()
    }
}
```

```java
import java.util.*;

public class MKAverage {
    private final int m, k;
    private final Deque<Integer> deque = new LinkedList<>();
    private final TreeMap<Integer, Integer> low = new TreeMap<>();    // k smallest
    private final TreeMap<Integer, Integer> high = new TreeMap<>();   // k largest
    private final TreeMap<Integer, Integer> mid = new TreeMap<>();    // the middle
    private int lowSize = 0, highSize = 0, midSize = 0;
    private long midSum = 0;

    public MKAverage(int m, int k) {
        this.m = m;
        this.k = k;
    }

    private void add(TreeMap<Integer, Integer> map, int v) {
        map.put(v, map.getOrDefault(v, 0) + 1);
    }

    private void remove(TreeMap<Integer, Integer> map, int v) {
        int c = map.get(v);
        if (c == 1) map.remove(v);
        else map.put(v, c - 1);
    }

    /**
     * @param num element to add
     */
    public void addElement(int num) {
        deque.add(num);

        // insert into the correct bucket
        if (lowSize < k || num <= low.lastKey()) {
            add(low, num); lowSize++;
            if (lowSize > k) { int x = low.lastKey(); remove(low, x); lowSize--; add(mid, x); midSize++; midSum += x; }
        } else if (highSize < k || num >= high.firstKey()) {
            add(high, num); highSize++;
            if (highSize > k) { int x = high.firstKey(); remove(high, x); highSize--; add(mid, x); midSize++; midSum += x; }
        } else {
            add(mid, num); midSize++; midSum += num;
        }

        // slide the window
        if (deque.size() > m) {
            int oldest = deque.poll();
            if (low.containsKey(oldest)) { remove(low, oldest); lowSize--; }
            else if (high.containsKey(oldest)) { remove(high, oldest); highSize--; }
            else { remove(mid, oldest); midSize--; midSum -= oldest; }
        }

        // rebalance buckets back to k / k / m-2k
        while (lowSize < k && !mid.isEmpty()) {
            int x = mid.firstKey(); remove(mid, x); midSize--; midSum -= x;
            add(low, x); lowSize++;
        }

        while (highSize < k && !mid.isEmpty()) {
            int x = mid.lastKey(); remove(mid, x); midSize--; midSum -= x;
            add(high, x); highSize++;
        }

        while (lowSize > k) {
            int x = low.lastKey(); remove(low, x); lowSize--;
            add(mid, x); midSize++; midSum += x;
        }

        while (highSize > k) {
            int x = high.firstKey(); remove(high, x); highSize--;
            add(mid, x); midSize++; midSum += x;
        }
    }

    /**
     * @return average of the middle m-2k elements
     */
    public int calculateMKAverage() {
        if (deque.size() < m) return -1;
        return (int) (midSum / (m - 2 * k));
    }
}
```

```cpp
#include <deque>
#include <map>

class MKAverage {
    int m, k;
    std::deque<int> window;
    std::map<int, int> low, mid, high;
    int lowSize = 0, midSize = 0, highSize = 0;
    long long midSum = 0;

    void add(std::map<int, int>& map, int v) { map[v]++; }

    void remove(std::map<int, int>& map, int v) {
        if (--map[v] == 0) map.erase(v);
    }

    void rebalance() {
        while (lowSize > k) {
            int x = low.rbegin()->first; remove(low, x); lowSize--;
            add(mid, x); midSize++; midSum += x;
        }

        while (highSize > k) {
            int x = high.begin()->first; remove(high, x); highSize--;
            add(mid, x); midSize++; midSum += x;
        }

        while (lowSize < k && !mid.empty()) {
            int x = mid.begin()->first; remove(mid, x); midSize--; midSum -= x;
            add(low, x); lowSize++;
        }

        while (highSize < k && !mid.empty()) {
            int x = mid.rbegin()->first; remove(mid, x); midSize--; midSum -= x;
            add(high, x); highSize++;
        }
    }

public:
    MKAverage(int m, int k) : m(m), k(k) {}

    /**
     * @param num element to add
     */
    void addElement(int num) {
        window.push_back(num);

        if (lowSize < k || num <= low.rbegin()->first) { add(low, num); lowSize++; }
        else if (highSize < k || num >= high.begin()->first) { add(high, num); highSize++; }
        else { add(mid, num); midSize++; midSum += num; }

        if ((int)window.size() > m) {
            int oldest = window.front(); window.pop_front();
            if (low.count(oldest)) { remove(low, oldest); lowSize--; }
            else if (high.count(oldest)) { remove(high, oldest); highSize--; }
            else { remove(mid, oldest); midSize--; midSum -= oldest; }
        }

        rebalance();
    }

    /**
     * @return average of the middle m-2k elements
     */
    int calculateMKAverage() {
        if ((int)window.size() < m) return -1;
        return (int)(midSum / (m - 2 * k));
    }
};
```

```python
from collections import deque
from sortedcontainers import SortedList   # balanced ordered list

class MKAverage:
    def __init__(self, m: int, k: int):
        self.m, self.k = m, k
        self.window = deque()
        self.low = SortedList()     # k smallest
        self.high = SortedList()    # k largest
        self.mid = SortedList()     # the middle
        self.mid_sum = 0

    def add_element(self, num: int) -> None:
        self.window.append(num)

        if len(self.low) < self.k or num <= self.low[-1]:
            self.low.add(num)
        elif len(self.high) < self.k or num >= self.high[0]:
            self.high.add(num)
        else:
            self.mid.add(num)
            self.mid_sum += num

        if len(self.window) > self.m:
            oldest = self.window.popleft()
            if oldest in self.low:
                self.low.remove(oldest)
            elif oldest in self.high:
                self.high.remove(oldest)
            else:
                self.mid.remove(oldest)
                self.mid_sum -= oldest

        self._rebalance()

    def _rebalance(self):
        while len(self.low) > self.k:
            x = self.low.pop(-1)
            self.mid.add(x)
            self.mid_sum += x
        while len(self.high) > self.k:
            x = self.high.pop(0)
            self.mid.add(x)
            self.mid_sum += x
        while len(self.low) < self.k and self.mid:
            x = self.mid.pop(0)
            self.mid_sum -= x
            self.low.add(x)
        while len(self.high) < self.k and self.mid:
            x = self.mid.pop(-1)
            self.mid_sum -= x
            self.high.add(x)

    def calculate_mk_average(self) -> int:
        if len(self.window) < self.m:
            return -1

        return self.mid_sum // (self.m - 2 * self.k)
```

```rust
use std::collections::{BTreeMap, VecDeque};

#[derive(Default)]
struct MultiSet {
    counts: BTreeMap<i32, usize>,
    len: usize,
    sum: i64,
}

impl MultiSet {
    fn insert(&mut self, v: i32) {
        *self.counts.entry(v).or_insert(0) += 1;
        self.len += 1;
        self.sum += v as i64;
    }

    fn remove(&mut self, v: i32) -> bool {
        let Some(c) = self.counts.get_mut(&v) else { return false; };
        *c -= 1;
        if *c == 0 {
            self.counts.remove(&v);
        }
        self.len -= 1;
        self.sum -= v as i64;
        true
    }

    fn pop_first(&mut self) -> Option<i32> {
        let &v = self.counts.keys().next()?;
        self.remove(v);
        Some(v)
    }

    fn pop_last(&mut self) -> Option<i32> {
        let &v = self.counts.keys().next_back()?;
        self.remove(v);
        Some(v)
    }
}

struct MKAverage {
    m: usize,
    k: usize,
    window: VecDeque<i32>,
    low: MultiSet,
    mid: MultiSet,
    high: MultiSet,
}

impl MKAverage {
    fn new(m: i32, k: i32) -> Self {
        Self {
            m: m as usize,
            k: k as usize,
            window: VecDeque::new(),
            low: MultiSet::default(),
            mid: MultiSet::default(),
            high: MultiSet::default(),
        }
    }

    fn add_element(&mut self, num: i32) {
        self.window.push_back(num);
        if self.low.len < self.k || self.low.counts.keys().next_back().is_some_and(|&max| num <= max) {
            self.low.insert(num);
        } else if self.high.len < self.k || self.high.counts.keys().next().is_some_and(|&min| num >= min) {
            self.high.insert(num);
        } else {
            self.mid.insert(num);
        }

        if self.window.len() > self.m {
            if let Some(oldest) = self.window.pop_front() {
                if !self.low.remove(oldest) && !self.high.remove(oldest) {
                    self.mid.remove(oldest);
                }
            }
        }

        while self.low.len > self.k {
            if let Some(x) = self.low.pop_last() { self.mid.insert(x); }
        }

        while self.high.len > self.k {
            if let Some(x) = self.high.pop_first() { self.mid.insert(x); }
        }

        while self.low.len < self.k && self.mid.len > 0 {
            if let Some(x) = self.mid.pop_first() { self.low.insert(x); }
        }

        while self.high.len < self.k && self.mid.len > 0 {
            if let Some(x) = self.mid.pop_last() { self.high.insert(x); }
        }
    }

    fn calculate_mk_average(&self) -> i32 {
        if self.window.len() < self.m {
            return -1;
        }
        (self.mid.sum / (self.m - 2 * self.k) as i64) as i32
    }
}
```

## Dry run

**Input:** `m = 3, k = 1`, sequence `add(3), add(1), add(10), add(5), add(5)`.

```
after 3, 1, 10: window = [3, 1, 10] -> low = {1}, mid = {3}, high = {10}, midSum = 3
add(5):         evict 3; window = [1, 10, 5] -> low = {1}, mid = {5}, high = {10}, midSum = 5
add(5):         evict 1; window = [10, 5, 5] -> low = {5}, mid = {5}, high = {10}, midSum = 5
calculate():    5 / (3 - 2) = 5
```

Maintaining the three-partition size invariant $(k, m - 2k, k)$ keeps every `calculateMKAverage()` call $O(1)$ by dividing `midSum` by $m - 2k$. Each window slide evicts one expired element and performs at most a constant number of boundary transfers across the three ordered maps.

## Complexity

Let $m$ be the sliding window size and $k$ be the number of smallest and largest elements excluded from each end.

**Time.** Each `addElement` performs a constant number of ordered-map insertions, deletions, and boundary transfers; `calculateMKAverage` runs in constant time:

$$
T_{\text{add}} = O(\log m), \qquad T_{\text{calc}} = O(1)
$$

In the algorithm, `addElement` performs one insertion, at most one eviction of `oldest`, and at most two boundary transfers across `low`, `mid`, and `high` (each $O(\log m)$), while `calculateMKAverage` divides the maintained scalar `midSum` by `m - 2 * k`.

**Space.** The deque and the three partitions store at most $m$ elements in total:

$$
S = O(m)
$$

Every active window element appears once in `deque` and once across `low`, `mid`, and `high`, bounding total memory linearly in $m$.

## Variants and follow-ups

- **Find Median From Data Stream** ([7.2](find-median-from-data-stream.md)): two-partition streaming ancestor.
- **Sliding Window Median** ([7.3](sliding-window-median.md)): two-partition sliding-window counterpart.
- **Why three partitions instead of two?** A median splits a collection into two halves, whereas a trimmed mean isolates two fixed-size tails ($k$ smallest and $k$ largest) from a central region whose running sum answers queries in $O(1)$ time.
