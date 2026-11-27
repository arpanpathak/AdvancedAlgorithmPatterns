# 1.4 Find K Closest Elements

> **Source:** [`src/main/kotlin/binarysearch/FindKClosestElements.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/FindKClosestElements.kt)
> **Pattern:** binary search on the *start index* · **Core page** (the heap version is a famous follow-up)

## The Problem

Given a **sorted** array `arr`, an integer `k`, and a target integer `x`, return the `k` elements of `arr` that are **closest** to `x` by absolute difference, arranged in **ascending sorted order**.

Ties are resolved in favor of the **smaller** value: if two elements satisfy $|a - x| = |b - x|$ with $a < b$, then $a$ is strictly preferred over $b$.

- Constraints: $1 \le k \le n \le 10^4$, with `arr` sorted in non-decreasing order.

## Examples

```
Input:  arr = [1, 2, 3, 4, 5], k = 4, x = 3
Output: [1, 2, 3, 4]
Explanation: distances from 3: 1→2, 2→1, 3→0, 4→1, 5→2. The 4 smallest are 1,2,3,4.

Input:  arr = [1, 2, 3, 4, 5], k = 4, x = -1
Output: [1, 2, 3, 4]
Explanation: everything is to the right; the 4 smallest values are closest.

Input:  arr = [1, 1, 1, 10, 10, 10], k = 1, x = 9
Output: [10]
Explanation: |1−9| = 8 vs |10−9| = 1 → the single 10 is closest.
```

<figure>
<img src="../figures/ch01_find_k_closest_elements.svg" alt="Find K Closest Elements diagram"/>
</figure>

## Intuition: Binary Search Over the Window Start Index

Plot the sorted array `[1, 2, 3, 4, 5]` on a number line and mark the target `x = 3`. The `k = 4` elements closest to `3` can never have a gap in the middle. If a subset picks `1` and `4` while skipping `2`, the skipped value `2` sits strictly closer to `3` than `1` does, so swapping `1` out for `2` always produces a closer group. Because the array is sorted, the answer is always a **contiguous window of `k` elements** starting at some index `left` between `0` and `n - k`.

**Contiguity Proof.** Take any three elements from the sorted array with values $a \le b \le c$ and any target $x$. Since $b$ lies between $a$ and $c$ on the number line, $b$ cannot be farther from $x$ than both endpoints simultaneously:

$$
|b - x| \le \max(|a - x|, |c - x|)
$$

If a candidate $k$-element subset included both outer values $a$ and $c$ while omitting the interior value $b$, replacing the farther endpoint with $b$ would either strictly decrease the distance to $x$ or break a tie in favor of the smaller value (if $c$ was replaced by $b < c$). Therefore, an optimal $k$-element subset can never contain a gap and must be a contiguous subarray $\text{arr}[s \dots s + k - 1]$ for some starting index $s \in [0, n - k]$.

Now compare two neighboring windows of size `k`:
- Window A starts at `mid`: `arr[mid .. mid + k - 1]`
- Window B shifts one step right: `arr[mid + 1 .. mid + k]`

Both windows share the exact same `k - 1` middle elements. The only difference is dropping the left edge `arr[mid]` and adding the new right edge `arr[mid + k]`.

<figure>
<img src="../figures/ch01_find_k_closest_elements_trace.svg" alt="Comparing adjacent windows for Find K Closest Elements"/>
</figure>

To decide whether shifting right improves the window, compare how far `x` sits from those two edges using signed distances `x - arr[mid]` and `arr[mid + k] - x`:

- If `x - arr[mid] > arr[mid + k] - x`, the new right element `arr[mid + k]` is strictly closer to `x` than the old left element `arr[mid]`. Shifting right helps, so every start index at or before `mid` can be discarded (`left = mid + 1`).
- Otherwise, `arr[mid]` is closer to `x` (or tied, and the tie-breaker prefers the smaller left value `arr[mid]`). Shifting right does not help, so the optimal start lies at `mid` or to its left (`right = mid`).

<div class="callout keyidea">
<span class="label">Key idea</span>

Using signed subtraction `x - arr[mid] > arr[mid + k] - x` instead of `abs(...)` handles duplicate values cleanly: when `arr[mid] == arr[mid + k]`, both sides can lie to the left or right of `x`, and signed comparison still points in the exact direction of `x`.

</div>

## Approach 1: Binary Search on the Window Start (Optimal)

```kotlin
/**
 * @param arr the sorted array to search in
 * @param k   the number of closest elements to return
 * @param x   the target value to be close to
 * @return    the k closest elements, in sorted order
 */
fun findClosestElements(arr: IntArray, k: Int, x: Int): List<Int> {
    // The optimal window starts somewhere in [0, arr.size - k].
    var (left, right) = 0 to arr.size - k

    while (left < right) {
        val mid = left + (right - left) / 2
        // Compare the left edge of window(mid) with the element just past its right edge.
        // If x - arr[mid] > arr[mid + k] - x, then arr[mid + k] is closer to x than
        // arr[mid] is, so shifting the window right improves it -> move left past mid.
        when {
            x - arr[mid] > arr[mid + k] - x -> left = mid + 1
            else                             -> right = mid
        }
    }
    return arr.toList().subList(left, left + k)
}
```

```java
import java.util.*;

public class FindKClosestElements {
    /**
     * @param arr the sorted array to search in
     * @param k   the number of closest elements to return
     * @param x   the target value to be close to
     * @return    the k closest elements, in sorted order
     */
    public List<Integer> findClosestElements(int[] arr, int k, int x) {
        int left = 0, right = arr.length - k;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (x - arr[mid] > arr[mid + k] - x) {
                left = mid + 1;          // right edge is closer -> shift window right
            } else {
                right = mid;             // keep window at or left of mid
            }
        }
        List<Integer> result = new ArrayList<>();

        for (int i = left; i < left + k; i++) result.add(arr[i]);
        return result;
    }
}
```

```cpp
#include <vector>

class FindKClosestElements {
public:
    /**
     * @param arr the sorted array to search in
     * @param k   the number of closest elements to return
     * @param x   the target value to be close to
     * @return    the k closest elements, in sorted order
     */
    std::vector<int> findClosestElements(const std::vector<int>& arr, int k, int x) {
        int left = 0, right = (int)arr.size() - k;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (x - arr[mid] > arr[mid + k] - x) {
                left = mid + 1;
            } else {
                right = mid;
            }
        }

        return std::vector<int>(arr.begin() + left, arr.begin() + left + k);
    }
};
```

```python
def find_closest_elements(arr: list[int], k: int, x: int) -> list[int]:
    """
    @param arr: the sorted array to search in
    @param k:   the number of closest elements to return
    @param x:   the target value to be close to
    @return:    the k closest elements, in sorted order
    """
    left, right = 0, len(arr) - k

    while left < right:
        mid = left + (right - left) // 2
        # arr[mid + k] closer to x than arr[mid]? Then shift the window right.
        if x - arr[mid] > arr[mid + k] - x:
            left = mid + 1
        else:
            right = mid

    return arr[left:left + k]
```

```rust
impl Solution {
    /// @param arr the sorted array to search in
    /// @param k   the number of closest elements to return
    /// @param x   the target value to be close to
    /// @return    the k closest elements, in sorted order
    pub fn find_closest_elements(arr: Vec<i32>, k: i32, x: i32) -> Vec<i32> {
        let k = k as usize;
        let (mut left, mut right) = (0usize, arr.len() - k);

        while left < right {
            let mid = left + (right - left) / 2;
            if x - arr[mid] > arr[mid + k] - x {
                left = mid + 1;
            } else {
                right = mid;
            }
        }
        arr[left..left + k].to_vec()
    }
}
```

## Approach 2: Max-Heap of Size k (Unsorted-Input Alternative)

This alternative applies even when `arr` is **unsorted**. Maintain a max-heap of size at most `k` holding the `k` closest elements observed so far; whenever the heap size exceeds `k`, evict the root. Ordering the max-heap by `(distance, value)` places the largest distance (and, on a tie, the largest value) at the root, ensuring that smaller values are retained whenever distances are equal.

```kotlin
/**
 * @param arr the array (sorted or not) to search in
 * @param k   the number of closest elements to return
 * @param x   the target value to be close to
 * @return    the k closest elements, in sorted order
 */
fun findClosestElementsHeap(arr: IntArray, k: Int, x: Int): List<Int> {
    // Max-heap on (distance from x, value): comparator returns positive when b is "bigger" = worse.
    val priorityQueue = PriorityQueue<Int> { a, b ->
        val diffA = abs(a - x)
        val diffB = abs(b - x)
        if (diffA == diffB) b - a else diffB - diffA
    }
    for (element in arr) {
        priorityQueue.offer(element)
        if (priorityQueue.size > k) priorityQueue.poll()   // evict the worst
    }
    return priorityQueue.sorted()
}
```

```java
import java.util.*;

public class FindKClosestElementsHeap {
    /**
     * @param arr the array (sorted or not) to search in
     * @param k   the number of closest elements to return
     * @param x   the target value to be close to
     * @return    the k closest elements, in sorted order
     */
    public List<Integer> findClosestElements(int[] arr, int k, int x) {
        PriorityQueue<Integer> pq = new PriorityQueue<>((a, b) -> {
            int da = Math.abs(a - x), db = Math.abs(b - x);
            return da == db ? b - a : db - da;   // max-heap on (distance, value)
        });

        for (int element : arr) {
            pq.offer(element);
            if (pq.size() > k) pq.poll();
        }
        List<Integer> result = new ArrayList<>(pq);
        Collections.sort(result);
        return result;
    }
}
```

```cpp
#include <vector>
#include <queue>
#include <algorithm>

class FindKClosestElementsHeap {
public:
    /**
     * @param arr the array (sorted or not) to search in
     * @param k   the number of closest elements to return
     * @param x   the target value to be close to
     * @return    the k closest elements, in sorted order
     */
    std::vector<int> findClosestElements(const std::vector<int>& arr, int k, int x) {
        auto worse = [x](int a, int b) {
            int da = std::abs(a - x), db = std::abs(b - x);
            return da == db ? a < b : da < db;   // max-heap: "less" means "worse" on top
        };
        std::priority_queue<int, std::vector<int>, decltype(worse)> pq(worse);

        for (int element : arr) {
            pq.push(element);
            if ((int)pq.size() > k) pq.pop();
        }
        std::vector<int> result;

        while (!pq.empty()) { result.push_back(pq.top()); pq.pop(); }
        std::sort(result.begin(), result.end());
        return result;
    }
};
```

```python
def find_closest_elements_heap(arr: list[int], k: int, x: int) -> list[int]:
    """
    @param arr: the array (sorted or not) to search in
    @param k:   the number of closest elements to return
    @param x:   the target value to be close to
    @return:    the k closest elements, in sorted order
    """
    import heapq
    heap: list[tuple[int, int]] = []            # max-heap keyed by (-distance, -value)

    for element in arr:
        heapq.heappush(heap, (-abs(element - x), -element))
        if len(heap) > k:
            heapq.heappop(heap)                 # evict the worst

    return sorted(-neg_value for _, neg_value in heap)
```

```rust
use std::collections::BinaryHeap;

impl Solution {
    /// @param arr the array (sorted or not) to search in
    /// @param k   the number of closest elements to return
    /// @param x   the target value to be close to
    /// @return    the k closest elements, in sorted order
    pub fn find_closest_elements_heap(arr: Vec<i32>, k: i32, x: i32) -> Vec<i32> {
        let mut heap = BinaryHeap::new();

        for element in arr {
            heap.push(((element - x).abs(), element));
            if heap.len() > k as usize {
                heap.pop();
            }
        }
        let mut result: Vec<i32> = heap.into_iter().map(|(_, val)| val).collect();
        result.sort_unstable();
        result
    }
}
```

**Complexity comparison:** The max-heap requires $O(n \log k)$ time ($n$ insertions and at most $n - k$ evictions, plus $O(k \log k)$ to sort the final output) and $O(k)$ auxiliary space. The binary search approach requires $O(\log(n - k))$ search time and $O(1)$ extra space beyond the $O(k)$ output slice. When `arr` is sorted, binary search is strictly superior; when `arr` is unsorted, the bounded max-heap avoids sorting the entire array.

## Dry Run (Binary Search Approach)

**Input:** `arr = [1, 2, 3, 4, 5]`, `k = 4`, `x = 3`. The candidate start-index interval is $[0, 1]$:

```
left=0  right=1  mid=0
  x - arr[0] = 3 - 1 = 2
  arr[0+4] - x = arr[4] - 3 = 5 - 3 = 2
  2 > 2 is FALSE  -> right = 0
left=0  right=0  -> return arr[0..4] = [1, 2, 3, 4] ✓
```

This trace demonstrates the tie-breaking rule: window `[1, 2, 3, 4]` (distances `2, 1, 0, 1`) and window `[2, 3, 4, 5]` (distances `1, 0, 1, 2`) have identical boundary distances, and the strict `>` inequality retains the leftward window with the smaller values.

**Input:** `arr = [1, 2, 3, 4, 5]`, `k = 4`, `x = -1`. The candidate start-index interval is $[0, 1]$:

```
left=0  right=1  mid=0
  x - arr[0] = -1 - 1 = -2
  arr[4] - x = 5 - (-1) = 6
  -2 > 6 is FALSE -> right = 0
return [1, 2, 3, 4] ✓   (leftmost window wins)
```

**Input:** `arr = [1, 1, 1, 10, 10, 10]`, `k = 1`, `x = 9`. The candidate start-index interval is $[0, 5]$:

```
left=0  right=5  mid=2
  x - arr[2] = 9 - 1 = 8
  arr[3] - x = 10 - 9 = 1
  8 > 1 TRUE -> left = 3
left=3  right=5  mid=4
  x - arr[4] = 9 - 10 = -1
  arr[5] - x = 10 - 9 = 1
  -1 > 1 FALSE -> right = 4
left=3  right=4  mid=3
  x - arr[3] = 9 - 10 = -1
  arr[4] - x = 10 - 9 = 1
  -1 > 1 FALSE -> right = 3
return arr[3..4] = [10] ✓
```

## Complexity

**Binary search approach.** The start-index space contains $n - k + 1$ candidates; halving requires $\lceil \log_2(n - k + 1) \rceil$ comparisons of $O(1)$ cost each, followed by copying the $k$-element slice:

$$
T(n) = O(\log(n - k) + k), \qquad S(n) = O(k) \text{ (the output)}
$$

**Heap approach.** Each of the $n$ elements is inserted once ($O(\log k)$) and evicted at most once ($O(\log k)$), followed by sorting the $k$ surviving elements:

$$
T(n) = O(n \log k), \qquad S(n) = O(k)
$$

## Variants and Follow-Ups

- **K Closest Points to Origin** ([`src/main/kotlin/heap/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/heap/)): Uses the same bounded max-heap pattern with Euclidean distance in $\mathbb{R}^2$. Because points in two dimensions lack a single total order compatible with distance to the origin, the binary-search window reduction does not apply, making a heap or quickselect the standard solution.
- **Contiguity proof:** For any sorted triple $a \le b \le c$ and any target $x$, convexity of $|\cdot - x|$ implies $|b - x| \le \max(|a - x|, |c - x|)$. Hence an interior element can never be strictly farther from $x$ than both surrounding elements, guaranteeing that the optimal $k$-subset forms a contiguous subarray.
- **Strict versus non-strict comparison:** Using `>` rather than `>=` directs equal-distance comparisons into the `right = mid` branch, biasing convergence toward the smaller starting index and satisfying the problem's tie-breaking specification. Using signed differences `x - arr[mid] > arr[mid + k] - x` instead of `abs` also handles duplicate elements correctly when `arr[mid] == arr[mid + k]`.
