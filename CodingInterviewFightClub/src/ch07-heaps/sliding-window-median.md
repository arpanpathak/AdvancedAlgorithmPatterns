# 7.3 Sliding Window Median

> **Source:** [`src/main/kotlin/heap/SlidingWindowMedian.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/SlidingWindowMedian.kt)
> **Pattern:** dual heap + lazy deletion · **Core page**

## The Problem

Given an integer array `nums` of length $n$ and a window size `k`, consider every contiguous subarray (window) of length `k` as it slides from left to right by one index at a time, starting at `nums[0..k - 1]` and ending at `nums[n - k..n - 1]`. For each of the $n - k + 1$ windows, compute its **median** as a floating-point value: when `k` is odd, the median is the middle element of the sorted window; when `k` is even, the median is the arithmetic mean of the two middle elements of the sorted window. Return an array of all $n - k + 1$ medians in left-to-right window order (answers within $10^{-5}$ of the exact value are accepted).

- Constraints: $1 \le k \le n \le 10^5$; $-2^{31} \le \text{nums}[i] \le 2^{31} - 1$.

## Examples

**Example 1:**
```
Input:  nums = [1, 3, -1, -3, 5, 3, 6, 7], k = 3
Output: [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]
```
**Explanation:** Because `n = 8` and `k = 3` (odd), there are `8 - 3 + 1 = 6` windows, and each median is the 2nd element of the sorted 3-element window:
- `[1, 3, -1]` sorted is `[-1, 1, 3]` -> median `1.0`
- `[3, -1, -3]` sorted is `[-3, -1, 3]` -> median `-1.0`
- `[-1, -3, 5]` sorted is `[-3, -1, 5]` -> median `-1.0`
- `[-3, 5, 3]` sorted is `[-3, 3, 5]` -> median `3.0`
- `[5, 3, 6]` sorted is `[3, 5, 6]` -> median `5.0`
- `[3, 6, 7]` sorted is `[3, 6, 7]` -> median `6.0`

**Example 2:**
```
Input:  nums = [1, 4, 2, 3, 8, 2], k = 4
Output: [2.5, 3.5, 2.5]
```
**Explanation:** Because `k = 4` is even, each of the `6 - 4 + 1 = 3` windows averages its two middle elements after sorting:
- `[1, 4, 2, 3]` sorted is `[1, 2, 3, 4]` -> `(2 + 3) / 2.0 = 2.5`
- `[4, 2, 3, 8]` sorted is `[2, 3, 4, 8]` -> `(3 + 4) / 2.0 = 3.5`
- `[2, 3, 8, 2]` sorted is `[2, 2, 3, 8]` -> `(2 + 3) / 2.0 = 2.5`

<figure>
<img src="../figures/ch07_sliding_window_median.svg" alt="Sliding Window Median diagram"/>
</figure>

## Intuition: Maintaining a Dynamic Partition Under Arbitrary Deletions

Consider `nums = [1, 3, -1, -3, 5, 3]` with window size `k = 3`. On the first window `[1, 3, -1]`, the dual-heap split from [7.2](find-median-from-data-stream.md) places `[-1, 1]` in the lower max-heap (root `1`) and `[3]` in the upper min-heap (root `3`), yielding median `1.0`. When the window slides one step right to `[3, -1, -3]`, `-3` enters and `1` departs. If `1` has been pushed down inside one of the heaps rather than sitting at the root, a binary heap cannot delete it in $O(\log k)$ time. Instead of digging through the heap to remove `1` immediately, the algorithm writes an IOU note `deadCount[1] = 1` and leaves `1` buried until it naturally rises to a heap root, at which point `prune()` discards it in $O(\log k)$ time.

More formally, let $n$ be the length of `nums` and $k$ be the window size. Each of the $n - k + 1$ window slides inserts one incoming element `nums[i]` and expires one departing element `nums[i - k]`. Copying and sorting every window costs $O((n - k + 1) k \log k)$ time, while calling `PriorityQueue.remove(x)` directly scans the backing array linearly in $O(k)$ time per step, degrading to $O(n \cdot k)$ when $k = \Theta(n)$.

**Lazy deletion** resolves this structural limitation by decoupling logical membership from physical eviction. Recording the departed value in an auxiliary frequency map `deadCount[x] += 1` keeps eviction $O(1)$ at the moment an element leaves the window, while a `prune()` loop cleans up expired entries only when they reach the root of `maxHeap` or `minHeap`.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Logical-balance and root-pruning invariant:** Let $|\text{lower}\sb{{\text{live}}}|$ and $|\text{upper}\sb{{\text{live}}}|$ denote the counts of non-expired elements in the lower max-heap and upper min-heap. Maintain $|\text{lower}\sb{{\text{live}}}| - |\text{upper}\sb{{\text{live}}}| \in \{0, 1\}$, and call `prune()` on both heaps before reading their roots. Physically, `prune()` pops any stale root whose entry in `deadCount` is positive so that `maxHeap.peek()` and `minHeap.peek()` always expose live window values, and because every element enters once and is popped at most once, total pruning work across all $n$ elements stays bounded by $O(n \log k)$.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two subtle bugs frequently corrupt sliding-window median implementations: (1) storing expired values in a `Set` instead of a multiplicity map (`Map<T, Int>`) erroneously discards live duplicate copies of a value when one copy departs; and (2) computing `(maxHeap.peek() + minHeap.peek()) / 2.0` in 32-bit integer arithmetic overflows when `nums[i]` reaches $\pm 2^{31} - 1$. Always store multiplicity counts in `deadCount` and promote both roots to `Double` (or 64-bit `Long`/`i64`) before averaging.

</div>

Tracing the lazy-deletion state on `nums = [1, 3, -1, -3, 5, 3]` with `k = 3` shows how expired values (marked with `*`) remain inert until they surface at a root:

| Window | In / Out | `maxHeap` (lower) | `minHeap` (upper) | `deadCount` | Root Pruning | Median |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| `[1, 3, -1]` | `+1, +3, -1` | `[1, -1]` | `[3]` | `{}` | None | `1.0` |
| `[3, -1, -3]` | `+-3 / -1` | `[-1, -3]` | `[3, 1*]` | `{1: 1}` | `1*` buried in `minHeap` | `-1.0` |
| `[-1, -3, 5]` | `+5 / -3` | `[-1, -3]` | `[5]` | `{}` | Prune `1*`, `3*` from `minHeap` | `-1.0` |
| `[-3, 5, 3]` | `+3 / --1` | `[3, -3]` | `[5]` | `{}` | Prune `-1*` from `maxHeap` | `3.0` |

<figure>
<img src="../figures/ch07_sliding_window_median_trace.svg" alt="Sliding Window Median Dual-Heap Lazy Deletion Trace"/>
</figure>

Each slide executes five deterministic steps: insert the incoming element, mark the outgoing element in `deadCount`, adjust the logical balance between the two halves, prune any logically deleted roots from both heaps, and read the median from the live roots.

## Approach 1: Sorting Each Window (Baseline)

Copying each of the $n - k + 1$ windows, sorting its $k$ elements, and reading the middle index requires $O((n - k + 1) \cdot k \log k)$ time. While correct, this baseline exceeds time limits when $k$ approaches $10^5$.

## Approach 2: Dual Heaps With Direct Removal (Repository Baseline)

```kotlin
import java.util.*

class SlidingWindowMedian {
    private val minHeap = PriorityQueue<Double>()                  // larger half (smallest on top)
    private val maxHeap = PriorityQueue<Double>(compareBy { -it }) // smaller half (largest on top)
    private val delayedRemoval = TreeMap<Double, Int>()            // lazy-deletion counter (see below)

    private fun balanceHeaps() {
        if (maxHeap.size > minHeap.size + 1) {                     // keep sizes within 1
            minHeap.add(maxHeap.poll())
        } else if (minHeap.size > maxHeap.size) {
            maxHeap.add(minHeap.poll())
        }
    }

    private fun add(num: Int) {
        if (maxHeap.isEmpty() || num <= maxHeap.peek()) {          // route to the right half
            maxHeap.add(num.toDouble())
        } else {
            minHeap.add(num.toDouble())
        }
        balanceHeaps()
    }

    private fun remove(num: Int) {
        if (num <= maxHeap.peek()) {                               // which half holds it?
            maxHeap.remove(num.toDouble())                         // O(k) linear scan
        } else {
            minHeap.remove(num.toDouble())
        }
        balanceHeaps()
    }

    private fun getMedian(): Double {
        return if (maxHeap.size == minHeap.size) {
            (maxHeap.peek() + minHeap.peek()) / 2.0
        } else {
            maxHeap.peek()                                         // odd window -> max-heap root
        }
    }

    /**
     * @param nums the input array
     * @param k    sliding window size
     * @return     the median of every window of size k
     */
    fun medianSlidingWindow(nums: IntArray, k: Int): DoubleArray {
        val result = DoubleArray(nums.size - k + 1)

        for (i in nums.indices) {
            add(nums[i])                                           // 1. new element enters
            if (i >= k) remove(nums[i - k])                        // 2. old element leaves
            if (i >= k - 1) result[i - k + 1] = getMedian()        // 3. window full -> record
        }
        return result
    }
}
```

> **Complexity note on the repository baseline:** Because `PriorityQueue.remove(x)` performs a linear scan in $O(k)$ time, direct removal runs in $O(n \cdot k)$ worst-case time, which is unsuitable for $k = 10^5$. The `delayedRemoval` `TreeMap` field declared in the class above corresponds to the **lazy deletion** counter implemented in Approach 3 to achieve $O(n \log k)$ time.

## Approach 3: Dual Heaps With Lazy Deletion (Optimal $O(n \log k)$)

```kotlin
class SlidingWindowMedianLazy {
    private val minHeap = PriorityQueue<Double>()
    private val maxHeap = PriorityQueue<Double>(compareBy { -it })
    private val deadCount = TreeMap<Double, Int>()          // value -> dead multiplicity

    private fun balance() {
        if (maxHeap.size > minHeap.size + 1) minHeap.add(maxHeap.poll())
        if (minHeap.size > maxHeap.size) maxHeap.add(minHeap.poll())
    }

    private fun prune() {                                   // flush dead roots from both heaps
        while (true) {
            val root = maxHeap.peek() ?: return
            val c = deadCount.getOrDefault(root, 0)
            if (c == 0) break
            maxHeap.poll(); if (c == 1) deadCount.remove(root) else deadCount[root] = c - 1
        }
        while (true) {
            val root = minHeap.peek() ?: return
            val c = deadCount.getOrDefault(root, 0)
            if (c == 0) break
            minHeap.poll(); if (c == 1) deadCount.remove(root) else deadCount[root] = c - 1
        }
    }

    /**
     * @param nums the input array
     * @param k    sliding window size
     * @return     the median of every window of size k
     */
    fun medianSlidingWindow(nums: IntArray, k: Int): DoubleArray {
        val result = DoubleArray(nums.size - k + 1)

        for (i in nums.indices) {
            // 1. add and route
            if (maxHeap.isEmpty() || nums[i].toDouble() <= maxHeap.peek()) {
                maxHeap.add(nums[i].toDouble())
            } else {
                minHeap.add(nums[i].toDouble())
            }
            balance()

            // 2. mark the leaving element dead (never remove eagerly)
            if (i >= k) {
                val old = nums[i - k].toDouble()
                deadCount[old] = deadCount.getOrDefault(old, 0) + 1
            }

            // 3. flush dead roots, then rebalance (pruning shifts sizes!)
            prune()
            balance()

            // 4. record the median once the window is full
            if (i >= k - 1) {
                result[i - k + 1] = if (maxHeap.size == minHeap.size)
                    (maxHeap.peek() + minHeap.peek()) / 2.0
                else maxHeap.peek()
            }
        }
        return result
    }
}
```

```java
import java.util.*;

public class SlidingWindowMedianLazy {
    private PriorityQueue<Double> minHeap = new PriorityQueue<>();   // larger half
    private PriorityQueue<Double> maxHeap = new PriorityQueue<>(Collections.reverseOrder());
    private TreeMap<Double, Integer> dead = new TreeMap<>();         // lazy-deletion counter

    private void balance() {
        if (maxHeap.size() > minHeap.size() + 1) minHeap.offer(maxHeap.poll());
        if (minHeap.size() > maxHeap.size()) maxHeap.offer(minHeap.poll());
    }

    private void prune() {
        while (!maxHeap.isEmpty() && dead.getOrDefault(maxHeap.peek(), 0) > 0) {
            double x = maxHeap.poll();
            int c = dead.get(x);
            if (c == 1) dead.remove(x); else dead.put(x, c - 1);
        }

        while (!minHeap.isEmpty() && dead.getOrDefault(minHeap.peek(), 0) > 0) {
            double x = minHeap.poll();
            int c = dead.get(x);
            if (c == 1) dead.remove(x); else dead.put(x, c - 1);
        }
    }

    /**
     * @param nums the input array
     * @param k    sliding window size
     * @return     the median of every window of size k
     */
    public double[] medianSlidingWindow(int[] nums, int k) {
        double[] result = new double[nums.length - k + 1];

        for (int i = 0; i < nums.length; i++) {
            if (maxHeap.isEmpty() || nums[i] <= maxHeap.peek()) maxHeap.offer((double) nums[i]);
            else minHeap.offer((double) nums[i]);
            balance();

            if (i >= k) dead.merge((double) nums[i - k], 1, Integer::sum);  // mark dead

            prune();
            balance();                                        // pruning shifts sizes!

            if (i >= k - 1) {
                result[i - k + 1] = maxHeap.size() == minHeap.size()
                    ? (maxHeap.peek() + minHeap.peek()) / 2.0
                    : maxHeap.peek();
            }
        }

        return result;
    }
}
```

```cpp
#include <functional>
#include <queue>
#include <unordered_map>
#include <vector>

class SlidingWindowMedianLazy {
    std::priority_queue<double> maxHeap;                    // smaller half (largest on top)
    std::priority_queue<double, std::vector<double>, std::greater<double>> minHeap;
    std::unordered_map<double, int> dead;                   // lazy-deletion counter

    void balance() {
        if (maxHeap.size() > minHeap.size() + 1) { minHeap.push(maxHeap.top()); maxHeap.pop(); }
        if (minHeap.size() > maxHeap.size()) { maxHeap.push(minHeap.top()); minHeap.pop(); }
    }

    void prune() {
        while (!maxHeap.empty() && dead[maxHeap.top()] > 0) { dead[maxHeap.top()]--; maxHeap.pop(); }
        while (!minHeap.empty() && dead[minHeap.top()] > 0) { dead[minHeap.top()]--; minHeap.pop(); }
    }

public:
    /**
     * @param nums the input array
     * @param k    sliding window size
     * @return     the median of every window of size k
     */
    std::vector<double> medianSlidingWindow(std::vector<int>& nums, int k) {
        std::vector<double> result(nums.size() - k + 1);

        for (int i = 0; i < (int)nums.size(); i++) {
            if (maxHeap.empty() || nums[i] <= maxHeap.top()) maxHeap.push(nums[i]);
            else minHeap.push(nums[i]);
            balance();

            if (i >= k) dead[nums[i - k]]++;                 // mark dead

            prune();
            balance();                                       // pruning shifts sizes!

            if (i >= k - 1) {
                result[i - k + 1] = maxHeap.size() == minHeap.size()
                    ? (maxHeap.top() + minHeap.top()) / 2.0
                    : maxHeap.top();
            }
        }

        return result;
    }
};
```

```python
import heapq

def median_sliding_window(nums: list[int], k: int) -> list[float]:
    """
    @param nums: the input array
    @param k:    sliding window size
    @return:     the median of every window of size k
    """
    lower = []          # max-heap (negated values)
    upper = []          # min-heap
    dead = {}           # value -> dead multiplicity

    def prune() -> None:
        while lower and -lower[0] in dead and dead[-lower[0]] > 0:
            x = -heapq.heappop(lower)
            dead[x] -= 1
            if dead[x] == 0:
                del dead[x]
        while upper and upper[0] in dead and dead[upper[0]] > 0:
            x = heapq.heappop(upper)
            dead[x] -= 1
            if dead[x] == 0:
                del dead[x]

    def balance() -> None:
        if len(lower) > len(upper) + 1:
            heapq.heappush(upper, -heapq.heappop(lower))
        if len(upper) > len(lower):
            heapq.heappush(lower, -heapq.heappop(upper))

    result = []

    for i, num in enumerate(nums):
        if not lower or num <= -lower[0]:
            heapq.heappush(lower, -num)
        else:
            heapq.heappush(upper, num)
        balance()

        if i >= k:                                   # mark the leaving element dead
            old = nums[i - k]
            dead[old] = dead.get(old, 0) + 1

        prune()
        balance()                                    # pruning shifts sizes!

        if i >= k - 1:
            result.append(-lower[0] if len(lower) > len(upper)
                          else (-lower[0] + upper[0]) / 2.0)

    return result
```

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    /// @param nums the input array
    /// @param k    sliding window size
    /// @return     the median of every window of size k
    pub fn median_sliding_window(nums: Vec<i32>, k: i32) -> Vec<f64> {
        let mut lower: BinaryHeap<i64> = BinaryHeap::new();        // smaller half
        let mut upper: BinaryHeap<Reverse<i64>> = BinaryHeap::new();
        let mut dead: HashMap<i64, i32> = HashMap::new();          // lazy-deletion counter
        let k = k as usize;

        fn prune(lower: &mut BinaryHeap<i64>, upper: &mut BinaryHeap<Reverse<i64>>, dead: &mut HashMap<i64, i32>) {
            while let Some(&x) = lower.peek() {
                let e = dead.entry(x).or_insert(0);
                if *e == 0 { break; }
                *e -= 1; lower.pop();
            }

            while let Some(&Reverse(x)) = upper.peek() {
                let e = dead.entry(x).or_insert(0);
                if *e == 0 { break; }
                *e -= 1; upper.pop();
            }
        }

        fn balance(lower: &mut BinaryHeap<i64>, upper: &mut BinaryHeap<Reverse<i64>>) {
            if lower.len() > upper.len() + 1 { upper.push(Reverse(lower.pop().unwrap())); }
            if upper.len() > lower.len() { lower.push(upper.pop().unwrap().0); }
        }

        let mut result = Vec::new();

        for (i, &num) in nums.iter().enumerate() {
            let x = num as i64;
            if lower.is_empty() || x <= *lower.peek().unwrap() { lower.push(x); }
            else { upper.push(Reverse(x)); }
            balance(&mut lower, &mut upper);

            if i >= k {                                            // mark dead
                *dead.entry(nums[i - k] as i64).or_insert(0) += 1;
            }

            prune(&mut lower, &mut upper, &mut dead);
            balance(&mut lower, &mut upper);                       // pruning shifts sizes!

            if i >= k - 1 {
                result.push(if lower.len() > upper.len() {
                    *lower.peek().unwrap() as f64
                } else {
                    (*lower.peek().unwrap() + upper.peek().unwrap().0) as f64 / 2.0
                });
            }
        }

        result
    }
}
```

> **Source:** [`src/main/kotlin/tree/SlidingWindowMedianTreeSet.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/SlidingWindowMedianTreeSet.kt)
> **Pattern:** Balanced BST variant (index-ordered `TreeSet` pair vs. lazy-deletion heaps)

### Approach 4: Dual Balanced Trees Ordered by Value and Index

An alternative $O(n \log k)$ design replaces the two binary heaps with **two balanced binary search trees (`TreeSet`) ordered lexicographically by `(value, index)`**. Unlike binary heaps, balanced search trees support exact $O(\log k)$ deletion of arbitrary elements without lazy-deletion bookkeeping.

### Implementation

```kotlin
class SlidingWindowMedianTreeSet {
    // Index-based comparison to handle duplicates:
    // two entries with equal values are ordered by their array index
    private val lower = TreeSet<Int> { a, b ->
        if (nums[a] != nums[b]) nums[a].compareTo(nums[b])
        else a.compareTo(b)
    }

    private val upper = TreeSet<Int> { a, b ->
        if (nums[a] != nums[b]) nums[a].compareTo(nums[b])
        else a.compareTo(b)
    }

    private lateinit var nums: IntArray
    private val removalQueue = ArrayDeque<Int>()

    fun medianSlidingWindow(nums: IntArray, k: Int): DoubleArray {
        this.nums = nums
        val result = DoubleArray(nums.size - k + 1)

        nums.indices.forEach { i ->
            // ... the standard two-multiset slide:
            // add nums[i] (balanced into lower/upper), evict the leaving index,
            // rebalance, then read the median from lower.last()/upper.first()
        }
        return result
    }
}
```

Storing array indices rather than raw values in both `TreeSet` instances resolves duplicate collisions structurally. Because the comparator compares `nums[a]` against `nums[b]` and breaks ties by index `a.compareTo(b)`, two occurrences of the same value at distinct indices remain distinct tree entries. Consequently, `remove(leavingIndex)` deletes the exact departing element in $O(\log k)$ time with no stale entries and no pruning pass, while `lower.last()` and `upper.first()` expose the median endpoints directly. The sole precondition is that `nums` remains immutable during the scan so that the comparator's ordering relation stays consistent.

### Comparison: Dual Heaps vs. Dual Balanced Trees

| Dimension | Dual Heaps + Lazy Deletion | Dual `TreeSet` (Value, Index) |
|---|---|---|
| Duplicate handling | Multiplicity map + prune + rebalance | Total order `(value, index)` comparator |
| Eviction | Mark logically dead, prune at roots | Exact `remove(index)` in $O(\log k)$ |
| Median query | `maxHeap.peek()` / `minHeap.peek()` | `lower.last()` / `upper.first()` |
| Auxiliary state | Deferred-deletion counter map | Two balanced trees + index tracking |
| Implementation footprint | Approximately 40 lines of bookkeeping | Approximately 20 lines + comparator |
| Operational caveat | Stale roots must be pruned before peek | Comparator closes over immutable `nums` |

When the target language provides a standard balanced tree (such as Java/Kotlin `TreeSet` or C++ `std::multiset`), the index-keyed comparator offers a concise and exact eviction mechanism. When the standard library provides only a binary heap (such as Python's `heapq`), the lazy-deletion dual-heap architecture remains the portable solution.

### TreeSet Dry Run

**Input:** `nums = [1,3,-1,-3,5,3,6,7]`, `k = 3`.

```
window [1,3,-1]: lower=[-1,1], upper=[3].  median = lower.last() = 1.  -> 1.0
window [3,-1,-3]: remove index 0 (1).  add -3.  lower=[-3,-1], upper=[3].  median = -1.  -> -1.0
window [-1,-3,5]: add 5 -> lower=[-3,-1], upper=[3,5].  median = -1.  -> -1.0
window [-3,5,3]: add 3 -> lower=[-3,3], upper=[5]... balanced -> median = 3.  -> 3.0
window [5,3,6]: median 5.  -> 5.0
window [3,6,7]: median 6.  -> 6.0

Output: [1.0,-1.0,-1.0,3.0,5.0,6.0] ✓
```

In the window `[-3, 5, 3]`, the `(value, index)` total order keeps duplicate values distinct so that eviction removes the exact departing index without ambiguity.

## Dry Run (Dual Heaps With Lazy Deletion)

**Input:** `nums = [1,3,-1,-3,5,3,6,7]`, `k = 3`. (`L` denotes the lower max-heap, `U` denotes the upper min-heap, and logically deleted values are shown in `{}`.)

```
i=0, add 1:  L empty -> L=[1].                              no removal, window not full
i=1, add 3:  3 <= L.root 1? no -> U=[3].  L=[1], U=[3]
i=2, add -1: -1 <= 1? yes -> L=[1,-1].
             median: L.size(2) > U.size(1) -> L.root = 1 ✓    window [1,3,-1]

i=3, add -3: -3 <= 1? yes -> L=[1,-1,-3]; balance: L too big -> move 1 to U.
             L=[-1,-3], U=[1,3].
             mark dead nums[0]=1 -> dead={1}
             prune: U.root 1 dead -> pop.  L=[-1,-3], U=[3]
             balance: sizes ok.
             median: L.size(2) > U.size(1) -> L.root = -1 ✓   window [3,-1,-3]

i=4, add 5:  5 <= -1? no -> U=[3,5].   L=[-1,-3], U=[3,5]
             mark dead nums[1]=3 -> dead={3}
             prune: U.root 3 dead -> pop.  L=[-1,-3], U=[5]
             median: L.size(2) > U.size(1) -> L.root = -1 ✓   window [-1,-3,5]

i=5, add 3:  3 <= -1? no -> U=[3,5].   L=[-1,-3], U=[3,5]
             mark dead nums[2]=-1 -> dead={-1}
             prune: L.root -1 dead -> pop.  L=[-3], U=[3,5]
             balance: U.size(2) > L.size(1) -> move 3 to L.  L=[-3,3], U=[5]
             median: L.size(2) > U.size(1) -> L.root = 3 ✓    window [-3,5,3]

i=6, add 6:  6 <= 3? no -> U=[5,6].   L=[-3,3], U=[5,6]
             mark dead nums[3]=-3 -> dead={-3}
             prune: L.root -3 dead -> pop.  L=[3], U=[5,6]
             balance: move 5 to L.  L=[3,5], U=[6]
             median: L.root = 5 ✓                              window [5,3,6]

i=7, add 7:  7 <= 5? no -> U=[6,7].   L=[3,5], U=[6,7]
             mark dead nums[4]=5 -> dead={5}
             prune: L.root 5 dead -> pop.  L=[3], U=[6,7]
             balance: move 6 to L.  L=[3,6], U=[7]
             median: L.root = 6 ✓                              window [3,6,7]

Output: [1, -1, -1, 3, 5, 6] ✓
```

Step `i = 5` illustrates why rebalancing after pruning is mandatory. Once the logically deleted value `-1` is popped from `L`, the effective heap sizes shift to `|L| = 1` and `|U| = 2`, violating the partition invariant $|L| \in \{|U|, |U| + 1\}$. The subsequent `balance()` transfers `3` from `U` to `L`, restoring the invariant before the median is read. Omitting this post-prune rebalance is a common implementation defect.

## Complexity

Let $n$ be the length of `nums` and $k$ be the sliding window size.

**Time.** Each of the $n$ input elements is inserted once, transferred at most a constant number of times, marked deleted once, and pruned at most once. Because each heap operation takes $O(\log k)$ time (or $O(\log n)$ in the worst case if stale entries accumulate before surfacing):

$$
T(n, k) = O(n \log k)
$$

In the algorithm, every stale entry popped inside `prune()` is paid for by its earlier insertion, amortizing all heap sifts to $O(\log k)$ per window slide. (The direct-removal baseline instead requires $O(n \cdot k)$ time due to linear scans in `PriorityQueue.remove`.)

**Space.** Both heaps store live and logically deleted entries simultaneously, and the counter map tracks pending deletions:

$$
S(n, k) = O(n)
$$

Physical memory is $O(n)$ rather than $O(k)$ because expired values can remain buried inside the heaps until later slides bring them to a root.

## Variants and Follow-Ups

**Finding MK Average** ([`src/main/kotlin/heap/FindingMKAverage.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/FindingMKAverage.kt)) generalizes this architecture to *three* balanced partitions (the smallest $k$ elements, the middle window, and the largest $k$ elements) governed by the same lazy-deletion discipline; the sliding median corresponds to the special case where the middle partition contains one or two elements. **Dual Balanced Heap** ([`src/main/kotlin/heap/DualBalancedHeap.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/DualBalancedHeap.kt)) encapsulates the same two-heap invariant as a reusable container.

By contrast, **Sliding Window Maximum** queries an extremum rather than a middle order statistic and therefore admits an $O(n)$ monotonic-deque solution. A frequent interview question asks why `balance()` is invoked after `prune()` rather than solely after insertion. Because pruning removes logically deleted roots and shrinks one half unpredictably, balancing only on insertion allows eviction to break the $\pm 1$ size invariant; the two balancing steps guard distinct state transitions (insertion and logical eviction).
