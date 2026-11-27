# 1.12 Median Of Two Sorted Arrays

> **Source:** [`src/main/kotlin/binarysearch/MedianOfTwoSortedARrays.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/MedianOfTwoSortedARrays.kt)
> **Pattern:** partition-based search · **Capstone page**

## The Problem

Given two **sorted** integer arrays `nums1` (of length $m$) and `nums2` (of length $n$), compute the **median** of the combined sorted sequence of length $m + n$ as a floating-point `Double` in $O(\log \min(m, n))$ time. If $m + n$ is odd, the median is the single middle element at 0-based index $(m + n - 1) / 2$ of the merged sorted array; if $m + n$ is even, the median is the arithmetic mean of the two middle elements at indices $(m + n) / 2 - 1$ and $(m + n) / 2$.

- Constraints: $0 \le m, n \le 10^3$, $m + n \ge 1$, and all elements fit within a 32-bit signed integer.

## Examples

```
Example 1
Input:  nums1 = [1, 3], nums2 = [2]
Output: 2.0
Explanation: The merged sorted sequence is [1, 2, 3] of odd length 3. The middle element at index 1 is 2, so the median is 2.0.

Example 2
Input:  nums1 = [1, 2], nums2 = [3, 4]
Output: 2.5
Explanation: The merged sorted sequence is [1, 2, 3, 4] of even length 4. The two middle elements are 2 and 3, so the median is (2 + 3) / 2 = 2.5.

Example 3
Input:  nums1 = [], nums2 = [1]
Output: 1.0
Explanation: One input array is empty, so the merged sequence is [1] of length 1 and its median is 1.0.
```

<figure>
<img src="../figures/ch01_median_of_two_sorted_arrays.svg" alt="Median Of Two Sorted Arrays diagram"/>
</figure>

## Intuition: Binary Search on a Partition

Consider `nums1 = [1, 2]` and `nums2 = [3, 4]`. Together they have `4` elements, so the median sits between the `2` smallest elements (left half) and the `2` largest elements (right half). Suppose a cut takes `1` element from `nums1` (`[1 | 2]`), which forces taking `1` element from `nums2` (`[3 | 4]`) so the left half has size `2`. Comparing across the cuts shows `3 > 2`, meaning `3` from `nums2` is larger than `2` from `nums1` and does not belong on the left. Moving the cut in `nums1` one step right to `[1, 2 | ]` forces the cut in `nums2` one step left to `[ | 3, 4]`. Now every element on the left (`1, 2`) is at most every element on the right (`3, 4`), and the median is the average of the largest left border (`2`) and smallest right border (`3`), giving `2.5`.

In general, let $m$ and $n$ be the lengths of `nums1` and `nums2`. The median divides the combined sorted sequence into a left half and a right half of equal size (with the left half holding one extra element when $m + n$ is odd). Rather than merging the two arrays, the algorithm determines **where the partition boundary falls within each array**.

Let `partitionX` denote the number of elements contributed by `nums1` to the left half, and let `partitionY` denote the number contributed by `nums2`. Balancing the two halves requires:

$$
\text{partitionX} + \text{partitionY} = \frac{m + n + 1}{2} \quad \text{(integer division)}
$$

In the algorithm, this equation eliminates one degree of freedom: choosing `partitionX` immediately fixes `partitionY = (m + n + 1) / 2 - partitionX`, so the binary search only needs to search over `partitionX`.

Let `leftX = nums1[partitionX - 1]` and `rightX = nums1[partitionX]` be the elements immediately bordering the cut in `nums1`, and define `leftY` and `rightY` analogously for `nums2`. Because each individual array is already sorted (`leftX <= rightX` and `leftY <= rightY`), the combined partition is **valid** if and only if every element in the left half is less than or equal to every element in the right half:

$$
\text{leftX} \le \text{rightY} \quad \text{and} \quad \text{leftY} \le \text{rightX}
$$

Each violated inequality directly chooses which pointer moves: if `leftX > rightY`, too many elements were placed from `nums1` into the left half, so `partitionX` must move left (`end = partitionX - 1`); if `leftY > rightX`, too few elements were placed from `nums1` into the left half, so `partitionX` must move right (`start = partitionX + 1`). Each comparison eliminates half of the remaining candidate cut positions, yielding a binary search over `partitionX`.

The search ranges over `partitionX ∈ [0, m]`, where `nums1` is guaranteed to be the shorter array ($m \le n$). Once a valid partition is found, the median is determined directly from the four border elements:

$$
\text{median} =
\begin{cases}
\max(\text{leftX}, \text{leftY}), & m + n \text{ odd} \\\\[2mm]
\dfrac{\max(\text{leftX},\text{leftY}) + \min(\text{rightX},\text{rightY})}{2}, & m + n \text{ even}
\end{cases}
$$

Physically, $\max(\text{leftX}, \text{leftY})$ is the rightmost element of the combined left half, and $\min(\text{rightX}, \text{rightY})$ is the leftmost element of the combined right half, so reading those two values yields the exact median in $O(1)$ time without ever merging the arrays.

Empty sides at the array boundaries are represented by sentinels: $-\infty$ for a missing left element and $+\infty$ for a missing right element (`Int.MIN_VALUE` and `Int.MAX_VALUE` in fixed-width integer code). These sentinels allow boundary partitions to satisfy the cross-inequalities without special-case branches.

**Why search the shorter array?** The complementary cut `partitionY = (m + n + 1) / 2 - partitionX` must remain within `[0, n]`. If binary search operated on the longer array, extreme values of `partitionX` could push `partitionY` outside `[0, n]`. Swapping the arguments whenever `nums1.size > nums2.size` guarantees $0 \le \text{partitionY} \le n$ for every `partitionX ∈ [0, m]` and tightens the running time to $O(\log \min(m, n))$.

## Approach 1: Merge and Select

Merge both sorted arrays into a single sorted sequence in $O(m + n)$ time and read the middle element (or the average of the two middle elements). While straightforward, this linear scan exceeds the required $O(\log \min(m, n))$ time bound.

## Approach 2: Partition Binary Search (Optimal)

```kotlin
/**
 * @param nums1 the first sorted array (may be empty)
 * @param nums2 the second sorted array (may be empty)
 * @return      the median of the combined sorted sequence as a Double
 */
fun findMedianSortedArrays(nums1: IntArray, nums2: IntArray): Double {
    // Always binary search the SMALLER array: keeps partitionY in bounds.
    if (nums1.size > nums2.size) {
        return findMedianSortedArrays(nums2, nums1)
    }

    val m = nums1.size
    val n = nums2.size
    var start = 0
    var end = m

    while (start <= end) {
        val partitionX = (start + end) / 2
        val partitionY = (m + n + 1) / 2 - partitionX   // balance the halves

        // Sentinels: nonexistent left cells are -inf, right cells are +inf.
        val leftX  = nums1.getOrNull(partitionX - 1) ?: Int.MIN_VALUE
        val rightX = nums1.getOrNull(partitionX) ?: Int.MAX_VALUE
        val leftY  = nums2.getOrNull(partitionY - 1) ?: Int.MIN_VALUE
        val rightY = nums2.getOrNull(partitionY) ?: Int.MAX_VALUE

        when {
            // Valid split: everything left <= everything right.
            leftX <= rightY && leftY <= rightX -> {
                return if ((m + n) % 2 == 0) {
                    (maxOf(leftX, leftY) + minOf(rightX, rightY)) / 2.0
                } else {
                    maxOf(leftX, leftY).toDouble()
                }
            }
            // Too many elements taken from nums1: push partitionX left.
            leftX > rightY -> end = partitionX - 1
            // Too few from nums1: push partitionX right.
            else           -> start = partitionX + 1
        }
    }
    return -1.0 // Unreachable for valid inputs
}
```

```java
public class MedianOfTwoSortedArrays {
    /**
     * @param nums1 the first sorted array (may be empty)
     * @param nums2 the second sorted array (may be empty)
     * @return      the median of the combined sorted sequence
     */
    public double findMedianSortedArrays(int[] nums1, int[] nums2) {
        if (nums1.length > nums2.length) return findMedianSortedArrays(nums2, nums1);
        int m = nums1.length, n = nums2.length;
        int start = 0, end = m;

        while (start <= end) {
            int partitionX = (start + end) / 2;
            int partitionY = (m + n + 1) / 2 - partitionX;

            int leftX  = partitionX - 1 >= 0 ? nums1[partitionX - 1] : Integer.MIN_VALUE;
            int rightX = partitionX < m ? nums1[partitionX] : Integer.MAX_VALUE;
            int leftY  = partitionY - 1 >= 0 ? nums2[partitionY - 1] : Integer.MIN_VALUE;
            int rightY = partitionY < n ? nums2[partitionY] : Integer.MAX_VALUE;

            if (leftX <= rightY && leftY <= rightX) {
                if ((m + n) % 2 == 0) {
                    return (Math.max(leftX, leftY) + Math.min(rightX, rightY)) / 2.0;
                }

                return Math.max(leftX, leftY);
            }
            if (leftX > rightY) end = partitionX - 1;
            else start = partitionX + 1;
        }

        return -1.0;
    }
}
```

```cpp
#include <vector>
#include <algorithm>
#include <climits>

class MedianOfTwoSortedArrays {
public:
    /**
     * @param nums1 the first sorted array (may be empty)
     * @param nums2 the second sorted array (may be empty)
     * @return      the median of the combined sorted sequence
     */
    double findMedianSortedArrays(std::vector<int> nums1, std::vector<int> nums2) {
        if (nums1.size() > nums2.size()) return findMedianSortedArrays(nums2, nums1);
        int m = (int)nums1.size(), n = (int)nums2.size();
        int start = 0, end = m;

        while (start <= end) {
            int partitionX = (start + end) / 2;
            int partitionY = (m + n + 1) / 2 - partitionX;

            int leftX  = partitionX - 1 >= 0 ? nums1[partitionX - 1] : INT_MIN;
            int rightX = partitionX < m ? nums1[partitionX] : INT_MAX;
            int leftY  = partitionY - 1 >= 0 ? nums2[partitionY - 1] : INT_MIN;
            int rightY = partitionY < n ? nums2[partitionY] : INT_MAX;

            if (leftX <= rightY && leftY <= rightX) {
                if ((m + n) % 2 == 0) {
                    return (std::max(leftX, leftY) + std::min(rightX, rightY)) / 2.0;
                }

                return std::max(leftX, leftY);
            }
            if (leftX > rightY) end = partitionX - 1;
            else start = partitionX + 1;
        }

        return -1.0;
    }
};
```

```python
def find_median_sorted_arrays(nums1: list[int], nums2: list[int]) -> float:
    """
    @param nums1: the first sorted array (may be empty)
    @param nums2: the second sorted array (may be empty)
    @return:      the median of the combined sorted sequence
    """
    if len(nums1) > len(nums2):
        return find_median_sorted_arrays(nums2, nums1)   # search the smaller array

    m, n = len(nums1), len(nums2)
    start, end = 0, m
    import sys
    NEG, POS = -sys.maxsize - 1, sys.maxsize

    while start <= end:
        partition_x = (start + end) // 2
        partition_y = (m + n + 1) // 2 - partition_x

        left_x  = nums1[partition_x - 1] if partition_x - 1 >= 0 else NEG
        right_x = nums1[partition_x] if partition_x < m else POS
        left_y  = nums2[partition_y - 1] if partition_y - 1 >= 0 else NEG
        right_y = nums2[partition_y] if partition_y < n else POS

        if left_x <= right_y and left_y <= right_x:
            if (m + n) % 2 == 0:
                return (max(left_x, left_y) + min(right_x, right_y)) / 2.0

            return float(max(left_x, left_y))
        if left_x > right_y:
            end = partition_x - 1
        else:
            start = partition_x + 1

    return -1.0
```

```rust
impl Solution {
    /// @param nums1 the first sorted array (may be empty)
    /// @param nums2 the second sorted array (may be empty)
    /// @return      the median of the combined sorted sequence
    pub fn find_median_sorted_arrays(nums1: Vec<i32>, nums2: Vec<i32>) -> f64 {
        if nums1.len() > nums2.len() {
            return Self::find_median_sorted_arrays(nums2, nums1);
        }
        let (m, n) = (nums1.len(), nums2.len());
        let (mut start, mut end) = (0usize, m);

        while start <= end {
            let px = start + (end - start) / 2;
            let py = (m + n + 1) / 2 - px;

            let left_x = nums1.get(px.wrapping_sub(1)).map_or(i32::MIN, |&v| v);
            let right_x = nums1.get(px).map_or(i32::MAX, |&v| v);
            let left_y = nums2.get(py.wrapping_sub(1)).map_or(i32::MIN, |&v| v);
            let right_y = nums2.get(py).map_or(i32::MAX, |&v| v);

            if left_x <= right_y && left_y <= right_x {
                let left_max = left_x.max(left_y) as f64;
                return if (m + n) % 2 == 0 {
                    (left_max + right_x.min(right_y) as f64) / 2.0
                } else {
                    left_max
                };
            }
            if left_x > right_y {
                end = px - 1; // guaranteed px > 0 since left_x > i32::MIN
            } else {
                start = px + 1;
            }
        }
        unreachable!("valid sorted inputs always have a median partition")
    }
}
```

## Dry Run

**Input:** `nums1 = [1, 3]`, `nums2 = [2]`. After swapping to search the shorter array or tracing with $m = 2, n = 1, m + n = 3$ (odd, so the median is the maximum of the left halves):

```
start=0  end=2  partitionX=1  partitionY=(3+1)/2 - 1 = 1
  leftX = nums1[0] = 1        rightX = nums1[1] = 3
  leftY = nums2[0] = 2        rightY = +inf (partitionY = 1 == n)
  leftX(1) <= rightY(inf) ✓   leftY(2) <= rightX(3) ✓  -> VALID
  odd -> return max(1, 2) = 2.0 ✓
```

Partition layout:

```
nums1: [1 | 3]        partitionX = 1 (take 1 into the left half)
nums2: [2 | ]         partitionY = 1 (take 2 into the left half)
left half  = {1, 2}   right half = {3}
median = max(1, 2) = 2 ✓
```

**Input:** `nums1 = [1, 2]`, `nums2 = [3, 4]`. Here $m + n = 4$ (even, so the median is the average of the two central values):

```
start=0  end=2  partitionX=1  partitionY=(4+1)/2 - 1 = 1
  leftX=1  rightX=2  leftY=3  rightY=4
  leftX(1) <= rightY(4) ✓   leftY(3) <= rightX(2)? NO  -> leftY > rightX: take MORE from nums1 -> start=2
start=2  end=2  partitionX=2  partitionY=2 - 2 = 0
  leftX = nums1[1] = 2    rightX = +inf
  leftY = -inf            rightY = nums2[0] = 3
  leftX(2) <= rightY(3) ✓  leftY(-inf) <= rightX(inf) ✓ -> VALID
  even -> (max(2, -inf) + min(inf, 3)) / 2 = (2 + 3) / 2 = 2.5 ✓
```

Final partition layout:

```
nums1: [1, 2 | ]      partitionX = 2 (take both into the left half)
nums2: [   | 3, 4]    partitionY = 0 (take none)
left half  = {1, 2}   right half = {3, 4}
median = (max(2, -inf) + min(inf, 3)) / 2 = 2.5 ✓
```

The sentinels (`-inf` and `+inf`) allow empty partitions on either side to pass through the same median formula without special-case branches.

## Complexity

**Time.** The binary search operates over `partitionX ∈ [0, m]` with $m = \min(m, n)$ after the initial swap, performing $O(1)$ work per iteration:

$$
T(m, n) = O(\log \min(m, n))
$$

This improves upon the $O(\log(m + n))$ $k$-th element elimination method and matches the comparison-based lower bound.

**Space.** $O(1)$.

## Variants and Follow-Ups

- **Kth Element of Two Sorted Arrays:** Generalizes the partition formulation by replacing $(m + n + 1) / 2$ with $k$ and restricting `partitionX` to $[\max(0, k - n), \min(m, k)]$.
- **Median of a Data Stream** ([`src/main/kotlin/heap/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/heap/)): Addresses the dynamic streaming setting using two heaps (a max-heap for the lower half and a min-heap for the upper half), supporting $O(\log n)$ insertions and $O(1)$ median queries.
- **Follow-up question:** *"Why must `partitionY` remain within `[0, n]`?"* Values outside `[0, n]` would index beyond the bounds of `nums2` and represent an invalid partition. Enforcing $m \le n$ guarantees $0 \le (m + n + 1) / 2 - x \le n$ for every $x \in [0, m]$: at $x = 0$, $\text{partitionY} = (m + n + 1) / 2 \le n$ (since $m \le n$); at $x = m$, $\text{partitionY} = (n - m + 1) / 2 \ge 0$.
- **Follow-up question:** *"Why use `(m + n + 1) / 2` instead of `(m + n) / 2`?"* Adding `1` ensures the left half contains at least as many elements as the right half. When $m + n$ is odd, the median is always the maximum of the left half (`max(leftX, leftY)`), eliminating any branch on which side holds the extra element.
