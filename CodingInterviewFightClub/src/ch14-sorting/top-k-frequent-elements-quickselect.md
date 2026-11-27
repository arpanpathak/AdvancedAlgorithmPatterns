# 14.7 Top K Frequent Elements (QuickSelect)

> **Source:** [`src/main/kotlin/quicksort/TopKFrequentElements.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/quicksort/TopKFrequentElements.kt)
> **Pattern:** quickselect on frequency · **Core page**

## The Problem

Given an integer array `nums` of length `n` and an integer `k`, return an array containing the `k` distinct elements with the highest occurrence counts (frequencies) in `nums`. Each selected distinct value appears once in the output, the returned elements may be in any order, and the set of top `k` frequent elements is guaranteed to be unique.

- Constraints: $1 \le n \le 10^5$; $1 \le k \le \text{number of distinct elements}$.

## Examples

```
Input:  nums = [1, 1, 1, 2, 2, 3], k = 2
Output: [1, 2]
Explanation: Counting occurrences yields the frequency map {1: 3, 2: 2, 3: 1}.
             The two highest frequencies are 3 (for value 1) and 2 (for value 2),
             so the top 2 most frequent elements are [1, 2] (in any order).
```

```
Input:  nums = [4, -1, 2, -1, 2, 3, -1], k = 2
Output: [-1, 2]
Explanation: Counting occurrences yields the frequency map {-1: 3, 2: 2, 4: 1, 3: 1}.
             Value -1 appears 3 times and value 2 appears 2 times, while 4 and 3 each
             appear once. The top 2 most frequent elements are [-1, 2] (in any order).
```

<figure>
<img src="../figures/ch14_top_k_frequent_elements_quickselect.svg" alt="Top K Frequent Elements (QuickSelect) diagram"/>
</figure>

## Intuition: Randomized Quickselect Keyed by Frequency

Consider `nums = [1, 1, 1, 2, 2, 3]` with `k = 2`. Tallying occurrences collapses the six input entries into three unique candidates with frequencies `{1: 3, 2: 2, 3: 1}`. Because the problem accepts the top `2` values in any order, partitioning `[1, 2, 3]` around pivot `2` (frequency `2`) places `1` (frequency `3`) and `2` (frequency `2`) into the first two slots `[0..1]`, isolating the answer without ever sorting the prefix or the discarded tail.

Formally, let $n$ be the length of `nums`, let $u \le n$ be the number of distinct values, and let `freq[val]` denote the occurrence count of `val`. Sorting all $u$ distinct values by frequency requires $O(u \log u)$ time, and maintaining a size-$k$ min-heap (as in [7.1](../ch07-heaps/top-k-frequent-elements.md)) requires $O(n \log k)$ time. Both perform unnecessary relative ordering work inside the top-$k$ set.

Two structural steps achieve $O(n)$ expected time:
1. **Deduplicate into a frequency-keyed array:** Tally occurrences in a hash map `freq`, then extract the $u \le n$ unique keys into `uniqueNums`. Each distinct value now occupies exactly one slot, keyed indirectly by `freq[val]`.
2. **Descending Lomuto quickselect to target index `k - 1`:** Apply the randomized partition from [14.2](kth-largest-element.md) over `[start..end]` with the comparison reversed to `freq[val] >= pivotFreq`. Every partition places elements with frequency $\ge \text{pivotFreq}$ to the left of `partitionIndex` and strictly lower-frequency elements to the right. When `partitionIndex > k - 1`, `end` shrinks to `partitionIndex - 1` (pruning all lower-frequency keys); when `partitionIndex < k - 1`, `start` advances to `partitionIndex + 1`; once `partitionIndex == k - 1` (or `start == end`), the prefix `uniqueNums[0..k)` contains exactly the $k$ highest-frequency keys.

<div class="callout keyidea">
<span class="label">Key idea</span>

Counting frequencies takes $O(n)$ time and reduces the problem to selecting the $k$ largest keys from an array of $u \le n$ unique integers. Randomized one-sided partitioning on `freq[key]` isolates the top-$k$ prefix in $O(u)$ expected time without sorting or maintaining a priority queue.

</div>

For `nums = [1, 1, 1, 2, 2, 3]` (`freq = {1: 3, 2: 2, 3: 1}`, `unique = [1, 2, 3]`) and `k = 2` (`target = k - 1 = 1`):

| Iteration | Active Range `[start, end]` | Pivot (Freq) | Array After Descending Partition | `partitionIndex` | Action vs. `k - 1 = 1` |
|-----------|-----------------------------|--------------|----------------------------------|------------------|------------------------|
| `1` | `[0, 2]` | `3` (`freq = 1`) | `[1(3), 2(2), 3(1)]` | `2` | `2 > 1` -> `end = 1` |
| `2` | `[0, 1]` | `2` (`freq = 2`) | `[1(3), 2(2), 3(1)]` | `1` | `1 == 1` -> break, return `[1, 2]` |

<div class="callout warn">
<span class="label">Partition direction and deduplication</span>

Partitioning the raw input array instead of the deduplicated key array breaks the index-`k` boundary because repeated copies of the most frequent element consume multiple prefix slots. Additionally, targeting `k - 1` requires **descending** frequency partitioning (`>= pivot`); an ascending partition (`<= pivot`) would instead require targeting `u - k` and returning the suffix `unique[u - k..u)`.

</div>

**Trade-off against heaps and bucket sort.** A min-heap guarantees $O(n \log k)$ worst-case time, and frequency bucket sort achieves deterministic $O(n)$ time using $n + 1$ buckets. Randomized quickselect attains $O(n)$ expected time in place over `uniqueNums`, trading a $O(u^2)$ worst case under adversarial pivot luck for minimal auxiliary structure.

## Approach 1: Bounded Min-Heap of Size $k$ (See [7.1](../ch07-heaps/top-k-frequent-elements.md))

Maintaining a min-heap of size $k$ over `(value, frequency)` pairs achieves a guaranteed $O(n \log k)$ running time and $O(k)$ auxiliary heap space.

## Approach 2: Randomized Quickselect on Unique Frequencies (Repository Version, Optimal Expected Time)

```kotlin
import kotlin.random.Random

class TopKFrequentElements {
    private val map = HashMap<Int, Int>()

    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements (any order)
     */
    fun topKFrequent(nums: IntArray, k: Int): IntArray {
        nums.forEach { map[it] = map.getOrPut(it) { 0 } + 1 }      // count frequencies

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
        return uniqueNums.copyOfRange(0, k)                         // the k most frequent
    }

    // Randomized partition keyed by FREQUENCY (descending)
    private fun partition(nums: IntArray, start: Int, end: Int): Int {
        val randomIndex = Random.nextInt(start, end + 1)
        swap(nums, randomIndex, end)                                // random pivot to the end
        val pivot = map[nums[end]] ?: 0

        var partitionIndex = start
        for (i in start until end) {
            if ((map[nums[i]] ?: 0) >= pivot) {                     // high frequency first
                swap(nums, i, partitionIndex++)
            }
        }
        swap(nums, partitionIndex, end)
        return partitionIndex
    }

    private fun swap(nums: IntArray, i: Int, j: Int) {
        nums[i] = nums[j].also { nums[i] = it }
    }
}
```

```java
import java.util.*;

public class TopKFrequentElements {
    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements (any order)
     */
    public int[] topKFrequent(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();

        for (int x : nums) freq.merge(x, 1, Integer::sum);          // count frequencies

        int[] unique = new int[freq.size()];
        int idx = 0;

        for (int key : freq.keySet()) unique[idx++] = key;

        int start = 0, end = unique.length - 1;

        while (start < end) {
            int pivotIndex = partition(unique, start, end, freq);
            if (pivotIndex < k - 1) start = pivotIndex + 1;
            else if (pivotIndex > k - 1) end = pivotIndex - 1;
            else break;
        }

        return Arrays.copyOf(unique, k);                            // the k most frequent
    }

    private int partition(int[] nums, int start, int end, Map<Integer, Integer> freq) {
        int pivotIdx = start + new Random().nextInt(end - start + 1);
        swap(nums, pivotIdx, end);                                  // random pivot to the end
        int pivot = freq.get(nums[end]);

        int i = start;

        for (int j = start; j < end; j++) {
            if (freq.get(nums[j]) >= pivot) swap(nums, i++, j);     // high frequency first
        }
        swap(nums, i, end);
        return i;
    }

    private void swap(int[] a, int i, int j) {
        int t = a[i]; a[i] = a[j]; a[j] = t;
    }
}
```

```cpp
#include <cstdlib>
#include <unordered_map>
#include <vector>

class TopKFrequentElements {
    int partition(std::vector<int>& nums, int start, int end,
                  std::unordered_map<int, int>& freq) {
        int pivotIdx = start + std::rand() % (end - start + 1);     // random pivot
        std::swap(nums[pivotIdx], nums[end]);
        int pivot = freq[nums[end]];

        int i = start;

        for (int j = start; j < end; j++) {
            if (freq[nums[j]] >= pivot) std::swap(nums[i++], nums[j]);  // high frequency first
        }
        std::swap(nums[i], nums[end]);
        return i;
    }

public:
    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements (any order)
     */
    std::vector<int> topKFrequent(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;

        for (int x : nums) freq[x]++;                                // count frequencies

        std::vector<int> unique;

        for (auto& [v, _] : freq) unique.push_back(v);

        int start = 0, end = unique.size() - 1;

        while (start < end) {
            int pivotIndex = partition(unique, start, end, freq);
            if (pivotIndex < k - 1) start = pivotIndex + 1;
            else if (pivotIndex > k - 1) end = pivotIndex - 1;
            else break;
        }

        return std::vector<int>(unique.begin(), unique.begin() + k);  // the k most frequent
    }
};
```

```python
import random

def top_k_frequent(nums: list[int], k: int) -> list[int]:
    """
    @param nums: input array
    @param k:    how many top-frequency elements to return
    @return:     the k most frequent elements (any order)
    """
    from collections import Counter

    freq = Counter(nums)                             # count frequencies
    unique = list(freq.keys())

    def partition(start: int, end: int) -> int:
        pivot_idx = random.randint(start, end)       # random pivot
        unique[pivot_idx], unique[end] = unique[end], unique[pivot_idx]
        pivot = freq[unique[end]]

        i = start

        for j in range(start, end):
            if freq[unique[j]] >= pivot:             # high frequency first
                unique[i], unique[j] = unique[j], unique[i]
                i += 1
        unique[i], unique[end] = unique[end], unique[i]
        return i

    start, end = 0, len(unique) - 1

    while start < end:
        pivot_index = partition(start, end)
        if pivot_index < k - 1:
            start = pivot_index + 1
        elif pivot_index > k - 1:
            end = pivot_index - 1
        else:
            break

    return unique[:k]
```

```rust
use rand::Rng;
use std::collections::HashMap;

impl Solution {
    /// @param nums input array
    /// @param k    how many top-frequency elements to return
    /// @return     the k most frequent elements (any order)
    pub fn top_k_frequent(nums: Vec<i32>, k: i32) -> Vec<i32> {
        let mut freq: HashMap<i32, i32> = HashMap::new();

        for x in nums { *freq.entry(x).or_insert(0) += 1; }        // count frequencies

        let mut unique: Vec<i32> = freq.keys().map(|&k| k).collect();

        fn partition(unique: &mut Vec<i32>, start: usize, end: usize,
                     freq: &HashMap<i32, i32>) -> usize {
            let pivot_idx = start + rand::thread_rng().gen_range(0..end - start + 1);
            unique.swap(pivot_idx, end);
            let pivot = freq[&unique[end]];

            let mut i = start;

            for j in start..end {
                if freq[&unique[j]] >= pivot {        // high frequency first
                    unique.swap(i, j);
                    i += 1;
                }
            }
            unique.swap(i, end);
            i
        }

        let k = k as usize;
        let (mut start, mut end) = (0, unique.len() - 1);

        while start < end {
            let pivot_index = partition(&mut unique, start, end, &freq);
            if pivot_index < k - 1 { start = pivot_index + 1; }
            else if pivot_index > k - 1 { end = pivot_index - 1; }
            else { break; }
        }
        unique.truncate(k);                            // the k most frequent
        unique
    }
}
```

## Dry Run

**Input:** `nums = [1,1,1,2,2,3]`, `k = 2`.

```
freq = {1:3, 2:2, 3:1}.  unique = [1,2,3].  target = k-1 = 1.

partition(0,2): random pivot, say 2 (value 3, freq 1):
  partition by freq >= 1: 1(3), 2(2), then pivot.  -> [1,2,3], pivotIndex=2.
  pivotIndex 2 > target 1 -> end = 1.
partition(0,1): subarray [1,2]; random pivot, say 1 (value 2, freq 2):
  freq[1]=3 >= 2 -> swap into left.  -> [1,2,3], pivotIndex=1.
  pivotIndex == target 1 -> break.

return unique[0..2) = [1,2] ✓
```

During the second partition over `[1, 2]`, the pivot lands directly at index $k - 1 = 1$, terminating the loop. Because the `>=` comparison partitions frequencies in descending order, the prefix `unique[0..k)` contains the two highest-frequency elements.

## Complexity

**Time.** Frequency counting takes $O(n)$, and randomized quickselect over $u \le n$ distinct values takes $O(u)$ expected time ($O(u^2)$ worst case):

$$
T(n) = O(n) \text{ average}, \quad O(n^2) \text{ worst}
$$

**Space.** Frequency hash map and distinct-keys array:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Heap formulation** ([7.1](../ch07-heaps/top-k-frequent-elements.md)): Guarantees $O(n \log k)$ worst-case time using a bounded min-heap.
- **Bucket-sort formulation:** Because every element's frequency lies in $[1, n]$, grouping distinct values into $n + 1$ frequency buckets and scanning downward from $n$ achieves deterministic $O(n)$ time with no randomization and no quadratic worst case.
- **Kth Largest Element** ([14.2](kth-largest-element.md)): Applies the same randomized quickselect loop directly to raw element values without a frequency map.
- **Follow-up question:** *Why partition over unique values rather than the raw input array?* Quickselect places individual array entries on either side of the pivot. Deduplicating via the frequency map ensures each distinct integer appears once in the partitioned array, ordered by its frequency; partitioning the raw array would repeatedly process duplicate copies of the same value and break the index-$k$ boundary condition.
