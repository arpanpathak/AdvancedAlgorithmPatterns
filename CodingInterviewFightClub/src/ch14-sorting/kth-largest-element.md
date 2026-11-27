# 14.2 Kth Largest Element In An Array

> **Source:** [`src/main/kotlin/quicksort/KThLargestElementInArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/quicksort/KThLargestElementInArray.kt)
> **Pattern:** randomized quickselect · **Core page**

## The Problem

Given an integer array `nums` of length `n` and a 1-indexed integer `k`, return the **$k$-th largest** element in sorted order. Duplicate values are counted individually toward rank rather than deduplicated, so the $k$-th largest element is the value that would occupy 0-based index `n - k` if `nums` were sorted in ascending order.

- Constraints: $1 \le k \le n \le 10^5$; values fit in 32-bit signed integers.

## Examples

```
Input:  nums = [3, 2, 1, 5, 6, 4], k = 2
Output: 5
Explanation: Sorting nums in ascending order gives [1, 2, 3, 4, 5, 6] (length n = 6).
             The 2nd largest element sits at 0-based index n - k = 6 - 2 = 4, which is 5.
```

```
Input:  nums = [3, 2, 3, 1, 2, 4, 5, 5, 6], k = 4
Output: 4
Explanation: Sorting nums in ascending order gives [1, 2, 2, 3, 3, 4, 5, 5, 6] (length n = 9).
             Duplicates count separately: the 1st largest is 6, the 2nd is 5, the 3rd is 5,
             and the 4th largest is 4 (at 0-based index n - k = 9 - 4 = 5).
```

<figure>
<img src="../figures/ch14_kth_largest_element.svg" alt="Kth Largest Element In An Array diagram"/>
</figure>

## Intuition: One-Sided Partitioning

Consider `nums = [3, 2, 1, 5, 6, 4]` with `k = 2`. In sorted ascending order `[1, 2, 3, 4, 5, 6]`, the 2nd largest element sits at 0-based index `4` (`6 - 2 = 4`). Suppose a single pass rearranges the array around pivot `5` so that every element $\le 5$ (`3, 2, 1, 4`) sits to its left and every element $> 5$ (`6`) sits to its right: `5` lands directly at index `4`. The answer is known immediately without ever sorting `[3, 2, 1, 4]` on the left.

Formally, let $n$ be the array length and $k$ be the 1-indexed rank from the largest element. Sorting the entire array requires $\Omega(n \log n)$ comparisons in the comparison model, yet finding the $k$-th largest element requires fixing only a **single rank** at 0-based index `target = n - k`, such that all elements to its left are $\le$ `nums[target]` and all elements to its right are $\ge$ `nums[target]`.

Quicksort's **Lomuto partition** achieves this rank placement over the active window `[left..right]` using two pointers: a write boundary `i` (marking the end of the $\le \text{pivot}$ region) and a scanner `j`. After swapping a uniformly random pivot into `nums[right]`, a single linear scan maintains three contiguous regions over `[left..right - 1]`:
- `[left..i - 1]`: elements $\le \text{pivot}$,
- `[i..j - 1]`: elements $> \text{pivot}$,
- `[j..right - 1]`: unexamined elements.

Swapping the pivot into index `i` at the end of the scan places the pivot at its **exact final sorted index** `pivotIndex = i`. Comparing `pivotIndex` against `target = n - k` immediately eliminates an entire side:
- If `pivotIndex == target`, `nums[pivotIndex]` is the answer.
- If `pivotIndex < target`, the left side `[left..pivotIndex]` is discarded and search continues in `[pivotIndex + 1, right]`.
- If `pivotIndex > target`, the right side `[pivotIndex..right]` is discarded and search continues in `[left, pivotIndex - 1]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Unlike quicksort, which recurses into both partitions and solves $T(n) = 2T(n/2) + O(n) = O(n \log n)$, quickselect recurses into **only one side**. With a uniformly random pivot, the expected subarray size shrinks by a constant factor each step, turning the total work into a converging geometric series $n + n/2 + n/4 + \cdots = O(n)$. Physically, each term in this series is one linear partition pass over the shrinking active window `[left, right]` after either `left` jumps past `pivotIndex` or `right` pulls back before it.

</div>

<figure>
<img src="../figures/ch14_kth_largest_element_trace.svg" alt="Randomized Quickselect Lomuto Invariant and Search-Space Pruning"/>
</figure>

For `nums = [3, 2, 1, 5, 6, 4]` and `k = 2` (`target = 6 - 2 = 4`), the active window `[left, right]` narrows strictly across iterations:

| Iteration | Active Range `[left, right]` | Chosen Pivot | Array After Partition | `pivotIndex` | Action vs. `target = 4` |
|-----------|------------------------------|--------------|-----------------------|--------------|-------------------------|
| `1` | `[0, 5]` | `6` | `[3, 2, 1, 5, 4, 6]` | `5` | `5 > 4` -> `right = 4` |
| `2` | `[0, 4]` | `2` | `[1, 2, 3, 5, 4, 6]` | `1` | `1 < 4` -> `left = 2` |
| `3` | `[2, 4]` | `5` | `[1, 2, 3, 4, 5, 6]` | `4` | `4 == 4` -> return `5` |

<div class="callout warn">
<span class="label">Pivot randomization and duplicates</span>

Choosing a deterministic pivot (such as `nums[right]`) degrades runtime to $\Theta(n^2)$ on already-sorted or reverse-sorted inputs because each partition shrinks the window by only $1$. Uniform random selection eliminates input-order bias, though arrays composed almost entirely of equal values still require three-way partitioning ([14.8](sort-colors.md)) to avoid quadratic Lomuto splits.

</div>

## Approach 1: Sort and Index ($O(n \log n)$)

Sorting the array and returning `nums[n - k]` requires $O(n \log n)$ time. Quickselect improves this to $O(n)$ expected time by avoiding sorting subarrays that cannot contain index `n - k`.

## Approach 2: Randomized Quickselect (Optimal)

```kotlin
import kotlin.random.Random

class KThLargestElementInArray {
    /**
     * Partition nums[left..right] around a random pivot (<= left, > right).
     * @return the pivot's final index
     */
    fun partition(nums: IntArray, left: Int, right: Int): Int {
        // Randomly select pivot index and swap with the last element
        val pivotIndex = Random.nextInt(left, right + 1)
        nums[pivotIndex] = nums[right].also { nums[right] = nums[pivotIndex] }
        val pivot = nums[right]

        var i = left                                  // boundary of "<= pivot" region
        for (j in left until right) {
            if (nums[j] <= pivot) {
                nums[i] = nums[j].also { nums[j] = nums[i] }
                i++
            }
        }
        nums[i] = nums[right].also { nums[right] = nums[i] }   // pivot to its final spot
        return i
    }

    /**
     * @param nums input array
     * @param k    1-indexed rank (largest)
     * @return     the k-th largest element
     */
    fun findKthLargest(nums: IntArray, k: Int): Int {
        var left = 0
        var right = nums.size - 1
        val target = nums.size - k                   // index of the k-th largest

        while (left <= right) {
            val pivotIndex = partition(nums, left, right)
            when {
                pivotIndex == target -> return nums[pivotIndex]
                pivotIndex < target -> left = pivotIndex + 1     // answer in the right side
                else -> right = pivotIndex - 1                   // answer in the left side
            }
        }
        return -1                                    // unreachable for valid k
    }
}
```

```java
import java.util.Random;

public class KthLargestElement {
    private final Random random = new Random();

    /**
     * @param nums input array
     * @param k    1-indexed rank (largest)
     * @return     the k-th largest element
     */
    public int findKthLargest(int[] nums, int k) {
        int left = 0, right = nums.length - 1;
        int target = nums.length - k;                // index of the k-th largest

        while (left <= right) {
            int pivotIndex = partition(nums, left, right);
            if (pivotIndex == target) return nums[pivotIndex];
            if (pivotIndex < target) left = pivotIndex + 1;
            else right = pivotIndex - 1;
        }

        return -1;
    }

    private int partition(int[] nums, int left, int right) {
        int pivotIdx = left + random.nextInt(right - left + 1);
        swap(nums, pivotIdx, right);                 // random pivot to the end
        int pivot = nums[right];

        int i = left;

        for (int j = left; j < right; j++) {
            if (nums[j] <= pivot) swap(nums, i++, j);
        }
        swap(nums, i, right);                        // pivot to its final spot
        return i;
    }

    private void swap(int[] a, int i, int j) {
        int t = a[i]; a[i] = a[j]; a[j] = t;
    }
}
```

```cpp
#include <cstdlib>
#include <vector>

class KthLargestElement {
    int partition(std::vector<int>& nums, int left, int right) {
        int pivotIdx = left + std::rand() % (right - left + 1);   // random pivot
        std::swap(nums[pivotIdx], nums[right]);
        int pivot = nums[right];

        int i = left;

        for (int j = left; j < right; j++) {
            if (nums[j] <= pivot) std::swap(nums[i++], nums[j]);
        }
        std::swap(nums[i], nums[right]);            // pivot to its final spot
        return i;
    }

public:
    /**
     * @param nums input array
     * @param k    1-indexed rank (largest)
     * @return     the k-th largest element
     */
    int findKthLargest(std::vector<int>& nums, int k) {
        int left = 0, right = nums.size() - 1;
        int target = nums.size() - k;               // index of the k-th largest

        while (left <= right) {
            int pivotIndex = partition(nums, left, right);
            if (pivotIndex == target) return nums[pivotIndex];
            if (pivotIndex < target) left = pivotIndex + 1;
            else right = pivotIndex - 1;
        }

        return -1;
    }
};
```

```python
import random

def find_kth_largest(nums: list[int], k: int) -> int:
    """
    @param nums: input array
    @param k:    1-indexed rank (largest)
    @return:     the k-th largest element
    """
    def partition(left: int, right: int) -> int:
        pivot_idx = random.randint(left, right)     # random pivot
        nums[pivot_idx], nums[right] = nums[right], nums[pivot_idx]
        pivot = nums[right]

        i = left

        for j in range(left, right):
            if nums[j] <= pivot:
                nums[i], nums[j] = nums[j], nums[i]
                i += 1
        nums[i], nums[right] = nums[right], nums[i]   # pivot to its final spot
        return i

    left, right = 0, len(nums) - 1
    target = len(nums) - k                          # index of the k-th largest

    while left <= right:
        pivot_index = partition(left, right)
        if pivot_index == target:
            return nums[pivot_index]
        if pivot_index < target:
            left = pivot_index + 1
        else:
            right = pivot_index - 1

    return -1
```

```rust
use rand::Rng;
use std::cmp::Ordering;

impl Solution {
    /// @param nums input array
    /// @param k    1-indexed rank (largest)
    /// @return     the k-th largest element
    pub fn find_kth_largest(mut nums: Vec<i32>, k: i32) -> i32 {
        fn partition(nums: &mut [i32], left: usize, right: usize) -> usize {
            let pivot_idx = rand::thread_rng().gen_range(left..=right);
            nums.swap(pivot_idx, right);
            let pivot = nums[right];

            let mut i = left;

            for j in left..right {
                if nums[j] <= pivot {
                    nums.swap(i, j);
                    i += 1;
                }
            }
            nums.swap(i, right);
            i
        }

        let (mut left, mut right) = (0, nums.len() - 1);
        let target = nums.len() - k as usize;

        while left <= right {
            let pivot_index = partition(&mut nums, left, right);
            match pivot_index.cmp(&target) {
                Ordering::Equal => return nums[pivot_index],
                Ordering::Less => left = pivot_index + 1,
                Ordering::Greater => right = pivot_index - 1,
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `nums = [3,2,1,5,6,4]`, `k = 2` (`target = 4`).

```
partition(0,5): random pivot, say 4 (value 6):
  partition around 6: [3,2,1,5,4,6], pivot at index 5.
  pivotIndex 5 > target 4 -> right = 4.  (answer is in the LEFT side)
partition(0,4): random pivot, say 1 (value 2):
  partition around 2: [1,2,3,5,4], pivot at index 1.
  pivotIndex 1 < target 4 -> left = 2.  (answer is in the RIGHT side)
partition(2,4): random pivot, say 3 (value 5):
  partition around 5: [1,2,3,4,5], pivot at index 4.
  pivotIndex 4 == target 4 -> return 5 ✓
```

At every iteration, only one side of the partition is retained, narrowing `[left, right]` while performing linear partition work over the active slice. Upon termination, the array is partially partitioned so that all elements at indices $\ge \text{target}$ are greater than or equal to `nums[target]`.

## Complexity

**Time.** Let $n$ be the number of elements in `nums`. Expected linear time arises from randomized pivots discarding one side per step, whereas worst-case quadratic time occurs if every pivot happens to be an extreme value:

$$
T(n) = O(n) \text{ average}, \quad O(n^2) \text{ worst (adversarial pivots)}
$$

In the loop, balanced pivots halve the active interval `[left, right]` on each pass, while an extreme pivot shrinks the interval by only $1$ element per pass.

**Space.** In-place partitioning with an iterative control loop:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **K Closest Points To Origin** ([14.3](k-closest-points-to-origin.md)): Uses the same quickselect loop with squared Euclidean distance as the partition key.
- **Top K Frequent Elements** ([14.7](top-k-frequent-elements-quickselect.md)): Applies quickselect over unique elements keyed by frequency.
- **Min-Heap Selection** ([7.1](../ch07-heaps/top-k-frequent-elements.md)): Maintains a size-$k$ min-heap in $O(n \log k)$ worst-case time and $O(k)$ space, contrasting worst-case guarantees against quickselect's expected linear time and constant auxiliary space.
- **Handling Heavy Duplicates:** Standard Lomuto partitioning can degrade to $O(n^2)$ when all elements are equal. Three-way partitioning (Dutch National Flag, [14.8](sort-colors.md)) groups elements equal to the pivot into a middle band, avoiding quadratic behavior on duplicate-heavy inputs.
