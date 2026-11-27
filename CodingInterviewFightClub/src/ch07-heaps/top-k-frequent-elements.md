# 7.1 Top K Frequent Elements

> **Source:** [`src/main/kotlin/heap/TopKFrequentElements.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/TopKFrequentElements.kt)
> **Pattern:** min-heap of size k · **Core page**

## The Problem

Given an integer array `nums` of length $n$ and a positive integer `k`, return an array containing the `k` **most frequent** distinct elements in `nums`. The frequency of an element is the total number of times it appears in `nums`. The returned array must have length `k` and may list the elements in any order. The input guarantees that the set of top `k` frequent elements is unique (no frequency tie crosses the `k`-th boundary).

- Constraints: $1 \le n \le 10^5$; $-10^4 \le \text{nums}[i] \le 10^4$; $1 \le k \le u$, where $u$ is the number of distinct integers in `nums`.

## Examples

**Example 1:**
```
Input:  nums = [1, 1, 1, 2, 2, 3], k = 2
Output: [1, 2]
```
**Explanation:** Counting occurrences produces frequencies `1 -> 3`, `2 -> 2`, and `3 -> 1`. Ordering distinct values by descending frequency gives `1` (3 times), `2` (2 times), and `3` (1 time). The `k = 2` most frequent elements are `1` and `2` (either `[1, 2]` or `[2, 1]` is valid).

**Example 2:**
```
Input:  nums = [4, -1, 2, -1, 4, 4, 2, -1, -1], k = 2
Output: [-1, 4]
```
**Explanation:** Even with negative values and interleaved positions, counting occurrences yields `-1 -> 4`, `4 -> 3`, and `2 -> 2`. Selecting the `k = 2` highest-frequency elements excludes `2` and returns `[-1, 4]` (or `[4, -1]`).

<figure>
<img src="../figures/ch07_top_k_frequent_elements.svg" alt="Top K Frequent Elements diagram"/>
</figure>

## Intuition: Frequency Aggregation and Bounded Selection

Consider `nums = [1, 1, 1, 2, 2, 3]` with `k = 2`. Counting occurrences produces three pairs: `1` appears `3` times, `2` appears `2` times, and `3` appears `1` time. To keep only the `2` most frequent values without sorting all distinct keys, imagine a small podium with `k = 2` spots that always places the weakest resident at the exit door. Key `1` (frequency `3`) and key `2` (frequency `2`) take the two spots, with `2` at the door. When key `3` (frequency `1`) steps onto the podium, the podium overflows to `3` entries, so the lowest-frequency entry at the door (`3`) is evicted immediately, leaving `{1, 2}`.

More generally, let $n$ be the length of `nums` and $u$ be the number of unique values in `nums`. The problem decomposes into two independent computational phases: counting occurrences into a frequency map `freq[num]` in $O(n)$ time and selecting the top $k$ keys. A direct baseline sorts all $u$ unique keys in descending order of frequency in $O(u \log u)$ time. Sorting performs superfluous ordering work whenever $k \ll u$ because the relative order among the $u - k$ discarded keys (and even among the $k$ returned keys) is irrelevant.

Applying the bounded-heap selection pattern from [Pattern Primer](pattern-primer.md) reduces selection to $O(u \log k)$ time using a **min-heap of maximum capacity $k$**. Inverting the heap polarity is the decisive structural choice: whenever the heap size exceeds $k$, the algorithm must evict the candidate with the *smallest* frequency seen so far. A min-heap exposes that weakest candidate at its root for $O(\log k)$ eviction via `poll()`, leaving the $k$ highest-frequency keys intact once all $u$ unique elements have been scanned.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Bounded min-heap eviction invariant:** After processing the first $i \ge k$ unique keys (where $i$ counts distinct keys inspected so far), the min-heap contains the exact $k$ most frequent keys among those $i$ entries, and its root holds the $k$-th largest frequency seen so far. Physically, whenever `offer(num)` pushes the heap size to $k + 1$, `poll()` discards the root so that any key weaker than the current $k$-th best leaves immediately while a stronger key displaces the former root in $O(\log k)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two comparator mistakes frequently occur: (1) using a max-heap of size $k$ evicts the *most* frequent candidate instead of the least frequent; and (2) ordering the heap by raw key value rather than indirect frequency (`freqMap[a] - freqMap[b]`) selects the largest integers instead of the most frequent ones. In C++ and Rust, remember that `std::priority_queue` and `BinaryHeap` are max-heaps by default, so frequency ordering must be inverted (or wrapped in `Reverse`).

</div>

Tracing Phase 2 on `nums = [1, 1, 1, 2, 2, 3]`, `k = 2` (with `freqMap = {1: 3, 2: 2, 3: 1}`) shows how the min-heap bounds its size to $k = 2$:

| Step | Unique Key `(val, freq)` | Action | Heap Contents `(val:freq)` | Size $> k$? | Evicted Entry |
| :---: | :---: | :--- | :--- | :---: | :---: |
| 1 | `(1, 3)` | `offer(1)` | `[(1:3)]` | No | None |
| 2 | `(2, 2)` | `offer(2)` | `[(2:2), (1:3)]` | No | None |
| 3 | `(3, 1)` | `offer(3)`, then `poll()` | `[(2:2), (1:3)]` | Yes (`3 > 2`) | `(3:1)` |

After the final unique key is processed, the remaining heap contents `[2, 1]` are guaranteed to be the $k$ most frequent elements.

## Approach 1: Full Sorting Baseline

Constructing the frequency map and sorting all $u$ unique keys in descending order of frequency yields a direct baseline in $O(n + u \log u)$ time and $O(u)$ space. While straightforward to implement, this baseline sorts every distinct element even when only a small fraction $k \ll u$ is required.

## Approach 2: Min-Heap of Size k (Optimal Heap Solution)

```kotlin
import java.util.*

class TopKFrequentElements {
    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements
     */
    fun topKFrequent(nums: IntArray, k: Int): IntArray {
        val freqMap = mutableMapOf<Int, Int>()

        // Phase 1: count frequencies
        nums.forEach { freqMap[it] = freqMap.getOrPut(it) { 0 } + 1 }

        // Phase 2: min-heap that keeps the k largest frequencies
        //          (ordered by frequency, not by value)
        val minHeap = PriorityQueue<Int> { a, b -> freqMap[a]!! - freqMap[b]!! }

        for (num in freqMap.keys) {
            minHeap.offer(num)
            if (minHeap.size > k) {
                minHeap.poll()          // evict the least frequent
            }
        }

        return minHeap.toIntArray()
    }
}
```

```java
import java.util.*;

public class TopKFrequentElements {
    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements
     */
    public int[] topKFrequent(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();

        for (int num : nums) freq.merge(num, 1, Integer::sum);   // Phase 1: count

        PriorityQueue<Integer> minHeap = new PriorityQueue<>(
            (a, b) -> freq.get(a) - freq.get(b));                 // ordered by frequency

        for (int num : freq.keySet()) {                           // Phase 2: keep top k
            minHeap.offer(num);
            if (minHeap.size() > k) minHeap.poll();               // evict the least frequent
        }

        int[] result = new int[minHeap.size()];
        int i = 0;

        for (int num : minHeap) result[i++] = num;
        return result;
    }
}
```

```cpp
#include <queue>
#include <unordered_map>
#include <vector>

class TopKFrequentElements {
public:
    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements
     */
    std::vector<int> topKFrequent(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;

        for (int num : nums) freq[num]++;                        // Phase 1: count

        // min-heap of (frequency, value): ordered by frequency
        auto cmp = [&](int a, int b) { return freq[a] > freq[b]; };
        std::priority_queue<int, std::vector<int>, decltype(cmp)> minHeap(cmp);

        for (auto& [num, _] : freq) {                            // Phase 2: keep top k
            minHeap.push(num);
            if ((int)minHeap.size() > k) minHeap.pop();          // evict the least frequent
        }

        std::vector<int> result;

        while (!minHeap.empty()) { result.push_back(minHeap.top()); minHeap.pop(); }
        return result;
    }
};
```

```python
import heapq

def top_k_frequent(nums: list[int], k: int) -> list[int]:
    """
    @param nums: input array
    @param k:    how many top-frequency elements to return
    @return:     the k most frequent elements
    """
    freq = {}

    for num in nums:                       # Phase 1: count
        freq[num] = freq.get(num, 0) + 1

    # Phase 2: min-heap of size k, ordered by frequency
    min_heap = []

    for num, count in freq.items():
        heapq.heappush(min_heap, (count, num))
        if len(min_heap) > k:
            heapq.heappop(min_heap)        # evict the least frequent

    return [num for _, num in min_heap]
```

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

impl Solution {
    /// @param nums input array
    /// @param k    how many top-frequency elements to return
    /// @return     the k most frequent elements
    pub fn top_k_frequent(nums: Vec<i32>, k: i32) -> Vec<i32> {
        let mut freq: HashMap<i32, i32> = HashMap::new();

        for num in nums {                                  // Phase 1: count
            *freq.entry(num).or_insert(0) += 1;
        }

        // Phase 2: min-heap of size k.
        // BinaryHeap is a max-heap; Reverse makes (count, num) sort ascending.
        let mut heap: BinaryHeap<(Reverse<i32>, i32)> = BinaryHeap::new();

        for (num, count) in freq {
            heap.push((Reverse(count), num));
            if heap.len() > k as usize {
                heap.pop();                                // evict the least frequent
            }
        }
        heap.into_iter().map(|(_, num)| num).collect()
    }
}
```

> **Rust implementation note:** Because `std::collections::BinaryHeap` is a max-heap by default, wrapping the frequency in `Reverse` converts `(Reverse(count), num)` into a min-heap keyed on frequency. This corresponds directly to the sign-inversion idiom used with comparators in other languages throughout this chapter.

### Variant 1: Concise Frequency Counting (`heap/TopKFrequentElements.kt`)

The repository implementation of the [7.1](../ch07-heaps/top-k-frequent-elements.md) min-heap algorithm expresses frequency accumulation in a single statement:

```kotlin
class TopKFrequentElements {
    fun topKFrequent(nums: IntArray, k: Int): IntArray {
        val freqMap = mutableMapOf<Int, Int>()
        nums.forEach { freqMap[it] = freqMap.getOrPut(it) { 0 } + 1 }

        // Min-heap keeping the k most frequent
        val minHeap = PriorityQueue<Int> { a, b -> freqMap[a]!! - freqMap[b]!! }

        for (num in freqMap.keys) {
            minHeap.offer(num)
            if (minHeap.size > k) minHeap.poll()   // evict the least frequent
        }
        return minHeap.toIntArray()
    }
}
```

The expression `freqMap[it] = freqMap.getOrPut(it) { 0 } + 1` combines default initialization and increment into one map update (the same idiom used in `UniqueNumberOfOccurences.kt`). Pairing this frequency table with a min-heap ordered by frequency yields the canonical bounded-selection architecture of [7.1](../ch07-heaps/top-k-frequent-elements.md).

### Variant 2: Randomized Quickselect (`quicksort/TopKFrequentElements.kt`)

An alternative solution applies **randomized partitioning over the unique keys**, using the selection framework analyzed in [14.7](../ch14-sorting/top-k-frequent-elements-quickselect.md):

```kotlin
class TopKFrequentElements {
    private val map = HashMap<Int, Int>()

    fun topKFrequent(nums: IntArray, k: Int): IntArray {
        nums.forEach { map[it] = map.getOrPut(it) { 0 } + 1 }

        val uniqueNums = map.keys.toIntArray()
        var start = 0
        var end = uniqueNums.size - 1

        while (start < end) {
            val partitionIndex = partition(uniqueNums, start, end)
            when {
                partitionIndex < k - 1 -> start = partitionIndex + 1
                partitionIndex > k - 1 -> end = partitionIndex - 1
                else -> break
            }
        }
        return uniqueNums.copyOfRange(0, k)
    }

    // Randomized quick partition on FREQUENCY, not value...
    private fun partition(nums: IntArray, start: Int, end: Int): Int {
        val randomIndex = Random.nextInt(start, end + 1)
        // ...swap, partition by map[nums[i]] vs map[pivot]...
    }
}
```

After building the frequency map once, the partition routine compares keys strictly by their mapped frequencies (`map[nums[i]]`) rather than by their raw values. While the min-heap runs in deterministic $O(n + u \log k)$ time, randomized quickselect achieves $O(n)$ expected time (with $O(u^2)$ worst-case behavior), as compared in detail in [14.7](../ch14-sorting/top-k-frequent-elements-quickselect.md).

## Dry Run

**Input:** `nums = [1,1,1,2,2,3]`, `k = 2`.

```
Phase 1: freq = {1:3, 2:2, 3:1}
Phase 2: minHeap ordered by frequency (root = smallest freq):
  offer 1 -> heap [1]
  offer 2 -> heap [1,2]
  offer 3 -> heap [1,2,3]; size 3 > k=2 -> poll() removes 3 (freq 1, the least frequent)
Result: heap = {1, 2}  (frequencies 3 and 2 — the top 2) ✓
```

At the eviction step, element `3` has the minimum frequency ($1$) and therefore resides at the root of the min-heap, where `poll()` removes it. Had a max-heap been used instead, `poll()` would have evicted element `1` (the highest-frequency entry), corrupting the result.

## Complexity

Let $n$ be the number of elements in `nums`, $u \le n$ be the number of unique values, and $k \le u$ be the requested count of top frequencies.

**Time.** Counting requires one linear pass over the $n$ input elements. In the second phase, each of the $u$ unique keys undergoes at most one insertion and one removal on a heap bounded by size $k$:

$$
T(n, u, k) = O(n) + O(u \log k)
$$

In the algorithm, the $O(n)$ term is the single scan populating `freqMap`, and the $O(u \log k)$ term is the loop that pushes each unique key into `minHeap` and evicts the root whenever `minHeap.size > k`.

**Space.** Memory is dominated by the frequency map storing $u$ entries and the heap holding at most $k$ keys:

$$
S(n, u, k) = O(u + k)
$$

Because every heap entry also exists as a key in `freqMap`, the frequency map accounts for $O(u)$ space while the bounded heap adds at most $O(k)$ space.

## Variants and Follow-Ups

A **bucket sort** formulation eliminates the logarithmic factor altogether. Because every element frequency lies in the bounded integer range $[1, n]$, keys can be grouped into an array of $n + 1$ frequency buckets and collected by scanning downward from bucket $n$ until $k$ elements are gathered. This achieves deterministic $O(n)$ time and $O(n)$ space without a priority queue, answering the standard follow-up regarding whether $O(u \log k)$ can be improved.

A **QuickSelect** formulation partitions the array of $u$ unique keys by frequency and recurses only into the partition containing index $k - 1$. This runs in $O(u)$ expected time and $O(u^2)$ worst-case time, trading deterministic worst-case guarantees for linear average performance.

The same bounded min-heap template generalizes directly to **K Closest Points to Origin** by replacing frequency with squared Euclidean distance in the comparator (as demonstrated across `FindKClosestElements.kt` and `quicksort/TopKFrequentElements.kt`). When asked in an interview why a heap is preferable to full sorting, the decisive factor is the regime where $k \ll u$ (for example, $k = 2$ with $u = 10^5$): full sorting pays $O(u \log u)$ to totally order all unique keys, whereas the bounded min-heap pays $O(u \log k)$ and avoids establishing relative order among evicted elements.
