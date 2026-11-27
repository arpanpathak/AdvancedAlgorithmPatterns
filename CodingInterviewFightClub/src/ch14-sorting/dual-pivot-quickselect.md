# Dual-Pivot Quickselect (Top $K$ Frequent Elements)

> **Source:** [`src/main/kotlin/quicksort/DualPivotQuickSelect.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/quicksort/DualPivotQuickSelect.kt)
> **Pattern:** randomized three-way dual-pivot selection · **Core page**

## The Problem

Given an integer array `nums` and an integer `k`, return the `k` **most frequent** elements in any order. More generally, given an array `arr` of $m$ distinct items, a comparator ordering them, and a target rank `targetIndex = k - 1`, partition `arr` in place so that the top `k` items occupy indices `0..k - 1` in expected $O(m)$ time using Yaroslavskiy's **dual-pivot** partitioning scheme.

- Constraints: $1 \le |\text{nums}| \le 10^5$; $-10^4 \le \text{nums}[i] \le 10^4$; $1 \le k \le m$ where $m$ is the number of distinct elements in `nums`; the answer is unique.

## Examples

```
Input:  nums = [1, 1, 1, 2, 2, 3], k = 2
Output: [1, 2]
Explanation: Frequencies are {1: 3, 2: 2, 3: 1}.
             Partitioning unique elements [1, 2, 3] by descending frequency
             places the top 2 elements at indices [0, 1].
```

```
Input:  nums = [4, 4, 4, 4, 1, 1, 2, 2, 2, 3], k = 2
Output: [4, 2]
Explanation: Frequencies are {4: 4, 2: 3, 1: 2, 3: 1}.
             The two most frequent values are 4 and 2.
```

<figure>
<img src="../figures/ch14_dual_pivot_quickselect.svg" alt="Dual-Pivot Quickselect diagram"/>
</figure>

## Intuition: Three-Way Partitioning with Two Pivots

Trace `uniqueElements = [3, 1, 2, 4, 5]` with descending frequency keys `[1, 2, 3, 4, 5]` and `k = 2` (`targetIndex = 1`). Suppose random selection picks pivots `4` (key 4) and `2` (key 2). Under descending frequency order (`compareByDescending`), `4` precedes `2`, so `leftPivot = 4` is placed at `left = 0` and `rightPivot = 2` at `right = 4`. Scanning `current` from `1` to `largerBoundary = 3` classifies each element into one of three regions:

- **Region I (strictly before `leftPivot`):** elements with frequency $> 4$, placed left of `smallerBoundary` (`5` with frequency 5).
- **Region II (between `leftPivot` and `rightPivot`):** elements with frequency in $[2, 4]$, left in the middle (`3` with frequency 3).
- **Region III (strictly after `rightPivot`):** elements with frequency $< 2$, swapped to the right of `largerBoundary` (`1` with frequency 1).

Swapping `leftPivot` into `smallerBoundary - 1` and `rightPivot` into `largerBoundary + 1` yields `[5, 4, 3, 2, 1]` with `pivot1 = 1` and `pivot2 = 3`. Because `targetIndex = 1` equals `pivot1`, the top `k = 2` elements (`[5, 4]`) already occupy indices `0..1` and selection terminates.

### Why the Baseline Fails

Let $n = |\text{nums}|$ and $m \le n$ be the number of unique values. Sorting all $m$ unique elements by frequency costs $O(m \log m)$ time, and maintaining a size-$k$ min-heap costs $O(m \log k)$ time. Classical single-pivot quickselect achieves $O(m)$ expected time by discarding one side per partition, whereas **dual-pivot quickselect** splits the active range into three regions per pass, reducing the expected subproblem size from $\frac{1}{2}$ (or $\frac{3}{4}$ worst-branch) down to $\frac{1}{3}$ on average and improving CPU cache locality.

### The Structural Invariant

Let `arr[left..right]` be the active subarray and let $\prec$ denote the comparator order (`a < b` when `comparator.compare(a, b) < 0`). After placing the two random pivots at `arr[left]` and `arr[right]` with `arr[left] <= arr[right]`, set `leftPivot = arr[left]`, `rightPivot = arr[right]`, `smallerBoundary = left + 1`, `largerBoundary = right - 1`, and `current = left + 1`. Before every iteration of `while (current <= largerBoundary)`, the following four-region loop invariant holds:

1. `arr[left + 1 .. smallerBoundary - 1]` contains only elements strictly $\prec \text{leftPivot}$.
2. `arr[smallerBoundary .. current - 1]` contains only elements $x$ with $\text{leftPivot} \preceq x \preceq \text{rightPivot}$.
3. `arr[current .. largerBoundary]` is the unclassified region.
4. `arr[largerBoundary + 1 .. right - 1]` contains only elements strictly $\succ \text{rightPivot}$.

When `current > largerBoundary`, the unclassified region is empty. Swapping `arr[left]` with `arr[smallerBoundary - 1]` and `arr[right]` with `arr[largerBoundary + 1]` places the two pivots at their exact final sorted indices `pivot1 = smallerBoundary - 1` and `pivot2 = largerBoundary + 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Two random pivots split the active subarray into three independent regions in a single linear scan. Only the single region containing `targetIndex` requires further partitioning, shrinking the active interval to an expected $1/3$ of its length per iteration and converging in $O(m)$ expected time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

When `arr[current]` is swapped into `largerBoundary`, `current` must **not** be incremented because the element arriving from `arr[largerBoundary]` has not been inspected yet. Additionally, if `pivot1 < targetIndex < pivot2` (the target lies strictly inside the middle region), returning early without narrowing `[left, right]` to `[pivot1 + 1, pivot2 - 1]` leaves the middle region unpartitioned around `targetIndex`. The Kotlin reference returns on `else`, which suffices when `targetIndex` equals `pivot1` or `pivot2` (or all middle elements tie in frequency); the Java, C++, Python, and Rust implementations narrow into `[pivot1 + 1, pivot2 - 1]` whenever `pivot1 < targetIndex < pivot2` for full generality.

</div>

### Intermediate State Progression (`keys = [4, 5, 1, 3, 2]`, `leftPivot = 4`, `rightPivot = 2`, descending order)

| Step | `current` | `arr[current]` | Action | `smallerBoundary` | `largerBoundary` | Array State |
|------|-----------|----------------|--------|-------------------|------------------|-------------|
| init | `1` | `5` | pivots `4` (idx 0), `2` (idx 4) | `1` | `3` | `[4, 5, 1, 3, 2]` |
| 1 | `1` | `5` | `5 > 4` (before `leftPivot`): swap(1,1), `cur++`, `sb++` | `2` | `3` | `[4, 5, 1, 3, 2]` |
| 2 | `2` | `1` | `1 < 2` (after `rightPivot`): swap(2,3), `lb--` | `2` | `2` | `[4, 5, 3, 1, 2]` |
| 3 | `2` | `3` | `2 <= 3 <= 4`: `cur++` | `2` | `2` | `[4, 5, 3, 1, 2]` |
| end | `3` | - | swap pivots `(0, 1)` and `(4, 3)` | `pivot1=1` | `pivot2=3` | `[5, 4, 3, 2, 1]` |

## Approach 1: Frequency Map + Min-Heap of Size $k$ ($O(n + m \log k)$)

Build the frequency map in $O(n)$ time, then push each unique `(element, count)` pair into a min-heap capped at size $k$. Whenever the heap exceeds size $k$, pop the minimum-frequency element. This guarantees $O(n + m \log k)$ worst-case time and $O(m)$ space, without randomization, at the cost of the $\log k$ factor.

## Approach 2: Randomized Dual-Pivot Quickselect (Optimal Expected Time)

```kotlin
import kotlin.random.Random

fun topKFrequentDualPivot(nums: IntArray, k: Int): IntArray {
    val frequencyMap = nums.asIterable().groupingBy { it }.eachCount()
    val uniqueElements = frequencyMap.keys.toIntArray()

    // Descending order means top k elements are at indices 0..k-1
    quickSelectDual(uniqueElements, k - 1, compareByDescending { frequencyMap[it] })

    return uniqueElements.copyOfRange(0, k)
}

private fun quickSelectDual(arr: IntArray, targetIndex: Int, comparator: Comparator<Int>) {
    var left = 0
    var right = arr.size - 1

    while (left < right) {
        val (pivot1, pivot2) = partitionDual(arr, left, right, comparator)

        when {
            targetIndex < pivot1 -> right = pivot1 - 1
            targetIndex > pivot2 -> left = pivot2 + 1
            else -> return
        }
    }
}

private fun partitionDual(arr: IntArray, left: Int, right: Int, comparator: Comparator<Int>): Pair<Int, Int> {
    // Randomized pivot selection
    val r1 = Random.nextInt(left, right + 1)
    var r2 = Random.nextInt(left, right + 1)
    while (r1 == r2 && left != right) r2 = Random.nextInt(left, right + 1)

    arr.swap(r1, left)
    arr.swap(r2, right)

    if (comparator.compare(arr[left], arr[right]) > 0) {
        arr.swap(left, right)
    }

    val leftPivot = arr[left]
    val rightPivot = arr[right]

    var smallerBoundary = left + 1
    var largerBoundary = right - 1
    var current = left + 1



    while (current <= largerBoundary) {
        when {
            comparator.compare(arr[current], leftPivot) < 0 -> {
                arr.swap(current++, smallerBoundary++)
            }
            comparator.compare(arr[current], rightPivot) > 0 -> {
                arr.swap(current, largerBoundary--)
            }
            else -> current++
        }
    }

    // Final pivot placement
    arr.swap(left, smallerBoundary - 1)
    arr.swap(right, largerBoundary + 1)

    return Pair(smallerBoundary - 1, largerBoundary + 1)
}

private fun IntArray.swap(i: Int, j: Int) {
    val temp = this[i]
    this[i] = this[j]
    this[j] = temp
}
```

```java
import java.util.*;
import java.util.concurrent.ThreadLocalRandom;

public class DualPivotQuickSelect {
    public int[] topKFrequent(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();

        for (int num : nums) {
            freq.merge(num, 1, Integer::sum);
        }

        int[] unique = new int[freq.size()];
        int idx = 0;

        for (int key : freq.keySet()) {
            unique[idx++] = key;
        }

        Comparator<Integer> descByFreq = (a, b) -> Integer.compare(freq.get(b), freq.get(a));
        quickSelectDual(unique, k - 1, descByFreq);

        return Arrays.copyOfRange(unique, 0, k);
    }

    private void quickSelectDual(int[] arr, int targetIndex, Comparator<Integer> cmp) {
        int left = 0;
        int right = arr.length - 1;

        while (left < right) {
            int[] pivots = partitionDual(arr, left, right, cmp);
            int p1 = pivots[0];
            int p2 = pivots[1];

            if (targetIndex < p1) {
                right = p1 - 1;
            } else if (targetIndex > p2) {
                left = p2 + 1;
            } else if (targetIndex == p1 || targetIndex == p2) {
                return;
            } else {
                left = p1 + 1;
                right = p2 - 1;
            }
        }
    }

    private int[] partitionDual(int[] arr, int left, int right, Comparator<Integer> cmp) {
        ThreadLocalRandom rng = ThreadLocalRandom.current();
        int r1 = rng.nextInt(left, right + 1);
        int r2 = rng.nextInt(left, right + 1);

        while (r1 == r2 && left != right) {
            r2 = rng.nextInt(left, right + 1);
        }

        swap(arr, r1, left);
        if (r2 == left) r2 = r1;
        swap(arr, r2, right);

        if (cmp.compare(arr[left], arr[right]) > 0) {
            swap(arr, left, right);
        }

        int leftPivot = arr[left];
        int rightPivot = arr[right];
        int smallerBoundary = left + 1;
        int largerBoundary = right - 1;
        int current = left + 1;

        while (current <= largerBoundary) {
            if (cmp.compare(arr[current], leftPivot) < 0) {
                swap(arr, current++, smallerBoundary++);
            } else if (cmp.compare(arr[current], rightPivot) > 0) {
                swap(arr, current, largerBoundary--);
            } else {
                current++;
            }
        }

        swap(arr, left, smallerBoundary - 1);
        swap(arr, right, largerBoundary + 1);
        return new int[]{smallerBoundary - 1, largerBoundary + 1};
    }

    private void swap(int[] arr, int i, int j) {
        int tmp = arr[i];
        arr[i] = arr[j];
        arr[j] = tmp;
    }
}
```

```cpp
#include <algorithm>
#include <random>
#include <unordered_map>
#include <utility>
#include <vector>

class DualPivotQuickSelect {
public:
    std::vector<int> topKFrequent(const std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;

        for (int num : nums) {
            freq[num]++;
        }

        std::vector<int> unique;
        unique.reserve(freq.size());

        for (const auto& [val, _] : freq) {
            unique.push_back(val);
        }

        auto cmp = [&](int a, int b) -> int {
            if (freq[a] > freq[b]) return -1;
            if (freq[a] < freq[b]) return 1;
            return 0;
        };

        std::mt19937 rng(42);
        quickSelectDual(unique, k - 1, cmp, rng);
        unique.resize(static_cast<size_t>(k));
        return unique;
    }

private:
    template <typename Compare>
    void quickSelectDual(std::vector<int>& arr, int targetIndex, Compare cmp, std::mt19937& rng) {
        int left = 0;
        int right = static_cast<int>(arr.size()) - 1;

        while (left < right) {
            auto [p1, p2] = partitionDual(arr, left, right, cmp, rng);
            if (targetIndex < p1) {
                right = p1 - 1;
            } else if (targetIndex > p2) {
                left = p2 + 1;
            } else if (targetIndex == p1 || targetIndex == p2) {
                return;
            } else {
                left = p1 + 1;
                right = p2 - 1;
            }
        }
    }

    template <typename Compare>
    std::pair<int, int> partitionDual(
        std::vector<int>& arr, int left, int right, Compare cmp, std::mt19937& rng
    ) {
        std::uniform_int_distribution<int> dist(left, right);
        int r1 = dist(rng);
        int r2 = dist(rng);

        while (r1 == r2 && left != right) {
            r2 = dist(rng);
        }

        std::swap(arr[r1], arr[left]);
        if (r2 == left) r2 = r1;
        std::swap(arr[r2], arr[right]);

        if (cmp(arr[left], arr[right]) > 0) {
            std::swap(arr[left], arr[right]);
        }

        int leftPivot = arr[left];
        int rightPivot = arr[right];
        int smallerBoundary = left + 1;
        int largerBoundary = right - 1;
        int current = left + 1;

        while (current <= largerBoundary) {
            if (cmp(arr[current], leftPivot) < 0) {
                std::swap(arr[current++], arr[smallerBoundary++]);
            } else if (cmp(arr[current], rightPivot) > 0) {
                std::swap(arr[current], arr[largerBoundary--]);
            } else {
                current++;
            }
        }

        std::swap(arr[left], arr[smallerBoundary - 1]);
        std::swap(arr[right], arr[largerBoundary + 1]);
        return {smallerBoundary - 1, largerBoundary + 1};
    }
};
```

```python
from collections import Counter
import random

class DualPivotQuickSelect:
    def top_k_frequent(self, nums: list[int], k: int) -> list[int]:
        freq = Counter(nums)
        unique = list(freq.keys())

        def cmp(a: int, b: int) -> int:
            if freq[a] > freq[b]:
                return -1
            if freq[a] < freq[b]:
                return 1

            return 0

        self._quick_select_dual(unique, k - 1, cmp)
        return unique[:k]

    def _quick_select_dual(self, arr: list[int], target_index: int, cmp) -> None:
        left, right = 0, len(arr) - 1

        while left < right:
            p1, p2 = self._partition_dual(arr, left, right, cmp)
            if target_index < p1:
                right = p1 - 1
            elif target_index > p2:
                left = p2 + 1
            elif target_index == p1 or target_index == p2:
                return
            else:
                left = p1 + 1
                right = p2 - 1

    def _partition_dual(
        self, arr: list[int], left: int, right: int, cmp
    ) -> tuple[int, int]:
        r1 = random.randint(left, right)
        r2 = random.randint(left, right)

        while r1 == r2 and left != right:
            r2 = random.randint(left, right)

        arr[r1], arr[left] = arr[left], arr[r1]
        if r2 == left:
            r2 = r1
        arr[r2], arr[right] = arr[right], arr[r2]

        if cmp(arr[left], arr[right]) > 0:
            arr[left], arr[right] = arr[right], arr[left]

        left_pivot = arr[left]
        right_pivot = arr[right]
        smaller_boundary = left + 1
        larger_boundary = right - 1
        current = left + 1

        while current <= larger_boundary:
            if cmp(arr[current], left_pivot) < 0:
                arr[current], arr[smaller_boundary] = arr[smaller_boundary], arr[current]
                current += 1
                smaller_boundary += 1
            elif cmp(arr[current], right_pivot) > 0:
                arr[current], arr[larger_boundary] = arr[larger_boundary], arr[current]
                larger_boundary -= 1
            else:
                current += 1

        arr[left], arr[smaller_boundary - 1] = arr[smaller_boundary - 1], arr[left]
        arr[right], arr[larger_boundary + 1] = arr[larger_boundary + 1], arr[right]
        return smaller_boundary - 1, larger_boundary + 1
```

```rust
use std::collections::HashMap;

impl Solution {
    pub fn top_k_frequent(nums: Vec<i32>, k: i32) -> Vec<i32> {
        let mut freq: HashMap<i32, usize> = HashMap::new();

        for num in nums {
            *freq.entry(num).or_insert(0) += 1;
        }

        let mut unique: Vec<(i32, usize)> = freq.into_iter().collect();
        let k = k as usize;
        if k >= unique.len() {
            return unique.into_iter().map(|(val, _)| val).collect();
        }

        Self::quick_select_dual(&mut unique, k - 1);
        unique.into_iter().take(k).map(|(val, _)| val).collect()
    }

    fn quick_select_dual(arr: &mut [(i32, usize)], target_index: usize) {
        let mut left = 0usize;
        let mut right = arr.len().saturating_sub(1);
        let mut rng_state: u64 = 0x9E37_79B9_7F4A_7C15;

        while left < right {
            let (p1, p2) = Self::partition_dual(arr, left, right, &mut rng_state);

            if target_index < p1 {
                if p1 == 0 {
                    return;
                }
                right = p1 - 1;
            } else if target_index > p2 {
                left = p2 + 1;
            } else if target_index == p1 || target_index == p2 {
                return;
            } else {
                left = p1 + 1;
                right = p2 - 1;
            }
        }
    }

    fn next_rand(state: &mut u64, bound: usize) -> usize {
        *state ^= *state << 13;
        *state ^= *state >> 7;
        *state ^= *state << 17;
        (*state as usize) % bound
    }

    fn partition_dual(
        arr: &mut [(i32, usize)],
        left: usize,
        right: usize,
        rng_state: &mut u64,
    ) -> (usize, usize) {
        let span = right - left + 1;
        let r1 = left + Self::next_rand(rng_state, span);
        let mut r2 = left + Self::next_rand(rng_state, span);

        while r1 == r2 && left != right {
            r2 = left + Self::next_rand(rng_state, span);
        }

        arr.swap(r1, left);
        if r2 == left {
            r2 = r1;
        }
        arr.swap(r2, right);

        // Descending frequency order: higher frequency comes first
        if arr[left].1 < arr[right].1 {
            arr.swap(left, right);
        }

        let left_pivot_freq = arr[left].1;
        let right_pivot_freq = arr[right].1;

        let mut smaller_boundary = left + 1;
        let mut larger_boundary = right - 1;
        let mut current = left + 1;

        while current <= larger_boundary {
            if arr[current].1 > left_pivot_freq {
                arr.swap(current, smaller_boundary);
                current += 1;
                smaller_boundary += 1;
            } else if arr[current].1 < right_pivot_freq {
                arr.swap(current, larger_boundary);
                if larger_boundary == 0 {
                    break;
                }
                larger_boundary -= 1;
            } else {
                current += 1;
            }
        }

        let p1 = smaller_boundary - 1;
        let p2 = larger_boundary + 1;
        arr.swap(left, p1);
        arr.swap(right, p2);
        (p1, p2)
    }
}
```

## Dry Run

**Input:** `nums = [4, 4, 4, 4, 1, 1, 2, 2, 2, 3]`, `k = 2` (`targetIndex = 1`).

```
Frequencies: {4:4, 2:3, 1:2, 3:1}
unique = [4(4), 1(2), 2(3), 3(1)], left=0, right=3

Pick random pivots r1=2 (val 2, freq 3), r2=1 (val 1, freq 2).
Place at ends: arr = [2(3), 4(4), 3(1), 1(2)]   (leftPivot=2(3), rightPivot=1(2))
sb=1, lb=2, cur=1:
  cur=1: 4(4) has freq 4 > 3 -> swap(1,1), cur=2, sb=2  -> [2(3), 4(4), 3(1), 1(2)]
  cur=2: 3(1) has freq 1 < 2 -> swap(2,2), lb=1         -> cur > lb, stop!

Place pivots: swap(0, sb-1=1) and swap(3, lb+1=2):
  arr = [4(4), 2(3), 1(2), 3(1)], pivot1=1, pivot2=2

targetIndex (1) == pivot1 (1) -> return!
Top k=2 slice arr[0..1] = [4, 2]
```

## Complexity

Let $n = |\text{nums}|$ and $m \le n$ be the number of distinct elements in `nums`.

**Time.** Building the frequency map takes $O(n)$ expected time. Each dual-pivot partition scans the active range in linear time and shrinks it to an expected $1/3$ of its length (more precisely, $\mathbb{E}[T(m)] \le m + \frac{2}{3}\mathbb{E}[T(m)]$ even conservatively), giving a geometric series:

$$
\mathbb{E}[T(n, m)] = O(n + m) = O(n)
$$

In the pathological worst case (adversarial pivot luck), selection degrades to $O(m^2)$, though uniform randomization makes this event exponentially unlikely.

**Space.** Storing the frequency map and unique-element array uses $O(m)$ space, while the iterative `quickSelectDual` loop uses $O(1)$ stack frames:

$$
S(n, m) = O(m) \le O(n)
$$

## Variants and Follow-Ups

- **Bucket sort for Top $K$ Frequent Elements:** Because frequencies lie in $[1, n]$, indexing buckets by frequency achieves deterministic $O(n)$ worst-case time and $O(n)$ space without randomization.
- **Dual-Pivot Quicksort (Java `Arrays.sort`):** Recursing into all three partitions (`[left, p1 - 1]`, `[p1 + 1, p2 - 1]`, `[p2 + 1, right]`) turns this partitioner into Yaroslavskiy's Dual-Pivot Quicksort, the default primitive sorting algorithm in the JDK.
- **Deterministic linear selection (Median of Medians):** Guarantees $O(m)$ worst-case selection time by choosing pivots deterministically from groups of five, at the cost of a higher constant factor.
